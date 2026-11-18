from flask import Flask, request, jsonify
import database as db

app = Flask(__name__)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'POST, GET, OPTIONS'
    return response

@app.route('/api/ilan-ekle', methods=['POST', 'OPTIONS'])
def api_ilan_ekle():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
        
    data = request.json
    if not data or not data.get('baslik'):
        return jsonify({'status': 'error', 'message': 'Eksik ilan verisi'}), 400

    try:
        veri = {
            'kaynak': 'Sahibinden.com (API)',
            'baslik': data.get('baslik', '').strip(),
            'ilan_url': data.get('url', '').strip(),
            'islem_turu': data.get('islem_turu', 'Satılık'),
            'emlak_tipi': data.get('emlak_tipi', 'Daire'),
            'oda_sayisi': data.get('oda_sayisi', '').strip(),
            'm2': float(data.get('m2', 0) or 0),
            'kat': data.get('kat', '').strip(),
            'fiyat': float(data.get('fiyat', 0) or 0),
            'il': data.get('il', '').strip(),
            'ilce': data.get('ilce', '').strip(),
            'mahalle': data.get('mahalle', '').strip()
        }
        db.ilan_ekle(veri)
        return jsonify({'status': 'success', 'message': 'Ilan basariyla CRM veritabanina eklendi!'}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

def start_api():
    app.run(host='127.0.0.1', port=8765, debug=False, use_reloader=False)

if __name__ == '__main__':
    db.init_db()
    start_api()
