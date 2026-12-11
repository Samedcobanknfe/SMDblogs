import html
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "site.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")
POSTERS_DIR = os.path.join(BASE_DIR, "static", "posters")

POSTER_SPECS = [
    ("interstellar", "Interstellar", "FİLM · 2 SA 49 DK", "IMDb 8.7", "#0f172a", "#1e3a8a"),
    ("dark", "Dark", "DİZİ · 3 SEZON", "IMDb 8.7", "#111827", "#374151"),
    ("severance", "Severance", "DİZİ · 2 SEZON", "IMDb 8.7", "#0f2922", "#115e59"),
    ("from", "From", "DİZİ · 3 SEZON", "IMDb 7.8", "#1f1215", "#7f1d1d"),
    ("loki", "Loki", "DİZİ · 2 SEZON", "IMDb 8.2", "#06281e", "#15803d"),
    ("pacific-rim", "Pacific Rim", "FİLM · 2 SA 11 DK", "IMDb 6.9", "#0c1e35", "#0284c7"),
    ("inception", "Inception", "FİLM · 2 SA 28 DK", "IMDb 8.8", "#172554", "#475569"),
    ("tenet", "Tenet", "FİLM · 2 SA 30 DK", "IMDb 7.3", "#1e1b4b", "#312e81"),
    ("game-of-thrones", "Game of Thrones", "DİZİ · 8 SEZON", "IMDb 9.2", "#1c1917", "#78350f"),
    ("the-walking-dead", "The Walking Dead", "DİZİ · 11 SEZON", "IMDb 8.1", "#1a2016", "#3f6212"),
    ("kung-fu-panda", "Kung Fu Panda", "FİLM · 1 SA 32 DK", "IMDb 7.6", "#431407", "#c2410c"),
    ("travelers", "Travelers", "DİZİ · 3 SEZON", "IMDb 8.0", "#0f172a", "#0369a1"),
    ("lost", "Lost", "DİZİ · 6 SEZON", "IMDb 8.3", "#052e16", "#166534"),
    ("project-hail-mary", "Project Hail Mary", "FİLM · 2 SA 20 DK", "IMDb 8.2", "#090d16", "#4338ca"),
    ("gotham", "Gotham", "DİZİ · 5 SEZON", "IMDb 7.8", "#18181b", "#3f3f46"),
    ("silo", "Silo", "DİZİ · 2 SEZON", "IMDb 8.1", "#1c1917", "#57534e"),
    ("12-monkeys", "12 Monkeys", "DİZİ · 4 SEZON", "IMDb 7.7", "#2e1065", "#6d28d9"),
    ("wayward-pines", "Wayward Pines", "DİZİ · 2 SEZON", "IMDb 7.3", "#064e3b", "#047857"),
    ("28-days-later", "28 Days Later", "FİLM · 1 SA 53 DK", "IMDb 7.5", "#2a0a0a", "#991b1b"),
    ("default", "Kare & Sahne", "FİLM / DİZİ ARŞİVİ", "ÖZEL KAYIT", "#0f172a", "#1e3a8a"),
]

INITIAL_ITEMS = [
    (
        "Interstellar",
        "IMDb Tanımı: Dünya yaşanamaz hale gelirken insanlığın geleceğini kurtarmak için bir grup kaşif, uzayda bir solucan deliğinden geçerek yeni bir yuva arar.\n\nBenim Yorumum: Zaman kavramını ve baba-kız bağını uzayın derinlikleriyle harmanlayan, müzikleriyle tüyleri diken diken eden bir başyapıt.",
        "Bilim Kurgu · Film · 2 sa 49 dk · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
        "/static/posters/interstellar.svg",
    ),
    (
        "Dark",
        "IMDb Tanımı: Küçük bir Alman kasabasında iki çocuğun kaybolması, dört aile arasındaki karanlık sırları ve nesiller boyu uzanan gizemli bağları ortaya çıkarır.\n\nBenim Yorumum: Zaman yolculuğunu en tutarlı şekilde işleyen karmaşık ama büyüleyici bir dizi. İzlerken not tutmak isteyebilirsiniz.",
        "Gizem / Bilim Kurgu · Dizi · 3 Sezon · IMDb: 8.7/10 · Benim Puanım: 9.5/10",
        "/static/posters/dark.svg",
    ),
    (
        "Severance",
        "IMDb Tanımı: Bir teknoloji şirketinin çalışanları, iş anıları ile özel hayat anılarını cerrahi bir işlemle kalıcı olarak birbirinden ayırmayı kabul eder.\n\nBenim Yorumum: Atmosferi, kurgusu ve görsel diliyle son yılların en özgün yapımlarından biri. Her bölümün sonunda merak duygusunu zirvede bırakıyor.",
        "Psikolojik Gerilim · Dizi · 2 Sezon · IMDb: 8.7/10 · Benim Puanım: 9/10",
        "/static/posters/severance.svg",
    ),
    (
        "From",
        "IMDb Tanımı: Amerika'nın orta kesimlerinde yer alan ve içine giren herkesi hapseden gizemli bir kasabada, gece ortaya çıkan korkunç yaratıklara karşı hayatta kalmaya çalışan insanların hikâyesini anlatır.\n\nBenim Yorumum: Gizem dozu çok yüksek, her bölümde yeni sorular sorduran ve gece sahneleriyle gerilimi sonuna kadar hissettiren sürükleyici bir dizi.",
        "Gizem / Korku · Dizi · 3 Sezon · IMDb: 7.8/10 · Benim Puanım: 8.5/10",
        "/static/posters/from.svg",
    ),
    (
        "Loki",
        "IMDb Tanımı: Tesseract'ı çaldıktan sonra Zaman Değişim Otoritesi (TVA) tarafından yakalanan Loki, zaman çizgisindeki tehlikeli bir kırılmayı düzeltmek zorunda kalır.\n\nBenim Yorumum: Marvel evreninin en yaratıcı ve görsel olarak en özenli dizilerinden biri. Çoklu evren fikrini çok keyifli işliyor.",
        "Fantastik / Bilim Kurgu · Dizi · 2 Sezon · IMDb: 8.2/10 · Benim Puanım: 8.5/10",
        "/static/posters/loki.svg",
    ),
    (
        "Pacific Rim",
        "IMDb Tanımı: Okyanusun derinliklerinden çıkan dev canavarlara (Kaiju) karşı insanlık, iki pilotun zihinsel olarak yönettiği devasa robotlar (Jaeger) inşa eder.\n\nBenim Yorumum: Dev robotlar ve canavarların çarpışmasını en görkemli şekilde sunan, temposu yüksek, saf aksiyon ve bilim kurgu şöleni.",
        "Aksiyon / Bilim Kurgu · Film · 2 sa 11 dk · IMDb: 6.9/10 · Benim Puanım: 8/10",
        "/static/posters/pacific-rim.svg",
    ),
    (
        "Inception",
        "IMDb Tanımı: İnsanların rüyalarına girerek bilinçaltlarından sır çalan yetenekli bir hırsıza, bu kez bir fikri çalmak değil zihne yerleştirmek gibi imkânsız bir görev verilir.\n\nBenim Yorumum: Kurgu, müzik ve aksiyonun kusursuz birleşimi. Her izleyişte yeni bir detay yakaladığım nadir filmlerden.",
        "Bilim Kurgu / Aksiyon · Film · 2 sa 28 dk · IMDb: 8.8/10 · Benim Puanım: 9.5/10",
        "/static/posters/inception.svg",
    ),
    (
        "Tenet",
        "IMDb Tanımı: Zamanın tersine akabildiği bir dünyada geçen filmde, gizemli bir ajan küresel bir felaketi önlemek için zaman evrilmesi teknolojisinin peşine düşer.\n\nBenim Yorumum: İlk izleyişte kafa karıştırsa da sahnelerin ters zaman mantığıyla kurgulanışı hayranlık uyandırıcı. Müzikleriyle aksiyonu çok iyi taşıyor.",
        "Aksiyon / Bilim Kurgu · Film · 2 sa 30 dk · IMDb: 7.3/10 · Benim Puanım: 8/10",
        "/static/posters/tenet.svg",
    ),
    (
        "Game of Thrones",
        "IMDb Tanımı: Yedi Krallık'ın Demir Tahtı için soylu aileler arasında yaşanan amansız iktidar mücadelesini ve kuzeyden yaklaşan kadim tehdidi konu alır.\n\nBenim Yorumum: Televizyon tarihinin en büyük ölçekli yapımlarından biri. İlk sezonlardaki diyalog kalitesi ve politik entrikaları eşsiz.",
        "Fantastik / Dram · Dizi · 8 Sezon · IMDb: 9.2/10 · Benim Puanım: 9/10",
        "/static/posters/game-of-thrones.svg",
    ),
    (
        "The Walking Dead",
        "IMDb Tanımı: Komadan uyanan şerif yardımcısı Rick Grimes, dünyanın zombi salgınıyla harap olduğunu görür ve hayatta kalan bir gruba liderlik etmeye çalışır.\n\nBenim Yorumum: Kıyamet sonrası atmosferi ve insan psikolojisini çok iyi yansıtan bir klasik. Özellikle ilk sezonlardaki hayatta kalma gerilimi unutulmaz.",
        "Dram / Korku · Dizi · 11 Sezon · IMDb: 8.1/10 · Benim Puanım: 8/10",
        "/static/posters/the-walking-dead.svg",
    ),
    (
        "Kung Fu Panda",
        "IMDb Tanımı: Sakar ama kung fu hayranı olan panda Po, beklenmedik bir şekilde Barış Vadisi'ni yaklaşan büyük tehditten kurtaracak Ejderha Savaşçısı seçilir.\n\nBenim Yorumum: Hem eğlenceli hem de kendini bulma üzerine harika mesajlar veren, animasyon kalitesi ve müzikleriyle her yaşa hitap eden bir başyapıt.",
        "Animasyon / Aksiyon · Film · 1 sa 32 dk · IMDb: 7.6/10 · Benim Puanım: 8.5/10",
        "/static/posters/kung-fu-panda.svg",
    ),
    (
        "Travelers",
        "IMDb Tanımı: Yüzyıllar sonrasından gelen insanlar, bilinçlerini 21. yüzyılda ölmek üzere olan kişilerin bedenlerine aktararak insanlığı felaketlerden kurtarmaya çalışır.\n\nBenim Yorumum: Düşük bütçesine rağmen senaryo zekâsı ve karakter gelişimiyle öne çıkan, kıymeti az bilinen çok kaliteli bir zaman yolculuğu dizisi.",
        "Bilim Kurgu / Dram · Dizi · 3 Sezon · IMDb: 8.0/10 · Benim Puanım: 8.5/10",
        "/static/posters/travelers.svg",
    ),
    (
        "Lost",
        "IMDb Tanımı: Bir uçak kazasından sağ kurtulan yolcular, sıradan gibi görünen ancak doğaüstü sırlar barındıran ıssız bir adada hayatta kalmaya çalışır.\n\nBenim Yorumum: Karakter derinliği ve merak duygusuyla dizi kültürünü değiştiren efsanevi yapım. Ada gizemleri insanı ekrana kilitliyor.",
        "Gizem / Macera · Dizi · 6 Sezon · IMDb: 8.3/10 · Benim Puanım: 8.5/10",
        "/static/posters/lost.svg",
    ),
    (
        "Project Hail Mary",
        "IMDb Tanımı: Uzay gemisinde hafızasını kaybetmiş halde uyanan bir fen öğretmeni, Güneş'in sönmesini durdurup Dünya'yı kurtarmak için tek başına çıktığı görevi hatırlamaya çalışır.\n\nBenim Yorumum: Bilimsel problem çözme zekâsıyla duyguyu birleştiren, uzayda hayatta kalma temasını çok sıcak ve heyecanlı işleyen bir hikâye.",
        "Bilim Kurgu / Macera · Film · 2 sa 20 dk · IMDb: 8.2/10 · Benim Puanım: 9/10",
        "/static/posters/project-hail-mary.svg",
    ),
    (
        "Gotham",
        "IMDb Tanımı: Genç dedektif James Gordon'ın, Bruce Wayne'in çocukluğundan başlayarak Gotham şehrindeki suç örgütleri ve ikonik kötülerin doğuşuyla mücadelesini anlatır.\n\nBenim Yorumum: Batman evreninin karanlık atmosferini ve Penguen ile Riddler gibi kötü karakterlerin yükselişini izlemek oldukça keyifli.",
        "Suç / Dram · Dizi · 5 Sezon · IMDb: 7.8/10 · Benim Puanım: 8/10",
        "/static/posters/gotham.svg",
    ),
    (
        "Silo",
        "IMDb Tanımı: Dış dünyanın zehirli olduğuna inanılan distopik bir gelecekte, binlerce insan yerin yüzlerce kat altındaki dev bir siloda sıkı kurallarla yaşamaktadır.\n\nBenim Yorumum: Kapalı mekan gerilimini ve 'dışarıda gerçekten ne var?' merakını çok başarılı kuran, set tasarımı harika bir bilim kurgu dizisi.",
        "Bilim Kurgu / Gizem · Dizi · 2 Sezon · IMDb: 8.1/10 · Benim Puanım: 8.5/10",
        "/static/posters/silo.svg",
    ),
    (
        "12 Monkeys",
        "IMDb Tanımı: 2043 yılından gelen zaman yolcusu James Cole, insanlığın %93'ünü yok eden ölümcül virüsün kaynağını durdurmak için günümüze gönderilir.\n\nBenim Yorumum: Zaman döngülerini ve paradoksları en başarılı bağlayan dizilerden biri. Sezonlar ilerledikçe temposu daha da artıyor.",
        "Bilim Kurgu / Gizem · Dizi · 4 Sezon · IMDb: 7.7/10 · Benim Puanım: 8.5/10",
        "/static/posters/12-monkeys.svg",
    ),
    (
        "Wayward Pines",
        "IMDb Tanımı: Kaybolan iki federal ajanı araştırmak için Idaho'daki huzurlu bir kasabaya gelen ajan Ethan Burke, kasabadan çıkış olmadığını fark eder.\n\nBenim Yorumum: İlk sezonuyla büyük bir gizem ve ters köşe sunan, kısa sürede bitirilebilecek gerilimli bir kasaba hikâyesi.",
        "Gizem / Gerilim · Dizi · 2 Sezon · IMDb: 7.3/10 · Benim Puanım: 7.5/10",
        "/static/posters/wayward-pines.svg",
    ),
    (
        "28 Days Later",
        "IMDb Tanımı: Bir laboratuvardan yayılan öfke virüsünün ardından komadan uyanan Jim, Londra sokaklarını tamamen terk edilmiş ve tehlikeli bir halde bulur.\n\nBenim Yorumum: Hızlı hareket eden enfekte fikriyle zombi türüne yeni bir soluk getiren, gergin atmosferi ve müzikleriyle çok etkileyici bir film.",
        "Korku / Bilim Kurgu · Film · 1 sa 53 dk · IMDb: 7.5/10 · Benim Puanım: 8.5/10",
        "/static/posters/28-days-later.svg",
    ),
]


def generate_posters():
    """Tüm yapımlar için yerel SVG kapak görsellerini oluşturur."""
    os.makedirs(POSTERS_DIR, exist_ok=True)
    for slug, title, meta, badge, c1, c2 in POSTER_SPECS:
        t = html.escape(title)
        m = html.escape(meta)
        b = html.escape(badge)
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 300" width="600" height="300">\n'
            '  <defs>\n'
            '    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
            f'      <stop offset="0%" stop-color="{c1}"/>\n'
            f'      <stop offset="100%" stop-color="{c2}"/>\n'
            '    </linearGradient>\n'
            '  </defs>\n'
            '  <rect width="600" height="300" fill="url(#bg)"/>\n'
            '  <circle cx="520" cy="55" r="105" fill="#ffffff" fill-opacity="0.06"/>\n'
            '  <circle cx="90" cy="260" r="85" fill="#ffffff" fill-opacity="0.04"/>\n'
            '  <rect x="24" y="22" width="552" height="256" rx="14" fill="none" stroke="#ffffff" stroke-opacity="0.2" stroke-width="2"/>\n'
            f'  <text x="44" y="68" fill="#cbd5e1" font-family="system-ui,Segoe UI,sans-serif" font-size="16" font-weight="700" letter-spacing="1.5">{m}</text>\n'
            f'  <text x="44" y="160" fill="#ffffff" font-family="system-ui,Segoe UI,sans-serif" font-size="38" font-weight="800">{t}</text>\n'
            '  <rect x="44" y="206" width="128" height="34" rx="17" fill="#f59e0b"/>\n'
            f'  <text x="108" y="229" text-anchor="middle" fill="#111827" font-family="system-ui,Segoe UI,sans-serif" font-size="15" font-weight="800">{b}</text>\n'
            '</svg>\n'
        )
        with open(os.path.join(POSTERS_DIR, f"{slug}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)


def seed_database():
    """Kapak görsellerini ve veritabanını oluşturur, başlangıç kayıtlarını ekler."""
    os.makedirs(DATA_DIR, exist_ok=True)
    generate_posters()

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
