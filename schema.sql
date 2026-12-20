CREATE TABLE IF NOT EXISTS icerik (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik TEXT NOT NULL,
    aciklama TEXT NOT NULL,
    bilgi TEXT,
    kapak TEXT,
    ekleyen TEXT DEFAULT 'Arşiv',
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS kullanici (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_adi TEXT NOT NULL UNIQUE,
    sifre_hash TEXT NOT NULL,
    rol TEXT NOT NULL DEFAULT 'kullanici',
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS onay_bekleyen (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik TEXT NOT NULL,
    aciklama TEXT NOT NULL,
    bilgi TEXT,
    kapak TEXT,
    ekleyen TEXT NOT NULL,
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);
