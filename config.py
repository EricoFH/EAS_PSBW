import os
from dotenv import load_dotenv
from sqlalchemy.pool import NullPool

# Memuat variabel lingkungan dari file .env saat dijalankan di laptop lokal
load_dotenv()

def _db_url():
    # Ambil DATABASE_URL dari sistem/Vercel; jika tidak ada, gunakan SQLite lokal
    url = os.environ.get("DATABASE_URL", "sqlite:///inventrack.db")
    # SQLAlchemy versi baru mewajibkan awalan 'postgresql://', bukan 'postgres://'
    return url.replace("postgres://", "postgresql://", 1)

URI = _db_url()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "kunci-dev-saja")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-dev-saja")
    SQLALCHEMY_DATABASE_URI = URI
    
    # Pengaturan manajemen koneksi database:
    # Jika memakai SQLite (lokal), biarkan kosong {}.
    # Jika memakai database cloud (Filess.io), matikan connection pooling dengan NullPool.
    SQLALCHEMY_ENGINE_OPTIONS = {} if URI.startswith("sqlite") else {"poolclass": NullPool}
    
    # Keamanan Cookie Sesi
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("COOKIE_SECURE") == "1"