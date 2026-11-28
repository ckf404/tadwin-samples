import json, os, glob, subprocess, html
M = json.load(open('manifest.json', encoding='utf-8'))
for f in glob.glob('d-*.js'):
    os.remove(f)
os.makedirs('img', exist_ok=True)
def get(i, out):
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    for _ in range(3):
        subprocess.run(['gdown', '--id', i, '-O', out, '-q'])
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            return
    raise SystemExit('failed ' + i)
cards = ''
for m in M:
    k = m['key']
    cov = f"img/{k}.{m['cover']['ext']}"
    get(m['cover']['id'], cov)
    os.makedirs(f'files/{k}', exist_ok=True)
    rows = ''
    for n, p in enumerate(m['pdfs'], 1):
        path = f'files/{k}/{n:02d}.pdf'
        get(p['id'], path)
        t = html.escape(p['title'])
        rows += f'<div class="row"><div class="t">{t}<small>PDF - {p["mb"]} MB</small></div><div class="b"><a class="o" href="{path}" target="_blank">فتح</a><a class="d" href="{path}" download>تحميل</a></div></div>'
    cards += f'<section class="card"><h2>{html.escape(m["name"])}</h2><img src="{cov}" alt="{html.escape(m["name"])}" loading="lazy">{rows}</section>'
page = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>تدوين | عينات الملازم الدراسية</title>
<style>*{{box-sizing:border-box}}body{{margin:0;font-family:Tahoma,Arial,sans-serif;background:#f4f6fb;color:#1b2540}}
header{{background:#1f3a8a;color:#fff;text-align:center;padding:28px 16px}}h1{{margin:0 0 8px;font-size:28px}}header p{{margin:0;font-size:16px;opacity:.9}}
nav{{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;padding:12px;max-width:520px;margin:auto}}
main{{max-width:520px;margin:0 auto;padding:8px 16px}}.card{{background:#fff;border-radius:16px;box-shadow:0 2px 10px #0002;padding:14px;margin-bottom:22px}}
.card h2{{margin:0 0 10px;font-size:22px;color:#1f3a8a;text-align:center}}.card img{{width:100%;height:auto;border-radius:10px;display:block;margin-bottom:10px}}
.row{{border-top:1px solid #e3e7f0;padding:10px 0}}.t{{font-size:16px;font-weight:bold;margin-bottom:8px}}.t small{{display:block;font-weight:normal;color:#667;font-size:13px;margin-top:2px}}
.b{{display:flex;gap:8px}}.b a{{flex:1;text-align:center;text-decoration:none;font-size:17px;font-weight:bold;padding:12px;border-radius:10px;color:#fff}}.o{{background:#16a34a}}.d{{background:#1f3a8a}}
.wa{{display:block;background:#25d366;color:#fff;text-decoration:none;text-align:center;font-size:19px;font-weight:bold;padding:14px;border-radius:12px;max-width:488px;margin:0 auto 40px}}</style></head><body>
<header><h1>📚 تدوين</h1><p>عينات الملازم الدراسية: اختار المادة وافتح العينة</p></header>
<main>{cards}</main>
<a class="wa" href="https://wa.me/201010713077" target="_blank">💬 للطلب كلمنا على واتساب</a></body></html>'''
open('index.html', 'w', encoding='utf-8').write(page)
