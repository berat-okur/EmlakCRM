# -*- coding: utf-8 -*-
import re
import webbrowser
import urllib.parse
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
from config import whatsapp_portfoy_taslagi_olustur


class IzgaraTablo(ctk.CTkFrame):
    def __init__(self, master, sutunlar, **kwargs):
        super().__init__(master, fg_color="#1e222a", **kwargs)
        self.secili_id = None
        self.cift_tikla_callback = None

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "CRM.Treeview",
            background="#1e222a",
            foreground="#e6edf3",
            fieldbackground="#1e222a",
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10)
        )
        style.configure(
            "CRM.Treeview.Heading",
            background="#2b313c",
            foreground="#ffffff",
            relief="flat",
            font=("Segoe UI", 10, "bold")
        )
        style.map(
            "CRM.Treeview",
            background=[("selected", "#1f6aa5")],
            foreground=[("selected", "#ffffff")]
        )
        style.map(
            "CRM.Treeview.Heading",
            background=[("active", "#363d4b")]
        )

        col_ids = [f"c{idx}" for idx in range(len(sutunlar))]
        self.tree = ttk.Treeview(
            self,
            columns=col_ids,
            show="headings",
            style="CRM.Treeview",
            selectmode="browse"
        )

        for idx, (baslik, genislik, max_karakter, hiza) in enumerate(sutunlar):
            cid = col_ids[idx]
            anchor_map = {"w": "w", "e": "e", "center": "center"}
            self.tree.heading(cid, text=baslik, anchor=anchor_map.get(hiza, "w"))
            self.tree.column(
                cid,
                width=genislik,
                minwidth=max(45, int(genislik * 0.7)),
                anchor=anchor_map.get(hiza, "w"),
                stretch=True
            )

        self.tree.tag_configure("odd", background="#232832")
        self.tree.tag_configure("even", background="#1e222a")

        vsb = ctk.CTkScrollbar(self, orientation="vertical", command=self.tree.yview)
        hsb = ctk.CTkScrollbar(self, orientation="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", self._on_double_click)

    def satir_ekle(self, kayit_id, degerler, satir_index, rozet_sutun=None):
        temiz_degerler = ["-" if (v is None or str(v).strip() == "") else str(v) for v in degerler]
        tag = "odd" if satir_index % 2 else "even"
        self.tree.insert("", "end", iid=str(kayit_id), values=temiz_degerler, tags=(tag,))

    def _on_select(self, event=None):
        secilen = self.tree.selection()
        if secilen:
            val = secilen[0]
            self.secili_id = int(val) if val.isdigit() else val

    def _on_double_click(self, event=None):
        self._on_select()
        if self.secili_id is not None and self.cift_tikla_callback:
            self.cift_tikla_callback(self.secili_id)


class CokluSecimButonu(ctk.CTkButton):
    def __init__(self, master, baslik, secenekler, **kwargs):
        self.baslik = baslik
        self.secenekler = list(secenekler)
        self.secilenler = []
        super().__init__(
            master,
            text=f"{self.baslik}: Tümü / Seçiniz",
            fg_color="#2b3a4a",
            hover_color="#1f2c38",
            anchor="w",
            command=self.pencere_ac,
            **kwargs
        )

    def secenekleri_guncelle(self, yeni_secenekler):
        self.secenekler = list(yeni_secenekler)
        self.secilenler = [s for s in self.secilenler if s in self.secenekler]
        self._metni_guncelle()

    def _metni_guncelle(self):
        if not self.secilenler:
            self.configure(text=f"{self.baslik}: Tümü / Seçiniz")
        elif len(self.secilenler) <= 2:
            self.configure(text=f"{self.baslik}: {', '.join(self.secilenler)}")
        else:
            self.configure(text=f"{self.baslik}: {len(self.secilenler)} Seçili ({self.secilenler[0]}...)")

    def get(self):
        return ", ".join(self.secilenler)

    def pencere_ac(self):
        top = ctk.CTkToplevel(self)
        top.title(f"{self.baslik} Seçimi")
        top.geometry("340x430")
        top.transient(self.winfo_toplevel())
        top.grab_set()

        ctk.CTkLabel(
            top, text=f"{self.baslik} (Birden fazla seçebilirsiniz)",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(12, 6), padx=12)

        scroll = ctk.CTkScrollableFrame(top)
        scroll.pack(fill="both", expand=True, padx=12, pady=6)

        degiskenler = {}
        for sec in self.secenekler:
            var = ctk.BooleanVar(value=(sec in self.secilenler))
            chk = ctk.CTkCheckBox(scroll, text=sec, variable=var, font=ctk.CTkFont(size=13))
            chk.pack(anchor="w", pady=4, padx=6)
            degiskenler[sec] = var

        alt = ctk.CTkFrame(top, fg_color="transparent")
        alt.pack(fill="x", padx=12, pady=(6, 12))

        def temizle():
            for v in degiskenler.values():
                v.set(False)

        def uygula():
            self.secilenler = [k for k, v in degiskenler.items() if v.get()]
            self._metni_guncelle()
            top.destroy()

        ctk.CTkButton(alt, text="Temizle", width=95, fg_color="#555555", command=temizle).pack(side="left")
        ctk.CTkButton(alt, text="Seçimi Uygula", width=150, fg_color="#1f8b4c", hover_color="#166938", command=uygula).pack(side="right")


class WhatsAppTaslakPenceresi(ctk.CTkToplevel):
    def __init__(self, master, musteri: dict, ilan: dict, puan: int):
        super().__init__(master)
        self.musteri = musteri
        self.title(f"WhatsApp Bilgi Taslağı - {musteri['isim']} {musteri['soyisim']}")
        self.geometry("560x460")
        self.transient(master)
        self.grab_set()

        ctk.CTkLabel(
            self,
            text=f"Müşteri: {musteri['isim']} {musteri['soyisim']} ({musteri.get('telefon') or 'Telefon Kayıtlı Değil'})  |  %{puan} Uyum",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#4ea8de"
        ).pack(anchor="w", padx=16, pady=(14, 6))

        ctk.CTkLabel(
            self,
            text="Mesaj taslağını göndermeden önce düzenleyebilir veya kopyalayarak test edebilirsiniz:",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(anchor="w", padx=16, pady=(0, 8))

        self.metin_kutusu = ctk.CTkTextbox(self, font=ctk.CTkFont(size=13), wrap="word")
        self.metin_kutusu.pack(fill="both", expand=True, padx=16, pady=6)
        self.metin_kutusu.insert("1.0", whatsapp_portfoy_taslagi_olustur(musteri, ilan, puan))

        buton_bar = ctk.CTkFrame(self, fg_color="transparent")
        buton_bar.pack(fill="x", padx=16, pady=(8, 14))

        ctk.CTkButton(
            buton_bar, text="📋 Taslağı Kopyala (Test)", width=180, height=34,
            fg_color="#2b5b84", hover_color="#1f4363",
            command=self._kopyala
        ).pack(side="left")

        ctk.CTkButton(
            buton_bar, text="📲 WhatsApp'ta Aç & Gönder", width=210, height=34,
            fg_color="#25D366", hover_color="#1da851", text_color="black",
            font=ctk.CTkFont(weight="bold"),
            command=self._gonder
        ).pack(side="right")

    def _kopyala(self):
        son_metin = self.metin_kutusu.get("1.0", "end").strip()
        self.clipboard_clear()
        self.clipboard_append(son_metin)
        messagebox.showinfo(
            "Taslak Kopyalandı",
            "WhatsApp bilgi taslağı panoya kopyalandı. İstediğiniz sohbete yapıştırıp test edebilirsiniz.",
            parent=self
        )

    def _gonder(self):
        son_metin = self.metin_kutusu.get("1.0", "end").strip()
        tel = re.sub(r'\D', '', self.musteri.get('telefon') or '')
        if not tel:
            messagebox.showwarning(
                "Telefon Eksik",
                "Bu müşterinin telefon numarası kayıtlı değil. 'Taslağı Kopyala' butonunu kullanabilirsiniz.",
                parent=self
            )
            return
        if tel.startswith('0'):
            tel = '9' + tel
        elif not tel.startswith('90'):
            tel = '90' + tel
        webbrowser.open(f"https://wa.me/{tel}?text={urllib.parse.quote(son_metin)}")
        self.destroy()