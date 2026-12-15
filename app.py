# app.py
# Sistem Informasi Manajemen Inventaris & Distribusi Mitra (InvenTrack)
# Framework: Flask, Template: SB Admin 2 (Start Bootstrap, lisensi MIT)

from datetime import datetime
from flask import (
    Flask, render_template, request, redirect, url_for, flash, abort, session
)
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate

from data import KELOMPOK
from config import Config
from auth import login_required, role_required
from forms import BarangForm, LoginForm, TokoMitraForm, PermintaanBarangForm
from models import db, Barang, Kategori, User, TokoMitra, PermintaanBarang

app = Flask(__name__, static_folder="public/static")
app.config.from_object(Config)
csrf = CSRFProtect(app)

db.init_app(app)
migrate = Migrate(app, db)

APP_INFO = {
    "nama": "InvenTrack",
    "deskripsi": "Sistem Informasi Manajemen Inventaris & Distribusi Mitra",
    "versi": "1.1 (multi-mitra)",
    "tahun": 2026,
}


# --- Fungsi Bantu & Filter Template ---

def pilihan_kategori():
    return [
        (k.id, k.nama)
        for k in db.session.execute(db.select(Kategori).order_by(Kategori.id)).scalars()
    ]


def pilihan_barang_tersedia():
    return [
        (b.id, f"{b.kode} - {b.nama} (Stok Gudang: {b.stok})")
        for b in db.session.execute(
            db.select(Barang).where(Barang.stok > 0).order_by(Barang.nama)
        ).scalars()
    ]


@app.template_filter("rupiah")
def format_rupiah(nilai):
    return "Rp " + f"{nilai:,}".replace(",", ".")


@app.context_processor
def data_global():
    menipis = db.session.execute(
        db.select(Barang).where(Barang.stok <= Barang.stok_min)
    ).scalars().all()
    menunggu = db.session.execute(
        db.select(PermintaanBarang)
        .where(PermintaanBarang.status == "Menunggu")
        .order_by(PermintaanBarang.id.desc())
    ).scalars().all()
    return {
        "app_info": APP_INFO,
        "notif_stok": menipis,
        "notif_permintaan": menunggu,
        "jumlah_menunggu": len(menunggu),
    }


# --- Route Utama (Gudang Pusat) ---

@app.route("/")
@login_required
def dashboard():
    if session.get("role") == "mitra":
        return redirect(url_for("portal_mitra"))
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
        terbaru=terbaru,
    )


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
        b = Barang(
            nama=form.nama.data.strip(),
            kategori_id=form.kategori_id.data,
            harga=form.harga.data,
            stok=form.stok.data,
            stok_min=form.stok_min.data,
        )
        db.session.add(b)
        db.session.flush()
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


@app.route("/barang/<int:barang_id>")
@login_required
def detail_barang(barang_id):
    item = db.get_or_404(Barang, barang_id)
    return render_template("detail_barang.html", item=item)


# --- Route Manajemen Toko Mitra (Khusus Admin) ---

@app.route("/mitra")
@login_required
@role_required("admin")
def daftar_mitra():
    daftar = db.session.execute(db.select(TokoMitra).order_by(TokoMitra.id)).scalars().all()
    return render_template("mitra.html", daftar=daftar)


@app.route("/mitra/tambah", methods=["GET", "POST"])
@login_required
@role_required("admin")
def tambah_mitra():
    form = TokoMitraForm()
    if form.validate_on_submit():
        uname = form.username.data.strip().lower()
        sudah_ada = db.session.scalar(db.select(User).filter_by(username=uname))
        if sudah_ada:
            flash(f'Username "{uname}" sudah digunakan, silakan pilih username lain.', "danger")
            return render_template("form_mitra.html", judul="Tambah Toko Mitra", form=form)

        toko = TokoMitra(
            kode="TEMP",
            nama=form.nama.data.strip(),
            alamat=form.alamat.data.strip(),
            telepon=form.telepon.data.strip() if form.telepon.data else None,
        )
        db.session.add(toko)
        db.session.flush()
        toko.kode = f"TKO-{toko.id:03d}"

        akun = User(
            username=uname,
            role="mitra",
            toko_id=toko.id,
        )
        akun.set_password(form.password.data)
        db.session.add(akun)
        db.session.commit()

        flash(f'Toko "{toko.nama}" ({toko.kode}) dan akun "{uname}" berhasil dibuat.', "success")
        return redirect(url_for("daftar_mitra"))

    return render_template("form_mitra.html", judul="Tambah Toko Mitra", form=form)


# --- Route Persetujuan Permintaan Mitra (Admin & Staf Gudang) ---

@app.route("/permintaan")
@login_required
@role_required("admin", "staf")
def daftar_permintaan():
    semua = db.session.execute(
        db.select(PermintaanBarang).order_by(PermintaanBarang.id.desc())
    ).scalars().all()
    # Urutkan agar status 'Menunggu' selalu tampil di bagian paling atas
    daftar = sorted(semua, key=lambda p: (0 if p.status == "Menunggu" else 1, -p.id))
    return render_template("permintaan.html", daftar=daftar)


@app.route("/permintaan/<int:permintaan_id>/setujui", methods=["POST"])
@login_required
@role_required("admin", "staf")
def setujui_permintaan(permintaan_id):
    p = db.get_or_404(PermintaanBarang, permintaan_id)
    if p.status != "Menunggu":
        flash(f"Permintaan {p.kode_permintaan} sudah diproses sebelumnya.", "warning")
        return redirect(url_for("daftar_permintaan"))

    if p.barang.stok < p.jumlah:
        flash(
            f'Gagal menyetujui {p.kode_permintaan}: stok "{p.barang.nama}" di gudang tersisa {p.barang.stok} unit (diminta {p.jumlah} unit).',
            "danger",
        )
        return redirect(url_for("daftar_permintaan"))

    p.barang.stok -= p.jumlah
    p.status = "Disetujui"
    p.tanggal_proses = datetime.now()
    db.session.commit()

    flash(
        f'Permintaan {p.kode_permintaan} dari {p.toko.nama} disetujui. Stok "{p.barang.nama}" otomatis berkurang {p.jumlah} unit.',
        "success",
    )
    return redirect(url_for("daftar_permintaan"))


@app.route("/permintaan/<int:permintaan_id>/tolak", methods=["POST"])
@login_required
@role_required("admin", "staf")
def tolak_permintaan(permintaan_id):
    p = db.get_or_404(PermintaanBarang, permintaan_id)
    if p.status != "Menunggu":
        flash(f"Permintaan {p.kode_permintaan} sudah diproses sebelumnya.", "warning")
        return redirect(url_for("daftar_permintaan"))

    p.status = "Ditolak"
    p.tanggal_proses = datetime.now()
    db.session.commit()

    flash(f"Permintaan {p.kode_permintaan} dari {p.toko.nama} telah ditolak.", "warning")
    return redirect(url_for("daftar_permintaan"))


# --- Route Portal Khusus Toko Mitra ---

@app.route("/portal-mitra", methods=["GET", "POST"])
@login_required
@role_required("mitra")
def portal_mitra():
    toko_id = session.get("toko_id")
    if not toko_id:
        flash("Akun mitra ini belum terhubung ke profil toko cabang mana pun.", "danger")
        return redirect(url_for("logout"))

    toko = db.get_or_404(TokoMitra, toko_id)
    form = PermintaanBarangForm()
    form.barang_id.choices = pilihan_barang_tersedia()

    if form.validate_on_submit():
        barang_dipilih = db.get_or_404(Barang, form.barang_id.data)
        if form.jumlah.data > barang_dipilih.stok:
            flash(
                f'Jumlah permintaan ({form.jumlah.data}) melebihi stok gudang yang tersedia ({barang_dipilih.stok}).',
                "danger",
            )
        else:
            permintaan = PermintaanBarang(
                kode_permintaan="TEMP",
                toko_id=toko.id,
                barang_id=barang_dipilih.id,
                jumlah=form.jumlah.data,
                status="Menunggu",
                catatan=form.catatan.data.strip() if form.catatan.data else None,
            )
            db.session.add(permintaan)
            db.session.flush()
            permintaan.kode_permintaan = f"REQ-{permintaan.id:04d}"
            db.session.commit()
            flash(
                f'Permintaan {permintaan.kode_permintaan} untuk "{barang_dipilih.nama}" ({permintaan.jumlah} unit) berhasil dikirim ke gudang.',
                "success",
            )
            return redirect(url_for("portal_mitra"))

    riwayat = db.session.execute(
        db.select(PermintaanBarang)
        .where(PermintaanBarang.toko_id == toko.id)
        .order_by(PermintaanBarang.id.desc())
    ).scalars().all()

    return render_template("portal_mitra.html", toko=toko, form=form, riwayat=riwayat)


# --- Route Utilitas & Informasi ---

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


@app.route("/profil")
def profil():
    return render_template("profil.html", kelompok=KELOMPOK)


# --- Autentikasi & Penanganan Error ---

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
            session["role"] = user.role
            session["toko_id"] = user.toko_id
            session["toko_nama"] = user.toko.nama if user.toko else ""
            flash("Login berhasil", "success")
            return redirect(url_for("dashboard"))
        flash("Username atau password salah", "danger")
    return render_template("login.html", form=form)


@app.route("/logout")
def logout():
    session.clear()
    flash("Anda sudah keluar.", "info")
    return redirect(url_for("login"))


@app.errorhandler(404)
def halaman_tidak_ditemukan(error):
    return render_template("404.html"), 404


@app.errorhandler(403)
def akses_ditolak(error):
    return render_template("403.html"), 403


if __name__ == "__main__":
    app.run(debug=True)
