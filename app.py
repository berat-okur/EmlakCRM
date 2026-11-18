import re
import textwrap
import threading
import urllib.parse
import webbrowser
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import database as db
import api_server

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

DURUM_LISTESI = ["Aktif", "Yer Gösterildi", "Kapora Alındı", "Tamamlandı", "Pasif"]
DURUM_RENKLERI = {
    "Aktif": "#2563eb",
    "Yer Gösterildi": "#d97706",
    "Kapora Alındı": "#16a34a",
    "Tamamlandı": "#0d9488",
    "Pasif": "#52525b"
}

class IzgaraTablo(ctk.CTkFrame):
    """Hem yatay hem dikey kaydırmalı, belirgin ızgara çizgili ve otomatik satır kaydırmalı tablo."""
    def __init__(self, master, sutunlar, **kwargs):
        super().__init__(master, fg_color="#18181b", border_width=1, border_color="#52525b", **kwargs)
        self.sutunlar = sutunlar
        self.secili_id = None
        self.secili_satir_cercevesi = None
        self.secim_callback = None
        self.cift_tikla_callback = None

        self.canvas = tk.Canvas(self, bg="#18181b", highlightthickness=0)
        self.v_scroll = ctk.CTkScrollbar(self, orientation="vertical", command=self.canvas.yview)
        self.h_scroll = ctk.CTkScrollbar(self, orientation="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.v_scroll.set, xscrollcommand=self.h_scroll.set)

        self.v_scroll.pack(side="right", fill="y")
        self.h_scroll.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.toplam_genislik = sum(s[1] for s in self.sutunlar) + len(self.sutunlar)
        self.ic_cerceve = ctk.CTkFrame(self.canvas, fg_color="#18181b", corner_radius=0, width=self.toplam_genislik)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.ic_cerceve, anchor="nw")

        self.ic_cerceve.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        baslik_satiri = ctk.CTkFrame(self.ic_cerceve, fg_color="#1f538d", width=self.toplam_genislik, height=34, corner_radius=0)
        baslik_satiri.pack(fill="x")
        baslik_satiri.pack_propagate(False)

        for idx, (baslik, genislik, _, hiza) in enumerate(self.sutunlar):
            hucre = ctk.CTkFrame(baslik_satiri, width=genislik, height=34, fg_color="transparent", corner_radius=0)
            hucre.pack(side="left", fill="y")
            hucre.pack_propagate(False)

            ctk.CTkLabel(
                hucre, text=baslik, font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#ffffff", anchor=hiza
            ).pack(fill="both", expand=True, padx=6)

            if idx < len(self.sutunlar) - 1:
                ctk.CTkFrame(baslik_satiri, width=1, fg_color="#71717a", corner_radius=0).pack(side="left", fill="y")

        ctk.CTkFrame(self.ic_cerceve, height=1, fg_color="#71717a", corner_radius=0).pack(fill="x")

    def satir_ekle(self, kayit_id, degerler, satir_index, rozet_sutun=None):
        arka_plan = "#222226" if satir_index % 2 == 0 else "#2a2a32"
        satir_cerceve = ctk.CTkFrame(self.ic_cerceve, fg_color=arka_plan, width=self.toplam_genislik, corner_radius=0)
        satir_cerceve.pack(fill="x")

        sarilmis_metinler = []
        maks_satir = 1
        for idx, deger in enumerate(degerler):
            _, _, sarma_karakteri, _ = self.sutunlar[idx]
            metin = str(deger or "-")
            if sarma_karakteri and len(metin) > sarma_karakteri:
                metin = "\n".join(textwrap.wrap(metin, width=sarma_karakteri))
            sarilmis_metinler.append(metin)
            maks_satir = max(maks_satir, metin.count("\n") + 1)

        satir_yuksekligi = max(36, maks_satir * 19 + 12)

        def secim_yap(event=None):
            if self.secili_satir_cercevesi and self.secili_satir_cercevesi.winfo_exists():
                self.secili_satir_cercevesi.configure(fg_color=self.secili_satir_cercevesi._varsayilan_renk)
            self.secili_id = kayit_id
            self.secili_satir_cercevesi = satir_cerceve
            satir_cerceve.configure(fg_color="#1e3a5f")
            if self.secim_callback:
                self.secim_callback(kayit_id)

        def cift_tikla(event=None):
            secim_yap()
            if self.cift_tikla_callback:
                self.cift_tikla_callback(kayit_id)

        satir_cerceve._varsayilan_renk = arka_plan
        satir_cerceve.bind("<Button-1>", secim_yap)
        satir_cerceve.bind("<Double-Button-1>", cift_tikla)

        for idx, metin in enumerate(sarilmis_metinler):
            _, genislik, _, hiza = self.sutunlar[idx]
            hucre = ctk.CTkFrame(satir_cerceve, width=genislik, height=satir_yuksekligi, fg_color="transparent", corner_radius=0)
            hucre.pack(side="left", fill="y")
            hucre.pack_propagate(False)

            if rozet_sutun is not None and idx == rozet_sutun:
                rozet_renk = DURUM_RENKLERI.get(metin, "#3f3f46")
                lbl = ctk.CTkLabel(
                    hucre, text=metin, font=ctk.CTkFont(size=11, weight="bold"),
                    text_color="#ffffff", fg_color=rozet_renk, corner_radius=6
                )
                lbl.pack(expand=True, padx=6, pady=6, fill="x")
            else:
                lbl = ctk.CTkLabel(
                    hucre, text=metin, font=ctk.CTkFont(size=12),
                    text_color="#f4f4f5", anchor=hiza, justify="left"
                )
                lbl.pack(fill="both", expand=True, padx=6, pady=3)

            hucre.bind("<Button-1>", secim_yap)
            hucre.bind("<Double-Button-1>", cift_tikla)
            lbl.bind("<Button-1>", secim_yap)
            lbl.bind("<Double-Button-1>", cift_tikla)

            if idx < len(self.sutunlar) - 1:
                ctk.CTkFrame(satir_cerceve, width=1, fg_color="#52525b", corner_radius=0).pack(side="left", fill="y")

        ctk.CTkFrame(self.ic_cerceve, height=1, fg_color="#52525b", corner_radius=0).pack(fill="x")


class EmlakCRMApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        db.init_db()
        threading.Thread(target=api_server.start_api, daemon=True).start()

        self.title("Okur Emlak CRM & Otomatik Portföy Eşleştirici")
        try:
            import os, sys, ctypes
            if sys.platform.startswith("win"):
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("okuremlak.crm.uygulama.1")
                if os.path.exists("okur_emlak_crm.ico"):
                    self.iconbitmap("okur_emlak_crm.ico")
            elif os.path.exists("logo.jpg"):
                from PIL import Image, ImageTk
                self._ikon_img = ImageTk.PhotoImage(Image.open("logo.jpg"))
                self.wm_iconphoto(True, self._ikon_img)
        except Exception:
            pass

        self.geometry("1440x860")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1)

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
        self.btn_eslesmeler.grid(row=1, column=0, padx=16, pady=8, sticky="ew")

        self.btn_randevular = ctk.CTkButton(
            self.sidebar, text="Randevular & Süreç", height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#d97706", hover_color="#b45309",
            command=self.ekran_randevular
        )
        self.btn_randevular.grid(row=2, column=0, padx=16, pady=8, sticky="ew")

        self.btn_musteriler = ctk.CTkButton(
            self.sidebar, text="Müşteriler & Talep Ekle", height=40,
            font=ctk.CTkFont(size=14),
            command=self.ekran_musteriler
        )
        self.btn_musteriler.grid(row=3, column=0, padx=16, pady=8, sticky="ew")

        self.btn_ilanlar = ctk.CTkButton(
            self.sidebar, text="Portföy & Sahibinden İlan", height=40,
            font=ctk.CTkFont(size=14),
            command=self.ekran_ilanlar
        )
        self.btn_ilanlar.grid(row=4, column=0, padx=16, pady=8, sticky="ew")

        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=1, padx=16, pady=16, sticky="nsew")

        self.ekran_ilanlar()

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

        kat_str = f"{ilan.get('bulundugu_kat') or '-'}/{ilan.get('kat_sayisi') or '-'}"
        mesaj = (
            f"Merhaba {musteri['isim']} {musteri['soyisim']}, Okur Emlak'tan ulaşıyorum.\n"
            f"Aradığınız kriterlere %{puan} uyumlu yeni bir portföyümüz mevcut:\n\n"
            f"• İlan: {ilan['baslik']}\n"
            f"• Konum: {ilan['il']} / {ilan['ilce']} / {ilan['mahalle']}\n"
            f"• Özellikler: {ilan['islem_turu']} {ilan['emlak_tipi']} | {ilan['oda_sayisi']} | Net {int(ilan['m2'])} m² | Kat: {kat_str}\n"
            f"• Tapu & Kredi: {ilan.get('tapu_durumu') or '-'} | Krediye Uygun: {ilan.get('krediye_uygun') or '-'}\n"
            f"• Donanım: Asansör: {ilan.get('asansor') or '-'} | Otopark: {ilan.get('otopark') or '-'}\n"
            f"• Fiyat: {ilan['fiyat']:,.0f} TL\n"
        )
        if ilan['ilan_url']:
            mesaj += f"• İlan Linki: {ilan['ilan_url']}\n"
        mesaj += "\nDilerseniz detayları konuşabilir veya yer gösterimi planlayabiliriz."

        webbrowser.open(f"https://wa.me/{tel}?text={urllib.parse.quote(mesaj)}")

    def whatsapp_randevu_hatirlat(self, musteri):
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
            f"{musteri.get('randevu_tarih') or ''} tarihindeki saat {musteri.get('randevu_saat') or ''} yer gösterimi randevumuzu hatırlatmak isteriz.\n"
        )
        if musteri.get('randevu_not'):
            mesaj += f"Not: {musteri['randevu_not']}\n"
        mesaj += "Görüşmek üzere, iyi günler dileriz."
        webbrowser.open(f"https://wa.me/{tel}?text={urllib.parse.quote(mesaj)}")

    # ---------------- EKRAN 1: AKILLI EŞLEŞMELER ----------------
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
                text="Henüz eşleşme bulunamadı.\nSol menüden aktif müşteri talebi ve ilan ekleyerek eşleşmeleri anında görebilirsiniz.",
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

            durum_str = m.get('durum') or 'Aktif'
            ctk.CTkLabel(
                ust_satir,
                text=f"%{puan} UYUM  |  Müşteri: {m['isim']} {m['soyisim']} ({m['telefon'] or 'Tel Yok'})  [{durum_str}]",
                font=ctk.CTkFont(size=15, weight="bold"), text_color="#4ea8de"
            ).pack(side="left")

            ctk.CTkLabel(
                ust_satir,
                text=f"İlan No: {i.get('ilan_no') or '-'}  •  {i['kaynak']}",
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color="#2b2d42", corner_radius=6, padx=10, pady=2
            ).pack(side="right")

            kat_bilgi = f"{i.get('bulundugu_kat') or '-'}. Kat (Bina: {i.get('kat_sayisi') or '-'} Katlı)"
            detay_metin = (
                f"İlan: {i['baslik']}  •  {i['il']}/{i['ilce']}/{i['mahalle']}\n"
                f"Özellikler: {i['islem_turu']} {i['emlak_tipi']} | {i['oda_sayisi']} | Net {int(i['m2'])} m² (Brüt {int(i.get('brut_m2') or 0)}) | {kat_bilgi} | Fiyat: {i['fiyat']:,.0f} TL\n"
                f"Tapu: {i.get('tapu_durumu') or '-'} | Kredi: {i.get('krediye_uygun') or '-'} | Asansör: {i.get('asansor') or '-'} | Otopark: {i.get('otopark') or '-'} | Bina Yaşı: {i.get('bina_yasi') or '-'}\n"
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

    # ---------------- EKRAN 2: RANDEVULAR & SÜREÇ TAKİBİ ----------------
    def ekran_randevular(self):
        self.ekrani_temizle()
        tum_musteriler = db.tum_musterileri_getir()

        ctk.CTkLabel(
            self.main_frame, text="Müşteri Süreç Özeti & Randevu Takvimi",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        # Üst Özet Kartları
        kart_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        kart_bar.pack(fill="x", padx=20, pady=(0, 12))

        sayaclar = {d: 0 for d in DURUM_LISTESI}
        for m in tum_musteriler:
            d = m.get('durum') or 'Aktif'
            sayaclar[d] = sayaclar.get(d, 0) + 1

        for idx, durum_adi in enumerate(["Aktif", "Yer Gösterildi", "Kapora Alındı", "Tamamlandı"]):
            k = ctk.CTkFrame(kart_bar, fg_color=DURUM_RENKLERI[durum_adi], corner_radius=8)
            k.grid(row=0, column=idx, padx=6, sticky="ew")
            ctk.CTkLabel(k, text=durum_adi.upper(), font=ctk.CTkFont(size=12, weight="bold"), text_color="#fff").pack(pady=(8, 0))
            ctk.CTkLabel(k, text=str(sayaclar.get(durum_adi, 0)), font=ctk.CTkFont(size=24, weight="bold"), text_color="#fff").pack(pady=(0, 8))
            kart_bar.grid_columnconfigure(idx, weight=1)

        # Hızlı Randevu & Durum Güncelleme Paneli
        panel = ctk.CTkFrame(self.main_frame)
        panel.pack(fill="x", padx=20, pady=6)

        self.r_musteri_map = {f"#{m['id']} - {m['isim']} {m['soyisim']} ({m['telefon'] or 'Tel Yok'})": m for m in tum_musteriler}
        secenekler = list(self.r_musteri_map.keys()) or ["Kayıtlı Müşteri Yok"]

        self.r_secim = ctk.CTkOptionMenu(panel, values=secenekler, width=280, command=self.randevu_secim_degisti)
        self.r_secim.grid(row=0, column=0, padx=6, pady=8, sticky="ew")

        self.r_durum = ctk.CTkOptionMenu(panel, values=DURUM_LISTESI, width=150)
        self.r_durum.grid(row=0, column=1, padx=6, pady=8, sticky="ew")

        self.r_tarih = ctk.CTkEntry(panel, placeholder_text="Tarih (Örn: 20.11.2026)", width=150)
        self.r_tarih.grid(row=0, column=2, padx=6, pady=8, sticky="ew")

        self.r_saat = ctk.CTkEntry(panel, placeholder_text="Saat (Örn: 14:30)", width=110)
        self.r_saat.grid(row=0, column=3, padx=6, pady=8, sticky="ew")

        self.r_not = ctk.CTkEntry(panel, placeholder_text="Randevu Yeri / İlan Notu...")
        self.r_not.grid(row=1, column=0, columnspan=3, padx=6, pady=(0, 8), sticky="ew")

        ctk.CTkButton(
            panel, text="Durumu & Randevuyu Kaydet", fg_color="#1f8b4c", hover_color="#166938",
            command=self.randevu_kaydet_aksiyon
        ).grid(row=1, column=3, padx=6, pady=(0, 8), sticky="ew")

        for c in range(4):
            panel.grid_columnconfigure(c, weight=1)

        # Randevu & Süreç Tablosu
        tablo_ust = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        tablo_ust.pack(fill="x", padx=20, pady=(12, 4))

        ctk.CTkLabel(
            tablo_ust, text="Planlanan Randevular & Aktif Süreçler",
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            tablo_ust, text="WhatsApp Randevu Hatırlat", width=200, height=28,
            fg_color="#25D366", hover_color="#1da851", text_color="black",
            font=ctk.CTkFont(weight="bold"),
            command=self.secili_randevu_whatsapp
        ).pack(side="right")

        sutunlar = [
            ("ID", 45, None, "center"),
            ("Durum", 130, None, "center"),
            ("Randevu Tarihi", 115, None, "center"),
            ("Saat", 75, None, "center"),
            ("Müşteri Ad Soyad", 160, 22, "w"),
            ("Telefon", 115, None, "center"),
            ("Aradığı Kriter", 200, 28, "w"),
            ("Randevu / Görüşme Notu", 280, 38, "w")
        ]
        self.randevu_tablo = IzgaraTablo(self.main_frame, sutunlar=sutunlar)
        self.randevu_tablo.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        self.randevu_kayitlari = {}
        for idx, m in enumerate(db.randevulu_musterileri_getir()):
            kriter = f"{m['islem_turu']} {m['emlak_tipi']} | {m['oda_sayisi']} | {m['ilce']}/{m['mahalle']}".strip(" /|")
            self.randevu_tablo.satir_ekle(m['id'], [
                m['id'],
                m.get('durum') or 'Aktif',
                m.get('randevu_tarih') or '-',
                m.get('randevu_saat') or '-',
                f"{m['isim']} {m['soyisim']}",
                m['telefon'] or '-',
                kriter,
                m.get('randevu_not') or m.get('notlar') or '-'
            ], idx, rozet_sutun=1)
            self.randevu_kayitlari[m['id']] = m

        if tum_musteriler:
            self.randevu_secim_degisti(secenekler[0])

    def randevu_secim_degisti(self, secim_metni):
        m = self.r_musteri_map.get(secim_metni)
        if not m:
            return
        self.r_durum.set(m.get('durum') or 'Aktif')
        self.r_tarih.delete(0, "end")
        self.r_tarih.insert(0, m.get('randevu_tarih') or '')
        self.r_saat.delete(0, "end")
        self.r_saat.insert(0, m.get('randevu_saat') or '')
        self.r_not.delete(0, "end")
        self.r_not.insert(0, m.get('randevu_not') or '')

    def randevu_kaydet_aksiyon(self):
        m = self.r_musteri_map.get(self.r_secim.get())
        if not m:
            messagebox.showwarning("Müşteri Yok", "Önce Müşteriler sekmesinden bir müşteri ekleyin.")
            return
        db.musteri_surec_guncelle(
            m['id'],
            self.r_durum.get(),
            self.r_tarih.get().strip(),
            self.r_saat.get().strip(),
            self.r_not.get().strip()
        )
        self.ekran_randevular()

    def secili_randevu_whatsapp(self):
        mid = self.randevu_tablo.secili_id
        if not mid or mid not in self.randevu_kayitlari:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan hatırlatma göndermek istediğiniz satıra tıklayın.")
            return
        self.whatsapp_randevu_hatirlat(self.randevu_kayitlari[mid])

    # ---------------- EKRAN 3: MÜŞTERİLER (DURUM + RANDEVU + IZGARA TABLO) ----------------
    def ekran_musteriler(self):
        self.ekrani_temizle()
        ctk.CTkLabel(
            self.main_frame, text="Yeni Müşteri Talebi & Randevu Ekle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=20, pady=(12, 6))

        form = ctk.CTkFrame(self.main_frame)
        form.pack(fill="x", padx=20, pady=4)

        self.m_isim = ctk.CTkEntry(form, placeholder_text="İsim")
        self.m_isim.grid(row=0, column=0, padx=5, pady=4, sticky="ew")

        self.m_soyisim = ctk.CTkEntry(form, placeholder_text="Soyisim")
        self.m_soyisim.grid(row=0, column=1, padx=5, pady=4, sticky="ew")

        self.m_tel = ctk.CTkEntry(form, placeholder_text="Telefon (05XX...)")
        self.m_tel.grid(row=0, column=2, padx=5, pady=4, sticky="ew")

        self.m_islem = ctk.CTkOptionMenu(form, values=["Satılık", "Kiralık"])
        self.m_islem.grid(row=0, column=3, padx=5, pady=4, sticky="ew")

        self.m_tip = ctk.CTkOptionMenu(form, values=["Daire", "Villa", "Dükkan", "Arsa", "Ofis"])
        self.m_tip.grid(row=1, column=0, padx=5, pady=4, sticky="ew")

        self.m_oda = ctk.CTkEntry(form, placeholder_text="Oda (Örn: 3+1)")
        self.m_oda.grid(row=1, column=1, padx=5, pady=4, sticky="ew")

        self.m_min_m2 = ctk.CTkEntry(form, placeholder_text="Min Net m²")
        self.m_min_m2.grid(row=1, column=2, padx=5, pady=4, sticky="ew")

        self.m_max_m2 = ctk.CTkEntry(form, placeholder_text="Max Net m²")
        self.m_max_m2.grid(row=1, column=3, padx=5, pady=4, sticky="ew")

        self.m_kat = ctk.CTkEntry(form, placeholder_text="İstenen Kat (Örn: 1, 2, Ara)")
        self.m_kat.grid(row=2, column=0, padx=5, pady=4, sticky="ew")

        self.m_min_fiyat = ctk.CTkEntry(form, placeholder_text="Min Fiyat TL")
        self.m_min_fiyat.grid(row=2, column=1, padx=5, pady=4, sticky="ew")

        self.m_max_fiyat = ctk.CTkEntry(form, placeholder_text="Max Fiyat TL")
        self.m_max_fiyat.grid(row=2, column=2, padx=5, pady=4, sticky="ew")

        self.m_il = ctk.CTkEntry(form, placeholder_text="İl (Örn: İstanbul)")
        self.m_il.grid(row=2, column=3, padx=5, pady=4, sticky="ew")

        self.m_ilce = ctk.CTkEntry(form, placeholder_text="İlçe (Örn: Bahçelievler)")
        self.m_ilce.grid(row=3, column=0, padx=5, pady=4, sticky="ew")

        self.m_mahalle = ctk.CTkEntry(form, placeholder_text="Mahalle")
        self.m_mahalle.grid(row=3, column=1, padx=5, pady=4, sticky="ew")

        self.m_kredi = ctk.CTkOptionMenu(form, values=["Kredi: Fark Etmez", "Kredi: Evet", "Kredi: Hayır"])
        self.m_kredi.grid(row=3, column=2, padx=5, pady=4, sticky="ew")

        self.m_tapu = ctk.CTkOptionMenu(form, values=["Tapu: Fark Etmez", "Kat Mülkiyetli", "Kat İrtifaklı", "Hisseli Tapu"])
        self.m_tapu.grid(row=3, column=3, padx=5, pady=4, sticky="ew")

        self.m_asansor = ctk.CTkOptionMenu(form, values=["Asansör: Fark Etmez", "Asansör: Evet"])
        self.m_asansor.grid(row=4, column=0, padx=5, pady=4, sticky="ew")

        self.m_otopark = ctk.CTkOptionMenu(form, values=["Otopark: Fark Etmez", "Otopark: Evet"])
        self.m_otopark.grid(row=4, column=1, padx=5, pady=4, sticky="ew")

        self.m_durum = ctk.CTkOptionMenu(form, values=DURUM_LISTESI)
        self.m_durum.grid(row=4, column=2, padx=5, pady=4, sticky="ew")

        self.m_randevu_tarih = ctk.CTkEntry(form, placeholder_text="Randevu Tarihi (GG.AA.YYYY)")
        self.m_randevu_tarih.grid(row=4, column=3, padx=5, pady=4, sticky="ew")

        self.m_randevu_saat = ctk.CTkEntry(form, placeholder_text="Randevu Saati (Örn: 15:00)")
        self.m_randevu_saat.grid(row=5, column=0, padx=5, pady=4, sticky="ew")

        self.m_not = ctk.CTkEntry(form, placeholder_text="Özel Notlar / Randevu Detayı...")
        self.m_not.grid(row=5, column=1, columnspan=2, padx=5, pady=4, sticky="ew")

        ctk.CTkButton(
            form, text="Müşteriyi Kaydet", fg_color="#1f8b4c", hover_color="#166938",
            command=self.musteri_kaydet_aksiyon
        ).grid(row=5, column=3, padx=5, pady=4, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        # Hızlı Durum Değiştirme & Silme Barı
        tablo_ust = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        tablo_ust.pack(fill="x", padx=20, pady=(10, 4))

        ctk.CTkLabel(
            tablo_ust, text="Kayıtlı Müşteri Talepleri",
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            tablo_ust, text="Seçili Müşteriyi Sil", width=140, height=28,
            fg_color="#c0392b", hover_color="#962d22",
            command=self.secili_musteriyi_sil
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            tablo_ust, text="Durumu Uygula", width=120, height=28,
            fg_color="#2563eb", hover_color="#1d4ed8",
            command=self.secili_musteri_durum_degistir
        ).pack(side="right", padx=(6, 0))

        self.hizli_durum_menu = ctk.CTkOptionMenu(tablo_ust, values=DURUM_LISTESI, width=145, height=28)
        self.hizli_durum_menu.pack(side="right")

        sutunlar = [
            ("ID", 45, None, "center"),
            ("Durum", 125, None, "center"),
            ("Randevu", 125, 16, "center"),
            ("Ad Soyad", 145, 20, "w"),
            ("Telefon", 115, None, "center"),
            ("İşlem", 70, None, "center"),
            ("Tip", 65, None, "center"),
            ("Oda", 60, None, "center"),
            ("Net m²", 95, None, "center"),
            ("Kat", 80, 11, "w"),
            ("Konum", 175, 24, "w"),
            ("Bütçe (TL)", 150, 22, "w"),
            ("Kredi / Tapu", 140, 20, "w"),
            ("Asansör / Otopark", 130, 18, "w"),
            ("Notlar", 140, 20, "w")
        ]
        self.musteri_tablo = IzgaraTablo(self.main_frame, sutunlar=sutunlar)
        self.musteri_tablo.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        self.musteri_harita = {}
        for idx, m in enumerate(db.tum_musterileri_getir()):
            konum = f"{m['il']} / {m['ilce']} / {m['mahalle']}".strip(" /")
            butce = f"{m['min_fiyat']:,.0f} - {m['max_fiyat']:,.0f} TL"
            m2_str = f"{int(m['min_m2'])} - {int(m['max_m2'])}"
            kredi_tapu = f"Kredi: {m.get('kredi_istegi') or '-'} | {m.get('tapu_istegi') or '-'}"
            donanim = f"Asansör: {m.get('asansor_istegi') or '-'} | Otopark: {m.get('otopark_istegi') or '-'}"
            randevu_str = f"{m.get('randevu_tarih') or ''} {m.get('randevu_saat') or ''}".strip() or "-"

            self.musteri_tablo.satir_ekle(m['id'], [
                m['id'], m.get('durum') or 'Aktif', randevu_str,
                f"{m['isim']} {m['soyisim']}", m['telefon'],
                m['islem_turu'], m['emlak_tipi'], m['oda_sayisi'],
                m2_str, m['istenen_kat'], konum, butce, kredi_tapu, donanim, m['notlar']
            ], idx, rozet_sutun=1)
            self.musteri_harita[m['id']] = m

    def secili_musteri_durum_degistir(self):
        mid = self.musteri_tablo.secili_id
        if not mid or mid not in self.musteri_harita:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan durumunu değiştirmek istediğiniz müşteriye tıklayın.")
            return
        m = self.musteri_harita[mid]
        db.musteri_surec_guncelle(
            mid,
            self.hizli_durum_menu.get(),
            m.get('randevu_tarih') or '',
            m.get('randevu_saat') or '',
            m.get('randevu_not') or ''
        )
        self.ekran_musteriler()

    def secili_musteriyi_sil(self):
        if not self.musteri_tablo.secili_id:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan silmek istediğiniz müşteri satırına tıklayın.")
            return
        db.musteri_sil(self.musteri_tablo.secili_id)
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
                'kredi_istegi': self.m_kredi.get().replace("Kredi: ", ""),
                'tapu_istegi': self.m_tapu.get().replace("Tapu: ", ""),
                'asansor_istegi': self.m_asansor.get().replace("Asansör: ", ""),
                'otopark_istegi': self.m_otopark.get().replace("Otopark: ", ""),
                'durum': self.m_durum.get(),
                'randevu_tarih': self.m_randevu_tarih.get().strip(),
                'randevu_saat': self.m_randevu_saat.get().strip(),
                'randevu_not': self.m_not.get().strip(),
                'notlar': self.m_not.get().strip()
            }
            db.musteri_ekle(veri)
            self.ekran_musteriler()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece sayı girin.")

    # ---------------- EKRAN 4: İLAN HAVUZU ----------------
    def ekran_ilanlar(self):
        self.ekrani_temizle()
        ust_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        ust_bar.pack(fill="x", padx=20, pady=(12, 6))

        ctk.CTkLabel(
            ust_bar, text="Portföy veya Sahibinden İlanı Ekle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            ust_bar, text="↻ Tabloyu Yenile", width=130, height=30,
            fg_color="#2b5b84", hover_color="#1f4363",
            command=self.ekran_ilanlar
        ).pack(side="right")

        form = ctk.CTkFrame(self.main_frame)
        form.pack(fill="x", padx=20, pady=4)

        self.i_kaynak = ctk.CTkOptionMenu(form, values=["Kendi Portföyüm", "Sahibinden.com", "Diğer Portal"])
        self.i_kaynak.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.i_baslik = ctk.CTkEntry(form, placeholder_text="İlan Başlığı")
        self.i_baslik.grid(row=0, column=1, columnspan=2, padx=5, pady=5, sticky="ew")

        self.i_url = ctk.CTkEntry(form, placeholder_text="İlan Linki (Opsiyonel)")
        self.i_url.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        self.i_islem = ctk.CTkOptionMenu(form, values=["Satılık", "Kiralık"])
        self.i_islem.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        self.i_tip = ctk.CTkOptionMenu(form, values=["Daire", "Villa", "Dükkan", "Arsa", "Ofis"])
        self.i_tip.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        self.i_oda = ctk.CTkEntry(form, placeholder_text="Oda (Örn: 3+1)")
        self.i_oda.grid(row=1, column=2, padx=5, pady=5, sticky="ew")

        self.i_m2 = ctk.CTkEntry(form, placeholder_text="Net m² (Örn: 125)")
        self.i_m2.grid(row=1, column=3, padx=5, pady=5, sticky="ew")

        self.i_kat = ctk.CTkEntry(form, placeholder_text="Bulunduğu Kat (Örn: 1)")
        self.i_kat.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

        self.i_kat_sayisi = ctk.CTkEntry(form, placeholder_text="Toplam Kat (Örn: 6)")
        self.i_kat_sayisi.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        self.i_fiyat = ctk.CTkEntry(form, placeholder_text="Fiyat TL")
        self.i_fiyat.grid(row=2, column=2, padx=5, pady=5, sticky="ew")

        self.i_tapu = ctk.CTkOptionMenu(form, values=["Kat Mülkiyetli", "Kat İrtifaklı", "Hisseli Tapu", "Müstakil Tapulu"])
        self.i_tapu.grid(row=2, column=3, padx=5, pady=5, sticky="ew")

        self.i_kredi = ctk.CTkOptionMenu(form, values=["Krediye Uygun: Evet", "Krediye Uygun: Hayır"])
        self.i_kredi.grid(row=3, column=0, padx=5, pady=5, sticky="ew")

        self.i_asansor = ctk.CTkOptionMenu(form, values=["Asansör: Var", "Asansör: Yok"])
        self.i_asansor.grid(row=3, column=1, padx=5, pady=5, sticky="ew")

        self.i_otopark = ctk.CTkOptionMenu(form, values=["Otopark: Var", "Otopark: Yok"])
        self.i_otopark.grid(row=3, column=2, padx=5, pady=5, sticky="ew")

        self.i_il = ctk.CTkEntry(form, placeholder_text="İl (Örn: İstanbul)")
        self.i_il.grid(row=3, column=3, padx=5, pady=5, sticky="ew")

        self.i_ilce = ctk.CTkEntry(form, placeholder_text="İlçe (Örn: Bahçelievler)")
        self.i_ilce.grid(row=4, column=0, padx=5, pady=5, sticky="ew")

        self.i_mahalle = ctk.CTkEntry(form, placeholder_text="Mahalle")
        self.i_mahalle.grid(row=4, column=1, padx=5, pady=5, sticky="ew")

        ctk.CTkButton(
            form, text="İlanı Kaydet ve Müşterilerle Eşleştir", fg_color="#1f8b4c", hover_color="#166938",
            command=self.ilan_kaydet_aksiyon
        ).grid(row=4, column=2, columnspan=2, padx=5, pady=5, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        tablo_ust = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        tablo_ust.pack(fill="x", padx=20, pady=(12, 4))

        ctk.CTkLabel(
            tablo_ust, text="Sistemdeki İlan Havuzu (Satıra tıklayıp seçin, tarayıcıda açmak için çift tıklayın)",
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            tablo_ust, text="Seçili İlanı Sil", width=130, height=28,
            fg_color="#c0392b", hover_color="#962d22",
            command=self.secili_ilani_sil
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            tablo_ust, text="Seçili İlanı Tarayıcıda Aç", width=170, height=28,
            command=self.secili_ilani_ac
        ).pack(side="right")

        sutunlar = [
            ("İlan No", 95, None, "center"),
            ("İlan Başlığı", 240, 32, "w"),
            ("İşlem / Tip", 95, 13, "center"),
            ("Oda", 55, None, "center"),
            ("Brüt / Net m²", 105, None, "center"),
            ("Kat (Bulunduğu / Bina)", 135, None, "center"),
            ("Tapu Durumu", 115, 15, "center"),
            ("Kredi", 65, None, "center"),
            ("Asansör", 70, None, "center"),
            ("Otopark", 70, None, "center"),
            ("Bina Yaşı / Isıtma", 135, 18, "w"),
            ("Kullanım / Kimden", 130, 18, "w"),
            ("Konum (İl / İlçe / Mah.)", 180, 24, "w"),
            ("Fiyat", 115, None, "e")
        ]
        self.ilan_tablo = IzgaraTablo(self.main_frame, sutunlar=sutunlar)
        self.ilan_tablo.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        self.ilan_urlleri = {}
        for idx, i in enumerate(db.tum_ilanlari_getir()):
            konum = f"{i['il']} / {i['ilce']} / {i['mahalle']}".strip(" /")
            m2_metin = f"{int(i.get('brut_m2') or 0)} / {int(i['m2'])} m²"
            kat_metin = f"{i.get('bulundugu_kat') or '-'} / {i.get('kat_sayisi') or '-'} Kat"
            yas_isitma = f"{i.get('bina_yasi') or '-'} | {i.get('isitma') or '-'}"
            kullanim_kimden = f"{i.get('kullanim_durumu') or '-'} | {i.get('kimden') or '-'}"

            self.ilan_tablo.satir_ekle(i['id'], [
                i.get('ilan_no') or f"#{i['id']}",
                i['baslik'],
                f"{i['islem_turu']} {i['emlak_tipi']}",
                i['oda_sayisi'],
                m2_metin,
                kat_metin,
                i.get('tapu_durumu') or "-",
                i.get('krediye_uygun') or "-",
                i.get('asansor') or "-",
                i.get('otopark') or "-",
                yas_isitma,
                kullanim_kimden,
                konum,
                f"{i['fiyat']:,.0f} TL"
            ], idx)
            self.ilan_urlleri[i['id']] = i['ilan_url']

        self.ilan_tablo.cift_tikla_callback = lambda iid: self.secili_ilani_ac()

    def secili_ilani_sil(self):
        if not self.ilan_tablo.secili_id:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan silmek istediğiniz ilan satırına tıklayın.")
            return
        db.ilan_sil(self.ilan_tablo.secili_id)
        self.ekran_ilanlar()

    def secili_ilani_ac(self):
        iid = self.ilan_tablo.secili_id
        if not iid:
            return
        url = self.ilan_urlleri.get(iid)
        if url:
            webbrowser.open(url)

    def ilan_kaydet_aksiyon(self):
        if not self.i_baslik.get().strip() or not self.i_fiyat.get().strip():
            messagebox.showwarning("Eksik Bilgi", "Lütfen İlan Başlığı ve Fiyat alanlarını doldurun.")
            return
        try:
            veri = {
                'ilan_no': '',
                'kaynak': self.i_kaynak.get(),
                'baslik': self.i_baslik.get().strip(),
                'ilan_url': self.i_url.get().strip(),
                'islem_turu': self.i_islem.get(),
                'emlak_tipi': self.i_tip.get(),
                'oda_sayisi': self.i_oda.get().strip(),
                'brut_m2': float(self.i_m2.get() or 0),
                'm2': float(self.i_m2.get() or 0),
                'bulundugu_kat': self.i_kat.get().strip(),
                'kat_sayisi': self.i_kat_sayisi.get().strip(),
                'tapu_durumu': self.i_tapu.get(),
                'krediye_uygun': self.i_kredi.get().replace("Krediye Uygun: ", ""),
                'asansor': self.i_asansor.get().replace("Asansör: ", ""),
                'otopark': self.i_otopark.get().replace("Otopark: ", ""),
                'fiyat': float(self.i_fiyat.get()),
                'il': self.i_il.get().strip(),
                'ilce': self.i_ilce.get().strip(),
                'mahalle': self.i_mahalle.get().strip()
            }
            db.ilan_ekle(veri)
            self.ekran_ilanlar()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece rakam girin.")

if __name__ == "__main__":
    app = EmlakCRMApp()
    app.mainloop()