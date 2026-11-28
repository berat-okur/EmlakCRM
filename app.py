# -*- coding: utf-8 -*-
import os
import re
import webbrowser
import urllib.parse
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image, ImageTk

import database as db
from config import (
    SABIT_IL, ILCE_MAHALLELERI, ISLEM_TURLERI, EMLAK_TIPLERI,
    ODA_SECENEKLERI, KAT_SECENEKLERI, BINA_YASI_BAREMLERI, DURUM_LISTESI
)
from ui_components import IzgaraTablo, CokluSecimButonu, WhatsAppTaslakPenceresi

try:
    import api_server
except ImportError:
    api_server = None


class EmlakCRMApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Okur Emlak CRM — Portföy & Müşteri Yönetim Sistemi")
        self.geometry("1420x840")
        self.minsize(1180, 720)

        db.init_db()
        if api_server and hasattr(api_server, "baslat_arka_plan"):
            try:
                api_server.baslat_arka_plan()
            except Exception:
                pass

        self._ikon_ayarla()

        self.sayfalar = {}
        self.aktif_sayfa = None

        # Sol Menü
        self.sidebar = ctk.CTkFrame(self, width=230, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self._logo_ekle()

        ctk.CTkLabel(
            self.sidebar, text="OKUR EMLAK CRM",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(6, 2))

        ctk.CTkLabel(
            self.sidebar, text="İstanbul • Güngören / Bağcılar / Bahçelievler",
            font=ctk.CTkFont(size=11), text_color="gray", wraplength=200
        ).pack(pady=(0, 18))

        menu_butonlari = [
            ("🎯  Akıllı Eşleşmeler", self.ekran_eslesmeler),
            ("📅  Randevular & Süreç", self.ekran_randevular),
            ("👥  Müşteriler & Talep", self.ekran_musteriler),
            ("🏠  Portföy & İlanlar", self.ekran_ilanlar),
        ]
        for metin, komut in menu_butonlari:
            ctk.CTkButton(
                self.sidebar, text=metin, anchor="w", height=40,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color="transparent", hover_color="#1f6aa5",
                command=komut
            ).pack(fill="x", padx=14, pady=5)

        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.pack_propagate(False)
        self.main_frame.pack(side="right", fill="both", expand=True)

        self.ekran_eslesmeler()

    def _ikon_ayarla(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        ico_yolu = os.path.join(base_dir, "okur_emlak_crm.ico")
        jpg_yolu = os.path.join(base_dir, "logo.jpg")
        try:
            if os.name == "nt" and os.path.exists(ico_yolu):
                self.iconbitmap(ico_yolu)
            elif os.path.exists(jpg_yolu):
                img = Image.open(jpg_yolu)
                self._icon_photo = ImageTk.PhotoImage(img)
                self.iconphoto(True, self._icon_photo)
        except Exception:
            pass

    def _logo_ekle(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        jpg_yolu = os.path.join(base_dir, "logo.jpg")
        if os.path.exists(jpg_yolu):
            try:
                img = Image.open(jpg_yolu)
                self.logo_img = ctk.CTkImage(light_image=img, dark_image=img, size=(96, 96))
                ctk.CTkLabel(self.sidebar, image=self.logo_img, text="").pack(pady=(20, 6))
            except Exception:
                pass

    def ekrani_temizle(self):
        for child in self.main_frame.winfo_children():
            if child not in self.sayfalar.values():
                child.destroy()
            else:
                child.pack_forget()

    def whatsapp_gonder(self, musteri, ilan, puan):
        WhatsAppTaslakPenceresi(self, musteri, ilan, puan)

    def whatsapp_randevu_hatirlat(self, musteri):
        tel = re.sub(r'\D', '', musteri.get('telefon') or '')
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
        ust_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        ust_bar.pack(fill="x", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            ust_bar, text="Otomatik Müşteri - İlan Eşleşmeleri",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            ust_bar, text="🔄 Eşleştir",
            command=self.ekran_eslesmeler,
            fg_color="#1f6aa5", hover_color="#144870",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=34, width=130
        ).pack(side="right")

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
        ).pack(anchor="w", padx=20, pady=(18, 10))

        ozet_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        ozet_bar.pack(fill="x", padx=20, pady=6)

        for durum in DURUM_LISTESI:
            sayi = sum(1 for m in tum_musteriler if (m.get('durum') or 'Aktif') == durum)
            kutu = ctk.CTkFrame(ozet_bar)
            kutu.pack(side="left", fill="x", expand=True, padx=4)
            ctk.CTkLabel(kutu, text=durum, font=ctk.CTkFont(size=12), text_color="gray").pack(pady=(8, 2))
            ctk.CTkLabel(kutu, text=str(sayi), font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(0, 8))

        form = ctk.CTkFrame(self.main_frame)
        form.pack(fill="x", padx=20, pady=10)

        self.randevu_musteri_harita = {
            f"#{m['id']} - {m['isim']} {m['soyisim']} ({m['telefon'] or 'Tel Yok'})": m
            for m in tum_musteriler
        }
        secenekler = list(self.randevu_musteri_harita.keys()) or ["Kayıtlı Müşteri Yok"]

        self.r_musteri_menu = ctk.CTkOptionMenu(
            form, values=secenekler, command=self.randevu_secim_degisti
        )
        self.r_musteri_menu.grid(row=0, column=0, columnspan=2, padx=6, pady=8, sticky="ew")

        self.r_durum = ctk.CTkOptionMenu(form, values=DURUM_LISTESI)
        self.r_durum.grid(row=0, column=2, padx=6, pady=8, sticky="ew")

        self.r_tarih = ctk.CTkEntry(form, placeholder_text="Randevu Tarihi (GG.AA.YYYY)")
        self.r_tarih.grid(row=0, column=3, padx=6, pady=8, sticky="ew")

        self.r_saat = ctk.CTkEntry(form, placeholder_text="Saat (Örn: 14:30)")
        self.r_saat.grid(row=1, column=0, padx=6, pady=8, sticky="ew")

        self.r_not = ctk.CTkEntry(form, placeholder_text="Yer Gösterimi / Randevu Notu...")
        self.r_not.grid(row=1, column=1, columnspan=2, padx=6, pady=8, sticky="ew")

        ctk.CTkButton(
            form, text="Süreci & Randevuyu Kaydet", fg_color="#1f8b4c", hover_color="#166938",
            font=ctk.CTkFont(weight="bold"),
            command=self.randevu_kaydet_aksiyon
        ).grid(row=1, column=3, padx=6, pady=8, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        if tum_musteriler:
            self.randevu_secim_degisti(secenekler[0])

        ust_liste = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        ust_liste.pack(fill="x", padx=20, pady=(10, 4))

        ctk.CTkLabel(
            ust_liste, text="Planlanmış Randevular & Aktif Süreçler",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            ust_liste, text="Seçili Müşteriye WhatsApp Hatırlatma",
            fg_color="#25D366", hover_color="#1da851", text_color="black",
            font=ctk.CTkFont(weight="bold"), height=30,
            command=self.secili_randevu_whatsapp
        ).pack(side="right")

        sutunlar = [
            ("ID", 50, None, "center"),
            ("Durum", 130, None, "center"),
            ("Tarih", 110, None, "center"),
            ("Saat", 80, None, "center"),
            ("Müşteri", 180, 24, "w"),
            ("Telefon", 130, None, "center"),
            ("Talep Özeti", 240, 32, "w"),
            ("Randevu Notu", 280, 40, "w")
        ]
        self.randevu_tablo = IzgaraTablo(self.main_frame, sutunlar=sutunlar)
        self.randevu_tablo.pack(fill="both", expand=True, padx=20, pady=(0, 14))

        self.randevu_kayitlari = {}
        for idx, m in enumerate(db.randevulu_musterileri_getir()):
            talep = f"{m['islem_turu']} {m['emlak_tipi']} | {m['ilce']} | {m['max_fiyat']:,.0f} TL"
            self.randevu_tablo.satir_ekle(m['id'], [
                m['id'], m.get('durum') or 'Aktif',
                m.get('randevu_tarih') or '-', m.get('randevu_saat') or '-',
                f"{m['isim']} {m['soyisim']}", m.get('telefon') or '-',
                talep, m.get('randevu_not') or '-'
            ], idx)
            self.randevu_kayitlari[m['id']] = m

    def randevu_secim_degisti(self, secim_metni):
        m = self.randevu_musteri_harita.get(secim_metni)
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
        m = self.randevu_musteri_harita.get(self.r_musteri_menu.get())
        if not m:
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
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan bir randevu satırı seçin.")
            return
        self.whatsapp_randevu_hatirlat(self.randevu_kayitlari[mid])

    # ---------------- EKRAN 3: MÜŞTERİLER ----------------
    def ekran_musteriler(self):
        self.ekrani_temizle()
        if "musteriler" in self.sayfalar:
            self.sayfalar["musteriler"].pack(fill="both", expand=True)
            self._musteri_tablosunu_doldur()
            self.update_idletasks()
            return

        sayfa = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.sayfalar["musteriler"] = sayfa

        ctk.CTkLabel(
            sayfa, text="Yeni Müşteri Talebi & Randevu Ekle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=20, pady=(12, 6))

        form = ctk.CTkFrame(sayfa)
        form.pack(fill="x", padx=20, pady=4)

        self.m_isim = ctk.CTkEntry(form, placeholder_text="İsim")
        self.m_isim.grid(row=0, column=0, padx=5, pady=4, sticky="ew")

        self.m_soyisim = ctk.CTkEntry(form, placeholder_text="Soyisim")
        self.m_soyisim.grid(row=0, column=1, padx=5, pady=4, sticky="ew")

        self.m_tel = ctk.CTkEntry(form, placeholder_text="Telefon (05XX...)")
        self.m_tel.grid(row=0, column=2, padx=5, pady=4, sticky="ew")

        self.m_islem = ctk.CTkOptionMenu(form, values=ISLEM_TURLERI)
        self.m_islem.grid(row=0, column=3, padx=5, pady=4, sticky="ew")

        self.m_tip = ctk.CTkOptionMenu(form, values=EMLAK_TIPLERI)
        self.m_tip.grid(row=1, column=0, padx=5, pady=4, sticky="ew")

        self.m_oda_btn = CokluSecimButonu(form, "Oda", ODA_SECENEKLERI)
        self.m_oda_btn.grid(row=1, column=1, padx=5, pady=4, sticky="ew")

        self.m_min_m2 = ctk.CTkEntry(form, placeholder_text="Min Net m²")
        self.m_min_m2.grid(row=1, column=2, padx=5, pady=4, sticky="ew")

        self.m_max_m2 = ctk.CTkEntry(form, placeholder_text="Max Net m²")
        self.m_max_m2.grid(row=1, column=3, padx=5, pady=4, sticky="ew")

        self.m_kat_btn = CokluSecimButonu(form, "Kat", KAT_SECENEKLERI)
        self.m_kat_btn.grid(row=2, column=0, padx=5, pady=4, sticky="ew")

        self.m_yas_btn = CokluSecimButonu(form, "Bina Yaşı", BINA_YASI_BAREMLERI)
        self.m_yas_btn.grid(row=2, column=1, padx=5, pady=4, sticky="ew")

        self.m_min_fiyat = ctk.CTkEntry(form, placeholder_text="Min Fiyat TL (Örn: 3000000)")
        self.m_min_fiyat.grid(row=2, column=2, padx=5, pady=4, sticky="ew")

        self.m_max_fiyat = ctk.CTkEntry(form, placeholder_text="Max Fiyat TL (Örn: 4500000)")
        self.m_max_fiyat.grid(row=2, column=3, padx=5, pady=4, sticky="ew")

        self.m_il = ctk.CTkOptionMenu(form, values=[SABIT_IL])
        self.m_il.grid(row=3, column=0, padx=5, pady=4, sticky="ew")

        def musteri_ilce_degisti(secilen_ilce):
            self.m_mahalle_btn.secenekleri_guncelle(ILCE_MAHALLELERI.get(secilen_ilce, []))

        self.m_ilce = ctk.CTkOptionMenu(
            form,
            values=list(ILCE_MAHALLELERI.keys()),
            command=musteri_ilce_degisti
        )
        self.m_ilce.grid(row=3, column=1, padx=5, pady=4, sticky="ew")

        self.m_mahalle_btn = CokluSecimButonu(form, "Mahalle", ILCE_MAHALLELERI["Güngören"])
        self.m_mahalle_btn.grid(row=3, column=2, padx=5, pady=4, sticky="ew")

        self.m_kredi = ctk.CTkOptionMenu(form, values=["Kredi: Fark Etmez", "Kredi: Evet", "Kredi: Hayır"])
        self.m_kredi.grid(row=3, column=3, padx=5, pady=4, sticky="ew")

        self.m_tapu = ctk.CTkOptionMenu(form, values=["Tapu: Fark Etmez", "Kat Mülkiyetli", "Kat İrtifaklı", "Hisseli Tapu"])
        self.m_tapu.grid(row=4, column=0, padx=5, pady=4, sticky="ew")

        self.m_asansor = ctk.CTkOptionMenu(form, values=["Asansör: Fark Etmez", "Asansör: Evet"])
        self.m_asansor.grid(row=4, column=1, padx=5, pady=4, sticky="ew")

        self.m_otopark = ctk.CTkOptionMenu(form, values=["Otopark: Fark Etmez", "Otopark: Evet"])
        self.m_otopark.grid(row=4, column=2, padx=5, pady=4, sticky="ew")

        self.m_durum = ctk.CTkOptionMenu(form, values=DURUM_LISTESI)
        self.m_durum.grid(row=4, column=3, padx=5, pady=4, sticky="ew")

        self.m_randevu_tarih = ctk.CTkEntry(form, placeholder_text="Randevu Tarihi (GG.AA.YYYY)")
        self.m_randevu_tarih.grid(row=5, column=0, padx=5, pady=4, sticky="ew")

        self.m_randevu_saat = ctk.CTkEntry(form, placeholder_text="Randevu Saati (Örn: 15:00)")
        self.m_randevu_saat.grid(row=5, column=1, padx=5, pady=4, sticky="ew")

        self.m_not = ctk.CTkEntry(form, placeholder_text="Özel Notlar / Randevu Detayı...")
        self.m_not.grid(row=5, column=2, padx=5, pady=4, sticky="ew")

        ctk.CTkButton(
            form, text="Müşteriyi Kaydet", fg_color="#1f8b4c", hover_color="#166938",
            font=ctk.CTkFont(weight="bold"),
            command=self.musteri_kaydet_aksiyon
        ).grid(row=5, column=3, padx=5, pady=4, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        tablo_ust = ctk.CTkFrame(sayfa, fg_color="transparent")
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
            ("Durum", 120, None, "center"),
            ("Randevu", 120, 16, "center"),
            ("Ad Soyad", 140, 20, "w"),
            ("Telefon", 110, None, "center"),
            ("İşlem", 65, None, "center"),
            ("Tip", 65, None, "center"),
            ("Oda Seçenekleri", 105, 16, "w"),
            ("Net m²", 90, None, "center"),
            ("Kat Tercihi", 105, 16, "w"),
            ("Bina Yaşı", 95, 14, "w"),
            ("Konum (İstanbul)", 190, 26, "w"),
            ("Bütçe (TL)", 150, 22, "w"),
            ("Kredi / Tapu", 135, 20, "w"),
            ("Notlar", 135, 20, "w")
        ]
        self.musteri_tablo = IzgaraTablo(sayfa, sutunlar=sutunlar)
        self.musteri_tablo.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        self._musteri_tablosunu_doldur()
        sayfa.pack(fill="both", expand=True)
        self.update_idletasks()

    def _musteri_tablosunu_doldur(self):
        self.musteri_tablo.tree.delete(*self.musteri_tablo.tree.get_children())
        self.musteri_harita = {}
        for idx, m in enumerate(db.tum_musterileri_getir()):
            konum = f"{SABIT_IL} / {m['ilce']} / {m['mahalle'] or 'Tüm Mahalleler'}".strip(" /")
            butce = f"{m['min_fiyat']:,.0f} - {m['max_fiyat']:,.0f} TL"
            m2_str = f"{int(m['min_m2'])} - {int(m['max_m2'])}"
            kredi_tapu = f"Kredi: {m.get('kredi_istegi') or '-'} | {m.get('tapu_istegi') or '-'}"
            randevu_str = f"{m.get('randevu_tarih') or ''} {m.get('randevu_saat') or ''}".strip() or "-"

            self.musteri_tablo.satir_ekle(m['id'], [
                m['id'], m.get('durum') or 'Aktif', randevu_str,
                f"{m['isim']} {m['soyisim']}", m['telefon'],
                m['islem_turu'], m['emlak_tipi'], m['oda_sayisi'] or "Tümü",
                m2_str, m['istenen_kat'] or "Tümü", m.get('bina_yasi_istegi') or "Tümü",
                konum, butce, kredi_tapu, m['notlar']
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
        self._musteri_tablosunu_doldur()

    def secili_musteriyi_sil(self):
        if not self.musteri_tablo.secili_id:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan silmek istediğiniz müşteri satırına tıklayın.")
            return
        db.musteri_sil(self.musteri_tablo.secili_id)
        self._musteri_tablosunu_doldur()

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
                'oda_sayisi': self.m_oda_btn.get(),
                'min_m2': float(self.m_min_m2.get() or 0),
                'max_m2': float(self.m_max_m2.get() or 999999),
                'istenen_kat': self.m_kat_btn.get(),
                'bina_yasi_istegi': self.m_yas_btn.get(),
                'min_fiyat': float(self.m_min_fiyat.get() or 0),
                'max_fiyat': float(self.m_max_fiyat.get() or 999999999),
                'il': SABIT_IL,
                'ilce': self.m_ilce.get(),
                'mahalle': self.m_mahalle_btn.get(),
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
            self._musteri_tablosunu_doldur()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece sayı girin.")

    # ---------------- EKRAN 4: İLAN HAVUZU ----------------
    def ekran_ilanlar(self):
        self.ekrani_temizle()
        if "ilanlar" in self.sayfalar:
            self.sayfalar["ilanlar"].pack(fill="both", expand=True)
            self._ilan_tablosunu_doldur()
            self.update_idletasks()
            return

        sayfa = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.sayfalar["ilanlar"] = sayfa

        ust_bar = ctk.CTkFrame(sayfa, fg_color="transparent")
        ust_bar.pack(fill="x", padx=20, pady=(12, 6))

        ctk.CTkLabel(
            ust_bar, text="Portföy veya Sahibinden İlanı Ekle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            ust_bar, text="↻ Tabloyu Yenile", width=130, height=30,
            fg_color="#2b5b84", hover_color="#1f4363",
            command=self._ilan_tablosunu_doldur
        ).pack(side="right")

        form = ctk.CTkFrame(sayfa)
        form.pack(fill="x", padx=20, pady=4)

        self.i_kaynak = ctk.CTkOptionMenu(form, values=["Kendi Portföyüm", "Sahibinden.com", "Diğer Portal"])
        self.i_kaynak.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.i_baslik = ctk.CTkEntry(form, placeholder_text="İlan Başlığı")
        self.i_baslik.grid(row=0, column=1, columnspan=2, padx=5, pady=5, sticky="ew")

        self.i_url = ctk.CTkEntry(form, placeholder_text="İlan Linki (Opsiyonel)")
        self.i_url.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        self.i_islem = ctk.CTkOptionMenu(form, values=ISLEM_TURLERI)
        self.i_islem.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        self.i_tip = ctk.CTkOptionMenu(form, values=EMLAK_TIPLERI)
        self.i_tip.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        self.i_oda = ctk.CTkOptionMenu(form, values=ODA_SECENEKLERI)
        self.i_oda.set("3+1")
        self.i_oda.grid(row=1, column=2, padx=5, pady=5, sticky="ew")

        self.i_m2 = ctk.CTkEntry(form, placeholder_text="Net m² (Örn: 125)")
        self.i_m2.grid(row=1, column=3, padx=5, pady=5, sticky="ew")

        self.i_kat = ctk.CTkEntry(form, placeholder_text="Bulunduğu Kat (Örn: 2 veya Giriş)")
        self.i_kat.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

        self.i_kat_sayisi = ctk.CTkEntry(form, placeholder_text="Toplam Kat (Örn: 5)")
        self.i_kat_sayisi.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        self.i_bina_yasi = ctk.CTkOptionMenu(form, values=[f"Bina Yaşı: {y}" for y in BINA_YASI_BAREMLERI])
        self.i_bina_yasi.grid(row=2, column=2, padx=5, pady=5, sticky="ew")

        self.i_fiyat = ctk.CTkEntry(form, placeholder_text="Fiyat TL")
        self.i_fiyat.grid(row=2, column=3, padx=5, pady=5, sticky="ew")

        self.i_tapu = ctk.CTkOptionMenu(form, values=["Kat Mülkiyetli", "Kat İrtifaklı", "Hisseli Tapu", "Müstakil Tapulu"])
        self.i_tapu.grid(row=3, column=0, padx=5, pady=5, sticky="ew")

        self.i_kredi = ctk.CTkOptionMenu(form, values=["Krediye Uygun: Evet", "Krediye Uygun: Hayır"])
        self.i_kredi.grid(row=3, column=1, padx=5, pady=5, sticky="ew")

        self.i_asansor = ctk.CTkOptionMenu(form, values=["Asansör: Var", "Asansör: Yok"])
        self.i_asansor.grid(row=3, column=2, padx=5, pady=5, sticky="ew")

        self.i_otopark = ctk.CTkOptionMenu(form, values=["Otopark: Var", "Otopark: Yok"])
        self.i_otopark.grid(row=3, column=3, padx=5, pady=5, sticky="ew")

        self.i_il = ctk.CTkOptionMenu(form, values=[SABIT_IL])
        self.i_il.grid(row=4, column=0, padx=5, pady=5, sticky="ew")

        def ilan_ilce_degisti(secilen_ilce):
            self.i_mahalle.configure(values=ILCE_MAHALLELERI.get(secilen_ilce, []))
            self.i_mahalle.set(ILCE_MAHALLELERI.get(secilen_ilce, [""])[0])

        self.i_ilce = ctk.CTkOptionMenu(
            form,
            values=list(ILCE_MAHALLELERI.keys()),
            command=ilan_ilce_degisti
        )
        self.i_ilce.grid(row=4, column=1, padx=5, pady=5, sticky="ew")

        self.i_mahalle = ctk.CTkOptionMenu(form, values=ILCE_MAHALLELERI["Güngören"])
        self.i_mahalle.grid(row=4, column=2, padx=5, pady=5, sticky="ew")

        ctk.CTkButton(
            form, text="İlanı Kaydet", fg_color="#1f8b4c", hover_color="#166938",
            font=ctk.CTkFont(weight="bold"),
            command=self.ilan_kaydet_aksiyon
        ).grid(row=4, column=3, padx=5, pady=5, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        tablo_ust = ctk.CTkFrame(sayfa, fg_color="transparent")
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
            ("Konum (İstanbul / İlçe / Mah.)", 190, 26, "w"),
            ("Fiyat", 115, None, "e")
        ]
        self.ilan_tablo = IzgaraTablo(sayfa, sutunlar=sutunlar)
        self.ilan_tablo.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        self._ilan_tablosunu_doldur()
        sayfa.pack(fill="both", expand=True)
        self.update_idletasks()

    def _ilan_tablosunu_doldur(self):
        self.ilan_tablo.tree.delete(*self.ilan_tablo.tree.get_children())
        self.ilan_urlleri = {}
        for idx, i in enumerate(db.tum_ilanlari_getir()):
            konum = f"{SABIT_IL} / {i['ilce']} / {i['mahalle']}".strip(" /")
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
        self._ilan_tablosunu_doldur()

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
                'oda_sayisi': self.i_oda.get(),
                'brut_m2': float(self.i_m2.get() or 0),
                'm2': float(self.i_m2.get() or 0),
                'bulundugu_kat': self.i_kat.get().strip(),
                'kat_sayisi': self.i_kat_sayisi.get().strip(),
                'bina_yasi': self.i_bina_yasi.get().replace("Bina Yaşı: ", ""),
                'tapu_durumu': self.i_tapu.get(),
                'krediye_uygun': self.i_kredi.get().replace("Krediye Uygun: ", ""),
                'asansor': self.i_asansor.get().replace("Asansör: ", ""),
                'otopark': self.i_otopark.get().replace("Otopark: ", ""),
                'fiyat': float(self.i_fiyat.get()),
                'il': SABIT_IL,
                'ilce': self.i_ilce.get(),
                'mahalle': self.i_mahalle.get()
            }
            db.ilan_ekle(veri)
            self._ilan_tablosunu_doldur()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece rakam girin.")


if __name__ == "__main__":
    app = EmlakCRMApp()
    app.mainloop()