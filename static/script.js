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
    const sonucSayaci = document.getElementById("sonuc-sayaci");
    const bosSonuc = document.getElementById("bos-sonuc");

    let tumIcerikler = [];

    // İçerikler sayfası işlevleri
    if (kartListesi && aramaKutusu && temizleBtn && sonucSayaci && bosSonuc) {
        const kartlariCiz = (liste) => {
            kartListesi.innerHTML = "";

            liste.forEach((icerik) => {
                const kart = document.createElement("article");
                kart.className = "card";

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

            if (!aranan) {
                kartlariCiz(tumIcerikler);
                return;
            }

            const eslesenler = tumIcerikler.filter((icerik) =>
                icerik.baslik.toLowerCase().includes(aranan)
            );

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
                kartlariCiz(tumIcerikler);
            })
            .catch(() => {
                sonucSayaci.textContent = "0 sonuç gösteriliyor";
                bosSonuc.textContent = "İçerikler yüklenirken bir hata oluştu.";
                bosSonuc.hidden = false;
            });

        aramaKutusu.addEventListener("input", filtreleVeGoster);

        temizleBtn.addEventListener("click", () => {
            aramaKutusu.value = "";
            filtreleVeGoster();
            aramaKutusu.focus();
        });
    }

    // Ekle sayfası işlevleri
    const ekleForm = document.getElementById("ekle-form");
    const formMesaj = document.getElementById("form-mesaj");

    if (ekleForm && formMesaj) {
        const mesajGoster = (metin, tur) => {
            formMesaj.textContent = metin;
            formMesaj.className = `form-message ${tur}`;
            formMesaj.hidden = false;
        };

        ekleForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const baslikInput = document.getElementById("baslik");
            const bilgiInput = document.getElementById("bilgi");
            const imdbInput = document.getElementById("imdb-puani");
            const kisiselInput = document.getElementById("kisisel-puan");
            const imdbOzetInput = document.getElementById("imdb-ozet");
            const aciklamaInput = document.getElementById("aciklama");

            const bilgiParcalari = [];
            if (bilgiInput && bilgiInput.value.trim()) {
                bilgiParcalari.push(bilgiInput.value.trim());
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
