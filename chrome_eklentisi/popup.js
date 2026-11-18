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
  durumEl.textContent = "İlan detayları okunuyor...";

  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

  chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => {
      const bodyText = document.body.innerText;
      const satirlar = bodyText.split('\n').map(s => s.trim()).filter(Boolean);

      const baslik = document.querySelector('h1')?.innerText.trim() || document.title.split('-')[0].trim();

      // Fiyat yakalama
      const fiyatMatch = bodyText.match(/(\d{1,3}(?:\.\d{3})+)\s*TL/);
      const fiyat = fiyatMatch ? fiyatMatch[1].replace(/\./g, '') : "0";

      // Etiket bazlı akıllı okuyucu (Hem yan yana hem alt alta satırları yakalar)
      function degerBul(etiketListesi) {
        for (let i = 0; i < satirlar.length; i++) {
          for (const etiket of etiketListesi) {
            if (satirlar[i].toLowerCase() === etiket.toLowerCase() && satirlar[i + 1]) {
              return satirlar[i + 1];
            }
            const regex = new RegExp('^' + etiket.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*[:\\t]+\\s*(.+)$', 'i');
            const m = satirlar[i].match(regex);
            if (m) return m[1].trim();
          }
        }
        return "";
      }

      const netM2Raw = degerBul(['m² (Net)', 'Net m²', 'm² (Brüt)', 'Brüt m²']);
      const m2 = (netM2Raw || (bodyText.match(/(\d{2,4})\s*m²/)?.[1] || "0")).replace(/\D/g, '');
      const oda_sayisi = degerBul(['Oda Sayısı']) || (bodyText.match(/\b(\d\+\d)\b/)?.[1] || "");
      const kat = degerBul(['Bulunduğu Kat', 'Kat Sayısı']);
      const emlakTipiRaw = degerBul(['Emlak Tipi']) || document.title;

      const islem_turu = emlakTipiRaw.toLowerCase().includes('kiralık') ? 'Kiralık' : 'Satılık';
      let emlak_tipi = 'Daire';
      for (const tip of ['Villa', 'Dükkan', 'Arsa', 'Ofis', 'Daire']) {
        if (emlakTipiRaw.toLowerCase().includes(tip.toLowerCase())) {
          emlak_tipi = tip;
          break;
        }
      }

      // Konum (İl / İlçe / Mahalle) yakalama
      let il = "", ilce = "", mahalle = "";
      const konumSatiri = satirlar.find(s => s.includes('/') && (s.includes('Mah.') || s.split('/').length >= 3));
      if (konumSatiri) {
        const parcalar = konumSatiri.split('/').map(p => p.trim());
        il = parcalar[0] || "";
        ilce = parcalar[1] || "";
        mahalle = (parcalar[2] || "").replace(/Mah\.?/i, '').trim();
      } else {
        const breadcrumb = Array.from(document.querySelectorAll('a[href*="/satilik-"], a[href*="/kiralik-"]'))
          .map(a => a.innerText.trim())
          .filter(t => t && !t.includes('Satılık') && !t.includes('Kiralık') && !t.includes('Daire'));
        if (breadcrumb.length >= 2) {
          il = breadcrumb[0] || "";
          ilce = breadcrumb[1] || "";
          mahalle = (breadcrumb[2] || "").replace(/Mah\.?/i, '').trim();
        }
      }

      return { baslik, url: window.location.href, fiyat, m2, oda_sayisi, kat, il, ilce, mahalle, islem_turu, emlak_tipi };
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

        const baslik = baslikEl.innerText.trim();
        const url = baslikEl.href;
        const fiyatRaw = row.querySelector('.searchResultsPriceValue')?.innerText || "0";
        const fiyat = fiyatRaw.replace(/\D/g, '') || "0";

        const ozellikHucresi = Array.from(row.querySelectorAll('td.searchResultsAttributeValue')).map(td => td.innerText.trim());
        const m2 = (ozellikHucresi[0] || "0").replace(/\D/g, '');
        const oda_sayisi = ozellikHucresi[1] || "";

        const konumRaw = row.querySelector('td.searchResultsLocationValue')?.innerText.trim().split('\n') || [];
        const ilce = konumRaw[0]?.trim() || "";
        const mahalle = (konumRaw[1] || "").replace(/Mah\.?/i, '').trim();

        ilanlar.push({
          baslik, url, fiyat, m2, oda_sayisi, kat: "",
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
