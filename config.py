# -*- coding: utf-8 -*-

SABIT_IL = "İstanbul"

ILCE_MAHALLELERI = {
    "Güngören": [
        "Abdurrahman Nafiz Gürman", "Akıncılar", "Gençosman", "Güneştepe",
        "Güven", "Haznedar", "Mareşal Çakmak", "Mehmet Nesih Özmen",
        "Merkez", "Sanayi", "Tozkoparan"
    ],
    "Bağcılar": [
        "100. Yıl", "15 Temmuz", "Bağlar", "Barbaros", "Çınar", "Demirkapı",
        "Fatih", "Fevzi Çakmak", "Göztepe", "Güneşli", "Hürriyet", "İnönü",
        "Kazım Karabekir", "Kemalpaşa", "Kirazlı", "Mahmutbey", "Merkez",
        "Sancaktepe", "Yavuz Selim", "Yenigün", "Yenimahalle", "Yıldıztepe"
    ],
    "Bahçelievler": [
        "Bahçelievler", "Cumhuriyet", "Çobançeşme", "Fevzi Çakmak",
        "Hürriyet", "Kocasinan Merkez", "Siyavuşpaşa", "Soğanlı",
        "Şirinevler", "Yenibosna Merkez", "Zafer"
    ]
}

ISLEM_TURLERI = ["Satılık", "Kiralık"]
EMLAK_TIPLERI = ["Daire", "Villa", "Dükkan", "Arsa", "Ofis"]
ODA_SECENEKLERI = ["1+0", "1+1", "2+0", "2+1", "3+1", "3+2", "4+1", "4+2", "5+1", "Dublex", "Tripleks"]
KAT_SECENEKLERI = ["Bodrum / Kot", "Giriş / Bahçe", "Yüksek Giriş", "1", "2", "3", "4", "5", "6", "7+", "Ara Kat", "En Üst / Çatı"]
BINA_YASI_BAREMLERI = ["0", "1-5", "6-10", "11-15", "16-20", "21-25", "26-30", "31-35", "36-40", "40+"]
DURUM_LISTESI = ["Aktif", "Arandı", "Randevu Alındı", "Yer Gösterildi", "Kapora Alındı", "Pasif"]

def whatsapp_portfoy_taslagi_olustur(musteri: dict, ilan: dict, puan: int) -> str:
    kat_str = f"{ilan.get('bulundugu_kat') or '-'}/{ilan.get('kat_sayisi') or '-'}"
    yas_str = ilan.get('bina_yasi') or 'Belirtilmemiş'
    satirlar = [
        f"Merhaba {musteri['isim']} {musteri['soyisim']}, Okur Emlak'tan ulaşıyorum.",
        "",
        f"Talebinize %{puan} oranında uyum sağlayan, kriterlerinize uygun bir portföyümüz mevcut:",
        "",
        f"🏠 *İlan:* {ilan['baslik']}",
        f"📍 *Konum:* {SABIT_IL} / {ilan['ilce']} / {ilan['mahalle']} Mah.",
        f"📐 *Özellikler:* {ilan['islem_turu']} {ilan['emlak_tipi']} | {ilan['oda_sayisi']} | Net {int(ilan['m2'])} m²",
        f"🏢 *Kat & Bina Yaşı:* {kat_str}. Kat | Bina Yaşı: {yas_str}",
        f"📄 *Tapu & Kredi:* {ilan.get('tapu_durumu') or '-'} | Krediye Uygun: {ilan.get('krediye_uygun') or '-'}",
        f"✨ *Donanım:* Asansör: {ilan.get('asansor') or '-'} | Otopark: {ilan.get('otopark') or '-'}",
        f"💰 *Fiyat:* {ilan['fiyat']:,.0f} TL",
    ]
    if ilan.get('ilan_url'):
        satirlar.append(f"🔗 *İlan Linki:* {ilan['ilan_url']}")
    satirlar.extend([
        "",
        "Dairemiz sizin için uygun görünüyorsa detaylı bilgi verebilir veya yer gösterimi planlayabiliriz."
    ])
    return "\n".join(satirlar)
