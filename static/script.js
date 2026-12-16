document.addEventListener("DOMContentLoaded", () => {
    // Tema değiştirici (Aydınlık <-> Karanlık)
    const temaBtn = document.getElementById("tema-btn");
    const temayiUygula = (tema) => {
        document.documentElement.setAttribute("data-theme", tema);
        localStorage.setItem("tema", tema);
        if (temaBtn) {
            temaBtn.textContent = tema === "karanlik" ? "Karanlık Tema" : "Aydınlık Tema";
            temaBtn.setAttribute(
                "aria-pressed",
                tema === "karanlik" ? "true" : "false"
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
                const kart = document.createElement("article");
                kart.className = "card";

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
                    yorumBaslik.textContent = "Benim Yorumum: ";
                    yorumKutu.appendChild(yorumBaslik);
                    yorumKutu.appendChild(document.createTextNode(yorumMetni));
                    kart.appendChild(yorumKutu);
                } else {
                    const aciklamaEl = document.createElement("p");
                    aciklamaEl.className = "card-desc";
                    aciklamaEl.textContent = metin;
                    kart.appendChild(aciklamaEl);
                }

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

    // Ekle sayfası işlevleri
    const ekleForm = document.getElementById("ekle-form");
    const formMesaj = document.getElementById("form-mesaj");
    const dogrulaBtn = document.getElementById("dogrula-btn");
    const dogrulamaSonuc = document.getElementById("dogrulama-sonuc");

    if (dogrulaBtn && dogrulamaSonuc) {
        dogrulaBtn.addEventListener("click", async () => {
            const baslikInput = document.getElementById("baslik");
            const bilgiInput = document.getElementById("bilgi");
            const sureSezonInput = document.getElementById("sure-sezon");
            const imdbInput = document.getElementById("imdb-puani");
            const kapakInput = document.getElementById("kapak");
            const imdbOzetInput = document.getElementById("imdb-ozet");
            const arananBaslik = baslikInput ? baslikInput.value.trim() : "";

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
                    `/api/dogrula?baslik=${encodeURIComponent(arananBaslik)}`
                );
                const sonuc = await yanit.json();

                if (sonuc.bulundu) {
                    dogrulamaSonuc.textContent = `Doğrulandı (${sonuc.kaynak}): "${sonuc.baslik}" bulundu. Boş alanlar dolduruldu (düzenleyebilirsiniz).`;
                    dogrulamaSonuc.className = "verify-status ok";

                    if (bilgiInput && !bilgiInput.value.trim() && sonuc.bilgi) {
                        bilgiInput.value = sonuc.bilgi;
                    }
                    if (sureSezonInput && !sureSezonInput.value.trim() && sonuc.sure_sezon) {
                        sureSezonInput.value = sonuc.sure_sezon;
                    }
                    if (imdbInput && !imdbInput.value.trim() && sonuc.imdb_puani) {
                        imdbInput.value = sonuc.imdb_puani;
                    }
                    if (kapakInput && !kapakInput.value.trim() && sonuc.kapak) {
                        kapakInput.value = sonuc.kapak;
                    }
                    if (imdbOzetInput && !imdbOzetInput.value.trim() && sonuc.imdb_ozet) {
                        imdbOzetInput.value = sonuc.imdb_ozet;
                    }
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
                const yanit = await fetch("/api/icerikler", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify(gonderilecekVeri),
                });

                const sonuc = await yanit.json();

                if (!yanit.ok) {
                    mesajGoster(sonuc.hata || "Kayıt eklenemedi.", "error");
                    return;
                }

                ekleForm.reset();
                mesajGoster(
                    `"${sonuc.baslik}" başarıyla kaydedildi! İçerikler sayfasından görüntüleyebilirsiniz.`,
                    "success"
                );
            } catch {
                mesajGoster("Sunucuya bağlanırken bir hata oluştu.", "error");
            }
        });
    }
});
