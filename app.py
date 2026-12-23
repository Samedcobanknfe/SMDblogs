import json
import os
import re
import secrets
import sqlite3
import time
import urllib.parse
import urllib.request
from flask import Flask, jsonify, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "site.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

SAATLIK_EKLEME_LIMITI = 10
SAAT_SANIYE = 3600
ekleme_gecmisi = {}

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)


def get_db_connection():
    """SQLite veritabanına bağlanır ve satırları sözlük benzeri Row nesnesi olarak döndürür."""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_db():
    """Veritabanı tablolarının ve gerekli sütunların mevcut olduğundan emin olur."""
    conn = get_db_connection()
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        sutunlar = [row[1] for row in conn.execute("PRAGMA table_info(icerik)").fetchall()]
        if "ekleyen" not in sutunlar:
            conn.execute("ALTER TABLE icerik ADD COLUMN ekleyen TEXT DEFAULT 'Arşiv'")
        conn.commit()
    finally:
        conn.close()


ensure_db()


@app.context_processor
def inject_user():
    """Tüm HTML şablonlarına oturum açmış kullanıcı bilgisini otomatik gönderir."""
    kullanici_adi = session.get("kullanici_adi")
    rol = session.get("rol")
    if kullanici_adi:
        return {"aktif_kullanici": {"kullanici_adi": kullanici_adi, "rol": rol}}
    return {"aktif_kullanici": None}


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


@app.route("/giris")
def giris():
    """Giriş yap ve kaydol sayfası."""
    return render_template("giris.html")


@app.route("/yonetici")
def yonetici():
    """Sadece yönetici rolüne sahip kullanıcıların erişebildiği yönetim paneli."""
    if session.get("rol") != "yonetici":
        return render_template("yonetici.html", yetkili=False), 403
    return render_template("yonetici.html", yetkili=True), 200


# --- Kimlik Doğrulama (Oturum) API Uçları ---


@app.route("/api/kaydol", methods=["POST"])
def api_kaydol():
    """Yeni normal kullanıcı hesabı oluşturur ve oturumu başlatır."""
    veri = request.get_json(silent=True) or {}
    kullanici_adi = (veri.get("kullanici_adi") or "").strip()
    sifre = veri.get("sifre") or ""

    if len(kullanici_adi) < 3:
        return jsonify({"hata": "Kullanıcı adı en az 3 karakter olmalıdır."}), 400
    if len(sifre) < 4:
        return jsonify({"hata": "Şifre en az 4 karakter olmalıdır."}), 400

    sifre_hash = generate_password_hash(sifre)
    conn = get_db_connection()
    try:
        mevcut = conn.execute(
            "SELECT id FROM kullanici WHERE LOWER(kullanici_adi) = LOWER(?)",
            (kullanici_adi,),
        ).fetchone()
        if mevcut:
            return jsonify({"hata": "Bu kullanıcı adı zaten alınmış."}), 409

        conn.execute(
            "INSERT INTO kullanici (kullanici_adi, sifre_hash, rol) VALUES (?, ?, 'kullanici')",
            (kullanici_adi, sifre_hash),
        )
        conn.commit()
        session["kullanici_adi"] = kullanici_adi
        session["rol"] = "kullanici"
        return jsonify({"kullanici_adi": kullanici_adi, "rol": "kullanici"}), 201
    finally:
        conn.close()


@app.route("/api/giris", methods=["POST"])
def api_giris():
    """Kullanıcı adı ve şifre doğrulaması yaparak oturum açar."""
    veri = request.get_json(silent=True) or {}
    kullanici_adi = (veri.get("kullanici_adi") or "").strip()
    sifre = veri.get("sifre") or ""

    if not kullanici_adi or not sifre:
        return jsonify({"hata": "Kullanıcı adı ve şifre zorunludur."}), 400

    conn = get_db_connection()
    try:
        kullanici = conn.execute(
            "SELECT id, kullanici_adi, sifre_hash, rol FROM kullanici WHERE LOWER(kullanici_adi) = LOWER(?)",
            (kullanici_adi,),
        ).fetchone()
        if not kullanici or not check_password_hash(kullanici["sifre_hash"], sifre):
            return jsonify({"hata": "Kullanıcı adı veya şifre hatalı."}), 401

        session["kullanici_adi"] = kullanici["kullanici_adi"]
        session["rol"] = kullanici["rol"]
        return jsonify(
            {"kullanici_adi": kullanici["kullanici_adi"], "rol": kullanici["rol"]}
        ), 200
    finally:
        conn.close()


@app.route("/api/cikis", methods=["POST"])
def api_cikis():
    """Aktif kullanıcı oturumunu kapatır."""
    session.clear()
    return jsonify({"mesaj": "Çıkış yapıldı."}), 200


@app.route("/api/ben", methods=["GET"])
def api_ben():
    """Aktif oturumdaki kullanıcı bilgisini döndürür."""
    kullanici_adi = session.get("kullanici_adi")
    if not kullanici_adi:
        return jsonify({"giris_yapildi": False}), 200
    return jsonify(
        {
            "giris_yapildi": True,
            "kullanici_adi": kullanici_adi,
            "rol": session.get("rol"),
        }
    ), 200


# --- API Uçları ---


@app.route("/api/icerikler", methods=["GET"])
def api_icerikleri_listele():
    """Tüm onaylı içerik kayıtlarını JSON listesi olarak döndürür."""
    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, COALESCE(ekleyen, 'Arşiv') AS ekleyen, olusturma FROM icerik ORDER BY id DESC"
        ).fetchall()
        sonuc = [dict(row) for row in rows]
        return jsonify(sonuc), 200
    finally:
        conn.close()


@app.route("/api/bekleyenlerim", methods=["GET"])
def api_bekleyenlerim():
    """Sadece oturum açmış kullanıcının kendi onay bekleyen gönderilerini döndürür."""
    kullanici_adi = session.get("kullanici_adi")
    if not kullanici_adi:
        return jsonify({"hata": "Bu listeyi görmek için giriş yapmalısınız."}), 401

    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, ekleyen, olusturma FROM onay_bekleyen WHERE ekleyen = ? ORDER BY id DESC",
            (kullanici_adi,),
        ).fetchall()
        return jsonify([dict(row) for row in rows]), 200
    finally:
        conn.close()


@app.route("/api/icerikler", methods=["POST"])
def api_icerik_ekle():
    """Yeni bir içerik kaydı oluşturur. Normal kullanıcılar onay kuyruğuna, yöneticiler doğrudan arşive ekler."""
    kullanici_adi = session.get("kullanici_adi")
    rol = session.get("rol")
    if not kullanici_adi:
        return jsonify(
            {"hata": "İçerik eklemek için önce sağ üstten giriş yapmalısınız."}
        ), 401

    istemci_ip = request.remote_addr or "local"
    simdi = time.time()
    son_bir_saat = [
        t for t in ekleme_gecmisi.get(istemci_ip, []) if simdi - t < SAAT_SANIYE
    ]
    ekleme_gecmisi[istemci_ip] = son_bir_saat

    if rol != "yonetici" and len(son_bir_saat) >= SAATLIK_EKLEME_LIMITI:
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
        mevcut_kayit = conn.execute(
            "SELECT id FROM icerik WHERE LOWER(TRIM(baslik)) = LOWER(?)",
            (baslik,),
        ).fetchone()
        mevcut_bekleyen = conn.execute(
            "SELECT id FROM onay_bekleyen WHERE LOWER(TRIM(baslik)) = LOWER(?)",
            (baslik,),
        ).fetchone()
        if mevcut_kayit or mevcut_bekleyen:
            return jsonify(
                {"hata": "Bu başlıkta bir yapım zaten arşivde veya onay kuyruğunda mevcut."}
            ), 409

        if rol == "yonetici":
            cur = conn.execute(
                "INSERT INTO icerik (baslik, aciklama, bilgi, kapak, ekleyen) VALUES (?, ?, ?, ?, ?)",
                (baslik, aciklama, bilgi, kapak, kullanici_adi),
            )
            conn.commit()
            yeni_kayit = conn.execute(
                "SELECT id, baslik, aciklama, bilgi, kapak, ekleyen, olusturma FROM icerik WHERE id = ?",
                (cur.lastrowid,),
            ).fetchone()
            yanit_veri = dict(yeni_kayit)
            yanit_veri["durum"] = "onayli"
            return jsonify(yanit_veri), 201

        cur = conn.execute(
            "INSERT INTO onay_bekleyen (baslik, aciklama, bilgi, kapak, ekleyen) VALUES (?, ?, ?, ?, ?)",
            (baslik, aciklama, bilgi, kapak, kullanici_adi),
        )
        conn.commit()
        ekleme_gecmisi[istemci_ip].append(simdi)
        yeni_bekleyen = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, ekleyen, olusturma FROM onay_bekleyen WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        yanit_veri = dict(yeni_bekleyen)
        yanit_veri["durum"] = "onay_bekliyor"
        return jsonify(yanit_veri), 201
    finally:
        conn.close()


TUR_CEVIRI = {
    "Drama": "Dram",
    "Science-Fiction": "Bilim Kurgu",
    "Sci-Fi": "Bilim Kurgu",
    "Thriller": "Gerilim",
    "Mystery": "Gizem",
    "Horror": "Korku",
    "Crime": "Suç",
    "Action": "Aksiyon",
    "Adventure": "Macera",
    "Comedy": "Komedi",
    "Fantasy": "Fantastik",
    "Animation": "Animasyon",
    "History": "Tarih",
    "Music": "Müzik",
    "Romance": "Romantik",
}


def _wikipedia_ara(baslik, sadece_film=False):
    """Wikipedia REST API üzerinden yapım bilgisi arar."""
    headers = {"User-Agent": "SMDblog-Project/1.0"}
    adaylar = [f"{baslik} (film)", baslik] if sadece_film else [baslik, f"{baslik} (film)"]

    for aday in adaylar:
        try:
            slug = urllib.parse.quote(aday.replace(" ", "_"))
            wiki_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}"
            req = urllib.request.Request(wiki_url, headers=headers)
            with urllib.request.urlopen(req, timeout=6) as resp:
                veri = json.loads(resp.read().decode("utf-8"))
            if veri.get("type") == "disambiguation" or not veri.get("title"):
                continue

            aciklama_kisa = (veri.get("description") or "").lower()
            if sadece_film and "film" not in aciklama_kisa and "movie" not in aciklama_kisa:
                continue

            bilgi = ""
            if "film" in aciklama_kisa or "movie" in aciklama_kisa:
                bilgi = "Film"
            elif "series" in aciklama_kisa or "television" in aciklama_kisa:
                bilgi = "Dizi"

            imdb_ozet = (veri.get("extract") or "").strip()
            sure_sezon = ""
            dk_eslesme = re.search(
                r"(\d{2,3})\s*(?:minutes|min)\b", imdb_ozet, re.IGNORECASE
            )
            if dk_eslesme:
                toplam_dk = int(dk_eslesme.group(1))
                saat, dk = divmod(toplam_dk, 60)
                sure_sezon = f"{saat} sa {dk} dk" if saat > 0 else f"{dk} dk"

            # Wikipedia özetinde süre yoksa Wikidata P2047 (duration) üzerinden süreyi al
            qid = veri.get("wikibase_item")
            if not sure_sezon and qid:
                try:
                    wd_url = f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"
                    req_wd = urllib.request.Request(wd_url, headers=headers)
                    with urllib.request.urlopen(req_wd, timeout=6) as resp_wd:
                        wd = json.loads(resp_wd.read().decode("utf-8"))
                    p2047 = (
                        wd.get("entities", {})
                        .get(qid, {})
                        .get("claims", {})
                        .get("P2047", [])
                    )
                    if p2047:
                        ham_sure = p2047[0]["mainsnak"]["datavalue"]["value"]["amount"]
                        toplam_dk = int(float(ham_sure.lstrip("+")))
                        saat, dk = divmod(toplam_dk, 60)
                        sure_sezon = f"{saat} sa {dk} dk" if saat > 0 else f"{dk} dk"
                except Exception:
                    pass

            resim = (veri.get("thumbnail") or {}).get("source") or ""
            return {
                "bulundu": True,
                "kaynak": "Wikipedia",
                "baslik": veri.get("title", baslik),
                "bilgi": bilgi,
                "sure_sezon": sure_sezon,
                "imdb_puani": "",
                "imdb_ozet": imdb_ozet,
                "kapak": resim,
            }
        except Exception:
            continue
    return None


def _tvmaze_ara(baslik):
    """TVMaze API üzerinden dizi bilgisi arar."""
    headers = {"User-Agent": "SMDblog-Project/1.0"}
    try:
        tvmaze_url = "https://api.tvmaze.com/singlesearch/shows?q=" + urllib.parse.quote(
            baslik
        )
        req = urllib.request.Request(tvmaze_url, headers=headers)
        with urllib.request.urlopen(req, timeout=6) as resp:
            veri = json.loads(resp.read().decode("utf-8"))

        turler = [TUR_CEVIRI.get(g, g) for g in (veri.get("genres") or [])[:2]]
        bilgi = f"{' / '.join(turler)} · Dizi" if turler else "Dizi"

        sure_sezon = ""
        show_id = veri.get("id")
        if show_id:
            try:
                sezon_url = f"https://api.tvmaze.com/shows/{show_id}/seasons"
                req_sezon = urllib.request.Request(sezon_url, headers=headers)
                with urllib.request.urlopen(req_sezon, timeout=5) as resp_sezon:
                    sezonlar = json.loads(resp_sezon.read().decode("utf-8"))
                if isinstance(sezonlar, list) and len(sezonlar) > 0:
                    sure_sezon = f"{len(sezonlar)} Sezon"
            except Exception:
                pass

        puan = (veri.get("rating") or {}).get("average")
        imdb_puani = f"{puan}/10" if puan else ""
        ozet_ham = veri.get("summary") or ""
        imdb_ozet = re.sub(r"<[^>]+>", "", ozet_ham).strip()
        resim = (
            (veri.get("image") or {}).get("medium")
            or (veri.get("image") or {}).get("original")
            or ""
        )

        return {
            "bulundu": True,
            "kaynak": "TVMaze",
            "baslik": veri.get("name", baslik),
            "bilgi": bilgi,
            "sure_sezon": sure_sezon,
            "imdb_puani": imdb_puani,
            "imdb_ozet": imdb_ozet,
            "kapak": resim,
        }
    except Exception:
        return None


@app.route("/api/dogrula", methods=["GET"])
def api_yapim_dogrula():
    """TVMaze ve Wikipedia açık API'leri üzerinden film/dizi varlığını ve temel bilgilerini getirir."""
    baslik = (request.args.get("baslik") or "").strip()
    tur = (request.args.get("tur") or "oto").strip().lower()

    if not baslik:
        return jsonify({"bulundu": False, "mesaj": "Lütfen önce bir yapım adı yazın."}), 400

    sonuc = None
    if tur == "film":
        sonuc = _wikipedia_ara(baslik, sadece_film=True) or _wikipedia_ara(baslik)
    elif tur == "dizi":
        sonuc = _tvmaze_ara(baslik) or _wikipedia_ara(baslik)
    else:
        # Otomatik: önce ünlü bir film sayfası var mı kontrol et, yoksa TVMaze, o da yoksa genel Wikipedia
        sonuc = (
            _wikipedia_ara(baslik, sadece_film=True)
            or _tvmaze_ara(baslik)
            or _wikipedia_ara(baslik)
        )

    if sonuc:
        return jsonify(sonuc), 200

    return jsonify(
        {
            "bulundu": False,
            "mesaj": "Açık kaynaklarda bu isimde bir yapım bulunamadı; yine de manuel kaydedebilirsiniz.",
        }
    ), 200


@app.route("/api/bekleyenlerim/<int:bekleyen_id>", methods=["PUT"])
def api_bekleyenlerim_guncelle(bekleyen_id):
    """Kullanıcının kendi onay bekleyen gönderisini güncellemesini sağlar."""
    kullanici_adi = session.get("kullanici_adi")
    if not kullanici_adi:
        return jsonify({"hata": "Bu işlem için giriş yapmalısınız."}), 401

    veri = request.get_json(silent=True) or {}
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
        mevcut = conn.execute(
            "SELECT id FROM onay_bekleyen WHERE id = ? AND ekleyen = ?",
            (bekleyen_id, kullanici_adi),
        ).fetchone()
        if not mevcut:
            return jsonify({"hata": "Düzenlenecek bekleyen gönderi bulunamadı."}), 404

        ayni_icerik = conn.execute(
            "SELECT id FROM icerik WHERE LOWER(TRIM(baslik)) = LOWER(?)",
            (baslik,),
        ).fetchone()
        ayni_bekleyen = conn.execute(
            "SELECT id FROM onay_bekleyen WHERE LOWER(TRIM(baslik)) = LOWER(?) AND id != ?",
            (baslik, bekleyen_id),
        ).fetchone()
        if ayni_icerik or ayni_bekleyen:
            return jsonify(
                {"hata": "Bu başlıkta bir yapım zaten arşivde veya onay kuyruğunda mevcut."}
            ), 409

        conn.execute(
            "UPDATE onay_bekleyen SET baslik = ?, aciklama = ?, bilgi = ?, kapak = ? WHERE id = ? AND ekleyen = ?",
            (baslik, aciklama, bilgi, kapak, bekleyen_id, kullanici_adi),
        )
        conn.commit()
        guncel = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, ekleyen, olusturma FROM onay_bekleyen WHERE id = ?",
            (bekleyen_id,),
        ).fetchone()
        yanit = dict(guncel)
        yanit["durum"] = "onay_bekliyor"
        return jsonify(yanit), 200
    finally:
        conn.close()


@app.route("/api/bekleyenlerim/sil", methods=["POST"])
def api_bekleyenlerim_sil():
    """Kullanıcının kendi onay bekleyen gönderilerini seçerek iptal etmesini sağlar."""
    kullanici_adi = session.get("kullanici_adi")
    if not kullanici_adi:
        return jsonify({"hata": "Bu işlem için giriş yapmalısınız."}), 401

    veri = request.get_json(silent=True) or {}
    idler = veri.get("ids")
    if not isinstance(idler, list) or not idler:
        return jsonify({"hata": "İptal edilecek en az bir gönderi seçmelisiniz."}), 400

    temiz_idler = []
    for item in idler:
        try:
            temiz_idler.append(int(item))
        except (TypeError, ValueError):
            continue

    if not temiz_idler:
        return jsonify({"hata": "Geçerli gönderi kimliği bulunamadı."}), 400

    yer_tutucular = ",".join("?" for _ in temiz_idler)
    conn = get_db_connection()
    try:
        cur = conn.execute(
            f"DELETE FROM onay_bekleyen WHERE id IN ({yer_tutucular}) AND ekleyen = ?",
            temiz_idler + [kullanici_adi],
        )
        conn.commit()
        return jsonify({"silinen": cur.rowcount}), 200
    finally:
        conn.close()


@app.route("/api/icerikler/sil", methods=["POST"])
def api_icerikleri_sil():
    """Seçilen içerikleri SQLite veritabanından siler (yalnızca yönetici)."""
    if session.get("rol") != "yonetici":
        return jsonify(
            {"hata": "İçerik silme işlemi yalnızca yönetici tarafından yapılabilir."}
        ), 403

    veri = request.get_json(silent=True) or {}
    idler = veri.get("ids")

    if not isinstance(idler, list) or not idler:
        return jsonify({"hata": "Silinecek en az bir içerik seçmelisiniz."}), 400

    temiz_idler = []
    for item in idler:
        try:
            temiz_idler.append(int(item))
        except (TypeError, ValueError):
            continue

    if not temiz_idler:
        return jsonify({"hata": "Geçerli içerik kimliği bulunamadı."}), 400

    yer_tutucular = ",".join("?" for _ in temiz_idler)
    conn = get_db_connection()
    try:
        cur = conn.execute(
            f"DELETE FROM icerik WHERE id IN ({yer_tutucular})",
            temiz_idler,
        )
        conn.commit()
        return jsonify({"silinen": cur.rowcount}), 200
    finally:
        conn.close()


# --- Yönetici Paneli API Uçları ---


def _yonetici_mi():
    return session.get("rol") == "yonetici"


@app.route("/api/admin/bekleyenler", methods=["GET"])
def api_admin_bekleyenler():
    """Tüm kullanıcıların onay bekleyen gönderilerini listeler (sadece yönetici)."""
    if not _yonetici_mi():
        return jsonify({"hata": "Bu işlem için yönetici yetkisi gerekir."}), 403

    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, ekleyen, olusturma FROM onay_bekleyen ORDER BY id DESC"
        ).fetchall()
        return jsonify([dict(row) for row in rows]), 200
    finally:
        conn.close()


@app.route("/api/admin/onayla/<int:bekleyen_id>", methods=["POST"])
def api_admin_onayla(bekleyen_id):
    """Onay bekleyen bir kaydı tek transaction içinde ana icerik tablosuna taşır."""
    if not _yonetici_mi():
        return jsonify({"hata": "Bu işlem için yönetici yetkisi gerekir."}), 403

    conn = get_db_connection()
    try:
        kayit = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, ekleyen FROM onay_bekleyen WHERE id = ?",
            (bekleyen_id,),
        ).fetchone()
        if not kayit:
            return jsonify({"hata": "Onay bekleyen kayıt bulunamadı."}), 404

        cur = conn.execute(
            "INSERT INTO icerik (baslik, aciklama, bilgi, kapak, ekleyen) VALUES (?, ?, ?, ?, ?)",
            (
                kayit["baslik"],
                kayit["aciklama"],
                kayit["bilgi"],
                kayit["kapak"],
                kayit["ekleyen"],
            ),
        )
        conn.execute("DELETE FROM onay_bekleyen WHERE id = ?", (bekleyen_id,))
        conn.commit()

        onaylanan = conn.execute(
            "SELECT id, baslik, aciklama, bilgi, kapak, ekleyen, olusturma FROM icerik WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return jsonify(dict(onaylanan)), 200
    except Exception:
        conn.rollback()
        return jsonify({"hata": "Onaylama sırasında bir hata oluştu."}), 500
    finally:
        conn.close()


@app.route("/api/admin/reddet/<int:bekleyen_id>", methods=["POST"])
def api_admin_reddet(bekleyen_id):
    """Onay bekleyen bir kaydı reddederek onay kuyruğundan siler."""
    if not _yonetici_mi():
        return jsonify({"hata": "Bu işlem için yönetici yetkisi gerekir."}), 403

    conn = get_db_connection()
    try:
        cur = conn.execute(
            "DELETE FROM onay_bekleyen WHERE id = ?",
            (bekleyen_id,),
        )
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"hata": "Onay bekleyen kayıt bulunamadı."}), 404
        return jsonify({"reddedilen_id": bekleyen_id}), 200
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(debug=True)
