# -*- coding: utf-8 -*-
import sqlite3
import re
from contextlib import contextmanager
from datetime import datetime
from config import SABIT_IL

DB_NAME = "emlak_crm.db"

@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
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
                bina_yasi_istegi TEXT DEFAULT '',
                min_fiyat REAL DEFAULT 0,
                max_fiyat REAL DEFAULT 999999999,
                il TEXT DEFAULT 'İstanbul',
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
                il TEXT DEFAULT 'İstanbul',
                ilce TEXT,
                mahalle TEXT,
                eklenme_tarihi TEXT
            )
        ''')

        mevcut_ilan = {row[1] for row in c.execute("PRAGMA table_info(ilanlar)").fetchall()}
        for col, col_type in [
            ("ilan_no", "TEXT"), ("brut_m2", "REAL DEFAULT 0"), ("bulundugu_kat", "TEXT"),
            ("kat_sayisi", "TEXT"), ("bina_yasi", "TEXT"), ("isitma", "TEXT"),
            ("tapu_durumu", "TEXT"), ("krediye_uygun", "TEXT"), ("asansor", "TEXT"),
            ("otopark", "TEXT"), ("balkon", "TEXT"), ("esyali", "TEXT"),
            ("kullanim_durumu", "TEXT"), ("site_icerisinde", "TEXT"), ("kimden", "TEXT")
        ]:
            if col not in mevcut_ilan:
                c.execute(f"ALTER TABLE ilanlar ADD COLUMN {col} {col_type}")

        mevcut_musteri = {row[1] for row in c.execute("PRAGMA table_info(musteriler)").fetchall()}
        for col, col_type in [
            ("bina_yasi_istegi", "TEXT DEFAULT ''"),
            ("kredi_istegi", "TEXT DEFAULT 'Fark Etmez'"),
            ("tapu_istegi", "TEXT DEFAULT 'Fark Etmez'"),
            ("asansor_istegi", "TEXT DEFAULT 'Fark Etmez'"),
            ("otopark_istegi", "TEXT DEFAULT 'Fark Etmez'"),
            ("durum", "TEXT DEFAULT 'Aktif'"),
            ("randevu_tarih", "TEXT DEFAULT ''"),
            ("randevu_saat", "TEXT DEFAULT ''"),
            ("randevu_not", "TEXT DEFAULT ''")
        ]:
            if col not in mevcut_musteri:
                c.execute(f"ALTER TABLE musteriler ADD COLUMN {col} {col_type}")

        c.execute("CREATE INDEX IF NOT EXISTS idx_ilan_islem_tip ON ilanlar(islem_turu, emlak_tipi)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_musteri_durum ON musteriler(durum)")

def musteri_ekle(veri: dict):
    with get_connection() as conn:
        conn.execute('''
            INSERT INTO musteriler (
                isim, soyisim, telefon, islem_turu, emlak_tipi, oda_sayisi,
                min_m2, max_m2, istenen_kat, bina_yasi_istegi, min_fiyat, max_fiyat,
                il, ilce, mahalle, kredi_istegi, tapu_istegi,
                asansor_istegi, otopark_istegi, durum, randevu_tarih,
                randevu_saat, randevu_not, notlar, kayit_tarihi
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            veri['isim'], veri['soyisim'], veri['telefon'],
            veri['islem_turu'], veri['emlak_tipi'], veri['oda_sayisi'],
            veri['min_m2'], veri['max_m2'], veri['istenen_kat'],
            veri.get('bina_yasi_istegi', ''),
            veri['min_fiyat'], veri['max_fiyat'],
            SABIT_IL, veri['ilce'], veri['mahalle'],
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

def musteri_surec_guncelle(musteri_id: int, durum: str, r_tarih: str, r_saat: str, r_not: str):
    with get_connection() as conn:
        conn.execute(
            "UPDATE musteriler SET durum = ?, randevu_tarih = ?, randevu_saat = ?, randevu_not = ? WHERE id = ?",
            (durum, r_tarih, r_saat, r_not, musteri_id)
        )

def musteri_sil(musteri_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM musteriler WHERE id = ?", (musteri_id,))

def ilan_ekle(veri: dict):
    with get_connection() as conn:
        conn.execute('''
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
            SABIT_IL, veri['ilce'], veri['mahalle'],
            datetime.now().strftime("%d.%m.%Y")
        ))

def ilan_sil(ilan_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM ilanlar WHERE id = ?", (ilan_id,))

def tum_musterileri_getir() -> list:
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM musteriler ORDER BY id DESC").fetchall()]

def randevulu_musterileri_getir() -> list:
    with get_connection() as conn:
        rows = conn.execute('''
            SELECT * FROM musteriler
            WHERE (randevu_tarih IS NOT NULL AND TRIM(randevu_tarih) != '')
               OR durum IN ('Yer Gösterildi', 'Kapora Alındı')
            ORDER BY randevu_tarih ASC, randevu_saat ASC, id DESC
        ''').fetchall()
        return [dict(r) for r in rows]

def tum_ilanlari_getir() -> list:
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM ilanlar ORDER BY id DESC").fetchall()]

def _liste_ayir(deger) -> list:
    if not deger:
        return []
    return [x.strip().lower() for x in str(deger).split(",") if x.strip()]

def _kat_sayiya_cevir(kat_str):
    if not kat_str:
        return None
    s = str(kat_str).strip().lower()
    if any(k in s for k in ("giriş", "zemin", "bahçe", "yüksek giriş")):
        return 0
    if "bodrum" in s or "kot" in s:
        return -1
    m = re.search(r'-?\d+', s)
    return int(m.group()) if m else None

def _yas_aralik_coz(yas_str):
    if not yas_str:
        return None
    s = str(yas_str).strip().lower()
    if s == "0" or "sıfır" in s or "yeni" in s:
        return (0, 0)
    if "+" in s or "üzeri" in s:
        m = re.search(r'\d+', s)
        return (int(m.group()) if m else 40, 150)
    nums = [int(x) for x in re.findall(r'\d+', s)]
    if len(nums) >= 2:
        return (nums[0], nums[1])
    if len(nums) == 1:
        return (nums[0], nums[0])
    return None

def eslesmeleri_hesapla() -> list:
    with get_connection() as conn:
        musteriler = [dict(r) for r in conn.execute(
            "SELECT * FROM musteriler WHERE COALESCE(durum, 'Aktif') NOT IN ('Kapora Alındı', 'Tamamlandı', 'Pasif') ORDER BY id DESC"
        ).fetchall()]
        ham_ilanlar = [dict(r) for r in conn.execute("SELECT * FROM ilanlar ORDER BY id DESC").fetchall()]

    if not musteriler or not ham_ilanlar:
        return []

    hazir_ilanlar = []
    for i in ham_ilanlar:
        fiyat = float(i.get('fiyat') or 0)
        if fiyat <= 0:
            continue
        kat_str = (i.get('bulundugu_kat') or '').strip()
        yas_str = (i.get('bina_yasi') or '').strip()
        hazir_ilanlar.append({
            'raw': i,
            'islem': (i.get('islem_turu') or '').strip().lower(),
            'tip': (i.get('emlak_tipi') or '').strip().lower(),
            'fiyat': fiyat,
            'ilce': (i.get('ilce') or '').strip().lower(),
            'mahalle': (i.get('mahalle') or '').strip().lower(),
            'oda': (i.get('oda_sayisi') or '').strip().lower(),
            'kat_str': kat_str,
            'kat_low': kat_str.lower(),
            'kat_num': _kat_sayiya_cevir(kat_str),
            'yas_str': yas_str,
            'yas_low': yas_str.lower(),
            'yas_aralik': _yas_aralik_coz(yas_str),
            'm2': float(i.get('m2') or 0),
            'kredi': (i.get('krediye_uygun') or '').strip().lower(),
            'asansor': (i.get('asansor') or '').strip().lower(),
            'otopark': (i.get('otopark') or '').strip().lower(),
        })

    eslesmeler = []

    for m in musteriler:
        m_islem = (m.get('islem_turu') or '').strip().lower()
        m_tip = (m.get('emlak_tipi') or '').strip().lower()
        m_min_f = float(m.get('min_fiyat') or 0)
        m_max_f = float(m.get('max_fiyat') or 999999999)
        alt_sinir = m_min_f * 0.90
        ust_sinir = m_max_f * 1.10

        m_ilceler = set(_liste_ayir(m.get('ilce')))
        m_mahalleler = _liste_ayir(m.get('mahalle'))
        m_odalar = set(_liste_ayir(m.get('oda_sayisi')))
        m_katlar = [(k, _kat_sayiya_cevir(k)) for k in _liste_ayir(m.get('istenen_kat'))]
        m_yaslar = [(y, _yas_aralik_coz(y)) for y in _liste_ayir(m.get('bina_yasi_istegi'))]
        m_min_m2 = float(m.get('min_m2') or 0) * 0.90
        m_max_m2 = float(m.get('max_m2') or 999999) * 1.15

        for iln in hazir_ilanlar:
            if m_islem != iln['islem'] or m_tip != iln['tip']:
                continue
            fiyat = iln['fiyat']
            if not (alt_sinir <= fiyat <= ust_sinir):
                continue
            if m_ilceler and iln['ilce'] and iln['ilce'] not in m_ilceler:
                continue

            raw_i = iln['raw']
            puan = 0
            detaylar = []

            if m_min_f <= fiyat <= m_max_f:
                puan += 35
                detaylar.append("Bütçe Tam Uygun")
            elif fiyat < m_min_f:
                fark = round(((m_min_f - fiyat) / max(m_min_f, 1)) * 100)
                puan += 26
                detaylar.append(f"Bütçenin %{fark} Altında")
            else:
                fark = round(((fiyat - m_max_f) / max(m_max_f, 1)) * 100)
                puan += 22
                detaylar.append(f"Bütçe +%{fark} Esnek")

            if m_ilceler:
                if iln['ilce'] in m_ilceler:
                    puan += 12
                    detaylar.append(raw_i.get('ilce') or '')
            else:
                puan += 10

            if m_mahalleler:
                if iln['mahalle'] and any(mah in iln['mahalle'] or iln['mahalle'] in mah for mah in m_mahalleler):
                    puan += 13
                    detaylar.append(f"{raw_i.get('mahalle')} Mah.")
            else:
                puan += 10

            if m_odalar:
                if iln['oda'] in m_odalar:
                    puan += 15
                    detaylar.append(raw_i.get('oda_sayisi') or '')
            else:
                puan += 12

            if m_katlar and iln['kat_str']:
                kat_tam = any(k in iln['kat_low'] or iln['kat_low'] in k for k, _ in m_katlar)
                kat_esnek = (
                    not kat_tam
                    and iln['kat_num'] is not None
                    and any(num is not None and abs(num - iln['kat_num']) <= 1 for _, num in m_katlar)
                )
                if kat_tam:
                    puan += 10
                    detaylar.append(f"{iln['kat_str']}. Kat")
                elif kat_esnek:
                    puan += 6
                    detaylar.append(f"{iln['kat_str']}. Kat (±1 Esnek)")
            elif not m_katlar:
                puan += 8

            if m_yaslar and iln['yas_str']:
                i_aralik = iln['yas_aralik']
                yas_uyumlu = any(
                    (m_aralik and i_aralik and max(m_aralik[0], i_aralik[0]) <= min(m_aralik[1], i_aralik[1]))
                    or (my in iln['yas_low'])
                    for my, m_aralik in m_yaslar
                )
                if yas_uyumlu:
                    puan += 10
                    detaylar.append(f"Bina Yaşı: {iln['yas_str']}")
            elif not m_yaslar:
                puan += 8

            if m_min_m2 <= iln['m2'] <= m_max_m2:
                puan += 5
                if iln['m2'] > 0:
                    detaylar.append(f"{int(iln['m2'])} m²")

            if m.get('kredi_istegi') == 'Evet' and iln['kredi'] == 'hayır':
                puan -= 10
            if m.get('asansor_istegi') == 'Evet' and iln['asansor'] == 'yok':
                puan -= 5
            if m.get('otopark_istegi') == 'Evet' and iln['otopark'] == 'yok':
                puan -= 5

            son_puan = max(min(int(puan), 100), 1)
            if son_puan >= 40:
                eslesmeler.append({
                    'puan': son_puan,
                    'musteri': m,
                    'ilan': raw_i,
                    'nedenler': " | ".join(filter(None, detaylar)) or "Fiyat ve Bölge Uyumu"
                })

    eslesmeler.sort(key=lambda x: x['puan'], reverse=True)
    return eslesmeler