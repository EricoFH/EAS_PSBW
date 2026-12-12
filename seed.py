from app import app
from models import db, Kategori, Barang, User
from data import KATEGORI, BARANG

with app.app_context():
    if not db.session.scalar(db.select(Kategori).limit(1)):
        kat = {n: Kategori(nama=n) for n in KATEGORI}
        db.session.add_all(kat.values())
        for b in BARANG:
            db.session.add(Barang(kode=b["kode"], nama=b["nama"], stok=b["stok"],
                                  stok_min=b["stok_min"], harga=b["harga"],
                                  kategori=kat[b["kategori"]]))
        for u, p, r in (("admin", "admin123", "admin"), ("staf", "staf1234", "staf")):
            x = User(username=u, role=r); x.set_password(p); db.session.add(x)
        db.session.commit()