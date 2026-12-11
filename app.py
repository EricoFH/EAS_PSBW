# app.py
# ETS - Prototipe antarmuka Sistem Informasi Manajemen Inventaris (InvenTrack)
# Framework: Flask, Template: SB Admin 2 (Start Bootstrap, lisensi MIT)

from flask import (
    Flask, render_template, request, redirect, url_for, flash, abort, session
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate

from data import BARANG, KATEGORI, KELOMPOK
from config import Config
from auth import login_required, role_required
from forms import BarangForm, KontakForm, LoginForm
from models import db, Barang, Kategori, User

app = Flask(__name__)
app.config.from_object(Config)
csrf = CSRFProtect(app)

db.init_app(app)
migrate = Migrate(app, db)

APP_INFO = {
    "nama": "InvenTrack",
    "deskripsi": "Sistem Informasi Manajemen Inventaris Toko Alat Tulis",
    "versi": "1.0 (prototipe)",
    "tahun": 2026,
}

USERS = {
    "admin": {"password": generate_password_hash("admin123"), "role": "admin"},
    "staf":  {"password": generate_password_hash("staf1234"), "role": "staf"},
}

# Fungsi bantu

def pilihan_kategori():
    return [(k.id, k.nama) for k in db.session.execute(db.select(Kategori).order_by(Kategori.id)).scalars()]

@app.context_processor
def data_global():
    menipis = db.session.execute(
        db.select(Barang).where(Barang.stok <= Barang.stok_min)).scalars().all()
    return {"app_info": APP_INFO, "notif_stok": menipis}

@app.route("/")
@login_required
def dashboard():
    semua = db.session.execute(db.select(Barang)).scalars().all()
    kategori_all = db.session.execute(db.select(Kategori).order_by(Kategori.id)).scalars().all()
    terbaru = db.session.execute(db.select(Barang).order_by(Barang.id.desc()).limit(5)).scalars().all()
    return render_template(
        "dashboard.html",
        jumlah_jenis=len(semua),
        total_stok=sum(b.stok for b in semua),
        nilai_inventori=sum(b.stok * b.harga for b in semua),
        menipis=[b for b in semua if b.menipis],
        label_grafik=[k.nama for k in kategori_all],
        nilai_grafik=[sum(b.stok for b in k.barang) for k in kategori_all],
        terbaru=terbaru)

@app.route("/barang")
@login_required
def barang():
    q = request.args.get("q", "").strip()
    stmt = db.select(Barang).order_by(Barang.id)
    if q:
        stmt = stmt.where(Barang.nama.ilike(f"%{q}%"))
    return render_template("barang.html", daftar=db.session.execute(stmt).scalars().all(), q=q)

@app.route("/barang/tambah", methods=["GET", "POST"])
@login_required
@role_required("admin", "staf")
def tambah_barang():
    form = BarangForm()
    form.kategori_id.choices = pilihan_kategori()
    if form.validate_on_submit():
        b = Barang(nama=form.nama.data.strip(), kategori_id=form.kategori_id.data,
                   harga=form.harga.data, stok=form.stok.data, stok_min=form.stok_min.data)
        db.session.add(b)
        db.session.flush()                      # supaya b.id sudah ada
        b.kode = f"BRG-{b.id:03d}"
        db.session.commit()
        flash(f'Barang "{b.nama}" berhasil ditambahkan.', "success")
        return redirect(url_for("barang"))
    return render_template("form_barang.html", judul="Tambah Barang", form=form)

@app.route("/barang/<int:barang_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin", "staf")
def edit_barang(barang_id):
    item = db.get_or_404(Barang, barang_id)
    form = BarangForm(obj=item)
    form.kategori_id.choices = pilihan_kategori()
    if form.validate_on_submit():
        form.populate_obj(item)
        db.session.commit()
        flash(f'Barang "{item.nama}" berhasil diperbarui.', "success")
        return redirect(url_for("barang"))
    return render_template("form_barang.html", judul="Edit Barang", form=form)

@app.route("/barang/<int:barang_id>/hapus", methods=["POST"])
@login_required
@role_required("admin")
def hapus_barang(barang_id):
    item = db.get_or_404(Barang, barang_id)
    db.session.delete(item)
    db.session.commit()
    flash(f'Barang "{item.nama}" telah dihapus.', "warning")
    return redirect(url_for("barang"))


# Filter & context processor

@app.template_filter("rupiah")
def format_rupiah(nilai):
    return "Rp " + f"{nilai:,}".replace(",", ".")


# Variabel di bawah otomatis tersedia di semua template
@app.context_processor
def data_global():
    stok_menipis = [b for b in BARANG if b["stok"] <= b["stok_min"]]
    return {"app_info": APP_INFO, "notif_stok": stok_menipis}


# Route

@app.route("/")
@login_required
def dashboard():
    total_stok = sum(b["stok"] for b in BARANG)
    nilai = sum(b["stok"] * b["harga"] for b in BARANG)
    menipis = [b for b in BARANG if b["stok"] <= b["stok_min"]]

    # data grafik: total stok per kategori
    label_grafik = KATEGORI
    nilai_grafik = [
        sum(b["stok"] for b in BARANG if b["kategori"] == k) for k in KATEGORI
    ]

    return render_template(
        "dashboard.html",
        jumlah_jenis=len(BARANG),
        total_stok=total_stok,
        nilai_inventori=nilai,
        menipis=menipis,
        label_grafik=label_grafik,
        nilai_grafik=nilai_grafik,
        terbaru=BARANG[-5:][::-1],
    )


@app.route("/barang")
def barang():
    q = request.args.get("q", "").strip()
    daftar = BARANG
    if q:
        daftar = [b for b in BARANG if q.lower() in b["nama"].lower()]
    return render_template("barang.html", daftar=daftar, q=q)


@app.route("/barang/tambah", methods=["GET", "POST"])
@login_required
@role_required("admin", "staf")
def tambah_barang():
    form_lama = {}
    if request.method == "POST":
        data, errors = validasi_form(request.form)
        if errors:
            for pesan in errors:
                flash(pesan, "danger")
            form_lama = request.form
        else:
            baru_id = id_baru()
            BARANG.append({"id": baru_id, "kode": f"BRG-{baru_id:03d}", **data})
            flash(f'Barang "{data["nama"]}" berhasil ditambahkan.', "success")
            return redirect(url_for("barang"))
    return render_template(
        "form_barang.html", judul="Tambah Barang", item=form_lama,
        kategori=KATEGORI, aksi=url_for("tambah_barang")
    )

# Pertemuan 9
@app.route("/barang/<int:barang_id>/edit", methods=["GET", "POST"])
def edit_barang(barang_id):
    item = cari_barang(barang_id)
    if item is None:
        abort(404)

    if request.method == "POST":
        data, errors = validasi_form(request.form)
        if errors:
            for pesan in errors:
                flash(pesan, "danger")
            item_tampil = request.form
        else:
            item.update(data)
            flash(f'Barang "{item["nama"]}" berhasil diperbarui.', "success")
            return redirect(url_for("barang"))
    else:
        item_tampil = item

    return render_template(
        "form_barang.html", judul="Edit Barang", item=item_tampil,
        kategori=KATEGORI, aksi=url_for("edit_barang", barang_id=barang_id)
    )
@app.route("/barang/<int:barang_id>")
@login_required
def detail_barang(barang_id):
    item = db.get_or_404(Barang, barang_id)
    return render_template("detail_barang.html", item=item)

@app.route("/cek/<kode>")
@login_required
def cek_kode(kode):
    kode = kode.upper()
    if len(kode) < 4:
        return render_template("cek.html", kode=kode, status="invalid"), 400
    ada = db.session.scalar(db.select(Barang).filter_by(kode=kode)) is not None
    return render_template("cek.html", kode=kode, status="dipakai" if ada else "tersedia")

@app.route("/cek")
def cek_query():
    kode = request.args.get("u", "").strip()
    if not kode:
        return redirect(url_for("barang"))
    return redirect(url_for("cek_kode", kode=kode))

@app.get("/kontak")              
def kontak():
    return render_template("kontak.html")

# Hapus hanya lewat POST (dipanggil dari modal konfirmasi di halaman data)
@app.route("/barang/<int:barang_id>/hapus", methods=["POST"])
@login_required
@role_required("admin")
def hapus_barang(barang_id):
    item = cari_barang(barang_id)
    if item is None:
        abort(404)
    BARANG.remove(item)
    flash(f'Barang "{item["nama"]}" telah dihapus.', "warning")
    return redirect(url_for("barang"))


@app.route("/profil")
def profil():
    return render_template("profil.html", kelompok=KELOMPOK)

@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        u = form.username.data.strip().lower()
        user = db.session.execute(db.select(User).filter_by(username=u)).scalar_one_or_none()
        if user and user.check_password(form.password.data):
            session.clear()
            session["username"] = user.username
            session["role"] = user.role            flash("Login berhasil", "success")
            return redirect(url_for("dashboard"))
        flash("Username atau password salah", "danger")
    return render_template("login.html", form=form)


@app.route("/logout")
def logout():
    session.clear()
    flash("Kamu sudah keluar.", "info")
    return redirect(url_for("login"))

@app.errorhandler(404)
def halaman_tidak_ditemukan(error):
    return render_template("404.html"), 404

@app.errorhandler(403)
def akses_ditolak(error):
    return render_template("403.html"), 403

if __name__ == "__main__":
    app.run(debug=True)
