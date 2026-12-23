# AI_NOTLARI.md — Yapay Zekâ Kullanım Kaydı

Bu dosya, **BPR201 – Final Projesi (SMDblogs)** geliştirme sürecinde yapay zekâ asistanıyla yaptığım planlama, tasarım, mimari tartışma, özellik ekleme, hata ayıklama ve test çalışmalarının kaydını içerir. Tüm promptlar sohbet geçmişinden **tam metniyle** alınmıştır.

* **Kullanılan Araç:** Google Antigravity
* **Çalışma Tarzı:** Önce plan oturtup, her özelliği ayrı ve anlamlı commit'lerle GitHub'a taşıyarak ve kodların mantığını öğrenerek adım adım geliştirme.

---

## 1. Kullanılan Promptlar (Tam Metin)

### Prompt 1 — Planlama ve Başlangıç Düzeni
* **Tarih:** 2026-12-09
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Kod yazmaya hemen başlamadan önce tüm ödev yönergesini analiz edip net bir plan ve iş akışı oluşturmak.
* **Promptun Tam Metni:**
  > böyle bir ödevim var her şeyin düzenli ve planlı olması için öncelikle hiç bir şey yapma planları oturtup ben hazırız diyince ödeve başlayacağız
* **Alınan Yanıtın Özeti:** BPR201 Final Projesi PDF'indeki tüm kurallar (4 sayfa, SQLite şeması, API uçları, T1–T9 testleri, rubrik ve teslim kontrol listesi) 6 fazlık bir uygulama ve commit planına döküldü; benden konu, site adı ve backend tercihi soruldu.
* **Karar ve Gerekçesi:** **Kabul ettim.** Çünkü en baştan rastgele kod yazmak yerine planlı ilerlemek hem ödevden eksik kalmamamı hem de commit'lerimin düzenli olmasını sağladı.

---

### Prompt 2 — Konu Seçimi ve GitHub Commit İş Akışı
* **Tarih:** 2026-12-09
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Kişisel film/dizi yorumları blogu fikrini değerlendirmek ve yerel geliştirme → GitHub commit düzenini oturtmak.
* **Promptun Tam Metni:**
  > film/dizi konusunda yorumlarımı barındıran blog sayfası nası olur sence?
  >
  > bir de commitlerin anlamlı olması gerektiğinden sen benim local seçtiğim o dosyaya yazıcaksın bende bizim planladığımız açıklayıcı commit ile githuba taşıyacağım kodlarımızı
* **Alınan Yanıtın Özeti:** Film/dizi blogu fikrinin kart yapısına ve arama kurallarına çok uygun olduğu belirtildi; başlık, kısa yorum ve tür/puan alanları önerildi. Her faz sonunda benim GitHub'a atmam için açıklayıcı commit mesajı verilmesi kararlaştırıldı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Sevdiğim bir konuda içerik üretmek hem daha keyifli hem de özgün oldu; ayrıca her özelliği ayrı commit'lemek süreç takibini kolaylaştırdı.

---

### Prompt 3 — Öğrenerek İlerleme ve Veritabanı Kurulumu (Faz 1)
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Klasör yapısını, SQLite şemasını ve `seed.py` dosyasını sadece yazdırmak değil, mantığını da öğrenerek kurmak.
* **Promptun Tam Metni:**
  > faz 1 ri yapalım ama bana öğretmek amacıyla da neyin ne olduğunu açıkla
* **Alınan Yanıtın Özeti:** `schema.sql`, `seed.py`, `requirements.txt`, `.gitignore` ve `README.md` oluşturuldu. Her dosyanın ne işe yaradığı, `PRIMARY KEY AUTOINCREMENT`, `NOT NULL`, parametreli SQL sorguları ve `.gitignore` mantığı anlatıldı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Hem temeli sağlam kurduk hem de sözlüde sorulabilecek temel veritabanı kavramlarını doğrudan proje üzerinde görmüş oldum.

---

### Prompt 4 — API ile Site Mimarisini Sorgulama
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Ön yüz (site) ile arka yüz (API) ayrımının nasıl çalıştığını ve API'nin doğrudan tarayıcıdan erişilmesinin doğru olup olmadığını anlamak.
* **Promptun Tam Metni:**
  > apı ile siteyi birbirinden ayrıştırsak  gibi bir mantık düşüyorum siteyle apı haberleşmeli ama apı direk böyle mi erişilmeli
* **Alınan Yanıtın Özeti:** Gerçek dünya projelerinde yazma/silme uçlarının login/token ile korunduğu, farklı sunucularda CORS kullanıldığı; ancak bu ödevin tek `app.py` yapısında mantıksal ayrım (`/` sayfaları vs `/api/*` JSON uçları) yapılmasının hem normal hem de ödev kuralına uygun olduğu açıklandı.
* **Karar ve Gerekçesi:** **Kabul edip mevcut mimariyi korudum.** Gereksiz yere iki ayrı sunucu kurmak yerine ödevin beklediği tek `app.py` yapısında kaldım; daha sonra ise kullanıcı oturumu ve yetki kontrolü ekleyerek güvenliği artırdım.

---

### Prompt 5 — IMDb Puanı, Kişisel Puan ve Konu Özeti Ayrımı
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Film ve dizilerde IMDb puanı ile kendi değerlendirme puanımı, ayrıca IMDb konusu ile kişisel yorumumu net biçimde ayırmak.
* **Promptun Tam Metni:**
  > Dizi ve filmleri İMDB değerlendirme puanı ve kişisel değerlendirme puanım olarak ayıralım
* **Alınan Yanıtın Özeti:** `schema.sql`'in örnek yapısını bozmadan `bilgi` alanında tür, format, IMDb puanı ve kişisel puan ayrıştırıldı; kartlarda iki puan ayrı renkli rozetler halinde gösterildi ve ekleme formuna ayrı kutular eklendi.
* **Karar ve Gerekçesi:** **Kabul ettim.** Ardından hemen bir sonraki adımda IMDb konu özeti ile kişisel yorumun da ayrı bloklarda görünmesini istedim ki ziyaretçi neyin resmi özet, neyin benim yorumum olduğunu tek bakışta anlasın.

---

### Prompt 6 — Tema Paletini ve İsimlerini Özelleştirme (CSS & Mobil)
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Aydınlık ve karanlık tema geçişi ekleyip, beğenmediğim pembe paleti daha estetik lacivert tonlarıyla değiştirmek.
* **Promptun Tam Metni:**
  > aydınlık temanın pembe renk paleti çok çirkin gözüküyor onun yerine böyle estetik görünen lacivert bir renk kullan
* **Alınan Yanıtın Özeti:** `static/style.css` içindeki `[data-theme="aydinlik"]` değişkenleri gece laciverti üst menü (`#0f172a`), kraliyet laciverti butonlar (`#1e3a8a`) ve buz beyazı arka plan (`#f4f7fb`) tonlarına güncellendi. Daha sonra metinli buton yerine güneş/ay simgeli kaydırmalı anahtar (`role="switch"`) eklendi.
* **Karar ve Gerekçesi:** **Değiştirerek kabul ettim.** İlk önerilen tema isimlerini (`Ionia` / `Shadow`) de herkesin kolayca anlayacağı şekilde `Aydınlık Tema` ve `Karanlık Tema` olarak sadeleştirdim.

---

### Prompt 7 — İçerik Filtreleme Özellikleri
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Sadece başlık araması değil, türe, formata (film/dizi) ve IMDb puanına göre de filtreleme yapabilmek.
* **Promptun Tam Metni:**
  > filtreleme özelliği ekleyelim türe göre, imdb puanına göre, dizi veya film filtrelemesi ekleyelim
* **Alınan Yanıtın Özeti:** Ödevdeki "arama yalnızca başlıkları filtreler" kuralını bozmadan arama kutusunun altına erişilebilir `<label>` etiketli `Format`, `Tür` (verilerden dinamik dolan) ve `En Düşük IMDb` kutuları eklendi. Ardından `7.0+`, `6.0+`, `5.0+` ve `5.0 Altı` seçenekleri de eklendi.
* **Karar ve Gerekçesi:** **Kabul ettim.** Çünkü varsayılan değerler `Tümü` kaldığı için ödevin T1–T4 testleri bozulmadı ve site ziyaretçi için çok daha kullanışlı oldu.

---

### Prompt 8 — Kapak Afişleri ve Sezon/Süre Detayları
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Kendi tasarladığı SVG afişler yerine gerçek film ve dizi afişlerini indirip yerel klasörden kullanmak ve dizi/film sürelerini göstermek.
* **Promptun Tam Metni:**
  > kapak fotoğraflarını imdbden indirip koy kendi tasarladıklarını çıkar
* **Alınan Yanıtın Özeti:** IMDb'nin doğrudan scraping/bot koruması nedeniyle resmi ve anahtarsız açık API'ler (`TVMaze` ve `Wikipedia`) kullanılarak 19 yapımın gerçek `.jpg` afişleri `static/posters/` klasörüne indirildi; eski 19 SVG dosyası temizlendi ve `style.css` afiş oranları dikey görsellere göre ayarlandı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Dış linklerin kırılma riski olmadan tüm afişler yerel klasörden sorunsuz yükleniyor.

---

### Prompt 9 — Spam Koruması (Saatlik Ekleme Sınırı)
* **Tarih:** 2026-12-16
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Ekleme formunun art arda spam amaçlı kullanılmasını engellemek.
* **Promptun Tam Metni:**
  > ekleme yerinde spam eklemelerini engellemek için saatte 10 tane ekleme sınırı koyalım bitince ekranda bildirim olarak saatlik sınıra ulaşıldı yazsın
* **Alınan Yanıtın Özeti:** `app.py` içinde `POST /api/icerikler` ucuna istemci bazlı 3600 saniyelik 10 başarılı kayıt sınırı eklendi. 11. istekte `429 Too Many Requests` ve `"Saatlik sınıra ulaşıldı..."` mesajı döndürülüp ekranda gösterildi; `400` hataları kotadan düşülmedi.
* **Karar ve Gerekçesi:** **Kabul ettim.** Hem gerçekçi bir güvenlik önlemi oldu hem de hatalı boş başlık testini (T9) etkilemedi.

---

### Prompt 10 — Film/Dizi Varlık Doğrulama ve Otomatik Doldurma
* **Tarih:** 2026-12-16
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Eklenen yapımın gerçek olup olmadığını doğrulamak ve tür, süre/sezon, konu özeti ve kapak bilgilerini otomatik çekmek (düzenlenebilir bırakarak).
* **Promptun Tam Metni:**
  > Tür ve Format
  > Örn: Bilim Kurgu · Film
  > Süre veya Sezon Sayısı
  > Örn: 2 sa 28 dk veya 3 Sezon
  > IMDb Puanı
  > Örn: 8.8/10
  >
  > bunları da vikipediadan tür varlığını doğrulaya basınca otomatik çekmesin sağlayıp sonradan düzenlenebilir şekilde bırakmak için nasıl bir düzen kullanabilirizi
* **Alınan Yanıtın Özeti:** `/api/dogrula` ucu `TVMaze` (dizi: tür, sezon sayısı, puan, özet, kapak) ve `Wikipedia` + `Wikidata P2047` (film: format, süre, özet, kapak) kaynaklarından bilgi çekip form kutularına düzenlenebilir şekilde yazacak biçimde kuruldu.
* **Karar ve Gerekçesi:** **Kabul ettim ve test sırasında hata yakalayıp geliştirdim.** Test ederken *Oppenheimer* filmini TVMaze'deki eski mini dizi yüzünden dizi olarak çektiğini fark ettim ve *Otomatik / Film / Dizi* seçicisi ile Wikidata süre çekme desteğini eklettim.

---

### Prompt 11 — Hata Ayıklama: *Oppenheimer* Film/Dizi Karışması
* **Tarih:** 2026-12-16
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Doğrulama sırasında aynı ada sahip eski bir dizi yüzünden *Oppenheimer* filminin yanlışlıkla dizi olarak gelmesini düzeltmek.
* **Promptun Tam Metni:**
  > çekerken oppenheimer filmini dizi olarak ekledi bu konuda ne yapabiliriz mesela
* **Alınan Yanıtın Özeti:** `app.py` içinde `Otomatik` modda önce Wikipedia'da `"<Başlık> (film)"` sayfasına bakılması sağlandı ve `ekle.html` formuna `Otomatik / Film / Dizi` seçimi eklendi. Ardından kullanıcı tekrar doğrulamaya bastığında bilgi alanlarının kişisel yorum korunarak yenilenmesi sağlandı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Testte `Oppenheimer` artık `Wikipedia | Oppenheimer (film) | Film | 3 sa 0 dk` olarak doğru geldi.

---

### Prompt 12 — Güvenlik ve Yönetici Onay Kuyruğu + Kullanıcı Rolleri
* **Tarih:** 2026-12-16 / 2026-12-18
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Kullanıcıların eklediği içeriklerin doğrudan ana veritabanına düşmesi yerine yönetici onayından geçmesini sağlamak.
* **Promptun Tam Metni:**
  > normal şartlar altında kullanıcı bizim sitemize daha önce orada olmadığını düşündüğü bir dizi ya da film girmek istiyor bunu yapmak istediğinde ekleye basıyor, oraya eklemek istediği dizinin ya da filmin detaylarını giriyor daha sonra bu bilginin sadece o kullanıcının görebileceği şekilde "onay bekliyor"  yazısı ile birlikte frontendimizin bir kod bloğunda tutulacak. Eğer yönetici onayından geçerse o zaman bizim data baseimize bu veri girişi yapılacak. Benim bu söylediğim yapı daha tutarlı değil mi
* **Alınan Yanıtın Özeti:** Yalnızca `localStorage` kullanılırsa yöneticinin bekleyen kaydı göremeyeceği açıklandı; bunun yerine SQLite'ta ayrı bir `onay_bekleyen` tablosu, `werkzeug.security` ile hash'li kullanıcı oturumları (`Giriş Yap / Kaydol`), kullanıcıya özel `/api/bekleyenlerim`, sahip/yönetici yetkili silme (`403 Forbidden`) ve `/yonetici` onay paneli kuruldu.
* **Karar ve Gerekçesi:** **Değiştirerek kabul ettim.** Hocadan da onay aldıktan sonra bu mimariyi adım adım ve her özellik için ayrı commit atarak uyguladık. Ayrıca `AIhesabı` ile gönderim → `Onay Bekliyor` → `Admin` onayı → `Ekleyen: AIhesabı` akışını canlı test edip ekran görüntüleriyle kanıtladık.

---

### Prompt 13 — Kanıt Ekran Görüntüleri ve Uçtan Uca Onay Testi
* **Tarih:** 2026-12-21
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Eklenen tüm özelliklerin çalıştığını kanıtlayan ekran görüntülerini `screenshots/` klasörüne kaydetmek ve onay akışını test etmek.
* **Promptun Tam Metni:**
  > eklediğimiz her özellik mekanik vs için çalıştığını kanıtlayan ekran görüntüleri alıp ekran görüntülerini kaydetmen gereken klasörü oluşturup kaydet
* **Alınan Yanıtın Özeti:** `screenshots/` klasörüne zorunlu 5 görüntü dahil 12 ekran görüntüsü alındı. Ardından `AIhesabı` ile `The Matrix` eklenip `Admin` tarafından onaylanarak 3 ek kanıt görüntüsü (`13_ai_ekleme_onay_bekliyor.png`, `14_admin_onay_ekrani.png`, `15_ekleyen_ai_hesabi.png`) daha kaydedildi ve `py seed.py --aktar` ile `data/baslangic.json` güncellendi.
* **Karar ve Gerekçesi:** **Kabul ettim.** Böylece hem ödev rubriğindeki görsel kanıt şartı eksiksiz sağlandı hem de tüm mekaniklerin gerçekten çalıştığı belgelendi.

---

### Prompt 14 — Onay Bekleyen Gönderiyi Geri Çekip Düzenleme
* **Tarih:** 2026-12-23
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Kullanıcının onay bekleyen bir gönderisini iptal edip baştan yazmak zorunda kalmadan forma geri çekip düzenleyebilmesini sağlamak.
* **Promptun Tam Metni:**
  > onay bekleyen gönderimi tekrardan çekip düzenlemeyi de getir
* **Alınan Yanıtın Özeti:** `app.py` içine sahip kontrollü `PUT /api/bekleyenlerim/<id>` ucu eklendi (saatlik 10 ekleme kotasından düşmez). `ekle.html` ve `script.js` üzerinde her bekleyen satıra `Düzenle` düğmesi konuldu; tıklandığında mevcut bilgiler üstteki forma geri yüklenip buton `Değişiklikleri Kaydet` ve `Düzenlemeden Vazgeç` olarak değişiyor.
* **Karar ve Gerekçesi:** **Kabul ettim.** Kullanıcı deneyimini çok iyileştirdi; ayrıca sadece kaydın sahibinin güncelleyebilmesi (`AND ekleyen = ?`) ile yetki güvenliği korundu.

---

### Prompt 15 — Hata Ayıklama: Düzenleme Modunda `hidden` CSS Bug'ı
* **Tarih:** 2026-12-23
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Düzenleme modundan çıkıldığında `Düzenlemeden Vazgeç` düğmesinin ekranda kalmaya devam etmesi hatasını düzeltmek ve canlı sunucuda doğrulamak.
* **Promptun Tam Metni:**
  > düzenleme ekranından içeriklere geri döndüğümde bir düzenleme ekranı gitmedi o bugu düzelt yerel http açıp kontrol et çalıştığından emin ol
* **Alınan Yanıtın Özeti:** CSS'teki `.btn { display: inline-flex; }` kuralının HTML `hidden` özelliğini ezdiği tespit edildi ve `static/style.css` içine `[hidden] { display: none !important; }` kuralı eklendi. Ardından yerel sunucuda (`http://127.0.0.1:5000`) 7 adımlık canlı tarayıcı testiyle düzeltme doğrulandı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Bu sayede sadece düzenleme iptal düğmesi değil, `hidden` kullanan tüm mesaj ve düğmelerin tutarlı gizlenmesi sağlandı.

---

## 2. Kendi Sözlerimle 2 Kod Açıklaması

### Açıklama 1 — Bir `event listener`'ın Ne Yaptığı
* **Dosya Adı:** `static/script.js`
* **Kod Parçası:**
  ```javascript
  aramaKutusu.addEventListener("input", filtreleVeGoster);
  ```
* **Kendi Sözlerimle Açıklama:**
  Bu satır, HTML'deki `#arama-kutusu` giriş alanını sürekli dinler. Kullanıcı kutunun içine her yeni harf yazdığında, bir harf sildiğinde ya da bir metin yapıştırdığında `"input"` olayı tetiklenir ve tarayıcı hiçbir "Ara" butonuna basılmasına gerek kalmadan doğrudan `filtreleVeGoster` fonksiyonunu çalıştırır. Böylece arama sonuçları ve sonuç sayacı yazdıkça anlık olarak güncellenir.

### Açıklama 2 — Arama Filtreleme Koşulunun Ne Yaptığı
* **Dosya Adı:** `static/script.js`
* **Kod Parçası:**
  ```javascript
  const aranan = aramaKutusu.value.trim().toLowerCase();
  // ...
  if (aranan && !icerik.baslik.toLowerCase().includes(aranan)) {
      return false;
  }
  ```
* **Kendi Sözlerimle Açıklama:**
  İlk satırda kullanıcının arama kutusuna yazdığı metnin başındaki ve sonundaki gereksiz boşluklar `.trim()` ile silinir, `.toLowerCase()` ile de tamamı küçük harfe çevrilir (böylece `"  dArK  "` yazılsa bile `"dark"` olarak işlenir). Altındaki `if` koşulu ise eğer kutuda gerçekten bir arama metni varsa, her kartın yalnızca **başlığını** (`.toLowerCase()`) kontrol eder; başlık aranan metni içermiyorsa `return false` döndürerek o kartı sonuç listesinden eler. Kutu boşsa veya sadece boşluktan ibaretse `aranan` boş kalacağı için hiçbir kart elenmez ve tüm kayıtlar görünür.
