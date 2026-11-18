const API_URL = 'http://127.0.0.1:8765/api/ilan-ekle';

async function apiyeGonder(ilanVerisi, durumEl) {
  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(ilanVerisi)
    });
    const resJson = await response.json();
    if (response.ok) {
      durumEl.style.color = "#4ade80";
      durumEl.textContent = "✓ " + resJson.message;
      return true;
    } else {
      durumEl.style.color = "#f87171";
      durumEl.textContent = "Hata: " + resJson.message;
      return false;
    }
  } catch (err) {
    durumEl.style.color = "#f87171";
    durumEl.textContent = "API kapalı! Önce masaüstü uygulamasını (python3 app.py) başlatın.";
    return false;
  }
}

document.getElementById('tekIlanBtn').addEventListener('click', async () => {
  const durumEl = document.getElementById('durum');
  durumEl.textContent = "Tüm ilan teknik detayları okunuyor...";

  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

  chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => {
      const bodyText = document.body.innerText;
      const satirlar = bodyText.split('\n').map(s => s.trim()).filter(Boolean);

      const baslik = document.querySelector('.classifiedDetailTitle h1')?.innerText.trim()
        || document.querySelector('h1')?.innerText.trim()
        || document.title.split('-')[0].trim();

      const fiyatMatch = bodyText.match(/(\d{1,3}(?:\.\d{3})+)\s*TL/);
      const fiyat = fiyatMatch ? fiyatMatch[1].replace(/\./g, '') : "0";

      // DOM listesinden ve metinden birebir etiket eşleştirme
      const ozellikHaritasi = {};
      document.querySelectorAll('.classifiedInfoList li').forEach(li => {
        const k = li.querySelector('strong')?.innerText.trim();
        const v = li.querySelector('span')?.innerText.trim();
        if (k && v) ozellikHaritasi[k.toLowerCase()] = v;
      });

      function ozellikAl(etiketler) {
        for (const etiket of etiketler) {
          const alt = etiket.toLowerCase();
          if (ozellikHaritasi[alt]) return ozellikHaritasi[alt];
          for (let i = 0; i < satirlar.length; i++) {
            if (satirlar[i].toLowerCase() === alt && satirlar[i + 1]) {
              return satirlar[i + 1];
            }
          }
        }
        return "";
      }

      const ilan_no = ozellikAl(['İlan No']).replace(/\D/g, '');
      const brut_m2 = ozellikAl(['m² (Brüt)', 'Brüt m²']).replace(/\D/g, '') || "0";
      const m2 = ozellikAl(['m² (Net)', 'Net m²']).replace(/\D/g, '') || brut_m2;
      const oda_sayisi = ozellikAl(['Oda Sayısı']);
      const bulundugu_kat = ozellikAl(['Bulunduğu Kat']);
      const kat_sayisi = ozellikAl(['Kat Sayısı']);
      const bina_yasi = ozellikAl(['Bina Yaşı']);
      const isitma = ozellikAl(['Isıtma']);
      const tapu_durumu = ozellikAl(['Tapu Durumu']);
      const krediye_uygun = ozellikAl(['Krediye Uygun']);
      const asansor = ozellikAl(['Asansör']);
      const otopark = ozellikAl(['Otopark']);
      const balkon = ozellikAl(['Balkon']);
      const esyali = ozellikAl(['Eşyalı']);
      const kullanim_durumu = ozellikAl(['Kullanım Durumu']);
      const site_icerisinde = ozellikAl(['Site İçerisinde']);
      const kimden = ozellikAl(['Kimden']);
      const emlakTipiRaw = ozellikAl(['Emlak Tipi']) || document.title;

      const islem_turu = emlakTipiRaw.toLowerCase().includes('kiralık') ? 'Kiralık' : 'Satılık';
      let emlak_tipi = 'Daire';
      for (const tip of ['Villa', 'Dükkan', 'Arsa', 'Ofis', 'Daire']) {
        if (emlakTipiRaw.toLowerCase().includes(tip.toLowerCase())) {
          emlak_tipi = tip;
          break;
        }
      }

      let il = "", ilce = "", mahalle = "";
      const konumSatiri = satirlar.find(s => s.includes('/') && (s.includes('Mah.') || s.split('/').length >= 3));
      if (konumSatiri) {
        const parcalar = konumSatiri.split('/').map(p => p.trim());
        il = parcalar[0] || "";
        ilce = parcalar[1] || "";
        mahalle = (parcalar[2] || "").replace(/Mah\.?/i, '').trim();
      }

      return {
        ilan_no, baslik, url: window.location.href, fiyat,
        brut_m2, m2, oda_sayisi, bulundugu_kat, kat_sayisi,
        bina_yasi, isitma, tapu_durumu, krediye_uygun,
        asansor, otopark, balkon, esyali, kullanim_durumu,
        site_icerisinde, kimden, il, ilce, mahalle,
        islem_turu, emlak_tipi
      };
    }
  }, async (results) => {
    if (!results || !results[0] || !results[0].result) {
      durumEl.textContent = "Sayfa verisi okunamadı!";
      return;
    }
    await apiyeGonder(results[0].result, durumEl);
  });
});

document.getElementById('listeOkuBtn').addEventListener('click', async () => {
  const durumEl = document.getElementById('durum');
  const listeAlani = document.getElementById('listeAlani');
  listeAlani.innerHTML = "";
  durumEl.textContent = "Ekrandaki ilanlar taranıyor...";

  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

  chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => {
      const sayfaBaslik = document.title.toLowerCase();
      const islem_turu = sayfaBaslik.includes('kiralık') ? 'Kiralık' : 'Satılık';
      const ilanlar = [];

      document.querySelectorAll('tr.searchResultsItem').forEach(row => {
        const baslikEl = row.querySelector('a.classifiedTitle');
        if (!baslikEl) return;

        const ilan_no = row.getAttribute('data-id') || "";
        const baslik = baslikEl.innerText.trim();
        const url = baslikEl.href;
        const fiyatRaw = row.querySelector('.searchResultsPriceValue')?.innerText || "0";
        const fiyat = fiyatRaw.replace(/\D/g, '') || "0";

        const ozellikHucresi = Array.from(row.querySelectorAll('td.searchResultsAttributeValue')).map(td => td.innerText.trim());
        const brut_m2 = (ozellikHucresi[0] || "0").replace(/\D/g, '');
        const oda_sayisi = ozellikHucresi[1] || "";

        const konumRaw = row.querySelector('td.searchResultsLocationValue')?.innerText.trim().split('\n') || [];
        const ilce = konumRaw[0]?.trim() || "";
        const mahalle = (konumRaw[1] || "").replace(/Mah\.?/i, '').trim();

        ilanlar.push({
          ilan_no, baslik, url, fiyat, brut_m2, m2: brut_m2, oda_sayisi,
          bulundugu_kat: "", kat_sayisi: "", bina_yasi: "", isitma: "",
          tapu_durumu: "", krediye_uygun: "", asansor: "", otopark: "",
          balkon: "", esyali: "", kullanim_durumu: "", site_icerisinde: "", kimden: "",
          il: "İstanbul", ilce, mahalle, islem_turu, emlak_tipi: "Daire"
        });
      });
      return ilanlar;
    }
  }, (results) => {
    const ilanlar = results?.[0]?.result || [];
    if (ilanlar.length === 0) {
      durumEl.textContent = "Bu sayfada liste ilanı bulunamadı.";
      return;
    }

    durumEl.textContent = `${ilanlar.length} ilan bulundu. Eklemek istediklerinize tıklayın:`;
    ilanlar.forEach((ilan) => {
      const div = document.createElement('div');
      div.className = 'ilan-item';
      div.innerHTML = `
        <div class="ilan-bilgi">
          <strong>${ilan.baslik.substring(0, 38)}...</strong><br>
          ${Number(ilan.fiyat).toLocaleString('tr-TR')} TL • ${ilan.m2} m² • ${ilan.oda_sayisi}
        </div>
        <button class="aktar-btn">Aktar</button>
      `;
      const btn = div.querySelector('button');
      btn.addEventListener('click', async () => {
        btn.disabled = true;
        btn.textContent = "...";
        const ok = await apiyeGonder(ilan, durumEl);
        btn.textContent = ok ? "✓" : "Hata";
        if (ok) btn.style.background = "#4ade80";
      });
      listeAlani.appendChild(div);
    });
  });
});
