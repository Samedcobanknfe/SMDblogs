# Kare & Sahne — Film ve Dizi Yorumları Blogu

Kişisel film ve dizi değerlendirmelerini spoiler'sız bir şekilde paylaşan, SQLite veritabanı ve Flask API destekli dinamik web sitesi.

**Hedef Kitle:** Ne izleyeceğine karar vermekte zorlanan, spoiler'sız ve samimi film/dizi değerlendirmeleri arayan sinema ve dizi meraklıları.

## Proje Yapısı

```text
SMDblog/
├── app.py              # Flask uygulaması ve API uçları (Faz 2'de eklenecek)
├── schema.sql          # SQLite veritabanı tablo şeması
├── seed.py             # Veritabanını oluşturan ve örnek verileri yükleyen betik
├── requirements.txt    # Python bağımlılıkları
├── data/               # SQLite veritabanı dosyası (seed.py ile üretilir)
├── templates/          # HTML şablonları
├── static/             # CSS (style.css) ve JavaScript (script.js) dosyaları
├── screenshots/        # Test ve rapor ekran görüntüleri
├── README.md
├── AI_NOTLARI.md
└── TEST_NOTLARI.md
```

## Kurulum ve Çalıştırma

> **Not:** `data/site.db` veritabanı dosyası repoda tutulmaz; aşağıdaki `seed.py` adımı ile sıfırdan üretilir.

1. Sanal ortam oluşturun ve etkinleştirin (Windows PowerShell):
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Bağımlılıkları yükleyin:
   ```powershell
   pip install -r requirements.txt
   ```
3. Veritabanını oluşturun ve `data/baslangic.json` içindeki başlangıç verilerini yükleyin:
   ```powershell
   py seed.py
   ```
   *(Geliştirici notu: Yerel veritabanındaki güncel kayıtları başlangıç arşivine aktarmak için `py seed.py --aktar` komutu kullanılır.)*
4. Uygulamayı başlatın:
   ```powershell
   py app.py
   ```

## Veritabanı Şeması

`icerik` tablosu:
- `id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
- `baslik`: `TEXT NOT NULL` (Film veya dizi adı)
- `aciklama`: `TEXT NOT NULL` (Kısa yorum / inceleme)
- `bilgi`: `TEXT` (Tür · Format · Puan)
- `olusturma`: `TEXT DEFAULT CURRENT_TIMESTAMP`
