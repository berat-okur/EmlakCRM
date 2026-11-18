import threading
import api_server
﻿import re
import urllib.parse
import webbrowser
import customtkinter as ctk
from tkinter import messagebox
import database as db

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def sahibinden_ayristir(metin):
    sonuc = {
        'baslik': '', 'url': '', 'fiyat': '', 'm2': '', 'oda': '',
        'kat': '', 'il': '', 'ilce': '', 'mahalle': '',
        'islem': 'Kiralık', 'tip': 'Daire'
    }
    metin = metin.strip()

    # DURUM 1: Panoda doğrudan Sahibinden URL'si varsa URL içinden bilgileri çöz
    if metin.startswith("http") and "sahibinden.com" in metin:
        sonuc['url'] = metin
        url_alt = metin.lower()

        if "satilik" in url_alt:
            sonuc['islem'] = "Satılık"
        elif "kiralik" in url_alt:
            sonuc['islem'] = "Kiralık"

        for anahtar, deger in [('villa', 'Villa'), ('dukkan', 'Dükkan'), ('arsa', 'Arsa'), ('ofis', 'Ofis'), ('daire', 'Daire')]:
            if anahtar in url_alt:
                sonuc['tip'] = deger
                break

        oda_url = re.search(r'(\d+)-plus-(\d+)', url_alt)
        if oda_url:
            sonuc['oda'] = f"{oda_url.group(1)}+{oda_url.group(2)}"

        kat_sozluk = {
            'yuksek-giris': 'Yüksek Giriş',
            'giris-kati': 'Giriş Kat',
            'bahce-kati': 'Bahçe Katı',
            'ara-kat': 'Ara Kat',
            'cati-kati': 'Çatı Katı',
            'en-ust-kat': 'En Üst Kat',
            'bodrum': 'Bodrum'
        }
        for k_url, k_tr in kat_sozluk.items():
            if k_url in url_alt:
                sonuc['kat'] = k_tr
                break

        # URL slug'ından temiz başlık üretme
        parca = re.search(r'/ilan/emlak-[a-z]+-(?:satilik|kiralik)-(.+?)-\d+/detay', url_alt)
        if parca:
            ham_baslik = parca.group(1).replace('-plus-', '+').replace('-', ' ')
            sonuc['baslik'] = ham_baslik.title()

        return sonuc

    # DURUM 2: Sayfa içi metni (Ctrl+A -> Ctrl+C) kopyalandıysa metinden çöz
    satirlar = [s.strip() for s in metin.splitlines() if s.strip()]
    alt_metin = metin.lower()

    if 'satılık' in alt_metin:
        sonuc['islem'] = 'Satılık'
    elif 'kiralık' in alt_metin:
        sonuc['islem'] = 'Kiralık'

    for t in ['Villa', 'Dükkan', 'Arsa', 'Ofis', 'Daire']:
        if t.lower() in alt_metin:
            sonuc['tip'] = t
            break

    fiyat_eslesme = re.search(r'(\d{1,3}(?:\.\d{3})+)\s*TL', metin)
    if fiyat_eslesme:
        sonuc['fiyat'] = fiyat_eslesme.group(1).replace('.', '')

    oda_eslesme = re.search(r'\b(\d\+\d)\b', metin)
    if oda_eslesme:
        sonuc['oda'] = oda_eslesme.group(1)

    net_m2 = re.search(r'm²\s*\(Net\)\s*[:\t\n\r]*\s*(\d+)', metin, re.IGNORECASE)
    brut_m2 = re.search(r'm²\s*\(Brüt\)\s*[:\t\n\r]*\s*(\d+)', metin, re.IGNORECASE)
    genel_m2 = re.search(r'\b(\d{2,4})\s*m²\b', metin, re.IGNORECASE)
    if net_m2:
        sonuc['m2'] = net_m2.group(1)
    elif brut_m2:
        sonuc['m2'] = brut_m2.group(1)
    elif genel_m2:
        sonuc['m2'] = genel_m2.group(1)

    kat_eslesme = re.search(r'Bulunduğu Kat\s*[:\t\n\r]*\s*([^\n\r]+)', metin, re.IGNORECASE)
    if kat_eslesme:
        sonuc['kat'] = kat_eslesme.group(1).strip()

    konum_eslesme = re.search(r'([A-ZÇĞİÖŞÜa-zçğıöşü]+)\s*/\s*([A-ZÇĞİÖŞÜa-zçğıöşü]+)\s*/\s*([A-ZÇĞİÖŞÜa-zçğıöşü\s]+Mah\.?)', metin)
    if konum_eslesme:
        sonuc['il'] = konum_eslesme.group(1).strip()
        sonuc['ilce'] = konum_eslesme.group(2).strip()
        sonuc['mahalle'] = konum_eslesme.group(3).replace('Mah.', '').strip()

    yasakli = ['sahibinden', 'giriş yap', 'hesap aç', 'ücretsiz ilan', 'bana özel', 'favorilerim']
    for s in satirlar[:25]:
        if 15 < len(s) < 120 and not any(y in s.lower() for y in yasakli) and 'tl' not in s.lower():
            sonuc['baslik'] = s
            break

    return sonuc

class EmlakCRMApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        db.init_db()
        threading.Thread(target=api_server.start_api, daemon=True).start()

        self.title("Okur Emlak CRM & Otomatik Portföy Eşleştirici")
        self.geometry("1240x780")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(
            self.sidebar, text="OKUR EMLAK\nCRM SİSTEMİ",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(25, 30))

        self.btn_eslesmeler = ctk.CTkButton(
            self.sidebar, text="Akıllı Eşleşmeler", height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.ekran_eslesmeler
        )
        self.btn_eslesmeler.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        self.btn_musteriler = ctk.CTkButton(
            self.sidebar, text="Müşteriler & Talep Ekle", height=40,
            font=ctk.CTkFont(size=14),
            command=self.ekran_musteriler
        )
        self.btn_musteriler.grid(row=2, column=0, padx=20, pady=10, sticky="ew")

        self.btn_ilanlar = ctk.CTkButton(
            self.sidebar, text="Portföy & Sahibinden İlan", height=40,
            font=ctk.CTkFont(size=14),
            command=self.ekran_ilanlar
        )
        self.btn_ilanlar.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.ekran_eslesmeler()

    def ekrani_temizle(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def whatsapp_gonder(self, musteri, ilan, puan):
        tel = re.sub(r'\D', '', musteri['telefon'] or '')
        if not tel:
            messagebox.showwarning("Telefon Eksik", "Bu müşterinin telefon numarası kayıtlı değil.")
            return
        if tel.startswith('0'):
            tel = '9' + tel
        elif not tel.startswith('90'):
            tel = '90' + tel

        mesaj = (
            f"Merhaba {musteri['isim']} {musteri['soyisim']}, Okur Emlak'tan ulaşıyorum.\n"
            f"Aradığınız kriterlere %{puan} uyumlu yeni bir portföyümüz mevcut:\n\n"
            f"• İlan: {ilan['baslik']}\n"
            f"• Konum: {ilan['il']} / {ilan['ilce']} / {ilan['mahalle']}\n"
            f"• Özellikler: {ilan['islem_turu']} {ilan['emlak_tipi']} | {ilan['oda_sayisi']} | {int(ilan['m2'])} m² | Kat: {ilan['kat']}\n"
            f"• Fiyat: {ilan['fiyat']:,.0f} TL\n"
        )
        if ilan['ilan_url']:
            mesaj += f"• İlan Linki: {ilan['ilan_url']}\n"
        mesaj += "\nDilerseniz detayları konuşabilir veya yer gösterimi planlayabiliriz."

        url = f"https://wa.me/{tel}?text={urllib.parse.quote(mesaj)}"
        webbrowser.open(url)

    def ekran_eslesmeler(self):
        self.ekrani_temizle()
        baslik = ctk.CTkLabel(
            self.main_frame, text="Otomatik Müşteri - İlan Eşleşmeleri",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        baslik.pack(anchor="w", padx=20, pady=(20, 10))

        eslesmeler = db.eslesmeleri_hesapla()

        liste_alani = ctk.CTkScrollableFrame(self.main_frame)
        liste_alani.pack(fill="both", expand=True, padx=20, pady=10)

        if not eslesmeler:
            ctk.CTkLabel(
                liste_alani,
                text="Henüz eşleşme bulunamadı.\nSol menüden müşteri talebi ve ilan ekleyerek eşleşmeleri anında görebilirsiniz.",
                font=ctk.CTkFont(size=15), text_color="gray"
            ).pack(pady=60)
            return

        for e in eslesmeler:
            m = e['musteri']
            i = e['ilan']
            puan = e['puan']
            renk = "#1f8b4c" if puan >= 80 else "#d9822b"

            kart = ctk.CTkFrame(liste_alani, border_width=1, border_color=renk)
            kart.pack(fill="x", padx=10, pady=8)

            ust_satir = ctk.CTkFrame(kart, fg_color="transparent")
            ust_satir.pack(fill="x", padx=15, pady=(10, 5))

            ctk.CTkLabel(
                ust_satir,
                text=f"%{puan} UYUM  |  Müşteri: {m['isim']} {m['soyisim']} ({m['telefon'] or 'Tel Yok'})",
                font=ctk.CTkFont(size=16, weight="bold"), text_color="#4ea8de"
            ).pack(side="left")

            ctk.CTkLabel(
                ust_satir,
                text=f"Kaynak: {i['kaynak']}",
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color="#2b2d42", corner_radius=6, padx=10, pady=2
            ).pack(side="right")

            detay_metin = (
                f"İlan: {i['baslik']}  •  {i['il']}/{i['ilce']}/{i['mahalle']}\n"
                f"Özellikler: {i['islem_turu']} {i['emlak_tipi']} | {i['oda_sayisi']} | {int(i['m2'])} m² | Kat: {i['kat']} | Fiyat: {i['fiyat']:,.0f} TL\n"
                f"Eşleşme Nedeni: {e['nedenler']}"
            )
            ctk.CTkLabel(kart, text=detay_metin, justify="left", font=ctk.CTkFont(size=13)).pack(
                anchor="w", padx=15, pady=(0, 10)
            )

            buton_satiri = ctk.CTkFrame(kart, fg_color="transparent")
            buton_satiri.pack(fill="x", padx=15, pady=(0, 10))

            ctk.CTkButton(
                buton_satiri, text="WhatsApp'tan Gönder", width=180, height=30,
                fg_color="#25D366", hover_color="#1da851", text_color="black",
                font=ctk.CTkFont(weight="bold"),
                command=lambda mus=m, iln=i, p=puan: self.whatsapp_gonder(mus, iln, p)
            ).pack(side="right", padx=(10, 0))

            if i['ilan_url']:
                ctk.CTkButton(
                    buton_satiri, text="İlan Linkini Aç", width=140, height=30,
                    command=lambda url=i['ilan_url']: webbrowser.open(url)
                ).pack(side="right")

    def ekran_musteriler(self):
        self.ekrani_temizle()
        ctk.CTkLabel(
            self.main_frame, text="Yeni Müşteri Talebi Ekle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        form = ctk.CTkFrame(self.main_frame)
        form.pack(fill="x", padx=20, pady=5)

        self.m_isim = ctk.CTkEntry(form, placeholder_text="İsim (Örn: Berat)")
        self.m_isim.grid(row=0, column=0, padx=8, pady=8, sticky="ew")

        self.m_soyisim = ctk.CTkEntry(form, placeholder_text="Soyisim (Örn: Okur)")
        self.m_soyisim.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

        self.m_tel = ctk.CTkEntry(form, placeholder_text="Telefon (05XX...)")
        self.m_tel.grid(row=0, column=2, padx=8, pady=8, sticky="ew")

        self.m_islem = ctk.CTkOptionMenu(form, values=["Kiralık", "Satılık"])
        self.m_islem.grid(row=0, column=3, padx=8, pady=8, sticky="ew")

        self.m_tip = ctk.CTkOptionMenu(form, values=["Daire", "Villa", "Dükkan", "Arsa", "Ofis"])
        self.m_tip.grid(row=1, column=0, padx=8, pady=8, sticky="ew")

        self.m_oda = ctk.CTkEntry(form, placeholder_text="Oda (Örn: 2+1)")
        self.m_oda.grid(row=1, column=1, padx=8, pady=8, sticky="ew")

        self.m_min_m2 = ctk.CTkEntry(form, placeholder_text="Min m² (Örn: 80)")
        self.m_min_m2.grid(row=1, column=2, padx=8, pady=8, sticky="ew")

        self.m_max_m2 = ctk.CTkEntry(form, placeholder_text="Max m² (Örn: 120)")
        self.m_max_m2.grid(row=1, column=3, padx=8, pady=8, sticky="ew")

        self.m_kat = ctk.CTkEntry(form, placeholder_text="İstenen Kat (Örn: Ara Kat)")
        self.m_kat.grid(row=2, column=0, padx=8, pady=8, sticky="ew")

        self.m_min_fiyat = ctk.CTkEntry(form, placeholder_text="Min Fiyat TL (Örn: 15000)")
        self.m_min_fiyat.grid(row=2, column=1, padx=8, pady=8, sticky="ew")

        self.m_max_fiyat = ctk.CTkEntry(form, placeholder_text="Max Fiyat TL (Örn: 25000)")
        self.m_max_fiyat.grid(row=2, column=2, padx=8, pady=8, sticky="ew")

        self.m_il = ctk.CTkEntry(form, placeholder_text="İl (Örn: İstanbul)")
        self.m_il.grid(row=2, column=3, padx=8, pady=8, sticky="ew")

        self.m_ilce = ctk.CTkEntry(form, placeholder_text="İlçe (Örn: Kadıköy)")
        self.m_ilce.grid(row=3, column=0, padx=8, pady=8, sticky="ew")

        self.m_mahalle = ctk.CTkEntry(form, placeholder_text="Mahalle (Örn: Moda)")
        self.m_mahalle.grid(row=3, column=1, padx=8, pady=8, sticky="ew")

        self.m_not = ctk.CTkEntry(form, placeholder_text="Özel Notlar...")
        self.m_not.grid(row=3, column=2, padx=8, pady=8, sticky="ew")

        ctk.CTkButton(
            form, text="Müşteriyi Kaydet", fg_color="#1f8b4c", hover_color="#166938",
            command=self.musteri_kaydet_aksiyon
        ).grid(row=3, column=3, padx=8, pady=8, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        ctk.CTkLabel(
            self.main_frame, text="Kayıtlı Müşteri Talepleri",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=20, pady=(15, 5))

        liste = ctk.CTkScrollableFrame(self.main_frame)
        liste.pack(fill="both", expand=True, padx=20, pady=10)

        for m in db.tum_musterileri_getir():
            satir = ctk.CTkFrame(liste)
            satir.pack(fill="x", padx=5, pady=4)
            bilgi = (
                f"{m['isim']} {m['soyisim']} ({m['telefon']})  |  "
                f"{m['islem_turu']} {m['emlak_tipi']} ({m['oda_sayisi']})  |  "
                f"{m['il']}/{m['ilce']}/{m['mahalle']}  |  "
                f"{m['min_fiyat']:,.0f}-{m['max_fiyat']:,.0f} TL  |  "
                f"{int(m['min_m2'])}-{int(m['max_m2'])} m² | Kat: {m['istenen_kat']}"
            )
            ctk.CTkLabel(satir, text=bilgi, font=ctk.CTkFont(size=13)).pack(side="left", padx=12, pady=8)
            ctk.CTkButton(
                satir, text="Sil", width=55, height=26, fg_color="#c0392b", hover_color="#962d22",
                command=lambda mid=m['id']: self.musteri_sil_aksiyon(mid)
            ).pack(side="right", padx=10, pady=6)

    def musteri_sil_aksiyon(self, mid):
        db.musteri_sil(mid)
        self.ekran_musteriler()

    def musteri_kaydet_aksiyon(self):
        if not self.m_isim.get().strip() or not self.m_soyisim.get().strip():
            messagebox.showwarning("Eksik Bilgi", "Lütfen en az İsim ve Soyisim alanlarını doldurun.")
            return
        try:
            veri = {
                'isim': self.m_isim.get().strip(),
                'soyisim': self.m_soyisim.get().strip(),
                'telefon': self.m_tel.get().strip(),
                'islem_turu': self.m_islem.get(),
                'emlak_tipi': self.m_tip.get(),
                'oda_sayisi': self.m_oda.get().strip(),
                'min_m2': float(self.m_min_m2.get() or 0),
                'max_m2': float(self.m_max_m2.get() or 999999),
                'istenen_kat': self.m_kat.get().strip(),
                'min_fiyat': float(self.m_min_fiyat.get() or 0),
                'max_fiyat': float(self.m_max_fiyat.get() or 999999999),
                'il': self.m_il.get().strip(),
                'ilce': self.m_ilce.get().strip(),
                'mahalle': self.m_mahalle.get().strip(),
                'notlar': self.m_not.get().strip()
            }
            db.musteri_ekle(veri)
            messagebox.showinfo("Başarılı", "Müşteri kaydedildi ve eşleştirme motoru güncellendi!")
            self.ekran_musteriler()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece sayı girin.")

    def panodan_sahibinden_doldur(self):
        try:
            pano_metni = self.clipboard_get()
        except Exception:
            messagebox.showwarning("Pano Boş", "Panoda kopyalanmış metin veya link bulunamadı.")
            return

        if not pano_metni or len(pano_metni.strip()) < 10:
            messagebox.showwarning("Yetersiz Veri", "Önce Sahibinden ilan linkini veya sayfa içeriğini (Ctrl+A, Ctrl+C) kopyalayın.")
            return

        veri = sahibinden_ayristir(pano_metni)
        self.i_kaynak.set("Sahibinden.com")
        self.i_islem.set(veri['islem'])
        self.i_tip.set(veri['tip'])

        alanlar = [
            (self.i_baslik, veri['baslik']),
            (self.i_url, veri['url']),
            (self.i_fiyat, veri['fiyat']),
            (self.i_m2, veri['m2']),
            (self.i_oda, veri['oda']),
            (self.i_kat, veri['kat']),
            (self.i_il, veri['il']),
            (self.i_ilce, veri['ilce']),
            (self.i_mahalle, veri['mahalle']),
        ]
        doldurulan_sayisi = 0
        for widget, deger in alanlar:
            if deger:
                widget.delete(0, "end")
                widget.insert(0, deger)
                doldurulan_sayisi += 1

        if doldurulan_sayisi == 0:
            messagebox.showwarning(
                "Veri Bulunamadı",
                "Panodaki metinden ilan verisi okunamadı.\nİpucu: İlan linkini kopyaladıysanız linkin tamamını kopyaladığınızdan emin olun; tüm detaylar (fiyat, m², konum) için ise ilan sayfasındayken Ctrl+A ve Ctrl+C yapın."
            )
        else:
            messagebox.showinfo(
                "Otomatik Dolduruldu",
                f"{doldurulan_sayisi} alan otomatik dolduruldu!\n(Not: Sadece link kopyaladıysanız Fiyat, m² ve İl/İlçe alanlarını tamamlayıp kaydedin; sayfa içinde Ctrl+A + Ctrl+C yaparsanız onlar da otomatik dolar.)"
            )

    def ekran_ilanlar(self):
        self.ekrani_temizle()
        ust_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        ust_bar.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(
            ust_bar, text="Portföy veya Sahibinden İlanı Ekle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            ust_bar, text="⚡ Kopyalanan Link / Sayfadan Otomatik Doldur",
            fg_color="#f39c12", hover_color="#d68910", text_color="black",
            font=ctk.CTkFont(weight="bold"),
            command=self.panodan_sahibinden_doldur
        ).pack(side="right")

        form = ctk.CTkFrame(self.main_frame)
        form.pack(fill="x", padx=20, pady=5)

        self.i_kaynak = ctk.CTkOptionMenu(form, values=["Kendi Portföyüm", "Sahibinden.com", "Diğer Portal"])
        self.i_kaynak.grid(row=0, column=0, padx=8, pady=8, sticky="ew")

        self.i_baslik = ctk.CTkEntry(form, placeholder_text="İlan Başlığı (Örn: Moda'da Deniz Manzaralı 2+1)")
        self.i_baslik.grid(row=0, column=1, columnspan=2, padx=8, pady=8, sticky="ew")

        self.i_url = ctk.CTkEntry(form, placeholder_text="Sahibinden İlan Linki (Opsiyonel)")
        self.i_url.grid(row=0, column=3, padx=8, pady=8, sticky="ew")

        self.i_islem = ctk.CTkOptionMenu(form, values=["Kiralık", "Satılık"])
        self.i_islem.grid(row=1, column=0, padx=8, pady=8, sticky="ew")

        self.i_tip = ctk.CTkOptionMenu(form, values=["Daire", "Villa", "Dükkan", "Arsa", "Ofis"])
        self.i_tip.grid(row=1, column=1, padx=8, pady=8, sticky="ew")

        self.i_oda = ctk.CTkEntry(form, placeholder_text="Oda (Örn: 2+1)")
        self.i_oda.grid(row=1, column=2, padx=8, pady=8, sticky="ew")

        self.i_m2 = ctk.CTkEntry(form, placeholder_text="Net m² (Örn: 95)")
        self.i_m2.grid(row=1, column=3, padx=8, pady=8, sticky="ew")

        self.i_kat = ctk.CTkEntry(form, placeholder_text="Bulunduğu Kat (Örn: Ara Kat / 3. Kat)")
        self.i_kat.grid(row=2, column=0, padx=8, pady=8, sticky="ew")

        self.i_fiyat = ctk.CTkEntry(form, placeholder_text="Fiyat TL (Örn: 22000)")
        self.i_fiyat.grid(row=2, column=1, padx=8, pady=8, sticky="ew")

        self.i_il = ctk.CTkEntry(form, placeholder_text="İl (Örn: İstanbul)")
        self.i_il.grid(row=2, column=2, padx=8, pady=8, sticky="ew")

        self.i_ilce = ctk.CTkEntry(form, placeholder_text="İlçe (Örn: Kadıköy)")
        self.i_ilce.grid(row=2, column=3, padx=8, pady=8, sticky="ew")

        self.i_mahalle = ctk.CTkEntry(form, placeholder_text="Mahalle (Örn: Moda)")
        self.i_mahalle.grid(row=3, column=0, columnspan=2, padx=8, pady=8, sticky="ew")

        ctk.CTkButton(
            form, text="İlanı Kaydet ve Müşterilerle Eşleştir", fg_color="#1f8b4c", hover_color="#166938",
            command=self.ilan_kaydet_aksiyon
        ).grid(row=3, column=2, columnspan=2, padx=8, pady=8, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        ctk.CTkLabel(
            self.main_frame, text="Sistemdeki İlan Havuzu",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=20, pady=(15, 5))

        liste = ctk.CTkScrollableFrame(self.main_frame)
        liste.pack(fill="both", expand=True, padx=20, pady=10)

        for i in db.tum_ilanlari_getir():
            satir = ctk.CTkFrame(liste)
            satir.pack(fill="x", padx=5, pady=4)
            bilgi = (
                f"[{i['kaynak']}] {i['baslik']}  |  "
                f"{i['islem_turu']} {i['emlak_tipi']} ({i['oda_sayisi']})  |  "
                f"{i['il']}/{i['ilce']}/{i['mahalle']}  |  "
                f"{int(i['m2'])} m² | Kat: {i['kat']} | {i['fiyat']:,.0f} TL"
            )
            ctk.CTkLabel(satir, text=bilgi, font=ctk.CTkFont(size=13)).pack(side="left", padx=12, pady=8)
            ctk.CTkButton(
                satir, text="Sil", width=55, height=26, fg_color="#c0392b", hover_color="#962d22",
                command=lambda iid=i['id']: self.ilan_sil_aksiyon(iid)
            ).pack(side="right", padx=10, pady=6)

    def ilan_sil_aksiyon(self, iid):
        db.ilan_sil(iid)
        self.ekran_ilanlar()

    def ilan_kaydet_aksiyon(self):
        if not self.i_baslik.get().strip() or not self.i_fiyat.get().strip():
            messagebox.showwarning("Eksik Bilgi", "Lütfen İlan Başlığı ve Fiyat alanlarını doldurun.")
            return
        try:
            veri = {
                'kaynak': self.i_kaynak.get(),
                'baslik': self.i_baslik.get().strip(),
                'ilan_url': self.i_url.get().strip(),
                'islem_turu': self.i_islem.get(),
                'emlak_tipi': self.i_tip.get(),
                'oda_sayisi': self.i_oda.get().strip(),
                'm2': float(self.i_m2.get() or 0),
                'kat': self.i_kat.get().strip(),
                'fiyat': float(self.i_fiyat.get()),
                'il': self.i_il.get().strip(),
                'ilce': self.i_ilce.get().strip(),
                'mahalle': self.i_mahalle.get().strip()
            }
            db.ilan_ekle(veri)
            messagebox.showinfo("Başarılı", "İlan havuza eklendi! Uygun müşteriler Akıllı Eşleşmeler sekmesinde listelendi.")
            self.ekran_ilanlar()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece rakam girin.")

if __name__ == "__main__":
    app = EmlakCRMApp()
    app.mainloop()
