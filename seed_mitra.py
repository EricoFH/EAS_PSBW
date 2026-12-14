from app import app
from models import db, TokoMitra, User

DATA_MITRA = [
    {
        "kode": "TKO-001",
        "nama": "ATK Mitra Ketintang",
        "alamat": "Jl. Ketintang Barat No. 45, Gayungan, Surabaya",
        "telepon": "081234567801",
        "username": "mitra_ketintang",
        "password": "mitra123",
    },
    {
        "kode": "TKO-002",
        "nama": "ATK Mitra Gubeng",
        "alamat": "Jl. Gubeng Kertajaya VII No. 12, Gubeng, Surabaya",
        "telepon": "081234567802",
        "username": "mitra_gubeng",
        "password": "mitra123",
    },
    {
        "kode": "TKO-003",
        "nama": "ATK Mitra Rungkut",
        "alamat": "Jl. Rungkut Madya No. 88, Gunung Anyar, Surabaya",
        "telepon": "081234567803",
        "username": "mitra_rungkut",
        "password": "mitra123",
    },
]

with app.app_context():
    for item in DATA_MITRA:
        toko = TokoMitra.query.filter_by(kode=item["kode"]).first()
        if not toko:
            toko = TokoMitra(
                kode=item["kode"],
                nama=item["nama"],
                alamat=item["alamat"],
                telepon=item["telepon"],
            )
            db.session.add(toko)
            db.session.flush()

        akun = User.query.filter_by(username=item["username"]).first()
        if not akun:
            akun = User(
                username=item["username"],
                role="mitra",
                toko_id=toko.id,
            )
            akun.set_password(item["password"])
            db.session.add(akun)

    db.session.commit()
    print("Berhasil mengisi 3 toko mitra cabang Surabaya beserta akun login-nya!")