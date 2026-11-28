from flask import Flask, request, jsonify
import database as db

app = Flask(__name__)

# Guvenlik notu: Burada bilerek CORS izni ('Access-Control-Allow-Origin: *') verilmiyor.
# Chrome eklentisi, manifest.json'daki host_permissions sayesinde bu API'ye CORS izni
# olmadan istek atabilir. '*' izni olsaydi, tarayicida acilan herhangi bir web sitesi
# 127.0.0.1:8765 adresine istek atip CRM veritabanina sahte ilan ekleyebilirdi.

@app.route('/api/ilan-ekle', methods=['POST', 'OPTIONS'])
def api_ilan_ekle():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
        
    data = request.json
    if not data or not data.get('baslik'):
        return jsonify({'status': 'error', 'message': 'Eksik ilan verisi'}), 400

    try:
        veri = {
            'ilan_no': str(data.get('ilan_no', '')).strip(),
            'kaynak': 'Sahibinden.com (API)',
            'baslik': data.get('baslik', '').strip(),
            'ilan_url': data.get('url', '').strip(),
            'islem_turu': data.get('islem_turu', 'Satılık'),
            'emlak_tipi': data.get('emlak_tipi', 'Daire'),
            'oda_sayisi': data.get('oda_sayisi', '').strip(),
            'brut_m2': float(data.get('brut_m2', 0) or 0),
            'm2': float(data.get('m2', 0) or 0),
            'bulundugu_kat': str(data.get('bulundugu_kat', '')).strip(),
            'kat_sayisi': str(data.get('kat_sayisi', '')).strip(),
            'bina_yasi': str(data.get('bina_yasi', '')).strip(),
            'isitma': str(data.get('isitma', '')).strip(),
            'tapu_durumu': str(data.get('tapu_durumu', '')).strip(),
            'krediye_uygun': str(data.get('krediye_uygun', '')).strip(),
            'asansor': str(data.get('asansor', '')).strip(),
            'otopark': str(data.get('otopark', '')).strip(),
            'balkon': str(data.get('balkon', '')).strip(),
            'esyali': str(data.get('esyali', '')).strip(),
            'kullanim_durumu': str(data.get('kullanim_durumu', '')).strip(),
            'site_icerisinde': str(data.get('site_icerisinde', '')).strip(),
            'kimden': str(data.get('kimden', '')).strip(),
            'fiyat': float(data.get('fiyat', 0) or 0),
            'il': data.get('il', '').strip(),
            'ilce': data.get('ilce', '').strip(),
            'mahalle': data.get('mahalle', '').strip()
        }
        db.ilan_ekle(veri)
        return jsonify({'status': 'success', 'message': 'Tum ilan detaylari CRM veritabanina eklendi!'}), 200
    except Exception:
        # Hata ayrintisi istemciye degil, sadece sunucu loguna yazilir.
        app.logger.exception('Ilan eklenirken hata olustu')
        return jsonify({'status': 'error', 'message': 'Ilan eklenirken sunucu hatasi olustu'}), 500

def start_api():
    app.run(host='127.0.0.1', port=8765, debug=False, use_reloader=False)

def baslat_arka_plan():
    # app.py bu fonksiyonu cagirir: API'yi arayuzu kilitlemeden arka planda baslatir.
    import threading
    threading.Thread(target=start_api, daemon=True).start()

if __name__ == '__main__':
    db.init_db()
    start_api()
