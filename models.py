from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Kategori(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(50), unique=True, nullable=False)
    barang = db.relationship("Barang", back_populates="kategori")
    def __str__(self): return self.nama        # {{ b.kategori }} di template lama tetap jalan

class TokoMitra(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(20), unique=True, nullable=False)
    nama = db.Column(db.String(100), nullable=False)
    alamat = db.Column(db.String(200), nullable=False)
    telepon = db.Column(db.String(20))
    dibuat = db.Column(db.DateTime, default=datetime.now)
    users = db.relationship("User", back_populates="toko")
    permintaan = db.relationship("PermintaanBarang", back_populates="toko")
    def __str__(self): return self.nama

class Barang(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(20), unique=True)
    nama = db.Column(db.String(100), nullable=False)
    stok = db.Column(db.Integer, default=0, nullable=False)
    stok_min = db.Column(db.Integer, default=0, nullable=False)
    harga = db.Column(db.Integer, nullable=False)
    dibuat = db.Column(db.DateTime, default=datetime.now)
    kategori_id = db.Column(db.ForeignKey("kategori.id"), nullable=False)
    kategori = db.relationship("Kategori", back_populates="barang")
    permintaan = db.relationship("PermintaanBarang", back_populates="barang")

    @property
    def menipis(self): return self.stok <= self.stok_min

    def to_dict(self):                          # dipakai REST API di P15
        return {"id": self.id, "kode": self.kode, "nama": self.nama,
                "kategori": self.kategori.nama, "stok": self.stok,
                "stok_min": self.stok_min, "harga": self.harga,
                "menipis": self.menipis,
                "dibuat": self.dibuat.isoformat() if self.dibuat else None}

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default="staf")
    toko_id = db.Column(db.ForeignKey("toko_mitra.id"), nullable=True)
    toko = db.relationship("TokoMitra", back_populates="users")
    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)

class PermintaanBarang(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kode_permintaan = db.Column(db.String(25), unique=True, nullable=False)
    toko_id = db.Column(db.ForeignKey("toko_mitra.id"), nullable=False)
    barang_id = db.Column(db.ForeignKey("barang.id"), nullable=False)
    jumlah = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="Menunggu", nullable=False)  # Menunggu, Disetujui, Ditolak
    catatan = db.Column(db.String(200))
    tanggal_minta = db.Column(db.DateTime, default=datetime.now)
    tanggal_proses = db.Column(db.DateTime, nullable=True)
    toko = db.relationship("TokoMitra", back_populates="permintaan")
    barang = db.relationship("Barang", back_populates="permintaan")