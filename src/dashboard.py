"""Dasbor HTTP lokal: pilih ISO negara untuk melihat hasil prediksi historis."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
from html import escape
from tinydb import TinyDB, Query
import json
from pathlib import Path


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Query dokumen per ISO; escape output untuk mencegah HTML injection."""
        iso = parse_qs(urlparse(self.path).query).get('iso', ['IDN'])[0]
        # Nama model mengikuti hasil eksperimen yang dijalankan, bukan label tetap.
        manifest = json.loads(Path('results/run_manifest.json').read_text(encoding='utf-8'))
        selected = manifest['selected_model']
        model_name = {'LinearRegression': 'Linear Regression', 'RandomForest': 'Random Forest'}.get(selected, selected)
        with TinyDB('data/processed/serving.json') as db:
            table = db.table('predictions')
            countries = sorted({r['iso_code'] for r in table})
            rows = sorted(table.search(Query().iso_code == iso), key=lambda r:r['date'])
        options = ''.join(f'<option {"selected" if c==iso else ""}>{escape(c)}</option>' for c in countries)
        body = ''.join('<tr>'+''.join(f'<td>{escape(str(r[k])) if k in ("date","target_end") else format(float(r[k]),".2f")}</td>' for k in ['date','target_end','coverage','mean7','label','prediction'])+'</tr>' for r in rows)
        page = f'''<!doctype html><meta charset="utf-8"><title>COVID-19 Kelompok 9</title>
<style>body{{font:16px Arial;margin:40px;background:#f6f8fc;color:#163047}}table{{border-collapse:collapse;width:100%;background:white}}td,th{{padding:10px;border-bottom:1px solid #dde3ec;text-align:right}}th{{background:#163047;color:white}}select,button{{padding:10px}}</style>
<h1>Pemantauan historis COVID-19</h1><p>Kelompok 9, Mahadata IF25-40402. Target: rerata kasus per juta per hari, tujuh hari berikutnya.</p>
<form><label>Negara <select name="iso">{options}</select></label> <button>Tampilkan</button></form>
<p>{escape(iso)}: {len(rows)} tanggal prediksi. Model {escape(model_name)}. Periode uji Januari–Maret 2022.</p>
<p>Data historis agregat; cakupan kosong dan jendela kasus tidak lengkap dikeluarkan. Hubungan observasional tidak menetapkan sebab-akibat.</p>
<table><tr><th>Tanggal origin</th><th>Akhir target</th><th>Vaksin lengkap %</th><th>Rerata 7 hari lalu</th><th>Aktual 7 hari depan</th><th>Prediksi</th></tr>{body}</table>'''
        payload = page.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == '__main__':
    print('Dasbor: http://127.0.0.1:8765', flush=True)
    HTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
