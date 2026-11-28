import json, os, glob, subprocess, html
from urllib.parse import quote
M = json.load(open('manifest.json', encoding='utf-8'))
for f in glob.glob('d-*.js'):
    os.remove(f)
os.makedirs('img', exist_ok=True)
PAGE = '61595521358099'
BASE = 'https://ckf404.github.io/tadwin-samples'
def get(i, out):
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return
    for _ in range(3):
        subprocess.run(['gdown', i, '-O', out, '-q'])
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            return
    raise SystemExit('failed ' + i)
def redact_phone():
    import subprocess, sys
    try:
        from PIL import Image
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pillow'])
        from PIL import Image
    from collections import Counter
    W = {'acc': (250, 1000, 1705, 1754), 'biz': (250, 1000, 1705, 1754),
         'ar': (200, 900, 1610, 1685), 'chem-ar': (200, 900, 1680, 1750),
         'chem-en': (200, 900, 1680, 1750),
         'math-ar': (200, 900, 1700, 1765), 'math-en': (200, 900, 1700, 1765),
         'psy': (20, 1060, 1435, 1485),
         'rel': (250, 850, 1140, 1190), 'sci': (150, 950, 1650, 1700),
         'soc': (200, 900, 1620, 1675)}
    for k, (x0, x1, y0, y1) in W.items():
        p = f'img/{k}.png'
        try:
            im = Image.open(p).convert('RGB')
        except Exception:
            continue
        px = im.load()
        cnt = Counter(px[x, y] for x in range(x0, x1, 3) for y in range(y0, y1, 3))
        bg = cnt.most_common(1)[0][0]
        def far(c):
            return sum(abs(c[i] - bg[i]) for i in range(3)) > 60
        pts = [(x, y) for x in range(x0, x1) for y in range(y0, y1) if far(px[x, y])]
        if not pts:
            continue
        bx0 = min(a for a, b in pts) - 12; bx1 = max(a for a, b in pts) + 12
        by0 = min(b for a, b in pts) - 8; by1 = max(b for a, b in pts) + 8
        for x in range(max(bx0, 0), min(bx1, im.width)):
            for y in range(max(by0, 0), min(by1, im.height)):
                px[x, y] = bg
        im.save(p)
    for k in ('phys', 'phys-ar', 'phys-en'):
        p = f'img/{k}.jpg'
        if not os.path.exists(p):
            continue
        try:
            im = Image.open(p).convert('RGB')
        except Exception:
            continue
        px = im.load()
        if sum(px[x, 1200][0] > 200 for x in range(200, 600)) > 20:
            from PIL import ImageDraw
            m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).rounded_rectangle((28, 1124, 838, 1241), radius=58, fill=255)
            o = im.copy()
            po = o.load()
            for y in range(1124, 1242):
                c = px[158, y]
                for x in range(28, 839):
                    po[x, y] = c
            im.paste(o, (0, 0), m)
            im.save(p, quality=92)

redact_phone()
COLORS = ['#1f3a8a', '#0f766e', '#b45309', '#7c3aed', '#be123c', '#0369a1', '#4d7c0f', '#a21caf']
cards = ''
chips = ''
for idx, m in enumerate(M):
    k = m['key']
    col = COLORS[idx % len(COLORS)]
    cov = m.get('cover_path') or f"img/{k}.{m['cover']['ext']}"
    get(m['cover']['id'], cov)
    os.makedirs(f'files/{k}', exist_ok=True)
    rows = ''
    for n, p in enumerate(m['pdfs'], 1):
        path = p.get('path') or f'files/{k}/{n:02d}.pdf'
        if not p.get('path'):
            get(p['id'], path)
        t = html.escape(p['title'])
        msg = ('السلام عليكم 👋\nعايز أطلب الملف ده من موقع تدوين:\n\n'
               '📚 المادة: ' + m['name'] + '\n'
               '📄 الملف: ' + p['title'] + '\n'
               '🔗 ' + BASE + '/' + path)
        href = 'https://m.me/' + PAGE + '?text=' + quote(msg, safe='')
        rows += ('<div class="row"><div class="t">' + t + f'<small>PDF - {p["mb"]} MB</small></div>'
                 '<div class="b">'
                 f'<a class="o" href="{path}" target="_blank">فتح</a>'
                 f'<a class="d" href="{path}" download>تحميل</a>'
                 f'<a class="r" href="{href}" target="_blank" rel="noopener" data-msg="{html.escape(msg, quote=True)}">🛒 اطلب الملف ده</a>'
                 '</div></div>')
    nm = html.escape(m['name'])
    cards += f'<section class="card" data-key="{k}" style="--c:{col}"><h2>{nm}</h2><div class="cb"><img src="{cov}" alt="{nm}" loading="lazy">{rows}</div></section>'
    chips += f'<label class="chip"><input type="checkbox" value="{k}"><span class="dot" style="background:{col}"></span><span>{nm}</span></label>'
import base64
LOGO_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAKAAAACgCAMAAAC8EZcfAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAGDUExURf39/fr26fPo2fv22PLnx/z2x/Tr4vfrtfnpp+vhs/znl/71qP31uPnahvzkiurSkdfGkc6xb7alc72hXqyYasGeZvrWd//xjezHcbCPT3FpUGxTLlJHM0c5JzMlFSEeIRcWGAkRGwIIGAANJBUaJjExMW9YLox2TO/UefXIZ5WDWBEOEgISKQEXNgIiSQMpVf7zmufWpum5VvfFWPzUaLSGNwkVMgkxXQY4awc2ZyYnKNmmRui0StKqVgEdQxJBctaWKNuiOSwaDNSbN8aMK8mUNseEF5JsMTlAP4hdIhQiM6p4K+a8ZeurMsiaSU9PTcq3i+21SRI7aIx8XTdEVnV5g2VcSxUvUHyCiFZdaJebo5CIbo6Pj6SdlQICB9XLrn6BdNTQy25vbjE5SE4xEuXVu7KrkRoSCsi8qicXCb2BGevn47q9wuepN7uEKOrd0BUKBrJzE+zj1+bXxq2ur/jGUtrKuJpjEuHOvKhnB+GcJIpVC3NIENKMFcN8DWc6B////xGHBh4AAAABYktHRIBlvZ5oAAAAkHpUWHRSYXcgcHJvZmlsZSB0eXBlIDhiaW0AAAiZTU7BEcMgDPszRUawLaHCOm0+fXT/b+3kQiIdYIGko43399e2grsaBoOTuzG5oOEfixg5BZWOnYTJYcU8iZ5TnLrYMFP6unC8AGHpAjEuLeXedftVCbGKTgOVz+orQEmRFVeA8Kx/Fkzh4Vf9yI51mMzaH5FqMW/Epf88AAAAiHpUWHRSYXcgcHJvZmlsZSB0eXBlIGlwdGMAAAiZTY5BEoQwCATvvMInDAyZ1fe4l7158P8l0TUKVYSGGSr22/bVph6ONF8RMQOKVEZ+Mwk50bPeZKsuLj5zKfJBzg8pEvYf9EjOt0Cq2vQY1C3KsU/VVu1hkxQcguq87r8PLOLLUHz+CpcGsAMPfyy2rZCI2QAAK8hJREFUeNrtnIdbGtsarymKSMcgAaTOgIgMFhBMKAYVJQJSYsRYMh4RW4wKojH2f/1+q8wwmOy9s9s5z33uXSIqCrz8vroKymT/jww5DIVSoezr71co+pRKufx/TdRFUyn7+gYGBtS9A27p61f8rznl/X2DarVGo1ZrtTphwHda7YBOrR1AmIP9qv8RpFw5qNHoDUAHcFqgNJrM5qFXluFhs8loNGrUFBcw/weQ8r5BvdVq1Wteawy2IbtjxOlyuz0er8/HsH6P2xUIOEdGg69MxgFdPzAieyv/e4zyPuNYKGQDQNvw+IjLG2YYhuMikQk0JtGA64mJCMd4AyPBIdMUUhIZ+7+DqJi2RaPR2ExoOO70+FiWS2C0yYku3+zsm8nZt2ggzKTTMWRELqoeGPzXZZT3maKpdDoazQRdYYYF3ebIIHSY783kGzTg61v48u7t7OQcQFqMWMaBvn8TUd5nTmXnU4jOwzARkC4SoXhzRLtJSgiMb9+AgvDl7Zt37968neAWHEMQTQO6AcW/hSifNi/msosp+4gHtItEuMgEBaR4E5MSAREaJqTj3WzE77QMgorqfwcR1Ftazi0u5V3gd0S8rn6i903OIkIMOYn5COE79Pnu3ST33qLu79fp+pT/OJ8C8JZzuXwS6HrxEOGkxMCT2P9EDUUF32HESGBcDYT/tCsqjanccm5pJYlM+4KOOKCgINKPXCEN30gAEd9buETeWwb6+/v/0bzYl1lazi7mA4A3h8goYKQnfHtEJEZ+86brg8TMiHK24DQBofIfIwT5IDSKLhbR4U8BDkXHhDTDUBOLhKITilZGhO/eFsYHlGj8I3wDpfnF1fJIIjGHsCSWnZucIAJOSk2Mxtu3+PMN+qRkEjujMVupKuVg578vony6lKpFi0l2rmcIJY0G8IRoYoHzLSJ8O9njgeTr23ez7z68+xBYG1Qq+/929es3Rmu1DLLuD3go9wkphjoh+pidlCKKSRGnmXeE9O2HDx/evfs4UlX29+n+npkHxqIla9GTIFxC5GLl8NdJ4oECHFzW1+coHrmQekevgfDDm7cgICb8kAyq+wcG+v+GeQettlCpzuLeRFAvgvho9kMyooF9EP048WF9fZY2DCDgLAycD3G0zGLItxgPADfevZtwmvt1A3/ZzPJpvc1ackWo0Sa60UGuIEomxSpCTf3x06cP0nCZnZ3ECRsFDBB++IC+fnj7YRYxbryb8FhAw4G/Rqia1lsNZk+EyIdpiH0p4wS28RyOYgE0svlpa1PsG2aBb5YEC/ZI6MA+vJkFPHRBRobhd2ihDfsrhMppjWHKEo7QJ8Ns9ApnF5JoCDwdkQl2e+fzp7keCd+itEiDGlW+D7NvP7wV8MAREyNqaLlVf4FPq9GO89S1iInB0wikOGiUTKKMjfyT3f3Pzl6CBo2Qt4l+yB9BxDfomw9vINF8JAnxQ8KlgWnLnw1mxbRarQsyKACofNTtRE8UdJoQfXJujvMoG2vy/Yik859F9qXeODuJ++wPIOMHiOVZVJuBtuAy6v4sIfBN6daYiQ2qW098UO2EIYFmHXLHtrzBCalHEJD2YbNIR7ggPGTiWeD7sPEBNPyzhEqjQaN1MMh0E3NzkgCWyEfSC5FVSJNcVV5vyKuJyYLYIc5OSgey8wcwNPLB2VmUsTdmIaIjbqNWrf71SJEb9XrtWnhuAwNMCCbu1mFJJpwQFYxEWJdSWXco+yuRQrcCTr4kRNE8i7DA2BgYLpGmUa1R/2qkyKetVg3ExxzNzpNdiSSWniTRg/AFQKbar6w4lMoqJ8T15ORPCBHfhoCGvm5szHIu42vNr2o4PRbSW8Jz2IQ4m0wSONKkRkimkRQXypdg69oBZaUOHYAjUiiIs2RSBcWGbBaPSQq4IfzIjmg0+oFf4juwxWbMkP8mRAkniEC0WaX6vfTLCOcxagf6nSPKfuV0MjLR5Zukk2YhWDZwCt/ASmLESYTJjmoMhr5fCWBbtFRKJnB+6wGIiIxzL7IhamETCcai0aj7A05olvsPfRvIDQsTNE9SBQnjRtfYXT03Jli7Rq9R/EKARKMhFzch7Q5E/QQzT4oBE6GEiQQbBM+d6q840RKhcpzboCJSVyFqToiIG4gKs25g4I3ZOe+wRv/HbjgdTZVW2NmX9hPMiyckE3MJBJbAfBHqgMFQyarX9AcCSiRhv4MrTBRoqMzhagh33piUzl4AkJgbrhFyJGnT6Af/gLAvuhi1szSzTPSk5jk6mYtsmtY2NxJ40YMaPRLxrYWiIZveMMrwjn5AVPZvc4WCSIeuPn467NvEWm7Ax8QE5RMsDt9wToNB//tuKDfPz5c9Qq+MXWdO6o3I2eYa1pDeeLg5R2Iam70wFIqWQiGrnWcY3kI0rKJAjqDVB7j3/vrugE6rayQQ2iQiREaGx0fSwY9ERGb8tcH4uxVlenEp7WJJ80TwpPmZKJbYDkWjpRn97toGR6egXMCG+KIhB8/5+IYST3unAxFCOBHZ2Brs12o0Gt0ONxGRzGI2ui0Ftn3kyDylUf9eBGdy80F2glYIRJfAiwhchOsGRcIcKkGgR0P6g/UERwzPjFrhlnTUwiQ4vooF1I36oKBgvJ0BRKeemtJOzyFkIViQjjCJ2RARNziXQaP5bSPLTcu5sndO6JClnkcZP25E2IQFxEKIpZDxeB8TcuGjTCmdSpVLawn/Nsbrt5zgRQjoYQ+0Bj30llqtZmjNxxY+fJyUFJpZScEG8zNB9e8UlMH4l8URlkzaup0VwYNPLpI4Pf269dEfdq2VrBixNNhgIwmOZfhmajG3WD6zJgNKtArYP93kGZwfd3QG62uD4fWUefSE8W9u7clPiZnF4idegS9GPGbtb0ooN5/n4swcSQrdFoAIiBRk92UqmVx2sVUJt+olK5g0HTXuJDgOIqOVzxUXF6PWwHuYBmnVunyLZzjOVzh8PWO1Wl9rLG7e3/h6ip/oY4TUlknxenJCmGSzI9qp3+oaDs7buYBkQY3GKEfo4INpyE4VpxcKlWrvU5J3mkPpVHqxdFhgQEHevVTMpWp6qCQ66MVtJzzj49iCaWYGAA0WD7+/hS2HXuG6UAih1kx2101w6ZlgXmnVP6/J8uF2Mc/MiYCiesTEHAi1JT9VXF5c7HU6FxdXAb5uji6Wl6JXflCQ54u5pVRUH6jo1FCy8jwI6CtMz1xfz1gzbn5zj9DhcQWeicNHaBuplpiQC6i1P29eB4vtojsiTSt0pQhbGAbLXaguga/T2fv27Vvn8nOhFYwu5c7Lh34E2MwtpmMGV0Wn0etDbhCQ8Ztiq7Xrayf/EeHJyUUul51uoORD+50J0cpk3jXBWHS6n0o4fNNe4aR9n7DOhkyMEPmK7AJGZ+/7dwD8dnxx+olx2XPnxcw2gzQspqMxg7Ouhdm+HQRkmKHY6motflS4QlwIjzLKNmmAg4ELE91Bik7Erdb9bEHkoHhTdCcomSAidkF0gUjl+M8qxPcd6QcDKC/2Aq1grng73OAB0FlLxWaSbmsoXXMCIP+f2N1qbYRvECwCSW3MFFD5oWmc5m74QoorP97/43qIXGa+v1lhJX0V+Q6LF8H2Zfx7oB7o900Y3791VJ/4h/N22xwAG5/E51M2l9MQPVs84sP8e9vj3VmTBflO5UQ9zCiHSD4tUNdBdsaMlDCCvD/hUut+nMr3Fe+Lbkleod9yBA8AfUxF0em77HS+7cLH8bdvICTAKq787mK7vYNsvLK0lBrThFLZIhg4PJy9y50E9mQqlWha+qwq5aYPL3QXcJ2OdPmQhScizNBPJKyCgGHqd+ISL8kviUTC72d9PJ9MvndsH+4CIwL89h0PxV5yoXhbrvMtCJPcks0QzWVHwMCO+cfzVuUU+OR0oKe53N1xVJIehuH8yWQAOrICfkrMFyFBEpngnLof1mvk9vtbF9vNLBzBRM6cYJ02m9mceWUfH3Ef8bwv0Dj81ul8R4B73zudy9PASft2yM/zC/Gb80wodV6EGE5mlttHFbnqQkUI0XN8W/sY5nlvoL79eciEdkTrqNeZw/EygTEjxOLhqk79opwc3Nzn/SDVnBSQRG+EHZ65nkEXGLFX9lHXEe+t7ICQ3+EDxuVlYKGdc/B8y72w0BxtLiwgAR/bJxXV5YUC0joYWaa8anj4cMBxaFJPaaempl6jYfYTU02QLSHcm+Heo67Tvsg0w/c3qApHpL0B/eIbtQLdNRqr16sw5peKo+5Wq3KMUiKk7AvFZbLZtnt5dz5vNw/svrJ7eE95ubmvuOgAoEIhl3eA7qg+ZDTo9VZU+vQGg0Fj0EzVfYLHC8vzhNUD0+SeTKMoPtwkE93SQTMfHgWzFYuHGGurd3ePT09PxbLd4eYDnzuI4aKj2vM9x+t8oHibndENRNNufmT+wQv4ffBrleKqEvYCnQ36yGgohACthtcAaJgy+bvFICIKCBJapnrnoLv39xAiPXi0fkR8Dij3M1RBxIcAb29vH8vjTt6zfaG4uFRcyq9aNxbefX67ZNVpYpkjPn7TulIegMB9qkMXv79tLqXOzlLpaChWilFE0PC11oGe4sfBOjV6gxTQ/HDjYiXW5boJxmuCRyP6IQMjvtvbp9v2bfvxzOwIez6rlJenl/L1k7KnFW/PW/vVMyU+mTtpyA86Bx3FsYuvDJVS2eziYipdi9YAD/cPr6EF02impj2Rnw6fTT8mmYKqig95Nw1aobei+Y8Z18JjWW3RcjlehPHlKbeUyz4+Li+jy6rZ4Q0cy1SXClngYYSPP6ZDOvVMhh992FcMHBz0depM5dCce3paXJw/S6dTZXvcXozb7a8yZvOYXqPV9m+zPwVkxq0hiY0PwML+bltAdUTlgw0YzeMQmC1eHOEjt6s5WvySxdY+q1b4NYVcId9byPP27FlIp5l5xa8sfO0D+T57A5bhp/ZTdnEpVxxtQmR1H6Z15HbWx006sBy1GHErTJFgnDMhfTcVVu/vRzgcR3OidBwFdKNH8wYqdUdwHI81h6NeCXjCrebDzRMgZra9gQuZQr7p9BZXz6xaW8zudTmUB32D9XAD1CsW2ytNyJ9soVJvrI2Pb2+POxwVZ8AfRo8c2GepJiQusUaJCOcthUrdVGi/vwkQ/fAqn4jIQsVKVtaGqka9zRZNLS2dx6FYlFOZUqk6tF1PtloLD+2nJXOldShXnQZao6tnIU16fjSc/Pa97ziZHEq1l4vPC61wYNNSNcLESTOFhxadslFPmyxrzqSP4TjSE9PUxiYQImMPRQcFPmX+/sZP50WRuYhEwf1Dk2ZKY5gJRdPzgHd+Dj3j+fnS0tLifDpm05u2K16+eftUarR2ZLId6GdWr/Vn2Sa/1tc5PNo054orJ5DUP1dx+puxjkEG1BuMKDzQwOdtTEMBljoWl+AiTGJ9C35OMCOhmlF0wYf7UaFr4YT8AngsU9VYDfCoMOUFB4fe9Lx4Hj/PLYHLp1IoaVg10zsufuE+NRTell/6W6nV2szqedjzXfG5tVYqPrT4yqHRYA1FYyFyjkUPw0AA1RhySq079FGjRVi2sH4qayCjs4FouiQ4oenhfoS6aoSGCNABX0UTQikLAaZAQRzGRTByahHwUijrhqxq7W4lvBCverdl23x89Tq0mufXlGveocx9y9vYVYP8sVgIZReU+15PvZ4icGoCCR/aCgPOzibgso56sSSXgJ995XRaaGmgzrnAMVkhOyNHwIiHqC6BeWAanFpEFl7KLS2Vy6lyJpXJxHBR0BusWt1updWsJreUvKu2Gltt8p3PnmqxlVgb1BrwC5wJlTJlu308D2N83PLKbDOCfbXoPBUQaqvghgmW4RCeXLaFTmxAfium56fFTiafpAYm6sEVFTBkRSegbNFaKlMu2/P5UaerCS3BycnJgtvlHA2+sum1ME/U7SYXtpO7DX7xrLbEO449Q9BJD+rg+Q16W7m48vCM79Vq4UTTah2duEeCdrORQOrqDCjW2CNNd4XHcc2M1LJGMUZW/KIL0pSEAIes4DfIyDMlgHuA5yBPIWYz+ObINWoxatXagYan7vzM52vXef6z0+EO7EIAaDXm4OizG/qbo6MwvmeY794bup/RcZsGYrrq4wJ4XgWAFz4fzLOhgXelsiUCeHFzD81+pBslAMjCX1SMMaDT24Yhx8JzeI+keVY6FkbNGm3/YdJTDzTnz5pJR8Db0Gl1anMcXtRJz72YnjsC8YkzaNboHHwdNY3GDsoF0Ew2CizrSeUyJEpMkKZZcooIlw8CyPIgoNVWDgKc2330G2zCcFleawff8/5WbvGoEHYfgu1s+WdQnGLBjAB9kCsJZzjMtxac46bkUVWmM9v75fJAcv1K9pVh2XA8u6SgdaToZBNcRECMUAE1NrOjuXAiPItUAfqMUkGcZq26zvP5OFSHaV2/Pt6kd0R/C4OlH3SQOwWwR7ZczSQ/alx6tsvlx160PPKR51i+mM0NiEHMCgUnMcfh5SCW2bG4FlonL6VjJMNHn4o821HQoHXwI6N8xTg1nbltnqCpHfyRD2UskrfI8NE7hvmgNojuXe//fNRyLj2fVOWyRl2mgmkpCoGVpbaRFrqimxWKL6SbBLaw7+gFnRQNK8F2fySMzTEtaOhUa189A97RkQ/83Sep6+jh4eID87A+H8M3tFYrzBTqBkP/rvvIzR9Ny+RJmKbK9jHgQ44AynP3eU8XkMXzJJbtcWdiUkzGYkvhQVSRmMxt1jrqmrH8SbgVPvL5KVy30AqsGJRf6zdYo6URpy2k1yoPQYvwgWwvAHHxGTlngXEtt3EYy+P3RS9+dZiPJT7IMkyPeLzjMExNw0oGwwpakrC0T702uyCbhEE9P3os2h1FukJSNfmGckBjTS9BTYKKqZYDVeub7D8NyDUBJ0xuG4x7uY3DWFGEVoE+BHEWyIL0Ockn5tP2V91hhIOJ8B+wIit1SHgOlxM6K8aHfIXrDlqf8IIyfhYI0rxaZ7Cm54vlWsmq0aorcO+vssqVXL6zMKPVmbyM57xdJhOmmzzbbWAE0/U4HO9Au0jTAXD5roKMVEW2G5qiNyQE4xJIhsjNYFux3ue8VmOtpZrPtphVr3YhNz4+rcA00J2fMagDDOttt5eQgn3tmzyDOh4MxrGcRBYhIIIGq0E7oNx1M1Q5KRz5W7aL6H/f2NnZWf9YYCNdRDawg8an9UqBgcrG8kcP5xprrMk/x21WvZP3wR2/HjsuFDsLqdBUnWeZcPtWACwyQpixnNTBGCqN0wBNgWZgQLnNUwNTV0TXqK31Vw5dDEoggBjYuaBNyOnWPit4YIRxCN3d6VUFB6H3Pm9zQTis5G0jJBKvdtY6ncB91GqBn9jwyu05AhwstoM+4n8CHn5yH9UFrpspDerhdIdHmIvnfRWXqCEfrlgOlHInYgXCdZVcJS53qBqsYGOmilaP6BLNVRJp3XrG84lW8wSu6xWe31q/6hwuxNPmEwTIU8ADtPJL8DhOYmGM6cNfF4pR6OK0lhaPBQ2sHSvHeeoEge1dpUqlUDmxgt6vMrTYQUDQ546Pro4tDNJlQrzKdfoR+VxYSBPJ7T1UhHfWjr9VHnJptLwIz7RyW+zHgG07S/No18Q44XkdfhLO7mIG+OBuYSbpqHaUCmWQGNvHo9nIpepUCYDAt4veEkEJCSLujyPQnCixgjJhMa5CCxA8uMOEmNd4vrF2/Ll5m8vj1MEy97fnSmzip7hPTPVSBV3mfJgjGfHkPmPBj+YYVKpOFZcUkGGPhuWABx8j8IjhQ3mfUqVUqOhqIFLslEzb+KAgHsZTyU49JNz5bbr6v80z9bXjtYfb+ALi8yHANgZ8Ktq7PoiAOOxf4dFp04IYnEcjkN94lrfLTlWq01M5AkS/WzADIAwlxB2/Jlcqwd4qxbTpQCkw7jDosXmznL7HRFjNvCLJaKFK/26b5ytrV5WbtosnyQiZWInXVp/i/i6fECe+tV158ITp1hRUl5kTO4QAIMrHeZLMm2bZJUKWOxg2eYAOpsrlA+Wb5+a4Ei/4ymSXfvR4J0WYuxftVWxoFWYM4Ad4NlNkKCWenR3n7UqLx6HoY26IifuKy3a/UCNFC/uCRtnucwv+0i8WMvR6h3GMnsq3aYVpmvENKjm40LgSAJXyweLDAnQa48LCagVCkHE/3N8/PzefVw7wbgnyxR0e5YB7E1X0EDTYcdzfuLEDgl9AHsRR3Jd7KhdoBHPQfxDA0apcPgzOwPl9qHzQ2gA8Kvkp4hEBTYQYfNxr6u9TAOB4iyQPEwVEydNHW+iTheYBMalcthdGxskbsV+qECC/XS+OEP1AKW/7Nodr8dJyKkCbBaFXgfiQyxXBFjRt7vq2qYIrLYsFOyWC7VDAB+Op4vRUpQAFnQP47LHSRdyhNSzHBpd9xs5KU0prIS/H+RA+k+gBino52aBACjZWbrwEEGA8tJKoFpdTToZEsdBXhu2XcnnfA+/z16s6nW6EZGwwiMt4qrpUKC7lFgzo40eMF5eXaIWwwQfR4eh+ZYc2kS27EvPKd7vdDtqseMbKIqgKqm8rRpx5UNBAyl9p4gBmYRrKup9ucbMgLz+m6kyEdkIc2rJhRkxwj2n4Y4teb1BrHQwR18c39aeXaEB3hHMEmPiSADr4V7qBgf6+/kEvyXAn9n5ynPsbbfVp4oOwwmlSJdtEtwAgyY1XaN5w46UOyEZY19NtBgNmHs8cTILOOPHw2dHbuUwnDFOsxaAXWuNFQPMFHirig2HebbrEN0CasesGdGgrO4DJ+YUyOhkAnx3sxWLj3cyoyADRYUCQqHBiPIbfjjRJq4aEYp1Pt2Teac6lxxmkn7A2zbrMyEuq4Nz5s1QopNnmsdsiH6yihfNOR/GZJ2ZbwD9eXCjqMMMYQHvZSvwrH39kR+9kA+YDtICFPCRMXtKwAmqNAjLBJvpDEmWgJ8qLK17SjeGQXXl6qmJAW3be4pOu0bH5aeQix+AiI/PzqZp+m6HdPb+wCzgHaPthMwmj8P6YbEV0FE7+Qa3F76jr/w+eY7qqer1eA4QAyEimmq2qAq/9K1QuVIxdF1hNlfwrvFoXsS+GYYpP7Wkc4aa7O3MBvTOJmpj12hU4DcCjjWRzS/Gii/GR5opPXqDdpQ5cVNi0HcrX6Tj5Z7wCqDHo1cc7a2uHRmvIhgi1uz4+0NjcbOCP+qajo8BbF4rO+0AgUNmTU4MfA6yX8YkLMN7i8hNZITy4uysF0L4ZXaNj3RkcZJdenn8ortw/L7TItBEAG5ff6ej0gZTfv39DtAedjtHFL2SmQDO8GIZWjKIhGyGc9vFBOd2PRW+wFHdXFChSKN+p/JAXEgyZJCSzyzkycVek5kMVTljhR6siJTldxuHDC+4TUnpI13B8IALC+I52jsn3MCs7OdcjuFg0nU7V0DkatDqnN0ztMuEgGBQFO9b8AHttByMqLi+FkNkW+MghBNaZfVqi/VnmLDbOFugSOnA4jeT17nRnddjCfr6h+PYd7cfufu+gTQays40ITTAD5x9StmgtjVY3azW8eBjCK6q7/FFRgVpGhCMSdvqQiuR2VN77oISw3fXqBLuSfTLTHtw2fz0k7kDAhHCkRDuRpABI6gtfuUQGFbzwO+Hb/fatUx1Gvc5JMRVdXMrl0JZIdKZUnbHaANFQhZRIAYGpD8EdfBfMfKk4xb+7rPqpfekaKnt+92gSVljParYCeaMS5ECOd9potfzaXVJAnX7lgpj1+zdkos4BNjcIuGu2u8nE/Sa+eH6eW5xPR2P2pDlks82MWfWH/En59BTF7cUliSt8N0xIzAzspjpxJE5Y6U0u3j0eUMDBdE1fERYwOR/vylwKPVuLNLcow/jWTzuC/62NVI93v+/u7h5/q1aH7UE3ldp9kzsDxPh5vskHjOnrWGgsZBjn3ZkLJQbswwYWHPgCMYKGKtVF1YEaJ5yjyWo+6zx7XBTWqE+jaWuDKZDo9vl4T+qbsEO+t8niDMYUGnsq/NqR430PnjwUlxZTi+XFp2K73WyJaa71EF+azxbvF1r8eCyVjtkgzdchN4PHEfUQ2bfjatCyC4AXJFOZzHZIiWSqRvciIlx+9S4j7pPYrmfMXIEjFoZYjVdpv4FWPD9/Wtv5vHuquiCegxSsuvmF5kM8n79ZWXluevgWWYOg3YDbhfa9k6b5TBqt7huTvDsXhGbVbi+X4Qq+zT83H9rFIL7Jbi/mHxi+7sdNAivsLfoXVx+rIqApGjPuCwLCM42mLmQEEMIft8CqPhJ+EL3f96bzeEHQ+B57qN3sF9ZHJMM7BKGSSV9HrUNQIR4eVlbyaIsgv7Jy/zACHnHUfMY35vMPziN+we6Auiqsk6DhWl3NdkTAi1jM4OAKEXp6gnefD5GOA2XR09NL5D4XfX1Evs7uK9Tb1TUzYzA95C2ls+GksDYnFrSAeTG3ND+fTmeMzhfrvj+Ok5X0OM90qzAyZbB2l5Jsx5ZC1iGyRoH7Dn70fFdG0iekAEgEKMVi83a+H+wON+FBHVprLB118hZrbfGOEorPmNy2zedyS4vz8/Mhyx/Q8e586noc51pxhTwy58/UVs0SQGPIagyAF5L9OXSWrSjUSESooHUXmXi3/ACP2tBqrLGz7NLQ1EztbPnJEkCAyc2Ks1Kpb5uNsbv5bDaLEqLZyzMvFJT+eOSMp9OxPM8zkiydmEs4a7X5Awlgx2YDGycwIemiikCowHAgHw7ACyxgtdhEBq5qDaBgdjljsNbulttZsKOPr8/YxmZmrDNo4/sMALPn81Ho/32MOEcXJl/km7ArmEmvroZGhVol7CfOsfbrWkp6MEVus+qrREGIE3RvdzF/DHwAh8oTyv+QFTrH5XyTvPLq1Fjs7OzGpbeCgtkRPC/K1x4BrVa7vl49O7tDfGU3T5pDpnegKAo4Mtdnq/O1jIvvAtIckyzValWZrNfGmgp6AQnshUjDlZu1Y9SrYcI+SKl71XIxf4KVCPNHZmu0Fm/xTv31XWqEuOBoDcCua9cYcD57N0/+Wlxw9zEMeXDGUxk3R9N32buz6+ARllYoc1hC1jFTS3V6AC9CesMQU0jgYkxeY6v5fB+0HO+iYx2db8eHw4DnEkwECphn7ChBO2OxEXxTGADvzs5Wr2sg4urZaraI6ks4HPbBB5D5SM/P+J0NSyZ1l33MZc/S8QAtpiRHC0kwGquZZb3DZIMwSSQSxMbEr8MLTZSt8vlgESWxFaGgkd+60WtHPe2ocNto+g6ZeBVJOJ9347mnz+v1+gAR/6k/UHFYMuWl5fby8mN2fj5OahAj6bOwhUdnQmnTC8ADm1Wz7SvQnlqcgqGZdvPh4cHVJLsyLSQJfbqeyESvyZmGxHcN3WB8Bf15q3WE9ufCrTAf9gbeO/5jGcqkHpfb7faXL8C3SN1ZXJin69ggYCZWy7w8/iYv2azTAejDcC70vagLfNjtGgkG7fZhMwyTqVodGrJYtrfXHHUn9O1Jj9eH6VstuqFJ7+VNvnfWG9uWIXModH12d/e4vPzly9PTl8dcfNRNA1sQUHDCBOeM1dJV2csxHQoZtrkCMbLghzhg3SP5Yi6bBetdr9auQ+jMCz15MPVa89qAPqeNRpPJPO4YHamPjNRHHcG1ccvQkLk6NjZmwIdu0JGl7N0jIgTx4iuuI76XT8yCIGC5Viv/eBBYXpoJTQcSftJ2+dBAVWgkXj5bvVtcisPIx+1xKPiZjNlsM6L/8vEaZkjQkVrJaSyErZ0Sjo51jwOhI1UoNd7dgYuezcfzaKcCr64yZKGSArIJ9G8bEuxo7WzxRwFBQqh3h75CAdKhn2RDb/1VKbWUHx1xufFm7NGR291supBTOh9GR/Ng8ozZNoZOOQERzOc0BjyMBsw8Iw6KeZ0uj482T6gT0N0KYcMgwZGpecSfOjsr/+wktRz1bhXaMgBf8j9DdofrKMz/bISB9ghtuwPxw8hofhy80zZmMNBzJ6+JhOiI92vwBKu1lLHHR5/FXV2mmx2F9VzaJyTYPKTQnwmIJCxZq8mCP+IHEX0Vh9MjKUu8uNHL/LArTWOjhU8J5AHW8moIBdNYyWwrjRnGovGbZyQcWQPt7vuhwQlr9WTpKsEGyrms/een+UHCmKbhBUIoygW03eJDRYpCMeLLps/xA6mEudVC4rohi97f3N7eA94JOhQQDvMSNsl+EFm0R5Ne1v6YezqW/ZzwIBoqGd/7IRn6/RGcr33Mbw1eRH1BGmZQskQOe3J0gjwADTfi693L7W4fd7+FIjeSaz/ZZb81jNGo9dBf8MMFleSf4rE9P4UFWJ6RcOJi3aJO6nYveLyonoTxX+Mc63uhnTiS5dunYuc3AS9LsbTR4S0Ukn6SaHw4Z7M+sd4zQl4goGwPLy/hRuUNYXm8hA49EMbyMaJmyPOYHkYmeHtzOyT77TEdi9am33sAEBFy5ISI6C5CyhJ3ZNGMPixs6BFGaLtw14J2jOF3/rDX7/UjPHHLUdzo+3Ewozf3N8Xfe4un3FarlarohDNkbB9ZU8fnltDGXWPdQ/dq/UxjHz3g/v7+5uZHtDbnZ5lAg4HJKX4xPvz3fONjw+/3o0YGHimxD+zraPmA2axsNMjWvdQB0cp48eH+/rvs90ZfKFrTbyddYGPO5xfXrLF++42CuPu6tckk/YnGx82d9U1A+rjzkd+/YuGT8aPtT7TBsJnc2kTv5GDw0iezX2HXC18LqA9Zb+xv8dK9Zvqdx35/f1+V/f4YDMWi6jVXIOlH/bUfLVKilUo/x1a2vu7vr/ObV++ZHXanUrm6SmwGKp8AMPkRHr2xucWsV7bg2fl9/+bXdb6x/qmyVdja8vtYfv3Kv7/JX72/8rNbO/z65v4Ww3o8SU8yCdd+6jbh8ZX7+99IgZKhD8WsA3U3JGx/gn0/Pj6+PT6+FqyDIl+/VtavPu59+lrY299a39z7Grha39z51GD2vxaShavNLX5rc8u3fwpQX/e/eipbcFPj6goUbnzdAtGYnU9f97d2vlY+7cCLYRzjwbXttfG1bRepJMxa8f6+ePlHfDK5fmZGs+sMFPyosfEJxRJs/XF9a+vT1g7+pGPnanOzwrDw89XW/jpz9bGxeYV/2Nrah+vCuufTKRj/66erQmXn49XVDvwG3RmouW7iwqWYd8Tvb/KmP+STyZRQ7nVVkLCAukc8TUngSg6kjU0Uu5X1giSpCFvzDLO1hXej6O2VTfAzUDPBVK54prC3KWYmlv8xjPnKq5ubmz9yQDL61RqD9hDcEDPS0xvQbcA3+xvoHOLGfgIf8eoegyESF4S2Ez9lowHh7d/3oWOVoFCBdqUs++LcAQ5lvjIMGdD8i2/RVmqsM5ptT6AAI5KICMdupUQ9p2B6Tj5xrGRfnOtRiWN/GCQncEzA3L65Gf7lfxQwMBO7Njb8iC9S6C7/d8/ACGzCoSfx2empIvKtKC4nQfT14NLtjYC52G6/+uMAEQPFCE2wvuGjy64RYYsnQqeuktF7lEC8iZMi/AhK5YN+Cd3MB8zn7WL5V94/LhKOwaR/bJMrCG8+6p6g76XrAr28QTT9CyqOJHvxjA7jZwLV8y/n5YM/wYdq3upZ1rbJFiYiImP3CH3PgSzBrC/hWVHLnp3ybp/A4a8cX6met7/8ST4IlNDqXTbU4AoTEj7JQaceG/98sILxeyLGxxEvhC+ohQC+UrGds/9ZPplMUcpmH6MN6bs9uIi4Bt/DwUo2SnvIBQek/imNZw6Jh5qvhu38/M/al2oYzT4up7YL0nfKiAEjcUcp3kvyrni9eQfHBmrmfNu25eVcpvMX+GQyVSn7+JQdCnCRiDRWXkaLCMhGehElma+HlhWMzDHJQ1s2mx2++Et8KFIel9tfhvA+3oRUQlFAchhQhOohjHDSuiImGsrt8/m9fMUUm5+fN/96/vthGLNA+KqBJOwJ5h8Nim7vjRZ8jrO3igiigoI+P+PdVlvT1+lfrW8/H4OLX9rtc0tAamVxW48To4YT30cmnMaTxrgARi7o4Av0woxzV43exWD6O3gw+s6+tG/br+qRuYlI5IWIIigrvp/mZ8lckgQ5EhwQHXxjEK2PlP5K+PYOpe3L7e1t3P6e63VCUUWOHnv9IdFQVGrdniTDBw4NM1bDWPVvuF93TOeA8NbuCHATBYmR5ySAEu1e2Bj9MiIkHcrHe9eM12mbtWT6h/4DYV+mDYRtu6PQ+ya9bqAIkSy8p0eiohDuXfWYijmzmIrFzH8t+/10GM9vMWK94IvM4Q6nICabbkhHXnQ7pB3nuIiknDCMazxzvryYylT/0X/UqRwGwJvbc3s9yZH3gL6sGz0pWmJlSYKGyTPrWrO328VcbvgflI+MA/sNUrFoD+4nWHRkGz07focZ12tQSbtNUzMGTMB8xO8MFm/ub9tt+/G/8J9Y5ab4LTZ0ebyO/tlpoUAJf1AwwkUkXRZxUOhOA/UgTHxhapSv/vl/9faLiHaCaH8VrBQ4HycsF+PlEAToQ/8QBIvnE6RDi6YQGElnMH//8Hx/f79iuZD9C/pRxF3woDZk7lzZPj4SQItCXMLP+eHiQ6gFSRsjpEiGCYN2wZvn52cgXLH8I6nvd8becLz9hDZjcvMZu8P53ovW0zhEWECAiJXDsuKpM+tBcMX75+eHByBc+fxv46FxaSoXc09flr/ksvPR6CtLcMSZ9JMFQLoyjNcp/cmKI7hWhKgAPPT5HDw+/S/goSHvVDPx7DK0covZdC06Y7WVzK8s2+iNs41GY62xvW2xDA2Xl86L92QA3ejnfzyx/P7oTJszS4vzZ6k0PgcFldVKDpaFotFaej633G7jiLoBx3t2/LfpiI6qQZMtg/69N3lnvQ29ifbs7Cw7f4ffwt1u39zePzysrB3/1Y75H6G8mDaWSplotBQLxWK1dBrteMFkBuS7WckHPx+fyv69pPLrlIrOwa7JbB4eHi6X7WX78CtL9XB3778VEv9//N89/g9g8rJNjtdCwAAAAABJRU5ErkJggg=='
open('logo.png','wb').write(base64.b64decode(LOGO_B64))
has_logo = True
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
.b{display:flex;gap:6px}.b a{flex:1;text-align:center;text-decoration:none;font-size:16px;font-weight:bold;padding:12px 4px;border-radius:10px;color:#fff;white-space:nowrap}.o{background:#16a34a}.d{background:#1f3a8a}.b a.r{flex:1.45;background:#1877f2;font-size:14px}
#ts{position:fixed;right:12px;left:12px;bottom:16px;background:#0f172a;color:#fff;font-size:14px;line-height:1.6;padding:12px 14px;border-radius:12px;box-shadow:0 8px 20px #0005;opacity:0;transform:translateY(16px);transition:.25s;pointer-events:none;z-index:20;text-align:center}
#ts.on{opacity:1;transform:none}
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
function open(){var s=null;try{s=JSON.parse(localStorage.getItem('tw_sel'))}catch(e){}boxes.forEach(function(b){b.checked=false});ov.classList.add('on')}
function close(){ov.classList.remove('on')}
document.getElementById('all').onclick=function(){save(null);apply(null);close()};
document.getElementById('go').onclick=function(){var sel=boxes.filter(function(b){return b.checked}).map(function(b){return b.value});if(!sel.length){alert('اختار مادة واحدة على الأقل');return}if(sel.length==boxes.length){save(null);apply(null)}else{save(sel);apply(sel)}close()};
document.getElementById('chg').onclick=open;
var ts=document.getElementById('ts'),tid;
function toast(m){ts.textContent=m;ts.classList.add('on');clearTimeout(tid);tid=setTimeout(function(){ts.classList.remove('on')},7000)}
function copy(txt,after){function fb(){var a=document.createElement('textarea');a.value=txt;a.setAttribute('readonly','');a.style.position='fixed';a.style.top='-1000px';document.body.appendChild(a);a.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}document.body.removeChild(a);toast(ok?'تم نسخ الرسالة ✅ لو مش ظاهرة في المحادثة، اعمل لصق (Paste) في الخانة':'الرسالة جاهزة تحت: انسخها والصقها في المحادثة');after()}
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){toast('تم نسخ الرسالة ✅ لو مش ظاهرة في المحادثة، اعمل لصق (Paste) في الخانة');after()},fb)}else{fb()}}
document.addEventListener('click',function(e){var a=e.target.closest?e.target.closest('a.r'):null;if(!a)return;var m=a.getAttribute('data-msg');if(!m)return;e.preventDefault();var u=a.href;copy(m,function(){setTimeout(function(){location.href=u},1300)})});
var s=null;try{s=JSON.parse(localStorage.getItem('tw_sel'))}catch(e){}
if(s&&s.length){apply(s)}else{apply(null);open()}})();'''
page = '''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>تدوين | عينات الملازم الدراسية</title>''' + fav + '<style>' + CSS + '</style></head><body>' \
 + '<header>' + logo_img + '<h1>📚 تدوين</h1><p>عينات الملازم الدراسية: اختار المادة وافتح العينة</p></header>' \
 + '<div class="bar"><button class="sel" id="chg">📋 اختيار المواد</button><a class="ord" href="https://www.facebook.com/share/19td5gaSTP/" target="_blank" rel="noopener">🛒 اطلب الآن</a></div>' \
 + '<main>' + cards + '<div class="empty" id="em" style="display:none">مفيش مواد مختارة</div></main>' \
 + '<a class="fo" href="https://www.facebook.com/share/19td5gaSTP/" target="_blank" rel="noopener">🛒 اطلب الآن عن طريق صفحتنا على فيسبوك</a>' \
 + '<div id="ov"><div class="md"><h3>اختار المواد اللي عايز تشوفها</h3><div class="lst">' + chips + '</div><div class="act"><button class="all" id="all">عرض كل المواد</button><button class="go" id="go">عرض المختار</button></div></div></div>' \
 + '<div id="ts" role="status" aria-live="polite"></div>' \
 + '<script>' + JS + '</script></body></html>'
open('index.html', 'w', encoding='utf-8').write(page)
