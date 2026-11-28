import json, os, glob, subprocess, html
M = json.load(open('manifest.json', encoding='utf-8'))
for f in glob.glob('d-*.js'):
    os.remove(f)
os.makedirs('img', exist_ok=True)
def get(i, out):
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    for _ in range(3):
        subprocess.run(['gdown', i, '-O', out, '-q'])
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            return
    raise SystemExit('failed ' + i)
COLORS = ['#1f3a8a', '#0f766e', '#b45309', '#7c3aed', '#be123c', '#0369a1', '#4d7c0f', '#a21caf']
cards = ''
chips = ''
for idx, m in enumerate(M):
    k = m['key']
    col = COLORS[idx % len(COLORS)]
    cov = f"img/{k}.{m['cover']['ext']}"
    get(m['cover']['id'], cov)
    os.makedirs(f'files/{k}', exist_ok=True)
    rows = ''
    for n, p in enumerate(m['pdfs'], 1):
        path = f'files/{k}/{n:02d}.pdf'
        get(p['id'], path)
        t = html.escape(p['title'])
        rows += f'<div class="row"><div class="t">{t}<small>PDF - {p["mb"]} MB</small></div><div class="b"><a class="o" href="{path}" target="_blank">فتح</a><a class="d" href="{path}" download>تحميل</a></div></div>'
    nm = html.escape(m['name'])
    cards += f'<section class="card" data-key="{k}" style="--c:{col}"><h2>{nm}</h2><div class="cb"><img src="{cov}" alt="{nm}" loading="lazy">{rows}</div></section>'
    chips += f'<label class="chip"><input type="checkbox" value="{k}"><span class="dot" style="background:{col}"></span><span>{nm}</span></label>'
has_logo = os.path.exists('logo.png')
logo_img = '<img class="logo" src="logo.png" alt="تدوين">' if has_logo else ''
fav = '<link rel="icon" type="image/png" href="logo.png"><link rel="apple-touch-icon" href="logo.png">' if has_logo else ''
CSS = '''*{box-sizing:border-box}body{margin:0;font-family:Tahoma,Arial,sans-serif;background:#e9edf6;color:#1b2540}
header{background:#1f3a8a;color:#fff;text-align:center;padding:24px 16px}h1{margin:0 0 8px;font-size:28px}header p{margin:0;font-size:16px;opacity:.9}
.logo{width:84px;height:84px;object-fit:contain;border-radius:50%;background:#fff;padding:4px;display:block;margin:0 auto 10px}
.bar{max-width:520px;margin:12px auto 0;padding:0 16px;display:flex;gap:8px}.bar button,.bar a{flex:1;text-align:center;text-decoration:none;font-family:inherit;font-size:16px;font-weight:bold;padding:12px;border-radius:12px;border:0;cursor:pointer}
.sel{background:#fff;color:#1f3a8a;border:2px solid #1f3a8a!important}.ord{background:#1877f2;color:#fff}
main{max-width:520px;margin:0 auto;padding:12px 16px}
.card{background:#fff;border:3px solid var(--c);border-radius:18px;overflow:hidden;margin-bottom:36px;box-shadow:0 6px 16px #0003}
.card h2{margin:0;padding:14px;font-size:23px;color:#fff;background:var(--c);text-align:center}.cb{padding:14px}
.card img{width:100%;height:auto;border-radius:10px;display:block;margin-bottom:10px}
.row{border-top:1px solid #e3e7f0;padding:10px 0}.t{font-size:16px;font-weight:bold;margin-bottom:8px}.t small{display:block;font-weight:normal;color:#667;font-size:13px;margin-top:2px}
.b{display:flex;gap:8px}.b a{flex:1;text-align:center;text-decoration:none;font-size:17px;font-weight:bold;padding:12px;border-radius:10px;color:#fff}.o{background:#16a34a}.d{background:#1f3a8a}
.fo{display:block;background:#1877f2;color:#fff;text-decoration:none;text-align:center;font-size:19px;font-weight:bold;padding:14px;border-radius:12px;max-width:488px;margin:0 auto 40px}
.empty{text-align:center;padding:30px;font-weight:bold}
#ov{position:fixed;inset:0;background:#000a;display:none;align-items:center;justify-content:center;z-index:9;padding:14px}#ov.on{display:flex}
.md{background:#fff;border-radius:18px;width:100%;max-width:440px;max-height:90vh;display:flex;flex-direction:column;overflow:hidden}
.md h3{margin:0;padding:16px;background:#1f3a8a;color:#fff;text-align:center;font-size:20px}
.lst{padding:12px;overflow:auto;display:grid;gap:8px}.chip{display:flex;align-items:center;gap:10px;border:2px solid #d5dbea;border-radius:12px;padding:12px;font-size:17px;font-weight:bold}
.chip input{width:22px;height:22px}.dot{width:12px;height:12px;border-radius:50%}
.act{display:flex;gap:8px;padding:12px;border-top:1px solid #e3e7f0}.act button{flex:1;font-family:inherit;font-size:16px;font-weight:bold;padding:13px;border-radius:12px;border:0;cursor:pointer}
.all{background:#16a34a;color:#fff}.go{background:#1f3a8a;color:#fff}'''
JS = '''(function(){var ov=document.getElementById('ov'),boxes=[].slice.call(ov.querySelectorAll('input')),cards=[].slice.call(document.querySelectorAll('.card')),em=document.getElementById('em');
function apply(sel){var n=0;cards.forEach(function(c){var s=!sel||sel.indexOf(c.dataset.key)>-1;c.style.display=s?'':'none';if(s)n++});em.style.display=n?'none':'block'}
function save(sel){try{localStorage.setItem('tw_sel',JSON.stringify(sel))}catch(e){}}
function open(){var s=null;try{s=JSON.parse(localStorage.getItem('tw_sel'))}catch(e){}boxes.forEach(function(b){b.checked=!s||s.indexOf(b.value)>-1});ov.classList.add('on')}
function close(){ov.classList.remove('on')}
document.getElementById('all').onclick=function(){save(null);apply(null);close()};
document.getElementById('go').onclick=function(){var sel=boxes.filter(function(b){return b.checked}).map(function(b){return b.value});if(!sel.length){alert('اختار مادة واحدة على الأقل');return}if(sel.length==boxes.length){save(null);apply(null)}else{save(sel);apply(sel)}close()};
document.getElementById('chg').onclick=open;
var s=null;try{s=JSON.parse(localStorage.getItem('tw_sel'))}catch(e){}
if(s&&s.length){apply(s)}else{apply(null);open()}})();'''
page = '''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>تدوين | عينات الملازم الدراسية</title>''' + fav + '<style>' + CSS + '</style></head><body>' \
 + '<header>' + logo_img + '<h1>📚 تدوين</h1><p>عينات الملازم الدراسية: اختار المادة وافتح العينة</p></header>' \
 + '<div class="bar"><button class="sel" id="chg">📋 اختيار المواد</button><a class="ord" href="https://www.facebook.com/share/19td5gaSTP/" target="_blank" rel="noopener">🛒 اطلب الآن</a></div>' \
 + '<main>' + cards + '<div class="empty" id="em" style="display:none">مفيش مواد مختارة</div></main>' \
 + '<a class="fo" href="https://www.facebook.com/share/19td5gaSTP/" target="_blank" rel="noopener">🛒 اطلب الآن عن طريق صفحتنا على فيسبوك</a>' \
 + '<div id="ov"><div class="md"><h3>اختار المواد اللي عايز تشوفها</h3><div class="lst">' + chips + '</div><div class="act"><button class="all" id="all">عرض كل المواد</button><button class="go" id="go">عرض المختار</button></div></div></div>' \
 + '<script>' + JS + '</script></body></html>'
open('index.html', 'w', encoding='utf-8').write(page)
