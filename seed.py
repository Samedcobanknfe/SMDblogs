import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "site.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

INITIAL_ITEMS = [
    (
        "Interstellar",
        "IMDb Tanımı: Dünya yaşanamaz hale gelirken insanlığın geleceğini kurtarmak için bir grup kaşif, uzayda bir solucan deliğinden geçerek yeni bir yuva arar.\n\nBenim Yorumum: Zaman kavramını ve baba-kız bağını uzayın derinlikleriyle harmanlayan, müzikleriyle tüyleri diken diken eden bir başyapıt.",
        "Bilim Kurgu · Film · 2 sa 49 dk · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
        "/static/posters/interstellar.jpg",
    ),
    (
        "Dark",
        "IMDb Tanımı: Küçük bir Alman kasabasında iki çocuğun kaybolması, dört aile arasındaki karanlık sırları ve nesiller boyu uzanan gizemli bağları ortaya çıkarır.\n\nBenim Yorumum: Zaman yolculuğunu en tutarlı şekilde işleyen karmaşık ama büyüleyici bir dizi. İzlerken not tutmak isteyebilirsiniz.",
        "Gizem / Bilim Kurgu · Dizi · 3 Sezon · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
        "/static/posters/dark.jpg",
    ),
    (
        "Severance",
        "IMDb Tanımı: Bir teknoloji şirketinin çalışanları, iş anıları ile özel hayat anılarını cerrahi bir işlemle kalıcı olarak birbirinden ayırmayı kabul eder.\n\nBenim Yorumum: Atmosferi, kurgusu ve görsel diliyle son yılların en özgün yapımlarından biri. Her bölümün sonunda merak duygusunu zirvede bırakıyor.",
        "Psikolojik Gerilim · Dizi · 2 Sezon · IMDb: 8.7/10 · Benim Puanım: 9/10",
        "/static/posters/severance.jpg",
    ),
    (
        "From",
        "IMDb Tanımı: Amerika'nın orta kesimlerinde yer alan ve içine giren herkesi hapseden gizemli bir kasabada, gece ortaya çıkan korkunç yaratıklara karşı hayatta kalmaya çalışan insanların hikâyesini anlatır.\n\nBenim Yorumum: Gizem dozu çok yüksek, her bölümde yeni sorular sorduran ve gece sahneleriyle gerilimi sonuna kadar hissettiren sürükleyici bir dizi.",
        "Gizem / Korku · Dizi · 3 Sezon · IMDb: 7.8/10 · Benim Puanım: 8.5/10",
        "/static/posters/from.jpg",
    ),
    (
        "Loki",
        "IMDb Tanımı: Tesseract'ı çaldıktan sonra Zaman Değişim Otoritesi (TVA) tarafından yakalanan Loki, zaman çizgisindeki tehlikeli bir kırılmayı düzeltmek zorunda kalır.\n\nBenim Yorumum: Marvel evreninin en yaratıcı ve görsel olarak en özenli dizilerinden biri. Çoklu evren fikrini çok keyifli işliyor.",
        "Fantastik / Bilim Kurgu · Dizi · 2 Sezon · IMDb: 8.2/10 · Benim Puanım: 8.5/10",
        "/static/posters/loki.jpg",
    ),
    (
        "Pacific Rim",
        "IMDb Tanımı: Okyanusun derinliklerinden çıkan dev canavarlara (Kaiju) karşı insanlık, iki pilotun zihinsel olarak yönettiği devasa robotlar (Jaeger) inşa eder.\n\nBenim Yorumum: Dev robotlar ve canavarların çarpışmasını en görkemli şekilde sunan, temposu yüksek, saf aksiyon ve bilim kurgu şöleni.",
        "Aksiyon / Bilim Kurgu · Film · 2 sa 11 dk · IMDb: 6.9/10 · Benim Puanım: 8/10",
        "/static/posters/pacific-rim.jpg",
    ),
    (
        "Inception",
        "IMDb Tanımı: İnsanların rüyalarına girerek bilinçaltlarından sır çalan yetenekli bir hırsıza, bu kez bir fikri çalmak değil zihne yerleştirmek gibi imkânsız bir görev verilir.\n\nBenim Yorumum: Kurgu, müzik ve aksiyonun kusursuz birleşimi. Her izleyişte yeni bir detay yakaladığım nadir filmlerden.",
        "Bilim Kurgu / Aksiyon · Film · 2 sa 28 dk · IMDb: 8.8/10 · Benim Puanım: 9.5/10",
        "/static/posters/inception.jpg",
    ),
    (
        "Tenet",
        "IMDb Tanımı: Zamanın tersine akabildiği bir dünyada geçen filmde, gizemli bir ajan küresel bir felaketi önlemek için zaman evrilmesi teknolojisinin peşine düşer.\n\nBenim Yorumum: İlk izleyişte kafa karıştırsa da sahnelerin ters zaman mantığıyla kurgulanışı hayranlık uyandırıcı. Müzikleriyle aksiyonu çok iyi taşıyor.",
        "Aksiyon / Bilim Kurgu · Film · 2 sa 30 dk · IMDb: 7.3/10 · Benim Puanım: 8/10",
        "/static/posters/tenet.jpg",
    ),
    (
        "Game of Thrones",
        "IMDb Tanımı: Yedi Krallık'ın Demir Tahtı için soylu aileler arasında yaşanan amansız iktidar mücadelesini ve kuzeyden yaklaşan kadim tehdidi konu alır.\n\nBenim Yorumum: Televizyon tarihinin en büyük ölçekli yapımlarından biri. İlk sezonlardaki diyalog kalitesi ve politik entrikaları eşsiz.",
        "Fantastik / Dram · Dizi · 8 Sezon · IMDb: 9.2/10 · Benim Puanım: 9/10",
        "/static/posters/game-of-thrones.jpg",
    ),
    (
        "The Walking Dead",
        "IMDb Tanımı: Komadan uyanan şerif yardımcısı Rick Grimes, dünyanın zombi salgınıyla harap olduğunu görür ve hayatta kalan bir gruba liderlik etmeye çalışır.\n\nBenim Yorumum: Kıyamet sonrası atmosferi ve insan psikolojisini çok iyi yansıtan bir klasik. Özellikle ilk sezonlardaki hayatta kalma gerilimi unutulmaz.",
        "Dram / Korku · Dizi · 11 Sezon · IMDb: 8.1/10 · Benim Puanım: 8/10",
        "/static/posters/the-walking-dead.jpg",
    ),
    (
        "Kung Fu Panda",
        "IMDb Tanımı: Sakar ama kung fu hayranı olan panda Po, beklenmedik bir şekilde Barış Vadisi'ni yaklaşan büyük tehditten kurtaracak Ejderha Savaşçısı seçilir.\n\nBenim Yorumum: Hem eğlenceli hem de kendini bulma üzerine harika mesajlar veren, animasyon kalitesi ve müzikleriyle her yaşa hitap eden bir başyapıt.",
        "Animasyon / Aksiyon · Film · 1 sa 32 dk · IMDb: 7.6/10 · Benim Puanım: 8.5/10",
        "/static/posters/kung-fu-panda.jpg",
    ),
    (
        "Travelers",
        "IMDb Tanımı: Yüzyıllar sonrasından gelen insanlar, bilinçlerini 21. yüzyılda ölmek üzere olan kişilerin bedenlerine aktararak insanlığı felaketlerden kurtarmaya çalışır.\n\nBenim Yorumum: Düşük bütçesine rağmen senaryo zekâsı ve karakter gelişimiyle öne çıkan, kıymeti az bilinen çok kaliteli bir zaman yolculuğu dizisi.",
        "Bilim Kurgu / Dram · Dizi · 3 Sezon · IMDb: 8.0/10 · Benim Puanım: 8.5/10",
        "/static/posters/travelers.jpg",
    ),
    (
        "Lost",
        "IMDb Tanımı: Bir uçak kazasından sağ kurtulan yolcular, sıradan gibi görünen ancak doğaüstü sırlar barındıran ıssız bir adada hayatta kalmaya çalışır.\n\nBenim Yorumum: Karakter derinliği ve merak duygusuyla dizi kültürünü değiştiren efsanevi yapım. Ada gizemleri insanı ekrana kilitliyor.",
        "Gizem / Macera · Dizi · 6 Sezon · IMDb: 8.3/10 · Benim Puanım: 8.5/10",
        "/static/posters/lost.jpg",
    ),
    (
        "Project Hail Mary",
        "IMDb Tanımı: Uzay gemisinde hafızasını kaybetmiş halde uyanan bir fen öğretmeni, Güneş'in sönmesini durdurup Dünya'yı kurtarmak için tek başına çıktığı görevi hatırlamaya çalışır.\n\nBenim Yorumum: Bilimsel problem çözme zekâsıyla duyguyu birleştiren, uzayda hayatta kalma temasını çok sıcak ve heyecanlı işleyen bir hikâye.",
        "Bilim Kurgu / Macera · Film · 2 sa 20 dk · IMDb: 8.2/10 · Benim Puanım: 9/10",
        "/static/posters/project-hail-mary.jpg",
    ),
    (
        "Gotham",
        "IMDb Tanımı: Genç dedektif James Gordon'ın, Bruce Wayne'in çocukluğundan başlayarak Gotham şehrindeki suç örgütleri ve ikonik kötülerin doğuşuyla mücadelesini anlatır.\n\nBenim Yorumum: Batman evreninin karanlık atmosferini ve Penguen ile Riddler gibi kötü karakterlerin yükselişini izlemek oldukça keyifli.",
        "Suç / Dram · Dizi · 5 Sezon · IMDb: 7.8/10 · Benim Puanım: 8/10",
        "/static/posters/gotham.jpg",
    ),
    (
        "Silo",
        "IMDb Tanımı: Dış dünyanın zehirli olduğuna inanılan distopik bir gelecekte, binlerce insan yerin yüzlerce kat altındaki dev bir siloda sıkı kurallarla yaşamaktadır.\n\nBenim Yorumum: Kapalı mekan gerilimini ve 'dışarıda gerçekten ne var?' merakını çok başarılı kuran, set tasarımı harika bir bilim kurgu dizisi.",
        "Bilim Kurgu / Gizem · Dizi · 2 Sezon · IMDb: 8.1/10 · Benim Puanım: 8.5/10",
        "/static/posters/silo.jpg",
    ),
    (
        "12 Monkeys",
        "IMDb Tanımı: 2043 yılından gelen zaman yolcusu James Cole, insanlığın %93'ünü yok eden ölümcül virüsün kaynağını durdurmak için günümüze gönderilir.\n\nBenim Yorumum: Zaman döngülerini ve paradoksları en başarılı bağlayan dizilerden biri. Sezonlar ilerledikçe temposu daha da artıyor.",
        "Bilim Kurgu / Gizem · Dizi · 4 Sezon · IMDb: 7.7/10 · Benim Puanım: 8.5/10",
        "/static/posters/12-monkeys.jpg",
    ),
    (
        "Wayward Pines",
        "IMDb Tanımı: Kaybolan iki federal ajanı araştırmak için Idaho'daki huzurlu bir kasabaya gelen ajan Ethan Burke, kasabadan çıkış olmadığını fark eder.\n\nBenim Yorumum: İlk sezonuyla büyük bir gizem ve ters köşe sunan, kısa sürede bitirilebilecek gerilimli bir kasaba hikâyesi.",
        "Gizem / Gerilim · Dizi · 2 Sezon · IMDb: 7.3/10 · Benim Puanım: 7.5/10",
        "/static/posters/wayward-pines.jpg",
    ),
    (
        "28 Days Later",
        "IMDb Tanımı: Bir laboratuvardan yayılan öfke virüsünün ardından komadan uyanan Jim, Londra sokaklarını tamamen terk edilmiş ve tehlikeli bir halde bulur.\n\nBenim Yorumum: Hızlı hareket eden enfekte fikriyle zombi türüne yeni bir soluk getiren, gergin atmosferi ve müzikleriyle çok etkileyici bir film.",
        "Korku / Bilim Kurgu · Film · 1 sa 53 dk · IMDb: 7.5/10 · Benim Puanım: 8.5/10",
        "/static/posters/28-days-later.jpg",
    ),
]


def seed_database():
    """Veritabanını oluşturur ve başlangıç kayıtlarını ekler."""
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
                "INSERT INTO icerik (baslik, aciklama, bilgi, kapak) VALUES (?, ?, ?, ?)",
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
