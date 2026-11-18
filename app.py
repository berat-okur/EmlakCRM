import re
import threading
import urllib.parse
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import database as db
import api_server

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def tablo_stili_uygula():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "CRM.Treeview",
        background="#242424",
        foreground="#ffffff",
        fieldbackground="#242424",
        rowheight=32,
        borderwidth=0,
        font=("Segoe UI", 10)
    )
    style.configure(
        "CRM.Treeview.Heading",
        background="#1f538d",
        foreground="#ffffff",
        relief="flat",
        font=("Segoe UI", 10, "bold")
    )
    style.map("CRM.Treeview", background=[("selected", "#2b5b84")])
    style.map("CRM.Treeview.Heading", background=[("active", "#14375e")])

class EmlakCRMApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        db.init_db()
        threading.Thread(target=api_server.start_api, daemon=True).start()
        tablo_stili_uygula()

        self.title("Okur Emlak CRM & Otomatik Portföy Eşleştirici")
        self.geometry("1320x800")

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

    # ---------------- EKRAN 2: MÜŞTERİLER (TABLO GÖRÜNÜMÜ) ----------------
    def ekran_musteriler(self):
        self.ekrani_temizle()
        ctk.CTkLabel(
            self.main_frame, text="Yeni Müşteri Talebi Ekle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=20, pady=(15, 8))

        form = ctk.CTkFrame(self.main_frame)
        form.pack(fill="x", padx=20, pady=5)

        self.m_isim = ctk.CTkEntry(form, placeholder_text="İsim")
        self.m_isim.grid(row=0, column=0, padx=6, pady=6, sticky="ew")

        self.m_soyisim = ctk.CTkEntry(form, placeholder_text="Soyisim")
        self.m_soyisim.grid(row=0, column=1, padx=6, pady=6, sticky="ew")

        self.m_tel = ctk.CTkEntry(form, placeholder_text="Telefon (05XX...)")
        self.m_tel.grid(row=0, column=2, padx=6, pady=6, sticky="ew")

        self.m_islem = ctk.CTkOptionMenu(form, values=["Kiralık", "Satılık"])
        self.m_islem.grid(row=0, column=3, padx=6, pady=6, sticky="ew")

        self.m_tip = ctk.CTkOptionMenu(form, values=["Daire", "Villa", "Dükkan", "Arsa", "Ofis"])
        self.m_tip.grid(row=1, column=0, padx=6, pady=6, sticky="ew")

        self.m_oda = ctk.CTkEntry(form, placeholder_text="Oda (Örn: 3+1)")
        self.m_oda.grid(row=1, column=1, padx=6, pady=6, sticky="ew")

        self.m_min_m2 = ctk.CTkEntry(form, placeholder_text="Min m²")
        self.m_min_m2.grid(row=1, column=2, padx=6, pady=6, sticky="ew")

        self.m_max_m2 = ctk.CTkEntry(form, placeholder_text="Max m²")
        self.m_max_m2.grid(row=1, column=3, padx=6, pady=6, sticky="ew")

        self.m_kat = ctk.CTkEntry(form, placeholder_text="İstenen Kat")
        self.m_kat.grid(row=2, column=0, padx=6, pady=6, sticky="ew")

        self.m_min_fiyat = ctk.CTkEntry(form, placeholder_text="Min Fiyat TL")
        self.m_min_fiyat.grid(row=2, column=1, padx=6, pady=6, sticky="ew")

        self.m_max_fiyat = ctk.CTkEntry(form, placeholder_text="Max Fiyat TL")
        self.m_max_fiyat.grid(row=2, column=2, padx=6, pady=6, sticky="ew")

        self.m_il = ctk.CTkEntry(form, placeholder_text="İl (Örn: İstanbul)")
        self.m_il.grid(row=2, column=3, padx=6, pady=6, sticky="ew")

        self.m_ilce = ctk.CTkEntry(form, placeholder_text="İlçe (Örn: Güngören)")
        self.m_ilce.grid(row=3, column=0, padx=6, pady=6, sticky="ew")

        self.m_mahalle = ctk.CTkEntry(form, placeholder_text="Mahalle")
        self.m_mahalle.grid(row=3, column=1, padx=6, pady=6, sticky="ew")

        self.m_not = ctk.CTkEntry(form, placeholder_text="Özel Notlar...")
        self.m_not.grid(row=3, column=2, padx=6, pady=6, sticky="ew")

        ctk.CTkButton(
            form, text="Müşteriyi Kaydet", fg_color="#1f8b4c", hover_color="#166938",
            command=self.musteri_kaydet_aksiyon
        ).grid(row=3, column=3, padx=6, pady=6, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        tablo_ust = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        tablo_ust.pack(fill="x", padx=20, pady=(15, 5))

        ctk.CTkLabel(
            tablo_ust, text="Kayıtlı Müşteri Talepleri",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            tablo_ust, text="Seçili Müşteriyi Sil", width=150, height=28,
            fg_color="#c0392b", hover_color="#962d22",
            command=self.secili_musteriyi_sil
        ).pack(side="right")

        tablo_cerceve = ctk.CTkFrame(self.main_frame)
        tablo_cerceve.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        sutunlar = ("id", "ad_soyad", "telefon", "islem", "tip", "oda", "m2_aralik", "kat", "konum", "butce")
        self.musteri_tree = ttk.Treeview(tablo_cerceve, columns=sutunlar, show="headings", style="CRM.Treeview")

        basliklar = {
            "id": ("ID", 45),
            "ad_soyad": ("Ad Soyad", 150),
            "telefon": ("Telefon", 115),
            "islem": ("İşlem", 75),
            "tip": ("Tip", 75),
            "oda": ("Oda", 65),
            "m2_aralik": ("m² Aralığı", 95),
            "kat": ("Kat", 90),
            "konum": ("İl / İlçe / Mahalle", 190),
            "butce": ("Bütçe (TL)", 170)
        }
        for col, (text, width) in basliklar.items():
            self.musteri_tree.heading(col, text=text)
            self.musteri_tree.column(col, width=width, anchor="center" if col in ("id", "islem", "tip", "oda") else "w")

        scrollbar = ttk.Scrollbar(tablo_cerceve, orient="vertical", command=self.musteri_tree.yview)
        self.musteri_tree.configure(yscrollcommand=scrollbar.set)
        self.musteri_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for m in db.tum_musterileri_getir():
            konum = f"{m['il']} / {m['ilce']} / {m['mahalle']}".strip(" /")
            butce = f"{m['min_fiyat']:,.0f} - {m['max_fiyat']:,.0f} TL"
            m2_str = f"{int(m['min_m2'])} - {int(m['max_m2'])} m²"
            self.musteri_tree.insert("", "end", values=(
                m['id'], f"{m['isim']} {m['soyisim']}", m['telefon'],
                m['islem_turu'], m['emlak_tipi'], m['oda_sayisi'],
                m2_str, m['istenen_kat'], konum, butce
            ))

    def secili_musteriyi_sil(self):
        secili = self.musteri_tree.selection()
        if not secili:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan silmek istediğiniz müşteriyi seçin.")
            return
        mid = self.musteri_tree.item(secili[0])['values'][0]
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
            self.ekran_musteriler()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece sayı girin.")

    # ---------------- EKRAN 3: İLAN HAVUZU (TABLO GÖRÜNÜMÜ) ----------------
    def ekran_ilanlar(self):
        self.ekrani_temizle()
        ust_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        ust_bar.pack(fill="x", padx=20, pady=(15, 8))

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
        form.pack(fill="x", padx=20, pady=5)

        self.i_kaynak = ctk.CTkOptionMenu(form, values=["Kendi Portföyüm", "Sahibinden.com", "Diğer Portal"])
        self.i_kaynak.grid(row=0, column=0, padx=6, pady=6, sticky="ew")

        self.i_baslik = ctk.CTkEntry(form, placeholder_text="İlan Başlığı")
        self.i_baslik.grid(row=0, column=1, columnspan=2, padx=6, pady=6, sticky="ew")

        self.i_url = ctk.CTkEntry(form, placeholder_text="İlan Linki (Opsiyonel)")
        self.i_url.grid(row=0, column=3, padx=6, pady=6, sticky="ew")

        self.i_islem = ctk.CTkOptionMenu(form, values=["Satılık", "Kiralık"])
        self.i_islem.grid(row=1, column=0, padx=6, pady=6, sticky="ew")

        self.i_tip = ctk.CTkOptionMenu(form, values=["Daire", "Villa", "Dükkan", "Arsa", "Ofis"])
        self.i_tip.grid(row=1, column=1, padx=6, pady=6, sticky="ew")

        self.i_oda = ctk.CTkEntry(form, placeholder_text="Oda (Örn: 3+1)")
        self.i_oda.grid(row=1, column=2, padx=6, pady=6, sticky="ew")

        self.i_m2 = ctk.CTkEntry(form, placeholder_text="Net m² (Örn: 110)")
        self.i_m2.grid(row=1, column=3, padx=6, pady=6, sticky="ew")

        self.i_kat = ctk.CTkEntry(form, placeholder_text="Bulunduğu Kat")
        self.i_kat.grid(row=2, column=0, padx=6, pady=6, sticky="ew")

        self.i_fiyat = ctk.CTkEntry(form, placeholder_text="Fiyat TL")
        self.i_fiyat.grid(row=2, column=1, padx=6, pady=6, sticky="ew")

        self.i_il = ctk.CTkEntry(form, placeholder_text="İl (Örn: İstanbul)")
        self.i_il.grid(row=2, column=2, padx=6, pady=6, sticky="ew")

        self.i_ilce = ctk.CTkEntry(form, placeholder_text="İlçe (Örn: Güngören)")
        self.i_ilce.grid(row=2, column=3, padx=6, pady=6, sticky="ew")

        self.i_mahalle = ctk.CTkEntry(form, placeholder_text="Mahalle")
        self.i_mahalle.grid(row=3, column=0, columnspan=2, padx=6, pady=6, sticky="ew")

        ctk.CTkButton(
            form, text="İlanı Kaydet ve Müşterilerle Eşleştir", fg_color="#1f8b4c", hover_color="#166938",
            command=self.ilan_kaydet_aksiyon
        ).grid(row=3, column=2, columnspan=2, padx=6, pady=6, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        tablo_ust = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        tablo_ust.pack(fill="x", padx=20, pady=(15, 5))

        ctk.CTkLabel(
            tablo_ust, text="Sistemdeki İlan Havuzu (Linki açmak için satıra çift tıklayın)",
            font=ctk.CTkFont(size=16, weight="bold")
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

        tablo_cerceve = ctk.CTkFrame(self.main_frame)
        tablo_cerceve.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        sutunlar = ("id", "kaynak", "baslik", "islem", "tip", "oda", "m2", "kat", "konum", "fiyat")
        self.ilan_tree = ttk.Treeview(tablo_cerceve, columns=sutunlar, show="headings", style="CRM.Treeview")

        basliklar = {
            "id": ("ID", 40),
            "kaynak": ("Kaynak", 130),
            "baslik": ("İlan Başlığı", 260),
            "islem": ("İşlem", 65),
            "tip": ("Tip", 65),
            "oda": ("Oda", 55),
            "m2": ("m²", 60),
            "kat": ("Kat", 95),
            "konum": ("İl / İlçe / Mahalle", 180),
            "fiyat": ("Fiyat", 115)
        }
        for col, (text, width) in basliklar.items():
            self.ilan_tree.heading(col, text=text)
            self.ilan_tree.column(col, width=width, anchor="center" if col in ("id", "islem", "tip", "oda", "m2") else "w")

        scrollbar = ttk.Scrollbar(tablo_cerceve, orient="vertical", command=self.ilan_tree.yview)
        self.ilan_tree.configure(yscrollcommand=scrollbar.set)
        self.ilan_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.ilan_urlleri = {}
        for i in db.tum_ilanlari_getir():
            konum = f"{i['il']} / {i['ilce']} / {i['mahalle']}".strip(" /")
            self.ilan_tree.insert("", "end", values=(
                i['id'], i['kaynak'], i['baslik'],
                i['islem_turu'], i['emlak_tipi'], i['oda_sayisi'],
                f"{int(i['m2'])} m²", i['kat'], konum, f"{i['fiyat']:,.0f} TL"
            ))
            self.ilan_urlleri[str(i['id'])] = i['ilan_url']

        self.ilan_tree.bind("<Double-1>", lambda e: self.secili_ilani_ac())

    def secili_ilani_sil(self):
        secili = self.ilan_tree.selection()
        if not secili:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan silmek istediğiniz ilanı seçin.")
            return
        iid = self.ilan_tree.item(secili[0])['values'][0]
        db.ilan_sil(iid)
        self.ekran_ilanlar()

    def secili_ilani_ac(self):
        secili = self.ilan_tree.selection()
        if not secili:
            return
        iid = str(self.ilan_tree.item(secili[0])['values'][0])
        url = self.ilan_urlleri.get(iid)
        if url:
            webbrowser.open(url)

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
            self.ekran_ilanlar()
        except ValueError:
            messagebox.showerror("Hata", "Lütfen m² ve Fiyat alanlarına sadece rakam girin.")

if __name__ == "__main__":
    app = EmlakCRMApp()
    app.mainloop()
