# SMDblogs — Film ve Dizi Yorumları Blogu

Kişisel film ve dizi değerlendirmelerini spoiler'sız bir şekilde paylaşan, SQLite veritabanı, Flask API, kullanıcı oturumları ve yönetici onay kuyruğu destekli dinamik web sitesi.

**Hedef Kitle:** Ne izleyeceğine karar vermekte zorlanan, spoiler'sız ve samimi film/dizi değerlendirmeleri arayan sinema ve dizi meraklıları.

**GitHub Repository:** https://github.com/Samedcobanknfe/SMDblogs

> **Bağlantılı Proje Notu:** Bu web sitesinin ayrı geliştirilen Python REST API (BPR281) sürümü: https://github.com/Samedcobanknfe/SMDblogsAPI

## Proje Yapısı

```text
SMDblog/
├── app.py              # Flask uygulaması, oturum yönetimi ve REST API uçları
├── schema.sql          # SQLite veritabanı tablo şeması
├── seed.py             # Veritabanı kurulumu, migration, --aktar ve --admin-olustur
├── requirements.txt    # Python bağımlılıkları
├── data/               # baslangic.json (repoda) ve site.db (seed.py ile üretilir)
├── templates/          # base, index, icerikler, ekle, hakkinda, giris, yonetici HTML şablonları
├── static/             # style.css, script.js ve posters/ kapak görselleri
├── screenshots/        # Test ve rapor ekran görüntüleri
├── README.md
├── AI_NOTLARI.md
└── TEST_NOTLARI.md
```

## Kurulum ve Çalıştırma

> **Not:** `data/site.db` veritabanı dosyası repoda tutulmaz; `data/baslangic.json` dosyasından `seed.py` ile sıfırdan üretilir.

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
   *(Geliştirici notu: Yerel veritabanındaki güncel onaylı kayıtları başlangıç arşivine aktarmak için `py seed.py --aktar` komutu kullanılır.)*
4. **Yönetici (Admin) ve Demo Hesapları:**
   Hazır demo hesapları `data/site.db` içinde `werkzeug.security` ile hash'lenmiş parolalarla yer almaktadır. Yerel test için hazır giriş bilgileri:

   | Rol | Kullanıcı Adı | Şifre |
   | :--- | :--- | :--- |
   | Yönetici (`yonetici`) | `Admin` | `Admin123` |
   | Normal Kullanıcı (`kullanici`) | `Samed_Çoban` | `Samed123` |
   | Normal Kullanıcı (`kullanici`) | `AIhesabı` | `yapay123` |

   Yeni bir yönetici hesabı oluşturmak veya şifre güncellemek için:
   ```powershell
   py seed.py --admin-olustur
   ```
   Komut çalıştırıldığında terminal sizden yönetici kullanıcı adını ve gizli şifresini ister; şifre hash'lenerek SQLite `kullanici` tablosuna `yonetici` rolüyle kaydedilir.
5. Uygulamayı başlatın:
   ```powershell
   py app.py
   ```
   Tarayıcıdan `http://127.0.0.1:5000` adresini açabilirsiniz.

## Kullanıcı Rolleri ve Akış

* **Ziyaretçi (Giriş Yapmamış):** Ana Sayfa, İçerikler (arama ve format/tür/IMDb filtreleme) ve Hakkında sayfalarını gezebilir; yeni içerik ekleyemez.
* **Kayıtlı Kullanıcı (`kullanici`):** Sağ üstteki **Giriş Yap / Kaydol** sayfasından hesap açabilir. Gönderdiği içerikler **`onay_bekleyen`** tablosuna düşer ve onaylanana kadar sadece kendi ekranında **Onay Bekliyor** etiketiyle görünür. Kendi onay bekleyen gönderilerini iptal edebilir; onaylanmış içerikleri silme yetkisi yalnızca yöneticidedir.
* **Yönetici (`yonetici`):** Sağ üstte açılan **Yönetici** panelinden (`/yonetici`) tüm onay bekleyen gönderileri onaylayıp ana arşive taşıyabilir, reddedebilir veya arşivdeki tüm kayıtları yönetebilir/silebilir. Yöneticiler için saatlik ekleme sınırı yoktur.

## Veritabanı Şeması

* **`icerik`**: `id`, `baslik` (`NOT NULL`), `aciklama` (`NOT NULL`), `bilgi`, `kapak`, `ekleyen` (`DEFAULT 'Arşiv'`), `olusturma`
* **`kullanici`**: `id`, `kullanici_adi` (`UNIQUE NOT NULL`), `sifre_hash` (`NOT NULL`), `rol` (`DEFAULT 'kullanici'`), `olusturma`
* **`onay_bekleyen`**: `id`, `baslik` (`NOT NULL`), `aciklama` (`NOT NULL`), `bilgi`, `kapak`, `ekleyen` (`NOT NULL`), `olusturma`

## API Uçları

* `GET /api/icerikler` — Onaylı tüm içerikleri JSON olarak döndürür.
* `POST /api/icerikler` — Giriş yapmış kullanıcıdan yeni içerik alır (boş başlık/açıklamada `400`, girişsiz `401`, saatte 10 sınırında `429`, tekrar başlıkta `409`). Normal kullanıcı gönderileri `onay_bekleyen`, yönetici gönderileri doğrudan `icerik` tablosuna eklenir.
* `GET /api/bekleyenlerim` — Sadece giriş yapmış kullanıcının kendi onay bekleyen gönderilerini döndürür.
* `POST /api/bekleyenlerim/sil` — Kullanıcının kendi onay bekleyen gönderilerini iptal etmesini sağlar.
* `POST /api/icerikler/sil` — Yalnızca yönetici rolüne açık (`403` yetki korumalı) toplu onaylı içerik silme ucu.
* `GET /api/dogrula?baslik=...&tur=oto|film|dizi` — TVMaze, Wikipedia ve Wikidata açık API'leri üzerinden yapım varlığını, özetini, sezon/süre ve afiş bilgisini getirir.
* `POST /api/kaydol`, `POST /api/giris`, `POST /api/cikis`, `GET /api/ben` — Hash'li parola ve Flask `session` tabanlı kimlik doğrulama uçları.
* `GET /api/admin/bekleyenler`, `POST /api/admin/onayla/<id>`, `POST /api/admin/reddet/<id>` — Sadece yönetici rolüne açık (`403` korumalı) onay kuyruğu uçları.

## Geliştirilebilecek Alanlar

* **Film / Dizi Kıyaslama (Turnuva) Oyunu:** Veritabanındaki film ve dizileri rastgele ikili eşleştirmelerle (*Severance mı, Dark mı?* gibi) ekrana getirip, kullanıcının seçtiği kazananı finale kadar taşıyan eleme usulü bir oyun modu eklenmesi planlanmaktadır.
* **Kartlara Yorum Yazabilme:** Kayıtlı kullanıcıların onaylanmış film ve dizi kartlarının altına kendi yorumlarını ekleyebilmesi, diğer kullanıcıların değerlendirmelerini okuyabilmesi ve yorumların yönetici tarafından denetlenebilmesi geliştirilebilecek alanlar arasındadır.
* **Kalıcı Saatlik Ekleme Sınırı:** Normal kullanıcılar için saatte 10 ekleme sınırının sunucu yeniden başlatıldığında sıfırlanmaması amacıyla istek zaman damgalarının SQLite tablosunda saklanması planlanmaktadır.
