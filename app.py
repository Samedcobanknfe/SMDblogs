import os
import sqlite3
import time
from flask import Flask, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "site.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

SAATLIK_EKLEME_LIMITI = 10
SAAT_SANIYE = 3600
ekleme_gecmisi = {}

app = Flask(__name__)


def get_db_connection():
    """SQLite veritabanına bağlanır ve satırları sözlük benzeri Row nesnesi olarak döndürür."""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_db():
    """Veritabanı tablosunun mevcut olduğundan emin olur."""
    conn = get_db_connection()
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()


ensure_db()


# --- Sayfa Rotaları ---


@app.route("/")
def index():
    """Ana sayfa: veritabanındaki toplam içerik sayısını şablona gönderir."""
    conn = get_db_connection()
    try:
        toplam_icerik = conn.execute("SELECT COUNT(*) FROM icerik").fetchone()[0]
    finally:
        conn.close()
    return render_template("index.html", toplam_icerik=toplam_icerik)


@app.route("/icerikler")
def icerikler():
    """İçerikler sayfası: kartlar istemci tarafında API'den çekilir."""
    return render_template("icerikler.html")


@app.route("/ekle")
def ekle():
    """Yeni film/dizi yorumu ekleme sayfası."""
    return render_template("ekle.html")


@app.route("/hakkinda")
def hakkinda():
    """Site hakkında ve konu gerekçesi sayfası."""
    return render_template("hakkinda.html")


# --- API Uçları ---


@app.route("/api/icerikler", methods=["GET"])
def api_icerikleri_listele():
    """Tüm içerik kayıtlarını JSON listesi olarak döndürür."""
    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, olusturma FROM icerik ORDER BY id DESC"
        ).fetchall()
        sonuc = [dict(row) for row in rows]
        return jsonify(sonuc), 200
    finally:
        conn.close()


@app.route("/api/icerikler", methods=["POST"])
def api_icerik_ekle():
    """Yeni bir içerik kaydı oluşturur. Başlık/açıklama eksikse 400, saatlik sınır aşılırsa 429 döndürür."""
    istemci_ip = request.remote_addr or "local"
    simdi = time.time()
    son_bir_saat = [
        t for t in ekleme_gecmisi.get(istemci_ip, []) if simdi - t < SAAT_SANIYE
    ]
    ekleme_gecmisi[istemci_ip] = son_bir_saat

    if len(son_bir_saat) >= SAATLIK_EKLEME_LIMITI:
        return jsonify(
            {
                "hata": "Saatlik sınıra ulaşıldı. Spam koruması nedeniyle saatte en fazla 10 ekleme yapabilirsiniz."
            }
        ), 429

    veri = request.get_json(silent=True)
    if veri is None:
        veri = request.form

    baslik = (veri.get("baslik") or "").strip()
    aciklama = (veri.get("aciklama") or "").strip()
    bilgi = (veri.get("bilgi") or "").strip()
    kapak = (veri.get("kapak") or "").strip()

    if not baslik:
        return jsonify({"hata": "Başlık alanı boş bırakılamaz."}), 400

    if not aciklama:
        return jsonify({"hata": "Açıklama alanı boş bırakılamaz."}), 400

    conn = get_db_connection()
    try:
        cur = conn.execute(
            "INSERT INTO icerik (baslik, aciklama, bilgi, kapak) VALUES (?, ?, ?, ?)",
            (baslik, aciklama, bilgi, kapak),
        )
        conn.commit()
        ekleme_gecmisi[istemci_ip].append(simdi)
        yeni_kayit = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, olusturma FROM icerik WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return jsonify(dict(yeni_kayit)), 201
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(debug=True)
