from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Kategori(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(50), unique=True, nullable=False)
    barang = db.relationship("Barang", back_populates="kategori")
    def __str__(self): return self.nama        # {{ b.kategori }} di template lama tetap jalan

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
    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)