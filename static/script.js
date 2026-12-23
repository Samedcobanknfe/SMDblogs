document.addEventListener("DOMContentLoaded", () => {
    // Tema değiştirici (Aydınlık <-> Karanlık)
    const temaBtn = document.getElementById("tema-btn");
    const temayiUygula = (tema) => {
        document.documentElement.setAttribute("data-theme", tema);
        localStorage.setItem("tema", tema);
        if (temaBtn) {
            const karanlikMi = tema === "karanlik";
            temaBtn.setAttribute("aria-checked", karanlikMi ? "true" : "false");
            temaBtn.setAttribute(
                "title",
                karanlikMi ? "Karanlık Tema (Aydınlığa geç)" : "Aydınlık Tema (Karanlığa geç)"
            );
        }
    };

    const baslangicTema = localStorage.getItem("tema") || "aydinlik";
    temayiUygula(baslangicTema);

    if (temaBtn) {
        temaBtn.addEventListener("click", () => {
            const mevcut = document.documentElement.getAttribute("data-theme");
            const yeniTema = mevcut === "karanlik" ? "aydinlik" : "karanlik";
            temayiUygula(yeniTema);
        });
    }

    // Çıkış yapma düğmesi (tüm sayfalarda ortak)
    const cikisBtn = document.getElementById("cikis-btn");
    if (cikisBtn) {
        cikisBtn.addEventListener("click", async () => {
            try {
                await fetch("/api/cikis", { method: "POST" });
            } finally {
                window.location.href = "/";
            }
        });
    }

    // Giriş / Kaydol sayfası işlevleri
    const girisForm = document.getElementById("giris-form");
    const kaydolForm = document.getElementById("kaydol-form");
    const authMesaj = document.getElementById("auth-mesaj");

    const authMesajGoster = (metin, tur) => {
        if (!authMesaj) return;
        authMesaj.textContent = metin;
        authMesaj.className = `form-message ${tur}`;
        authMesaj.hidden = false;
    };

    if (girisForm) {
        girisForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            const kullanici_adi = document.getElementById("giris-kullanici").value.trim();
            const sifre = document.getElementById("giris-sifre").value;

            try {
                const yanit = await fetch("/api/giris", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ kullanici_adi, sifre }),
                });
                const sonuc = await yanit.json();
                if (!yanit.ok) {
                    authMesajGoster(sonuc.hata || "Giriş yapılamadı.", "error");
                    return;
                }
                window.location.href = "/";
            } catch {
                authMesajGoster("Sunucuya bağlanırken bir hata oluştu.", "error");
            }
        });
    }

    if (kaydolForm) {
        kaydolForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            const kullanici_adi = document.getElementById("kaydol-kullanici").value.trim();
            const sifre = document.getElementById("kaydol-sifre").value;

            try {
                const yanit = await fetch("/api/kaydol", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ kullanici_adi, sifre }),
                });
                const sonuc = await yanit.json();
                if (!yanit.ok) {
                    authMesajGoster(sonuc.hata || "Hesap oluşturulamadı.", "error");
                    return;
                }
                window.location.href = "/";
            } catch {
                authMesajGoster("Sunucuya bağlanırken bir hata oluştu.", "error");
            }
        });
    }

    const kartListesi = document.getElementById("kart-listesi");
    const aramaKutusu = document.getElementById("arama-kutusu");
    const temizleBtn = document.getElementById("temizle-btn");
    const formatFiltre = document.getElementById("format-filtre");
    const turFiltre = document.getElementById("tur-filtre");
    const imdbFiltre = document.getElementById("imdb-filtre");
    const sonucSayaci = document.getElementById("sonuc-sayaci");
    const bosSonuc = document.getElementById("bos-sonuc");

    let tumIcerikler = [];

    // İçerikler sayfası işlevleri
    if (kartListesi && aramaKutusu && temizleBtn && sonucSayaci && bosSonuc) {
        const aktifKullaniciAdi = (kartListesi.dataset.kullanici || "").trim();
        const imdbPuaniCikar = (bilgi) => {
            if (!bilgi) return null;
            const eslesme = bilgi.match(/IMDb:\s*([\d.]+)/i);
            return eslesme ? parseFloat(eslesme[1]) : null;
        };

        const turleriDoldur = (veriler) => {
            if (!turFiltre) return;
            const turSeti = new Set();

            veriler.forEach((icerik) => {
                if (!icerik.bilgi) return;
                const ilkParca = icerik.bilgi.split(" · ")[0] || "";
                if (
                    ilkParca.startsWith("IMDb:") ||
                    ilkParca.startsWith("Benim Puanım:")
                ) {
                    return;
                }
                ilkParca
                    .split("/")
                    .map((t) => t.trim())
                    .filter(Boolean)
                    .forEach((t) => turSeti.add(t));
            });

            turFiltre.innerHTML = '<option value="">Tümü</option>';
            Array.from(turSeti)
                .sort((a, b) => a.localeCompare(b, "tr"))
                .forEach((tur) => {
                    const secenek = document.createElement("option");
                    secenek.value = tur.toLowerCase();
                    secenek.textContent = tur;
                    turFiltre.appendChild(secenek);
                });
        };
        const kartlariCiz = (liste) => {
            kartListesi.innerHTML = "";

            liste.forEach((icerik) => {
                const ekleyenAdi = icerik.ekleyen || "Arşiv";
                const kendiGonderisiMi =
                    Boolean(aktifKullaniciAdi) && ekleyenAdi === aktifKullaniciAdi;

                const kart = document.createElement("article");
                kart.className = kendiGonderisiMi ? "card card-own" : "card";

                const kapakImg = document.createElement("img");
                kapakImg.className = "card-poster";
                kapakImg.src = icerik.kapak || "/static/posters/default.svg";
                kapakImg.alt = `${icerik.baslik} kapak görseli`;
                kapakImg.loading = "lazy";
                kapakImg.onerror = () => {
                    kapakImg.src = "/static/posters/default.svg";
                };
                kart.appendChild(kapakImg);

                const baslikEl = document.createElement("h2");
                baslikEl.className = "card-title";
                baslikEl.textContent = icerik.baslik;
                kart.appendChild(baslikEl);

                if (icerik.bilgi) {
                    const rozetGrubu = document.createElement("div");
                    rozetGrubu.className = "card-badges";

                    const parcalar = icerik.bilgi.split(" · ").map((p) => p.trim()).filter(Boolean);
                    const metaParcalar = [];

                    parcalar.forEach((parca) => {
                        if (parca.startsWith("IMDb:")) {
                            const imdbEl = document.createElement("span");
                            imdbEl.className = "card-badge card-badge-imdb";
                            imdbEl.textContent = parca;
                            rozetGrubu.appendChild(imdbEl);
                        } else if (parca.startsWith("Benim Puanım:")) {
                            const kisiselEl = document.createElement("span");
                            kisiselEl.className = "card-badge card-badge-personal";
                            kisiselEl.textContent = parca;
                            rozetGrubu.appendChild(kisiselEl);
                        } else {
                            metaParcalar.push(parca);
                        }
                    });

                    if (metaParcalar.length > 0) {
                        const bilgiEl = document.createElement("span");
                        bilgiEl.className = "card-badge";
                        bilgiEl.textContent = metaParcalar.join(" · ");
                        rozetGrubu.prepend(bilgiEl);
                    }

                    kart.appendChild(rozetGrubu);
                }

                const metin = icerik.aciklama || "";
                const imdbPrefix = "IMDb Tanımı:";
                const yorumPrefix = "Benim Yorumum:";

                if (metin.includes(imdbPrefix) && metin.includes(yorumPrefix)) {
                    const parcalar = metin.split(yorumPrefix);
                    const imdbMetni = parcalar[0].replace(imdbPrefix, "").trim();
                    const yorumMetni = parcalar.slice(1).join(yorumPrefix).trim();

                    const imdbKutu = document.createElement("div");
                    imdbKutu.className = "card-imdb-summary";
                    const imdbBaslik = document.createElement("strong");
                    imdbBaslik.textContent = "IMDb Tanımı: ";
                    imdbKutu.appendChild(imdbBaslik);
                    imdbKutu.appendChild(document.createTextNode(imdbMetni));
                    kart.appendChild(imdbKutu);

                    const yorumKutu = document.createElement("div");
                    yorumKutu.className = "card-my-review";
                    const yorumBaslik = document.createElement("strong");
                    yorumBaslik.textContent = `${ekleyenAdi} Yorumu: `;
                    yorumKutu.appendChild(yorumBaslik);
                    yorumKutu.appendChild(document.createTextNode(yorumMetni));
                    kart.appendChild(yorumKutu);
                } else {
                    const aciklamaEl = document.createElement("p");
                    aciklamaEl.className = "card-desc";
                    aciklamaEl.textContent = metin;
                    kart.appendChild(aciklamaEl);
                }

                const ekleyenEl = document.createElement("p");
                ekleyenEl.className = kendiGonderisiMi
                    ? "card-author card-author-own"
                    : "card-author";
                ekleyenEl.textContent = kendiGonderisiMi
                    ? `Ekleyen: ${ekleyenAdi} (Sizin Gönderiniz)`
                    : `Ekleyen: ${ekleyenAdi}`;
                kart.appendChild(ekleyenEl);

                kartListesi.appendChild(kart);
            });

            sonucSayaci.textContent = `${liste.length} sonuç gösteriliyor`;
            bosSonuc.hidden = liste.length > 0;
        };

        const filtreleVeGoster = () => {
            const aranan = aramaKutusu.value.trim().toLowerCase();
            const seciliFormat = formatFiltre ? formatFiltre.value : "";
            const seciliTur = turFiltre ? turFiltre.value : "";
            const seciliImdb = imdbFiltre ? imdbFiltre.value : "";

            const eslesenler = tumIcerikler.filter((icerik) => {
                // 1. Başlık araması (yalnızca kart başlıklarını filtreler)
                if (aranan && !icerik.baslik.toLowerCase().includes(aranan)) {
                    return false;
                }

                const bilgiMetni = (icerik.bilgi || "").toLowerCase();

                // 2. Format filtresi (Film / Dizi)
                if (seciliFormat === "film" && !bilgiMetni.includes("film")) {
                    return false;
                }
                if (seciliFormat === "dizi" && !bilgiMetni.includes("dizi")) {
                    return false;
                }

                // 3. Tür filtresi
                if (seciliTur) {
                    const ilkParca = (icerik.bilgi || "").split(" · ")[0].toLowerCase();
                    if (!ilkParca.includes(seciliTur)) {
                        return false;
                    }
                }

                // 4. IMDb puanı filtresi
                if (seciliImdb) {
                    const puan = imdbPuaniCikar(icerik.bilgi);
                    if (puan === null) {
                        return false;
                    }
                    if (seciliImdb === "under5") {
                        if (puan >= 5.0) return false;
                    } else if (puan < parseFloat(seciliImdb)) {
                        return false;
                    }
                }

                return true;
            });

            kartlariCiz(eslesenler);
        };

        // Sayfa açılırken veriler API'den bir kez çekilir
        fetch("/api/icerikler")
            .then((yanit) => {
                if (!yanit.ok) {
                    throw new Error("Veriler yüklenemedi.");
                }
                return yanit.json();
            })
            .then((veriler) => {
                tumIcerikler = veriler;
                turleriDoldur(tumIcerikler);
                kartlariCiz(tumIcerikler);
            })
            .catch(() => {
                sonucSayaci.textContent = "0 sonuç gösteriliyor";
                bosSonuc.textContent = "İçerikler yüklenirken bir hata oluştu.";
                bosSonuc.hidden = false;
            });

        aramaKutusu.addEventListener("input", filtreleVeGoster);
        if (formatFiltre) formatFiltre.addEventListener("change", filtreleVeGoster);
        if (turFiltre) turFiltre.addEventListener("change", filtreleVeGoster);
        if (imdbFiltre) imdbFiltre.addEventListener("change", filtreleVeGoster);

        temizleBtn.addEventListener("click", () => {
            aramaKutusu.value = "";
            if (formatFiltre) formatFiltre.value = "";
            if (turFiltre) turFiltre.value = "";
            if (imdbFiltre) imdbFiltre.value = "";
            filtreleVeGoster();
            aramaKutusu.focus();
        });
    }

    // Yönetici Paneli — Onay Bekleyen Gönderileri Yönetme
    const adminBekleyenListesi = document.getElementById("admin-bekleyen-listesi");
    const adminBekleyenSayaci = document.getElementById("admin-bekleyen-sayaci");
    const adminMesaj = document.getElementById("admin-mesaj");

    const adminMesajGoster = (metin, tur) => {
        if (!adminMesaj) return;
        adminMesaj.textContent = metin;
        adminMesaj.className = `form-message ${tur}`;
        adminMesaj.hidden = false;
    };

    if (adminBekleyenListesi && adminBekleyenSayaci) {
        let adminBekleyenler = [];

        const adminBekleyenleriCiz = () => {
            adminBekleyenListesi.innerHTML = "";
            adminBekleyenSayaci.textContent =
                adminBekleyenler.length > 0
                    ? `${adminBekleyenler.length} gönderi onayınızı bekliyor`
                    : "Şu anda onay bekleyen gönderi yok.";

            adminBekleyenler.forEach((kayit) => {
                const kart = document.createElement("article");
                kart.className = "admin-pending-card";

                const ust = document.createElement("div");
                ust.className = "admin-pending-header";
                const baslik = document.createElement("h3");
                baslik.textContent = kayit.baslik;
                const ekleyen = document.createElement("span");
                ekleyen.className = "status-badge-pending";
                ekleyen.textContent = `Ekleyen: ${kayit.ekleyen}`;
                ust.appendChild(baslik);
                ust.appendChild(ekleyen);
                kart.appendChild(ust);

                if (kayit.bilgi) {
                    const bilgi = document.createElement("span");
                    bilgi.className = "manage-item-meta";
                    bilgi.textContent = kayit.bilgi;
                    kart.appendChild(bilgi);
                }

                const aciklama = document.createElement("p");
                aciklama.className = "admin-pending-desc";
                aciklama.textContent = kayit.aciklama;
                kart.appendChild(aciklama);

                const aksiyonlar = document.createElement("div");
                aksiyonlar.className = "admin-actions";

                const onaylaBtn = document.createElement("button");
                onaylaBtn.type = "button";
                onaylaBtn.className = "btn btn-success";
                onaylaBtn.textContent = "Onayla";
                onaylaBtn.addEventListener("click", async () => {
                    try {
                        const r = await fetch(`/api/admin/onayla/${kayit.id}`, {
                            method: "POST",
                        });
                        const sonuc = await r.json();
                        if (!r.ok) {
                            adminMesajGoster(sonuc.hata || "Onaylama başarısız.", "error");
                            return;
                        }
                        adminBekleyenler = adminBekleyenler.filter((x) => x.id !== kayit.id);
                        adminBekleyenleriCiz();
                        if (yonetimListesi) {
                            yonetimKayitlari.unshift(sonuc);
                            yonetimListesiniCiz();
                        }
                        adminMesajGoster(
                            `"${sonuc.baslik}" onaylandı ve ana arşive eklendi.`,
                            "success"
                        );
                    } catch {
                        adminMesajGoster("Sunucuya bağlanırken hata oluştu.", "error");
                    }
                });

                const reddetBtn = document.createElement("button");
                reddetBtn.type = "button";
                reddetBtn.className = "btn btn-danger";
                reddetBtn.textContent = "Reddet";
                reddetBtn.addEventListener("click", async () => {
                    if (!window.confirm(`"${kayit.baslik}" gönderisini reddedip silmek istiyor musunuz?`)) {
                        return;
                    }
                    try {
                        const r = await fetch(`/api/admin/reddet/${kayit.id}`, {
                            method: "POST",
                        });
                        const sonuc = await r.json();
                        if (!r.ok) {
                            adminMesajGoster(sonuc.hata || "Reddetme başarısız.", "error");
                            return;
                        }
                        adminBekleyenler = adminBekleyenler.filter((x) => x.id !== kayit.id);
                        adminBekleyenleriCiz();
                        adminMesajGoster(`"${kayit.baslik}" reddedildi ve silindi.`, "success");
                    } catch {
                        adminMesajGoster("Sunucuya bağlanırken hata oluştu.", "error");
                    }
                });

                aksiyonlar.appendChild(onaylaBtn);
                aksiyonlar.appendChild(reddetBtn);
                kart.appendChild(aksiyonlar);
                adminBekleyenListesi.appendChild(kart);
            });
        };

        fetch("/api/admin/bekleyenler")
            .then((r) => (r.ok ? r.json() : []))
            .then((veriler) => {
                adminBekleyenler = veriler;
                adminBekleyenleriCiz();
            })
            .catch(() => {
                adminBekleyenSayaci.textContent = "Onay bekleyenler yüklenemedi.";
            });
    }

    // Ekle sayfası — Onay Bekleyen Gönderilerim listesi (düzenlenebilir ve iptal edilebilir)
    const bekleyenListesi = document.getElementById("bekleyenlerim-listesi");
    const bekleyenSayaci = document.getElementById("bekleyen-sayaci");
    const bekleyenSilBtn = document.getElementById("bekleyen-sil-btn");
    const kaydetBtn = document.getElementById("kaydet-btn");
    const duzenlemeIptalBtn = document.getElementById("duzenleme-iptal-btn");
    let bekleyenKayitlar = [];
    const seciliBekleyenIdler = new Set();
    let duzenlenenBekleyenId = null;

    const duzenlemeModundanCik = (formuTemizle = false) => {
        duzenlenenBekleyenId = null;
        if (kaydetBtn) kaydetBtn.textContent = "Yorumu Kaydet";
        if (duzenlemeIptalBtn) duzenlemeIptalBtn.hidden = true;
        if (formuTemizle) {
            const formEl = document.getElementById("ekle-form");
            if (formEl) formEl.reset();
        }
    };

    const bekleyenFormuDoldur = (icerik) => {
        const baslikInput = document.getElementById("baslik");
        const bilgiInput = document.getElementById("bilgi");
        const sureSezonInput = document.getElementById("sure-sezon");
        const imdbInput = document.getElementById("imdb-puani");
        const kisiselInput = document.getElementById("kisisel-puan");
        const kapakInput = document.getElementById("kapak");
        const imdbOzetInput = document.getElementById("imdb-ozet");
        const aciklamaInput = document.getElementById("aciklama");

        if (baslikInput) baslikInput.value = icerik.baslik || "";
        if (kapakInput) kapakInput.value = icerik.kapak || "";

        // bilgi alanını parçalarına ayır
        const metaParcalar = [];
        let sureVal = "";
        let imdbVal = "";
        let kisiselVal = "";
        if (icerik.bilgi) {
            icerik.bilgi
                .split(" · ")
                .map((p) => p.trim())
                .filter(Boolean)
                .forEach((parca) => {
                    if (parca.startsWith("IMDb:")) {
                        imdbVal = parca.replace("IMDb:", "").trim();
                    } else if (parca.startsWith("Benim Puanım:")) {
                        kisiselVal = parca.replace("Benim Puanım:", "").trim();
                    } else if (/sezon|sa\s*\d+|dk/i.test(parca)) {
                        sureVal = parca;
                    } else {
                        metaParcalar.push(parca);
                    }
                });
        }
        if (bilgiInput) bilgiInput.value = metaParcalar.join(" · ");
        if (sureSezonInput) sureSezonInput.value = sureVal;
        if (imdbInput) imdbInput.value = imdbVal;
        if (kisiselInput) kisiselInput.value = kisiselVal;

        // aciklama alanını IMDb Tanımı ve Kişisel Yorum olarak ayır
        const metin = icerik.aciklama || "";
        if (metin.includes("IMDb Tanımı:") && metin.includes("Benim Yorumum:")) {
            const parcalar = metin.split("Benim Yorumum:");
            if (imdbOzetInput) {
                imdbOzetInput.value = parcalar[0].replace("IMDb Tanımı:", "").trim();
            }
            if (aciklamaInput) {
                aciklamaInput.value = parcalar.slice(1).join("Benim Yorumum:").trim();
            }
        } else {
            if (imdbOzetInput) imdbOzetInput.value = "";
            if (aciklamaInput) aciklamaInput.value = metin;
        }

        duzenlenenBekleyenId = icerik.id;
        if (kaydetBtn) kaydetBtn.textContent = "Değişiklikleri Kaydet";
        if (duzenlemeIptalBtn) duzenlemeIptalBtn.hidden = false;
        const formEl = document.getElementById("ekle-form");
        if (formEl) formEl.scrollIntoView({ behavior: "smooth", block: "start" });
        if (baslikInput) baslikInput.focus();
    };

    if (duzenlemeIptalBtn) {
        duzenlemeIptalBtn.addEventListener("click", () => {
            duzenlemeModundanCik(true);
        });
    }

    const bekleyenSilButonunuGuncelle = () => {
        if (!bekleyenSilBtn) return;
        const sayi = seciliBekleyenIdler.size;
        bekleyenSilBtn.textContent = `Seçilenleri İptal Et (${sayi})`;
        bekleyenSilBtn.disabled = sayi === 0;
    };

    const bekleyenListesiniCiz = () => {
        if (!bekleyenListesi || !bekleyenSayaci) return;
        bekleyenListesi.innerHTML = "";

        bekleyenKayitlar.forEach((icerik) => {
            const li = document.createElement("li");
            li.className = "manage-item";

            const satir = document.createElement("div");
            satir.className = "pending-item-row";

            const label = document.createElement("label");
            label.className = "manage-item-label";

            const cb = document.createElement("input");
            cb.type = "checkbox";
            cb.className = "card-select-checkbox";
            cb.checked = seciliBekleyenIdler.has(icerik.id);
            cb.addEventListener("change", () => {
                if (cb.checked) {
                    seciliBekleyenIdler.add(icerik.id);
                } else {
                    seciliBekleyenIdler.delete(icerik.id);
                }
                bekleyenSilButonunuGuncelle();
            });

            const bilgiWrap = document.createElement("span");
            bilgiWrap.className = "manage-item-info";

            const baslikStrong = document.createElement("strong");
            baslikStrong.textContent = icerik.baslik;
            bilgiWrap.appendChild(baslikStrong);

            if (icerik.bilgi) {
                const detaySpan = document.createElement("span");
                detaySpan.className = "manage-item-meta";
                detaySpan.textContent = icerik.bilgi;
                bilgiWrap.appendChild(detaySpan);
            }

            label.appendChild(cb);
            label.appendChild(bilgiWrap);

            const aksiyonlar = document.createElement("div");
            aksiyonlar.className = "pending-item-actions";

            const duzenleBtn = document.createElement("button");
            duzenleBtn.type = "button";
            duzenleBtn.className = "btn btn-secondary btn-sm";
            duzenleBtn.textContent = "Düzenle";
            duzenleBtn.addEventListener("click", () => bekleyenFormuDoldur(icerik));

            const durumRozet = document.createElement("span");
            durumRozet.className = "status-badge-pending";
            durumRozet.textContent = "Onay Bekliyor";

            aksiyonlar.appendChild(duzenleBtn);
            aksiyonlar.appendChild(durumRozet);

            satir.appendChild(label);
            satir.appendChild(aksiyonlar);
            li.appendChild(satir);
            bekleyenListesi.appendChild(li);
        });

        bekleyenSayaci.textContent =
            bekleyenKayitlar.length > 0
                ? `${bekleyenKayitlar.length} gönderi onay bekliyor`
                : "Şu anda onay bekleyen gönderiniz yok.";
    };

    if (bekleyenSilBtn) {
        bekleyenSilBtn.addEventListener("click", async () => {
            if (seciliBekleyenIdler.size === 0) return;

            const onay = window.confirm(
                `Seçili ${seciliBekleyenIdler.size} bekleyen gönderiyi iptal etmek istediğinize emin misiniz?`
            );
            if (!onay) return;

            try {
                const yanit = await fetch("/api/bekleyenlerim/sil", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ ids: Array.from(seciliBekleyenIdler) }),
                });
                if (!yanit.ok) throw new Error("Silme başarısız.");

                bekleyenKayitlar = bekleyenKayitlar.filter(
                    (icerik) => !seciliBekleyenIdler.has(icerik.id)
                );
                seciliBekleyenIdler.clear();
                bekleyenSilButonunuGuncelle();
                bekleyenListesiniCiz();
            } catch {
                window.alert("Seçilen bekleyen gönderiler iptal edilirken bir hata oluştu.");
            }
        });
    }

    if (bekleyenListesi && bekleyenSayaci) {
        fetch("/api/bekleyenlerim")
            .then((r) => (r.ok ? r.json() : []))
            .then((veriler) => {
                bekleyenKayitlar = veriler;
                bekleyenListesiniCiz();
            })
            .catch(() => {
                bekleyenSayaci.textContent = "Onay bekleyenler yüklenemedi.";
            });
    }

    // Ekle sayfası işlevleri
    const ekleForm = document.getElementById("ekle-form");
    const formMesaj = document.getElementById("form-mesaj");
    const dogrulaBtn = document.getElementById("dogrula-btn");
    const dogrulamaSonuc = document.getElementById("dogrulama-sonuc");
    const yonetimListesi = document.getElementById("yonetim-listesi");
    const yonetimSayaci = document.getElementById("yonetim-sayaci");
    const yonetimArama = document.getElementById("yonetim-arama");
    const secilenleriSilBtn = document.getElementById("secilenleri-sil-btn");
    let yonetimKayitlari = [];
    const seciliIdler = new Set();

    const silButonunuGuncelle = () => {
        if (!secilenleriSilBtn) return;
        const sayi = seciliIdler.size;
        secilenleriSilBtn.textContent = `Seçilenleri Sil (${sayi})`;
        secilenleriSilBtn.disabled = sayi === 0;
    };

    const yonetimListesiniCiz = () => {
        if (!yonetimListesi || !yonetimSayaci) return;
        yonetimListesi.innerHTML = "";

        const aranan = yonetimArama ? yonetimArama.value.trim().toLowerCase() : "";
        const gosterilecekler = aranan
            ? yonetimKayitlari.filter((icerik) =>
                  icerik.baslik.toLowerCase().includes(aranan)
              )
            : yonetimKayitlari;

        gosterilecekler.forEach((icerik) => {
            const li = document.createElement("li");
            li.className = "manage-item";

            const label = document.createElement("label");
            label.className = "manage-item-label";

            const cb = document.createElement("input");
            cb.type = "checkbox";
            cb.className = "card-select-checkbox";
            cb.checked = seciliIdler.has(icerik.id);
            cb.addEventListener("change", () => {
                if (cb.checked) {
                    seciliIdler.add(icerik.id);
                } else {
                    seciliIdler.delete(icerik.id);
                }
                silButonunuGuncelle();
            });

            const bilgiWrap = document.createElement("span");
            bilgiWrap.className = "manage-item-info";

            const baslikStrong = document.createElement("strong");
            baslikStrong.textContent = icerik.baslik;
            bilgiWrap.appendChild(baslikStrong);

            if (icerik.bilgi) {
                const detaySpan = document.createElement("span");
                detaySpan.className = "manage-item-meta";
                detaySpan.textContent = icerik.bilgi;
                bilgiWrap.appendChild(detaySpan);
            }

            label.appendChild(cb);
            label.appendChild(bilgiWrap);
            li.appendChild(label);
            yonetimListesi.appendChild(li);
        });

        yonetimSayaci.textContent = `${gosterilecekler.length} / ${yonetimKayitlari.length} kayıtlı içerik`;
    };

    if (yonetimArama) {
        yonetimArama.addEventListener("input", yonetimListesiniCiz);
    }

    if (yonetimListesi && yonetimSayaci) {
        const yonetimBolumu = document.getElementById("kullanici-yonetim-bolumu");
        const aktifAd = yonetimBolumu ? yonetimBolumu.dataset.kullanici : "";
        const aktifRol = yonetimBolumu ? yonetimBolumu.dataset.rol : "";

        fetch("/api/icerikler")
            .then((r) => (r.ok ? r.json() : []))
            .then((veriler) => {
                yonetimKayitlari =
                    aktifRol === "yonetici"
                        ? veriler
                        : veriler.filter((icerik) => icerik.ekleyen === aktifAd);
                yonetimListesiniCiz();
            })
            .catch(() => {
                yonetimSayaci.textContent = "Kayıtlar yüklenemedi.";
            });
    }

    if (secilenleriSilBtn) {
        secilenleriSilBtn.addEventListener("click", async () => {
            if (seciliIdler.size === 0) return;

            const onay = window.confirm(
                `Seçili ${seciliIdler.size} içeriği kalıcı olarak silmek istediğinize emin misiniz?`
            );
            if (!onay) return;

            try {
                const yanit = await fetch("/api/icerikler/sil", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ ids: Array.from(seciliIdler) }),
                });

                if (!yanit.ok) {
                    throw new Error("Silme başarısız.");
                }

                yonetimKayitlari = yonetimKayitlari.filter(
                    (icerik) => !seciliIdler.has(icerik.id)
                );
                seciliIdler.clear();
                silButonunuGuncelle();
                yonetimListesiniCiz();
            } catch {
                window.alert("Seçilen içerikler silinirken bir hata oluştu.");
            }
        });
    }

    if (dogrulaBtn && dogrulamaSonuc) {
        dogrulaBtn.addEventListener("click", async () => {
            const baslikInput = document.getElementById("baslik");
            const bilgiInput = document.getElementById("bilgi");
            const sureSezonInput = document.getElementById("sure-sezon");
            const imdbInput = document.getElementById("imdb-puani");
            const kapakInput = document.getElementById("kapak");
            const imdbOzetInput = document.getElementById("imdb-ozet");
            const arananBaslik = baslikInput ? baslikInput.value.trim() : "";
            const turSecici = document.getElementById("dogrulama-turu");
            const seciliTur = turSecici ? turSecici.value : "oto";

            if (!arananBaslik) {
                dogrulamaSonuc.textContent = "Doğrulamak için önce bir film veya dizi adı yazın.";
                dogrulamaSonuc.className = "verify-status warn";
                dogrulamaSonuc.hidden = false;
                return;
            }

            dogrulamaSonuc.textContent = "Açık kaynaklardan kontrol ediliyor...";
            dogrulamaSonuc.className = "verify-status";
            dogrulamaSonuc.hidden = false;

            try {
                const yanit = await fetch(
                    `/api/dogrula?baslik=${encodeURIComponent(arananBaslik)}&tur=${encodeURIComponent(seciliTur)}`
                );
                const sonuc = await yanit.json();

                if (sonuc.bulundu) {
                    dogrulamaSonuc.textContent = `Doğrulandı (${sonuc.kaynak}): "${sonuc.baslik}" bilgileri getirildi (düzenleyebilirsiniz).`;
                    dogrulamaSonuc.className = "verify-status ok";

                    if (bilgiInput) bilgiInput.value = sonuc.bilgi || "";
                    if (sureSezonInput) sureSezonInput.value = sonuc.sure_sezon || "";
                    if (imdbInput) imdbInput.value = sonuc.imdb_puani || "";
                    if (kapakInput) kapakInput.value = sonuc.kapak || "";
                    if (imdbOzetInput) imdbOzetInput.value = sonuc.imdb_ozet || "";
                } else {
                    dogrulamaSonuc.textContent =
                        sonuc.mesaj || "Bu isimde bir yapım bulunamadı.";
                    dogrulamaSonuc.className = "verify-status warn";
                }
            } catch {
                dogrulamaSonuc.textContent =
                    "Doğrulama servisine ulaşılamadı; manuel olarak kaydedebilirsiniz.";
                dogrulamaSonuc.className = "verify-status warn";
            }
        });
    }

    if (ekleForm && formMesaj) {
        const mesajGoster = (metin, tur) => {
            formMesaj.textContent = metin;
            formMesaj.className = `form-message ${tur}`;
            formMesaj.hidden = false;
            formMesaj.scrollIntoView({ behavior: "smooth", block: "nearest" });
        };

        ekleForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const baslikInput = document.getElementById("baslik");
            const bilgiInput = document.getElementById("bilgi");
            const sureSezonInput = document.getElementById("sure-sezon");
            const imdbInput = document.getElementById("imdb-puani");
            const kisiselInput = document.getElementById("kisisel-puan");
            const kapakInput = document.getElementById("kapak");
            const imdbOzetInput = document.getElementById("imdb-ozet");
            const aciklamaInput = document.getElementById("aciklama");

            const bilgiParcalari = [];
            if (bilgiInput && bilgiInput.value.trim()) {
                bilgiParcalari.push(bilgiInput.value.trim());
            }
            if (sureSezonInput && sureSezonInput.value.trim()) {
                bilgiParcalari.push(sureSezonInput.value.trim());
            }
            if (imdbInput && imdbInput.value.trim()) {
                bilgiParcalari.push(`IMDb: ${imdbInput.value.trim()}`);
            }
            if (kisiselInput && kisiselInput.value.trim()) {
                bilgiParcalari.push(`Benim Puanım: ${kisiselInput.value.trim()}`);
            }

            const imdbOzet = imdbOzetInput ? imdbOzetInput.value.trim() : "";
            const kisiselYorum = aciklamaInput.value.trim();
            let birlesikAciklama = kisiselYorum;
            if (imdbOzet && kisiselYorum) {
                birlesikAciklama = `IMDb Tanımı: ${imdbOzet}\n\nBenim Yorumum: ${kisiselYorum}`;
            }

            const gonderilecekVeri = {
                baslik: baslikInput.value.trim(),
                bilgi: bilgiParcalari.join(" · "),
                kapak: kapakInput ? kapakInput.value.trim() : "",
                aciklama: birlesikAciklama,
            };

            try {
                const duzenlemeModu = duzenlenenBekleyenId !== null;
                const hedefUrl = duzenlemeModu
                    ? `/api/bekleyenlerim/${duzenlenenBekleyenId}`
                    : "/api/icerikler";
                const metod = duzenlemeModu ? "PUT" : "POST";

                const yanit = await fetch(hedefUrl, {
                    method: metod,
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify(gonderilecekVeri),
                });

                const sonuc = await yanit.json();

                if (!yanit.ok) {
                    mesajGoster(sonuc.hata || "Kayıt kaydedilemedi.", "error");
                    return;
                }

                ekleForm.reset();
                if (duzenlemeModu) {
                    bekleyenKayitlar = bekleyenKayitlar.map((item) =>
                        item.id === sonuc.id ? sonuc : item
                    );
                    bekleyenListesiniCiz();
                    duzenlemeModundanCik(false);
                    mesajGoster(
                        `"${sonuc.baslik}" güncellendi ve tekrar yönetici onayına hazır.`,
                        "success"
                    );
                } else if (sonuc.durum === "onay_bekliyor") {
                    if (bekleyenListesi) {
                        bekleyenKayitlar.unshift(sonuc);
                        bekleyenListesiniCiz();
                    }
                    mesajGoster(
                        `"${sonuc.baslik}" alındı ve yönetici onayına gönderildi. Onaylanana kadar sadece sizin ekranınızda "Onay Bekliyor" olarak görünür.`,
                        "success"
                    );
                } else {
                    if (yonetimListesi) {
                        yonetimKayitlari.unshift(sonuc);
                        yonetimListesiniCiz();
                    }
                    mesajGoster(
                        `"${sonuc.baslik}" doğrudan arşive eklendi! İçerikler sayfasından görüntüleyebilirsiniz.`,
                        "success"
                    );
                }
            } catch {
                mesajGoster("Sunucuya bağlanırken bir hata oluştu.", "error");
            }
        });
    }
});
