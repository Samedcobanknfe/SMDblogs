import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "site.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

INITIAL_ITEMS = [
    (
        "Interstellar",
        "Zaman kavramını ve baba-kız bağını uzayın derinlikleriyle harmanlayan, müzikleriyle tüyleri diken diken eden bir başyapıt. Bilim kurgu seven herkesin en az bir kez izlemesi gerekir.",
        "Bilim Kurgu · Film · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
    ),
    (
        "Dark",
        "Küçük bir Alman kasabasında kaybolan çocuklarla başlayan, zaman yolculuğunu en tutarlı şekilde işleyen karmaşık ama büyüleyici bir dizi. İzlerken not tutmak isteyebilirsiniz.",
        "Gizem / Bilim Kurgu · Dizi · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
    ),
    (
        "Parasite",
        "Sınıf farkını hem kara mizah hem de gerilimle anlatan, temposu bir an bile düşmeyen çok katmanlı bir hikâye. Senaryo kurgusu ders niteliğinde.",
        "Gerilim / Dram · Film · IMDb: 8.5/10 · Benim Puanım: 9/10",
    ),
    (
        "Severance",
        "İş ve özel hayat anılarını cerrahi bir işlemle birbirinden ayıran bir şirkette geçen, atmosferi ve görsel diliyle son yılların en özgün yapımlarından biri.",
        "Psikolojik Gerilim · Dizi · IMDb: 8.7/10 · Benim Puanım: 9/10",
    ),
    (
        "Whiplash",
        "Mükemmeliyetçilik ve hırsın sınırlarını zorlayan, ritmi hiç düşmeyen bir müzikal gerilim. Son sahnesindeki davul performansı tek başına bile filmi izlemek için yeterli.",
        "Müzik / Dram · Film · IMDb: 8.5/10 · Benim Puanım: 8.5/10",
    ),
    (
        "Chernobyl",
        "Tarihin en büyük nükleer felaketini ve arkasındaki ihmaller zincirini belgesel gerçekçiliğinde, nefes kesen bir gerilimle aktaran 5 bölümlük kusursuz bir mini dizi.",
        "Tarih / Dram · Mini Dizi · IMDb: 9.3/10 · Benim Puanım: 9.5/10",
    ),
]


def seed_database():
    """Veritabanı klasörünü ve tabloyu oluşturur, başlangıç kayıtlarını ekler."""
    os.makedirs(DATA_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())

        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM icerik")
        existing_count = cur.fetchone()[0]

        if existing_count == 0:
            cur.executemany(
                "INSERT INTO icerik (baslik, aciklama, bilgi) VALUES (?, ?, ?)",
                INITIAL_ITEMS,
            )
            conn.commit()
            print(f"Veritabanı oluşturuldu ve {len(INITIAL_ITEMS)} örnek kayıt eklendi: {DB_PATH}")
        else:
            print(f"Veritabanında zaten {existing_count} kayıt var, yeni kayıt eklenmedi.")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_database()
