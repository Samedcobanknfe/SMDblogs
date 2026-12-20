import getpass
import json
import os
import sqlite3
import sys

from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "site.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")
SEED_JSON_PATH = os.path.join(DATA_DIR, "baslangic.json")


def ensure_schema_and_migrations(conn):
    """Tabloları oluşturur ve mevcut veritabanında eksik sütun varsa güvenle ekler."""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    # Mevcut eski veritabanlarında 'ekleyen' sütunu yoksa veri kaybı olmadan ekle
    sutunlar = [row[1] for row in conn.execute("PRAGMA table_info(icerik)").fetchall()]
    if "ekleyen" not in sutunlar:
        conn.execute("ALTER TABLE icerik ADD COLUMN ekleyen TEXT DEFAULT 'Arşiv'")
        conn.commit()


def export_to_json():
    """Mevcut SQLite veritabanındaki onaylı kayıtları data/baslangic.json dosyasına aktarır."""
    if not os.path.exists(DB_PATH):
        print("Hata: Veritabanı bulunamadı:", DB_PATH)
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        ensure_schema_and_migrations(conn)
        rows = conn.execute(
            "SELECT baslik, aciklama, bilgi, kapak, ekleyen FROM icerik ORDER BY id ASC"
        ).fetchall()
        veriler = [dict(row) for row in rows]
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(SEED_JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(veriler, f, ensure_ascii=False, indent=2)
        print(f"{len(veriler)} kayıt başarıyla {SEED_JSON_PATH} dosyasına aktarıldı.")
    finally:
        conn.close()


def create_admin():
    """Terminalden veya ortam değişkenlerinden güvenli hash'li yönetici hesabı oluşturur."""
    os.makedirs(DATA_DIR, exist_ok=True)
    kullanici_adi = (os.environ.get("ADMIN_USER") or "").strip()
    sifre = os.environ.get("ADMIN_PASS") or ""

    if not kullanici_adi:
        kullanici_adi = input("Yönetici kullanıcı adı: ").strip()
    if not sifre:
        sifre = getpass.getpass("Yönetici şifresi (ekranda gizli yazılır): ").strip()

    if not kullanici_adi or len(sifre) < 4:
        print("Hata: Kullanıcı adı boş olamaz ve şifre en az 4 karakter olmalıdır.")
        return

    sifre_hash = generate_password_hash(sifre)

    conn = sqlite3.connect(DB_PATH)
    try:
        ensure_schema_and_migrations(conn)
        mevcut = conn.execute(
            "SELECT id FROM kullanici WHERE LOWER(kullanici_adi) = LOWER(?)",
            (kullanici_adi,),
        ).fetchone()

        if mevcut:
            conn.execute(
                "UPDATE kullanici SET sifre_hash = ?, rol = 'yonetici' WHERE id = ?",
                (sifre_hash, mevcut[0]),
            )
            print(f"'{kullanici_adi}' hesabının şifresi güncellendi ve yönetici yetkisi verildi.")
        else:
            conn.execute(
                "INSERT INTO kullanici (kullanici_adi, sifre_hash, rol) VALUES (?, ?, 'yonetici')",
                (kullanici_adi, sifre_hash),
            )
            print(f"Yönetici hesabı oluşturuldu: {kullanici_adi}")
        conn.commit()
    finally:
        conn.close()


def seed_database():
    """Veritabanını oluşturur ve data/baslangic.json dosyasındaki kayıtları yükler."""
    os.makedirs(DATA_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    try:
        ensure_schema_and_migrations(conn)

        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM icerik")
        existing_count = cur.fetchone()[0]

        if existing_count > 0:
            print(f"Veritabanında zaten {existing_count} kayıt var, şema güncellendi.")
            return

        if not os.path.exists(SEED_JSON_PATH):
            print("Uyarı: data/baslangic.json bulunamadı, boş veritabanı oluşturuldu.")
            return

        with open(SEED_JSON_PATH, "r", encoding="utf-8") as f:
            veriler = json.load(f)

        kayitlar = [
            (
                item.get("baslik", ""),
                item.get("aciklama", ""),
                item.get("bilgi", ""),
                item.get("kapak", ""),
                item.get("ekleyen", "Arşiv"),
            )
            for item in veriler
        ]
        cur.executemany(
            "INSERT INTO icerik (baslik, aciklama, bilgi, kapak, ekleyen) VALUES (?, ?, ?, ?, ?)",
            kayitlar,
        )
        conn.commit()
        print(f"Veritabanı oluşturuldu ve {len(kayitlar)} örnek kayıt eklendi: {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    if "--aktar" in sys.argv:
        export_to_json()
    elif "--admin-olustur" in sys.argv:
        create_admin()
    else:
        seed_database()
