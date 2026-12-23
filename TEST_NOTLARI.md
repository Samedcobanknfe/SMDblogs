# TEST_NOTLARI.md — SMDblogs Test Sonuçları

Bu belge, **BPR201 – Final Projesi** kapsamında geliştirilen **SMDblogs** uygulamasının zorunlu **T1–T9** test senaryolarını ve eklenen ek özelliklere ait doğrulama testlerini içerir.

* **Test Ortamı:** Windows 11, Python 3.9.13, Flask 3.1.3, SQLite (`data/site.db`), Tarayıcı (1280×900 masaüstü & 390×844 mobil)
* **Test Tarihi:** 21 Aralık 2026
* **Veritabanı Kayıt Sayısı:** 23 onaylı film/dizi kaydı (`Admin`: 21, `Samed_Çoban`: 1, `AIhesabı`: 1)

---

## 1. Zorunlu Test Tablosu (T1–T9)

| No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Karar | Ekran Görüntüsü |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T1** | Arama kutusuna bir başlığın ayırt edici bölümünü yazın (`Dark`) | Yalnızca eşleşen kartlar görünür; sayaç bu sayıya eşittir | Sadece **Dark** kartı listelendi; sayaç `1 sonuç gösteriliyor` gösterdi | **Geçti** | `screenshots/02_icerikler_arama.png` |
| **T2** | Harf büyüklüğünü değiştirip kenarlara boşluk ekleyin (`  dArK  `) | Aynı başlıklar eşleşir | `trim().toLowerCase()` ile aynı **Dark** kartı eşleşti (`1 sonuç gösteriliyor`) | **Geçti** | `screenshots/02_icerikler_arama.png` |
| **T3** | Hiçbir başlıkta olmayan bir ifade yazın (`zzzzolmayanfilm`) | Sayaç `0` olur ve boş sonuç mesajı görünür | Sayaç `0 sonuç gösteriliyor` oldu ve `"Aramanızla eşleşen bir film veya dizi bulunamadı."` mesajı göründü | **Geçti** | `screenshots/03_bos_sonuc.png` |
| **T4** | `Temizle`'ye basın; sonra yalnızca boşluk (`     `) yazın | Her iki durumda da tüm kartlar görünür | `Temizle` kutuyu ve filtreleri sıfırlayıp tüm 23 kartı gösterdi; yalnızca boşluk girildiğinde de 23 kart listelendi | **Geçti** | `screenshots/06_icerikler_tum.png` |
| **T5** | Her sayfadaki menü bağlantılarını açın (`Ana Sayfa`, `İçerikler`, `Ekle`, `Hakkında`) | Bağlantılar doğru sayfalara gider | Tüm ortak menü bağlantıları ilgili sayfalara sorunsuz yönlendi (`/`, `/icerikler`, `/ekle`, `/hakkinda`, `/giris` -> `200 OK`) | **Geçti** | `screenshots/01_ana_sayfa.png`, `screenshots/09_hakkinda.png` |
| **T6** | Ekranı `390 px` genişliğe getirin; `Tab` ile gezinin | Yatay taşma olmaz; input ve düğmeye klavyeyle ulaşılır | `390×844` görünümde yatay taşma yok (`anyOverflow = false`); `:focus-visible` ile tüm input, bağlantı ve düğmelere `Tab` ile görünür odakla ulaşıldı | **Geçti** | `screenshots/05_mobil_390px.png` |
| **T7** | `Ekle` formundan yeni kart kaydedin (`The Matrix`, `AIhesabı`), yönetici onayı sonrası sayfayı yenileyin | Kart listede kalıcı olarak görünür | Normal kullanıcı gönderisi önce `"Onay Bekliyor"` olarak kalıcı kaydedildi; `Admin` onayından sonra ana arşive taşındı ve yenileme sonrasında `Ekleyen: AIhesabı` etiketiyle görünür kaldı | **Geçti** | `screenshots/13_ai_ekleme_onay_bekliyor.png`, `screenshots/14_admin_onay_ekrani.png`, `screenshots/15_ekleyen_ai_hesabi.png` |
| **T8** | Sunucuyu durdurup yeniden başlatın (`Ctrl+C` -> `py app.py`) | Önceki tüm kayıtlar SQLite'tan yeniden gelir | Sunucu yeniden başlatıldığında `data/site.db` içindeki tüm 23 onaylı kayıt eksiksiz geri yüklendi | **Geçti** | `screenshots/06_icerikler_tum.png` |
| **T9** | Başlığı boş (`   `) bırakıp gönderin | Kayıt oluşmaz; hata mesajı görünür | `POST /api/icerikler` isteği `400 Bad Request` (`"Başlık alanı boş bırakılamaz."`) döndürdü; veritabanına kayıt eklenmedi | **Geçti** | — |

---

## 2. Ek Özellik Testleri (E1–E5)

| No | Test Senaryosu | Beklenen Sonuç | Gerçekleşen Sonuç | Karar | Ekran Görüntüsü |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **E1** | Çoklu filtreleme (`Format: Dizi`, `En Düşük IMDb: 8.5+`) | Yalnızca kriterlere uyan diziler listelenir | `3 sonuç gösteriliyor`: *Game of Thrones* (`9.2`), *Severance* (`8.7`), *Dark* (`8.7`) | **Geçti** | `screenshots/12_filtreleme.png` |
| **E2** | Aydınlık ↔ Karanlık tema anahtarı | Tema anında değişir ve `localStorage` ile korunur | `data-theme="karanlik"` aktifleşti ve sayfa geçişlerinde korundu | **Geçti** | `screenshots/11_karanlik_tema.png` |
| **E3** | Yapım Doğrulama (`Oppenheimer`, `Film`) | Wikipedia/Wikidata üzerinden film bilgileri otomatik dolar | `Film`, `3 sa 0 dk`, afiş URL'si ve konu özeti düzenlenebilir şekilde dolduruldu | **Geçti** | `screenshots/04_ekle_dogrulama.png` |
| **E4** | Yetki ve erişim kontrolü (girişsiz `/ekle`, normal üye `/yonetici`, başkasının kaydını silme) | Girişsiz ekleme gizlenir; yetkisiz yönetici/silme işlemleri `403` alır | Girişsiz `/ekle`'de form gizli (`auth-notice` görünür); yetkisiz `/yonetici` ve başkasının kaydını silme `403 Forbidden` döndürdü | **Geçti** | `screenshots/07_ekle_giris_engeli.png`, `screenshots/10_yonetici_paneli.png` |
| **E5** | Saatlik ekleme sınırı (spam koruması) | 10 başarılı eklemeden sonra `429` hatası ve bildirim döner | İlk 10 kayıt `201 Created`, 11. istek `429 Too Many Requests` (`"Saatlik sınıra ulaşıldı..."`) döndürdü *(yönetici rolü muaftır)* | **Geçti** | — |
| **E6** | Onay bekleyen gönderiyi geri çekip düzenleme ve vazgeçme | `Düzenle` ile form dolar; `Değişiklikleri Kaydet` günceller; `Düzenlemeden Vazgeç` formu temizler ve düğmeyi gizler | Bekleyen *You* gönderisi forma yüklendi, butonlar (`Değişiklikleri Kaydet` / `Düzenlemeden Vazgeç`) doğrulandı, vazgeçince düğme gizlendi (`display: none`) | **Geçti** | `screenshots/16_bekleyen_duzenleme.png` |
