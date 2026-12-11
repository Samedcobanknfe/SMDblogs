import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "site.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

INITIAL_ITEMS = [
    (
        "Interstellar",
        "IMDb Tanımı: Dünya yaşanamaz hale gelirken insanlığın geleceğini kurtarmak için bir grup kaşif, uzayda bir solucan deliğinden geçerek yeni bir yuva arar.\n\nBenim Yorumum: Zaman kavramını ve baba-kız bağını uzayın derinlikleriyle harmanlayan, müzikleriyle tüyleri diken diken eden bir başyapıt. Bilim kurgu seven herkesin en az bir kez izlemesi gerekir.",
        "Bilim Kurgu · Film · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
    ),
    (
        "Dark",
        "IMDb Tanımı: Küçük bir Alman kasabasında iki çocuğun kaybolması, dört aile arasındaki karanlık sırları ve nesiller boyu uzanan gizemli bağları ortaya çıkarır.\n\nBenim Yorumum: Zaman yolculuğunu en tutarlı şekilde işleyen karmaşık ama büyüleyici bir dizi. İzlerken not tutmak isteyebilirsiniz.",
        "Gizem / Bilim Kurgu · Dizi · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
    ),
    (
        "Parasite",
        "IMDb Tanımı: Yoksul Kim ailesi, tek tek zengin Park ailesinin evine sızarak iş sahibi olur; ancak beklenmedik bir olay tüm planlarını altüst eder.\n\nBenim Yorumum: Sınıf farkını hem kara mizah hem de gerilimle anlatan, temposu bir an bile düşmeyen çok katmanlı bir hikâye. Senaryo kurgusu ders niteliğinde.",
        "Gerilim / Dram · Film · IMDb: 8.5/10 · Benim Puanım: 9/10",
    ),
    (
        "Severance",
        "IMDb Tanımı: Bir teknoloji şirketinin çalışanları, iş anıları ile özel hayat anılarını cerrahi bir işlemle kalıcı olarak birbirinden ayırmayı kabul eder.\n\nBenim Yorumum: Atmosferi, kurgusu ve görsel diliyle son yılların en özgün yapımlarından biri. Her bölümün sonunda merak duygusunu zirvede bırakıyor.",
        "Psikolojik Gerilim · Dizi · IMDb: 8.7/10 · Benim Puanım: 9/10",
    ),
    (
        "Whiplash",
        "IMDb Tanımı: Genç ve hırslı bir caz davulcusu, acımasız yöntemleriyle tanınan bir müzik eğitmeninin gözetiminde sınırlarını sonuna kadar zorlar.\n\nBenim Yorumum: Mükemmeliyetçilik ve hırsın bedelini anlatan, ritmi hiç düşmeyen bir müzikal gerilim. Son sahnesindeki davul performansı tek başına bile filmi izlemek için yeterli.",
        "Müzik / Dram · Film · IMDb: 8.5/10 · Benim Puanım: 8.5/10",
    ),
    (
        "Chernobyl",
        "IMDb Tanımı: 1986 yılında Sovyetler Birliği'nde yaşanan Çernobil nükleer felaketinin perde arkasındaki olayları ve krizi durdurmaya çalışan insanların mücadelesini anlatır.\n\nBenim Yorumum: Tarihin en büyük nükleer felaketini ve ihmaller zincirini belgesel gerçekçiliğinde aktaran 5 bölümlük kusursuz bir mini dizi.",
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
