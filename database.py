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
            notlar TEXT,
            kayit_tarihi TEXT
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS ilanlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kaynak TEXT NOT NULL,
            baslik TEXT NOT NULL,
            ilan_url TEXT,
            islem_turu TEXT NOT NULL,
            emlak_tipi TEXT NOT NULL,
            oda_sayisi TEXT,
            m2 REAL NOT NULL,
            kat TEXT,
            fiyat REAL NOT NULL,
            il TEXT,
            ilce TEXT,
            mahalle TEXT,
            eklenme_tarihi TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def musteri_ekle(veri):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO musteriler (
            isim, soyisim, telefon, islem_turu, emlak_tipi, oda_sayisi,
            min_m2, max_m2, istenen_kat, min_fiyat, max_fiyat,
            il, ilce, mahalle, notlar, kayit_tarihi
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        veri['isim'], veri['soyisim'], veri['telefon'],
        veri['islem_turu'], veri['emlak_tipi'], veri['oda_sayisi'],
        veri['min_m2'], veri['max_m2'], veri['istenen_kat'],
        veri['min_fiyat'], veri['max_fiyat'],
        veri['il'], veri['ilce'], veri['mahalle'],
        veri['notlar'], datetime.now().strftime("%d.%m.%Y")
    ))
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
            kaynak, baslik, ilan_url, islem_turu, emlak_tipi, oda_sayisi,
            m2, kat, fiyat, il, ilce, mahalle, eklenme_tarihi
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        veri['kaynak'], veri['baslik'], veri['ilan_url'],
        veri['islem_turu'], veri['emlak_tipi'], veri['oda_sayisi'],
        veri['m2'], veri['kat'], veri['fiyat'],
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
        for i in ilanlar:
            if m['islem_turu'].lower() != i['islem_turu'].lower():
                continue
            if m['emlak_tipi'].lower() != i['emlak_tipi'].lower():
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
                puan += 35
                detaylar.append("Bütçe Tam Uygun")
            elif i['fiyat'] <= m['max_fiyat'] * 1.10:
                puan += 20
                detaylar.append("Bütçe %10 Esnek Sınırda")

            if m['min_m2'] <= i['m2'] <= m['max_m2']:
                puan += 15
                detaylar.append(f"{int(i['m2'])} m² Uygun")
            elif i['m2'] >= m['min_m2'] * 0.90:
                puan += 8

            if m['oda_sayisi'] and i['oda_sayisi'] and m['oda_sayisi'].strip() == i['oda_sayisi'].strip():
                puan += 10
                detaylar.append(f"{i['oda_sayisi']} Oda")
            if m['istenen_kat'] and i['kat'] and m['istenen_kat'].strip().lower() in i['kat'].strip().lower():
                puan += 5
                detaylar.append(f"Kat: {i['kat']}")

            if puan >= 50:
                eslesmeler.append({
                    'puan': min(puan, 100),
                    'musteri': m,
                    'ilan': i,
                    'nedenler': " | ".join(detaylar) if detaylar else "Temel Kriter Uyumu"
                })

    eslesmeler.sort(key=lambda x: x['puan'], reverse=True)
    return eslesmeler
