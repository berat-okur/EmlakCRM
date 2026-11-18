import sqlite3
from datetime import datetime

DB_NAME = "emlak_crm.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS musteriler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isim TEXT NOT NULL,
            soyisim TEXT NOT NULL,
            telefon TEXT,
            islem_turu TEXT NOT NULL,
            emlak_tipi TEXT NOT NULL,
            oda_sayisi TEXT,
            min_m2 REAL DEFAULT 0,
            max_m2 REAL DEFAULT 999999,
            istenen_kat TEXT,
            min_fiyat REAL DEFAULT 0,
            max_fiyat REAL DEFAULT 999999999,
            il TEXT,
            ilce TEXT,
            mahalle TEXT,
            kredi_istegi TEXT DEFAULT 'Fark Etmez',
            tapu_istegi TEXT DEFAULT 'Fark Etmez',
            asansor_istegi TEXT DEFAULT 'Fark Etmez',
            otopark_istegi TEXT DEFAULT 'Fark Etmez',
            durum TEXT DEFAULT 'Aktif',
            randevu_tarih TEXT DEFAULT '',
            randevu_saat TEXT DEFAULT '',
            randevu_not TEXT DEFAULT '',
            notlar TEXT,
            kayit_tarihi TEXT
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS ilanlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ilan_no TEXT,
            kaynak TEXT NOT NULL,
            baslik TEXT NOT NULL,
            ilan_url TEXT,
            islem_turu TEXT NOT NULL,
            emlak_tipi TEXT NOT NULL,
            oda_sayisi TEXT,
            brut_m2 REAL DEFAULT 0,
            m2 REAL NOT NULL,
            bulundugu_kat TEXT,
            kat_sayisi TEXT,
            bina_yasi TEXT,
            isitma TEXT,
            tapu_durumu TEXT,
            krediye_uygun TEXT,
            asansor TEXT,
            otopark TEXT,
            balkon TEXT,
            esyali TEXT,
            kullanim_durumu TEXT,
            site_icerisinde TEXT,
            kimden TEXT,
            fiyat REAL NOT NULL,
            il TEXT,
            ilce TEXT,
            mahalle TEXT,
            eklenme_tarihi TEXT
        )
    ''')

    yeni_ilan_sutunlari = [
        ("ilan_no", "TEXT"), ("brut_m2", "REAL DEFAULT 0"), ("bulundugu_kat", "TEXT"),
        ("kat_sayisi", "TEXT"), ("bina_yasi", "TEXT"), ("isitma", "TEXT"),
        ("tapu_durumu", "TEXT"), ("krediye_uygun", "TEXT"), ("asansor", "TEXT"),
        ("otopark", "TEXT"), ("balkon", "TEXT"), ("esyali", "TEXT"),
        ("kullanim_durumu", "TEXT"), ("site_icerisinde", "TEXT"), ("kimden", "TEXT")
    ]
    mevcut_ilan_sutunlari = [row[1] for row in c.execute("PRAGMA table_info(ilanlar)").fetchall()]
    for col, col_type in yeni_ilan_sutunlari:
        if col not in mevcut_ilan_sutunlari:
            c.execute(f"ALTER TABLE ilanlar ADD COLUMN {col} {col_type}")

    yeni_musteri_sutunlari = [
        ("kredi_istegi", "TEXT DEFAULT 'Fark Etmez'"),
        ("tapu_istegi", "TEXT DEFAULT 'Fark Etmez'"),
        ("asansor_istegi", "TEXT DEFAULT 'Fark Etmez'"),
        ("otopark_istegi", "TEXT DEFAULT 'Fark Etmez'"),
        ("durum", "TEXT DEFAULT 'Aktif'"),
        ("randevu_tarih", "TEXT DEFAULT ''"),
        ("randevu_saat", "TEXT DEFAULT ''"),
        ("randevu_not", "TEXT DEFAULT ''")
    ]
    mevcut_musteri_sutunlari = [row[1] for row in c.execute("PRAGMA table_info(musteriler)").fetchall()]
    for col, col_type in yeni_musteri_sutunlari:
        if col not in mevcut_musteri_sutunlari:
            c.execute(f"ALTER TABLE musteriler ADD COLUMN {col} {col_type}")

    conn.commit()
    conn.close()

def musteri_ekle(veri):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO musteriler (
            isim, soyisim, telefon, islem_turu, emlak_tipi, oda_sayisi,
            min_m2, max_m2, istenen_kat, min_fiyat, max_fiyat,
            il, ilce, mahalle, kredi_istegi, tapu_istegi,
            asansor_istegi, otopark_istegi, durum, randevu_tarih,
            randevu_saat, randevu_not, notlar, kayit_tarihi
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        veri['isim'], veri['soyisim'], veri['telefon'],
        veri['islem_turu'], veri['emlak_tipi'], veri['oda_sayisi'],
        veri['min_m2'], veri['max_m2'], veri['istenen_kat'],
        veri['min_fiyat'], veri['max_fiyat'],
        veri['il'], veri['ilce'], veri['mahalle'],
        veri.get('kredi_istegi', 'Fark Etmez'),
        veri.get('tapu_istegi', 'Fark Etmez'),
        veri.get('asansor_istegi', 'Fark Etmez'),
        veri.get('otopark_istegi', 'Fark Etmez'),
        veri.get('durum', 'Aktif'),
        veri.get('randevu_tarih', ''),
        veri.get('randevu_saat', ''),
        veri.get('randevu_not', ''),
        veri['notlar'], datetime.now().strftime("%d.%m.%Y")
    ))
    conn.commit()
    conn.close()

def musteri_surec_guncelle(musteri_id, durum, r_tarih, r_saat, r_not):
    conn = get_connection()
    conn.execute('''
        UPDATE musteriler
        SET durum = ?, randevu_tarih = ?, randevu_saat = ?, randevu_not = ?
        WHERE id = ?
    ''', (durum, r_tarih, r_saat, r_not, musteri_id))
    conn.commit()
    conn.close()

def musteri_sil(musteri_id):
    conn = get_connection()
    conn.execute("DELETE FROM musteriler WHERE id = ?", (musteri_id,))
    conn.commit()
    conn.close()

def ilan_ekle(veri):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO ilanlar (
            ilan_no, kaynak, baslik, ilan_url, islem_turu, emlak_tipi, oda_sayisi,
            brut_m2, m2, bulundugu_kat, kat_sayisi, bina_yasi, isitma,
            tapu_durumu, krediye_uygun, asansor, otopark, balkon,
            esyali, kullanim_durumu, site_icerisinde, kimden,
            fiyat, il, ilce, mahalle, eklenme_tarihi
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        veri.get('ilan_no', ''), veri['kaynak'], veri['baslik'], veri['ilan_url'],
        veri['islem_turu'], veri['emlak_tipi'], veri['oda_sayisi'],
        veri.get('brut_m2', 0), veri['m2'],
        veri.get('bulundugu_kat', veri.get('kat', '')), veri.get('kat_sayisi', ''),
        veri.get('bina_yasi', ''), veri.get('isitma', ''),
        veri.get('tapu_durumu', ''), veri.get('krediye_uygun', ''),
        veri.get('asansor', ''), veri.get('otopark', ''),
        veri.get('balkon', ''), veri.get('esyali', ''),
        veri.get('kullanim_durumu', ''), veri.get('site_icerisinde', ''),
        veri.get('kimden', ''), veri['fiyat'],
        veri['il'], veri['ilce'], veri['mahalle'],
        datetime.now().strftime("%d.%m.%Y")
    ))
    conn.commit()
    conn.close()

def ilan_sil(ilan_id):
    conn = get_connection()
    conn.execute("DELETE FROM ilanlar WHERE id = ?", (ilan_id,))
    conn.commit()
    conn.close()

def tum_musterileri_getir():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM musteriler ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def randevulu_musterileri_getir():
    conn = get_connection()
    rows = conn.execute('''
        SELECT * FROM musteriler
        WHERE (randevu_tarih IS NOT NULL AND TRIM(randevu_tarih) != '')
           OR durum IN ('Yer Gösterildi', 'Kapora Alındı')
        ORDER BY randevu_tarih ASC, randevu_saat ASC, id DESC
    ''').fetchall()
    conn.close()
    return [dict(r) for r in rows]

def tum_ilanlari_getir():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM ilanlar ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def eslesmeleri_hesapla():
    musteriler = tum_musterileri_getir()
    ilanlar = tum_ilanlari_getir()
    eslesmeler = []

    for m in musteriler:
        # Kapora alınan veya pasif müşterileri eşleşme listesinden hariç tut
        if (m.get('durum') or 'Aktif') in ('Kapora Alındı', 'Tamamlandı', 'Pasif'):
            continue

        for i in ilanlar:
            if m['islem_turu'].lower() != i['islem_turu'].lower():
                continue
            if m['emlak_tipi'].lower() != i['emlak_tipi'].lower():
                continue

            if m.get('kredi_istegi') == 'Evet' and (i.get('krediye_uygun') or '').lower() == 'hayır':
                continue
            if m.get('asansor_istegi') == 'Evet' and (i.get('asansor') or '').lower() == 'yok':
                continue
            if m.get('otopark_istegi') == 'Evet' and (i.get('otopark') or '').lower() == 'yok':
                continue

            puan = 0
            detaylar = []

            if m['il'] and i['il'] and m['il'].strip().lower() == i['il'].strip().lower():
                puan += 10
                if m['ilce'] and i['ilce'] and m['ilce'].strip().lower() == i['ilce'].strip().lower():
                    puan += 15
                    detaylar.append(f"İlçe Uyumu ({i['ilce']})")
                    if m['mahalle'] and i['mahalle'] and m['mahalle'].strip().lower() in i['mahalle'].strip().lower():
                        puan += 10
                        detaylar.append("Mahalle Tam İsabet")
            elif not m['il']:
                puan += 20

            if m['min_fiyat'] <= i['fiyat'] <= m['max_fiyat']:
                puan += 30
                detaylar.append("Bütçe Tam Uygun")
            elif i['fiyat'] <= m['max_fiyat'] * 1.10:
                puan += 15
                detaylar.append("Bütçe %10 Esnek")

            if m['min_m2'] <= i['m2'] <= m['max_m2']:
                puan += 15
                detaylar.append(f"Net {int(i['m2'])} m²")
            elif i['m2'] >= m['min_m2'] * 0.90:
                puan += 8

            if m['oda_sayisi'] and i['oda_sayisi'] and m['oda_sayisi'].strip() == i['oda_sayisi'].strip():
                puan += 10
                detaylar.append(f"{i['oda_sayisi']}")

            kat_bilgisi = i.get('bulundugu_kat') or ''
            if m['istenen_kat'] and kat_bilgisi and m['istenen_kat'].strip().lower() in kat_bilgisi.strip().lower():
                puan += 5
                detaylar.append(f"{kat_bilgisi}. Kat")

            if m.get('tapu_istegi') and m['tapu_istegi'] != 'Fark Etmez':
                if m['tapu_istegi'].lower() in (i.get('tapu_durumu') or '').lower():
                    puan += 5
                    detaylar.append(i['tapu_durumu'])

            if puan >= 45:
                eslesmeler.append({
                    'puan': min(puan, 100),
                    'musteri': m,
                    'ilan': i,
                    'nedenler': " | ".join(detaylar) if detaylar else "Temel Kriter Uyumu"
                })

    eslesmeler.sort(key=lambda x: x['puan'], reverse=True)
    return eslesmeler
