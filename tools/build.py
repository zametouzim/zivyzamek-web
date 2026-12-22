#!/usr/bin/env python3
"""Sestaví data webu z obsahu, který se upravuje v administraci.

content/akce/*.json   -> data/akce.js  (window.AKCE, window.ROKY, window.HERO)
                         data/rezervace.json (akce s rezervací; čte ho skript rezervací Google Apps Script)
content/web/*.json    -> data/web.js   (window.WEB)
content/stranky/*.json -> data/web.js  (window.WEB.stranky, vlastní stránky v menu)
Překlady: každý soubor má česká pole v kořeni a anglická/německá pod klíči "en" a "de"
(Sveltia i18n „single_file_default_root“). Výstup window.L10N = {en: {akce, web}, de: {...}};
co není přeložené, chybí a web použije češtinu.
Fotky akcí: zmenší na 1000 px a vytvoří náhledy v img/akce/t/.
Plakáty a fotky suvenýrů: zmenší na 1400 px.
Ukázková administrace: admin/demo/data.js a admin/demo/config.js.
Adresy stránek pro vyhledávače (program/, akce/<id>/ …), sitemap.xml a robots.txt: tools/adresy.py.
Spouští se automaticky na GitHubu po každé změně (.github/workflows/build.yml).
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TAGC = {'Pro děti': 'kids', 'Přijďte pomoct': 'help'}
LANGS = ('en', 'de')


def split(d):
    """Rozdělí soubor na českou verzi (kořen) a překlady {'en': {...}, 'de': {...}}."""
    if not isinstance(d, dict):
        return d, {}
    return {k: v for k, v in d.items() if k not in LANGS}, {l: d[l] for l in LANGS if isinstance(d.get(l), dict)}


def localized(cs, tr):
    """Přeložená verze: přeložená pole přepíší česká, chybějící zůstanou česky."""
    out = dict(cs)
    for k, v in tr.items():
        if v not in (None, '', []):
            out[k] = v
    return out


def md(text):
    """Jednoduchý převod textu z administrace: řádek = odstavec, **tučně**, [odkaz](url)."""
    out = []
    for line in text.replace('\r', '').split('\n'):
        line = line.strip()
        if not line:
            continue
        line = re.sub(r'\\([\\`*_{}\[\]()#+\-.!>])', r'\1', line)
        line = html.escape(line, quote=False)
        line = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', line)
        line = re.sub(r'(?<!\*)\*(?!\*)(.+?)\*', r'<i>\1</i>', line)
        line = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+|#[^)\s]*)\)',
                      lambda m: '<a href="%s"%s>%s</a>' % (m.group(2), '' if m.group(2).startswith('#') else ' target="_blank" rel="noopener"', m.group(1)), line)
        out.append(line)
    return '\n'.join(out)


def relativni(v):
    """Administrace ukládá obrázky jako "/img/…"; web běží i v podsložce, proto cesty bez úvodního lomítka."""
    if isinstance(v, str) and v.startswith('/img/'):
        return v[1:]
    if isinstance(v, list):
        return [relativni(x) for x in v]
    if isinstance(v, dict):
        return {k: relativni(x) for k, x in v.items()}
    return v


def load(path):
    with open(path, encoding='utf-8') as f:
        return relativni(json.load(f))


def akce(tr=None):
    items = []
    for fn in sorted(os.listdir('content/akce')):
        if not fn.endswith('.json'):
            continue
        a, loc = split(load('content/akce/' + fn))
        o = {'id': fn[:-5]}
        for l, t in loc.items():
            x = {k: t[k] for k in ('title', 'when', 'short') if t.get(k)}
            if t.get('text'):
                x['html'] = md(t['text'])
            if x and tr is not None:
                tr[l].setdefault('akce', {})[fn[:-5]] = x
        for k in ('date', 'title', 'end', 'when', 'ucinkujici', 'vstupne', 'vstupne_castka', 'short', 'poster', 'photos', 'tag', 'titleTodo', 'skryta'):
            v = a.get(k)
            if v in (None, '', [], False):
                continue
            o[k] = v
        # účinkující: [{jmeno, typ = druh z administrace}] (starší zápis = jen jméno → Jiný jednotlivec)
        if o.get('ucinkujici'):
            o['ucinkujici'] = [u for u in ({'jmeno': (x.get('jmeno') or '').strip(), 'typ': x.get('typ') or 'Jiný jednotlivec'}
                                           if isinstance(x, dict) else {'jmeno': str(x).strip(), 'typ': 'Jiný jednotlivec'}
                                           for x in o['ucinkujici']) if u['jmeno']]
            if not o['ucinkujici']:
                del o['ucinkujici']
        # vstupné: Neuvádět = nic (řádek se neukáže), doporučená částka bez čísla = jen dobrovolné
        if o.get('vstupne') == 'Neuvádět':
            del o['vstupne']
        if o.get('vstupne') != 'Dobrovolné, doporučená částka':
            o.pop('vstupne_castka', None)
        elif not o.get('vstupne_castka'):
            o['vstupne'] = 'Dobrovolné'
            o.pop('vstupne_castka', None)
        o['date'] = str(o['date'])[:10]
        if o.get('end'):
            o['end'] = str(o['end'])[:10]
            if o['end'] <= o['date']:
                del o['end']
        if o.get('tag') in TAGC:
            o['tagc'] = TAGC[o['tag']]
        if a.get('text'):
            o['html'] = md(a['text'])
        r = rezervace(a.get('rezervace'), o['date'])
        if r:
            o['rez'] = r
        items.append(o)
    items.sort(key=lambda a: (a['date'], a['id']))
    return items


def tipy():
    """Tipy z okolí: plakáty akcí sousedních obcí na hlavní stránce. Česky vždy, anglicky a německy jen s hotovým překladem názvu."""
    items = []
    if not os.path.isdir('content/tipy'):
        return items
    for fn in sorted(os.listdir('content/tipy')):
        if not fn.endswith('.json'):
            continue
        a, loc = split(load('content/tipy/' + fn))
        if not (a.get('nazev') and a.get('plakat') and a.get('datum')):
            continue
        o = {'id': fn[:-5], 'nazev': str(a['nazev']).strip(), 'datum': str(a['datum'])[:10], 'plakat': a['plakat']}
        for k in ('cas', 'popisek'):
            if str(a.get(k) or '').strip():
                o[k] = str(a[k]).strip()
        odkaz = str(a.get('odkaz') or '').strip()
        if odkaz:
            o['odkaz'] = odkaz if re.match(r'https?://', odkaz) else 'https://' + odkaz
        for l, t in loc.items():
            if str(t.get('nazev') or '').strip():
                o[l] = {k: str(t[k]).strip() for k in ('nazev', 'cas', 'popisek') if str(t.get(k) or '').strip()}
        items.append(o)
    return sorted(items, key=lambda t: t['datum'])


def rezervace(r, datum):
    """Rezervace u akce: zapnutá je přidáním oddílu Rezervace v administraci, musí mít počet míst nebo termíny."""
    if not isinstance(r, dict) or not (r.get('kapacita') or r.get('terminy')):
        return None
    ceny = [{'druh': c['druh'], 'cena': int(c.get('cena') or 0)} for c in r.get('ceny') or [] if c.get('druh')]
    if not ceny:  # akce zdarma: jen počet osob, rezervace se potvrdí hned
        ceny = [{'druh': 'Vstup zdarma', 'cena': 0}]
    # termíny (skupiny) s vlastní kapacitou; bez nich jeden termín "" s kapacitou akce
    terminy = [{'cas': str(t['cas']).strip(), 'kapacita': int(t['kapacita'])} for t in r.get('terminy') or []
               if str(t.get('cas') or '').strip() and t.get('kapacita')]
    if not terminy:
        terminy = [{'cas': '', 'kapacita': int(r['kapacita'])}]
    out = {'terminy': terminy, 'uzaverka': str(r.get('uzaverka') or datum + 'T00:00')[:16], 'ceny': ceny}
    if not any(c['cena'] for c in ceny):
        out['zdarma'] = True
    return out


def stranky():
    out = []
    for fn in sorted(os.listdir('content/stranky')) if os.path.isdir('content/stranky') else []:
        if not fn.endswith('.json'):
            continue
        s, loc = split(load('content/stranky/' + fn))
        o = {'id': fn[:-5], 'nazev': s.get('nazev', fn[:-5]), 'menu': s.get('menu') or s.get('nazev', fn[:-5]),
             'v_menu': s.get('v_menu', True), 'poradi': s.get('poradi', 10)}
        for k in ('nadtitulek', 'perex'):
            if s.get(k):
                o[k] = s[k]
        bloky = []
        for b in s.get('bloky') or []:
            b = dict(b)
            if b.get('type') == 'text':
                b['html'] = md(b.pop('text', ''))
            bloky.append(b)
        o['bloky'] = bloky
        o['_tr'] = loc
        out.append(o)
    out.sort(key=lambda o: (o['poradi'], o['nazev']))
    return out


def stranka_l(o, t):
    """Vlastní stránka v jiném jazyce (bloky, nadpisy), nepřeložené části česky."""
    x = {k: v for k, v in o.items() if k != '_tr'}
    for k in ('nazev', 'nadtitulek', 'perex'):
        if t.get(k):
            x[k] = t[k]
    if t.get('menu') or t.get('nazev'):
        x['menu'] = t.get('menu') or t['nazev']
    if t.get('bloky'):
        bl = []
        for b in t['bloky']:
            b = dict(b)
            if b.get('type') == 'text':
                b['html'] = md(b.pop('text', ''))
            bl.append(b)
        x['bloky'] = bl
    return x


def images(items, web, tips=()):
    try:
        from PIL import Image, ImageOps
    except ImportError:
        print('PIL není nainstalovaný, obrázky přeskakuji', file=sys.stderr)
        return
    def fit(path, size):
        if not os.path.exists(path):
            print('chybí obrázek', path, file=sys.stderr)
            return
        im = Image.open(path)
        if max(im.size) <= size and path.lower().endswith('.jpg'):
            return
        im = ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((size, size))
        im.save(path, quality=82, progressive=True, optimize=True)
    for a in items:
        for p in a.get('photos', []):
            fit(p, 1000)
            t = p.replace('img/akce/', 'img/akce/t/') if p.startswith('img/akce/') else None
            if t and os.path.exists(p) and not os.path.exists(t):
                os.makedirs(os.path.dirname(t), exist_ok=True)
                ImageOps.fit(Image.open(p).convert('RGB'), (192, 144)).save(t, quality=80)
        if a.get('poster'):
            fit(a['poster'], 1400)
            # malý náhled plakátu pro seznamy (zobrazuje se max. 160 px)
            t = os.path.join(os.path.dirname(a['poster']), 'n', os.path.basename(a['poster']))
            if os.path.exists(a['poster']):
                if not os.path.exists(t) or os.path.getmtime(t) < os.path.getmtime(a['poster']):
                    os.makedirs(os.path.dirname(t), exist_ok=True)
                    im = ImageOps.exif_transpose(Image.open(a['poster'])).convert('RGB')
                    im.thumbnail((320, 640))
                    im.save(t, quality=80, progressive=True, optimize=True)
                a['posterT'] = t
        sdileni(a, Image, ImageOps)
    for t in tips:  # plakát tipu z okolí: zmenšit a malý náhled na kartu
        fit(t['plakat'], 1400)
        n = os.path.join(os.path.dirname(t['plakat']), 'n', os.path.basename(t['plakat']))
        if os.path.exists(t['plakat']):
            if not os.path.exists(n) or os.path.getmtime(n) < os.path.getmtime(t['plakat']):
                os.makedirs(os.path.dirname(n), exist_ok=True)
                im = ImageOps.exif_transpose(Image.open(t['plakat'])).convert('RGB')
                im.thumbnail((320, 640))
                im.save(n, quality=80, progressive=True, optimize=True)
            t['plakatT'] = n
    for g in web['suvenyry'].get('polozky', []):
        if g.get('foto'):
            fit(g['foto'], 1000)
    for f in web['zahrada'].get('fotky', []):
        fit(f['src'], 1400)
    for st in web.get('stranky', []):
        for b in st['bloky']:
            for src in [b.get('src')] + (b.get('fotky') or []):
                if src:
                    fit(src, 1400)


def sdileni(a, Image, ImageOps):
    """Obrázek 1200 × 630 pro sdílení akce (Facebook, WhatsApp): plakát celý na rozmazaném podkladu z plakátu,
    bez plakátu první fotka z akce. Bez obojího se sdílí obecný obrázek webu (img/og.jpg)."""
    src = a.get('poster') or next(iter(a.get('photos') or []), None)
    if not src or not os.path.exists(src):
        return
    # v názvu otisk zdroje: po výměně plakátu vznikne nový obrázek (a Facebook nevezme starý z mezipaměti)
    import hashlib, glob
    otisk = hashlib.sha1(open(src, 'rb').read()).hexdigest()[:8]
    cil = 'img/sdileni/%s-%s.jpg' % (a['id'], otisk)
    a['share'] = cil
    for stary in glob.glob('img/sdileni/%s-*.jpg' % glob.escape(a['id'])):
        if stary != cil and re.fullmatch(r'[0-9a-f]{8}', stary[len('img/sdileni/%s-' % a['id']):-4]):
            os.remove(stary)
    if os.path.exists(cil):
        return
    from PIL import ImageFilter, ImageEnhance
    W, H = 1200, 630
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    if a.get('poster'):
        pod = ImageOps.fit(im, (W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.LANCZOS)
        out = ImageEnhance.Brightness(pod).enhance(0.55)
        pl = im.copy()
        pl.thumbnail((W - 80, H - 60), Image.LANCZOS)
        out.paste(pl, ((W - pl.width) // 2, (H - pl.height) // 2))
    else:
        out = ImageOps.fit(im, (W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(cil), exist_ok=True)
    out.save(cil, quality=82, progressive=True, optimize=True)


def heic():
    """Fotky z iPhonu (HEIC/HEIF) převede na JPG a v obsahu přepíše cestu, ať je zobrazí každý prohlížeč a dál se zmenší jako ostatní."""
    try:
        from PIL import Image, ImageOps
        import pillow_heif
        pillow_heif.register_heif_opener()
    except ImportError:
        print('pillow-heif není nainstalovaný, fotky HEIC přeskakuji', file=sys.stderr)
        return
    done = {}
    for base, _, files in os.walk('content'):
        for fn in files:
            if not fn.endswith('.json'):
                continue
            path = os.path.join(base, fn)
            with open(path, encoding='utf-8') as f:
                text = f.read()
            found = set(re.findall(r'"(/?[^"]+\.(?:heic|heif))"', text, re.I))
            changed = False
            for src in found:
                old = src.lstrip('/')
                if old in done:
                    text = text.replace('"%s"' % src, '"%s%s"' % ('/' if src.startswith('/') else '', done[old]))
                    changed = True
                    continue
                if not os.path.exists(old):
                    print('chybí obrázek', old, file=sys.stderr)
                    continue
                new = os.path.splitext(old)[0] + '.jpg'
                n = 2
                while os.path.exists(new):
                    new = '%s-%d.jpg' % (os.path.splitext(old)[0], n)
                    n += 1
                im = ImageOps.exif_transpose(Image.open(old)).convert('RGB')
                im.thumbnail((2000, 2000))
                im.save(new, quality=85, progressive=True, optimize=True)
                os.remove(old)
                done[old] = new
                text = text.replace('"%s"' % src, '"%s%s"' % ('/' if src.startswith('/') else '', new))
                changed = True
                print('HEIC převedeno:', old, '->', new)
            if changed:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(text)


KAL_WEB = 'https://www.zivyzamektouzim.cz/'
KAL_TEXT = {
    'cs': {'misto': 'Zámek Toužim, náměstí Jiřího z Poděbrad 1, 364 01 Toužim', 'vstupne': 'Vstupné', 'vice': 'Více na', 'nazev': 'Živý zámek Toužim: akce na zámku'},
    'en': {'misto': 'Toužim Castle, náměstí Jiřího z Poděbrad 1, 364 01 Toužim, Czech Republic', 'vstupne': 'Admission', 'vice': 'More at', 'nazev': 'Živý zámek Toužim: events at the castle'},
    'de': {'misto': 'Schloss Toužim, náměstí Jiřího z Poděbrad 1, 364 01 Toužim, Tschechien', 'vstupne': 'Eintritt', 'vice': 'Mehr unter', 'nazev': 'Živý zámek Toužim: Veranstaltungen im Schloss'},
}
KAL_TZ = ['BEGIN:VTIMEZONE', 'TZID:Europe/Prague',
          'BEGIN:DAYLIGHT', 'TZOFFSETFROM:+0100', 'TZOFFSETTO:+0200', 'TZNAME:CEST', 'DTSTART:19700329T020000', 'RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU', 'END:DAYLIGHT',
          'BEGIN:STANDARD', 'TZOFFSETFROM:+0200', 'TZOFFSETTO:+0100', 'TZNAME:CET', 'DTSTART:19701025T030000', 'RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU', 'END:STANDARD',
          'END:VTIMEZONE']


def kalendar(items, tr):
    """Akce do kalendáře v mobilu: kalendar/<id>.ics u budoucích akcí (+ en/, de/) a odběr všech akcí kalendar/akce.ics.
    Čas se bere z pole „Kdy“ (např. „sobota · 14:30–17:00“); bez času je akce celodenní."""
    import datetime
    dnes = datetime.date.today()
    def esc(t):
        return str(t).replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\r', '').replace('\n', '\\n')
    def fold(line):
        b, out = line.encode('utf-8'), []
        while len(b) > 74:
            i = 74
            while (b[i] & 0xC0) == 0x80:
                i -= 1
            out.append(b[:i].decode('utf-8'))
            b = b' ' + b[i:]
        out.append(b.decode('utf-8'))
        return '\r\n'.join(out)
    def udalost(a, l):
        t = dict(a, **{k: v for k, v in (tr.get(l, {}).get('akce', {}).get(a['id']) or {}).items() if k in ('title', 'short')}) if l != 'cs' else a
        T = KAL_TEXT[l]
        d0 = datetime.date.fromisoformat(a['date'])
        d1 = datetime.date.fromisoformat(a['end']) if a.get('end') else d0
        m = re.search(r'(\d{1,2})[:.](\d{2})(?:\s*[–-]\s*(\d{1,2})[:.](\d{2}))?', a.get('when') or '')
        r = ['BEGIN:VEVENT', 'UID:%s@zivyzamektouzim.cz' % a['id'], 'DTSTAMP:%sT000000Z' % d0.strftime('%Y%m%d')]
        if m and d0 == d1:
            h1, m1 = int(m.group(1)), int(m.group(2))
            r.append('DTSTART;TZID=Europe/Prague:%sT%02d%02d00' % (d0.strftime('%Y%m%d'), h1, m1))
            if m.group(3):
                r.append('DTEND;TZID=Europe/Prague:%sT%02d%s00' % (d0.strftime('%Y%m%d'), int(m.group(3)), m.group(4)))
            else:  # jen začátek: v kalendáři na 2 hodiny
                e = datetime.datetime(d0.year, d0.month, d0.day, h1, m1) + datetime.timedelta(hours=2)
                r.append('DTEND;TZID=Europe/Prague:%s' % e.strftime('%Y%m%dT%H%M00'))
        else:
            r.append('DTSTART;VALUE=DATE:%s' % d0.strftime('%Y%m%d'))
            r.append('DTEND;VALUE=DATE:%s' % (d1 + datetime.timedelta(days=1)).strftime('%Y%m%d'))
        url = KAL_WEB + ('' if l == 'cs' else l + '/') + 'akce/%s/' % a['id']
        popis = [t.get('short') or '']
        if a.get('vstupne'):
            popis.append('%s: %s' % (T['vstupne'], a['vstupne'] + (' (%s Kč)' % a['vstupne_castka'] if a.get('vstupne_castka') else '')))
        popis.append('%s %s' % (T['vice'], url))
        r += ['SUMMARY:' + esc(t['title']), 'LOCATION:' + esc(T['misto']), 'DESCRIPTION:' + esc('\n'.join(x for x in popis if x)), 'URL:' + url, 'END:VEVENT']
        return r
    def zapis(path, udalosti, l):
        lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Zivy zamek Touzim//Akce//CS', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
                 'X-WR-CALNAME:' + esc(KAL_TEXT[l]['nazev']), 'X-WR-TIMEZONE:Europe/Prague', 'REFRESH-INTERVAL;VALUE=DURATION:PT12H'] + KAL_TZ
        for u in udalosti:
            lines += u
        lines.append('END:VCALENDAR')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write('\r\n'.join(fold(x) for x in lines) + '\r\n')
    import shutil
    shutil.rmtree('kalendar', ignore_errors=True)
    verejne = [a for a in items if not a.get('skryta')]
    budouci = [a for a in verejne if (a.get('end') or a['date']) >= dnes.isoformat()]
    odber = [a for a in verejne if (a.get('end') or a['date']) >= (dnes - datetime.timedelta(days=90)).isoformat()]
    for l in ('cs',) + LANGS:
        slozka = 'kalendar' if l == 'cs' else 'kalendar/' + l
        for a in budouci:
            zapis('%s/%s.ics' % (slozka, a['id']), [udalost(a, l)], l)
        zapis('%s/akce.ics' % slozka, [udalost(a, l) for a in odber], l)


def main():
    heic()
    tr = {l: {} for l in LANGS}
    items = akce(tr)
    uvod, uvod_l = split(load('content/web/uvod.json'))
    web, web_l = {}, {l: {} for l in LANGS}
    for k in ('navsteva', 'suvenyry', 'zahrada', 'partneri'):
        cs, loc = split(load('content/web/%s.json' % k))
        web[k] = cs
        for l in LANGS:
            web_l[l][k] = localized(cs, loc.get(l, {}))
    web['partneri'] = web['partneri'].get('partneri', [])
    web['pozdrav'] = uvod.get('pozdrav') or {}  # sváteční přání na úvodu (PF apod.)
    for l in LANGS:
        web_l[l]['partneri'] = web_l[l]['partneri'].get('partneri', [])
        web_l[l]['hero'] = localized(uvod, uvod_l.get(l, {})).get('hero', [])
        if uvod.get('pozdrav'):
            web_l[l]['pozdrav'] = localized(uvod['pozdrav'], uvod_l.get(l, {}).get('pozdrav') or {})
    web['stranky'] = stranky()
    for l in LANGS:
        web_l[l]['stranky'] = [stranka_l(o, o['_tr'].get(l, {})) for o in web['stranky']]
        tr[l]['web'] = web_l[l]
    for o in web['stranky']:
        del o['_tr']
    tips = tipy()
    images(items, web, tips)
    j = lambda o: json.dumps(o, ensure_ascii=False)
    with open('data/akce.js', 'w', encoding='utf-8') as f:
        f.write('// Generováno z content/ (tools/build.py). Neupravovat ručně, akce se upravují v administraci.\n')
        f.write('window.ROKY=%s;\n' % j({r['rok']: r['plakat'] for r in uvod.get('roky', [])}))
        f.write('window.HERO=%s;\n' % json.dumps(uvod.get('hero', []), ensure_ascii=False, indent=1))
        f.write('window.AKCE=[\n' + ',\n'.join(j(a) for a in items) + '\n];\n')
        f.write('window.TIPY=%s;\n' % j(tips))
    with open('data/rezervace.json', 'w', encoding='utf-8') as f:
        rez = {}
        for a in items:
            if a.get('rez'):
                r = rez[a['id']] = dict(a['rez'], title=a['title'], date=a['date'], when=a.get('when', ''))
                for l in LANGS:  # názvy pro e-maily v angličtině a němčině
                    t = tr[l].get('akce', {}).get(a['id'], {})
                    for k in ('title', 'when'):
                        if t.get(k):
                            r['%s_%s' % (k, l)] = t[k]
        json.dump(rez, f, ensure_ascii=False, indent=1)
    with open('data/web.js', 'w', encoding='utf-8') as f:
        f.write('// Generováno z content/web/ (tools/build.py). Neupravovat ručně.\n')
        f.write('window.WEB=%s;\n' % json.dumps(web, ensure_ascii=False, indent=1))
        f.write('window.L10N=%s;\n' % json.dumps(tr, ensure_ascii=False, indent=1))
    kalendar(items, tr)
    demo()
    stamp()
    import adresy  # skutečné adresy stránek, mapa webu a strukturovaná data (tools/adresy.py)
    adresy.main()
    print('akce: %d, s fotkami %d, s plakátem %d' % (len(items), sum(1 for a in items if a.get('photos')), sum(1 for a in items if a.get('poster'))))


DEMO_STRANKA = {
    'nazev': 'Ukázková stránka', 'menu': 'Ukázka', 'v_menu': True, 'poradi': 10,
    'nadtitulek': 'Jen pro ukázku administrace',
    'perex': 'Takhle se skládá nová stránka. Na skutečném webu tato stránka není.',
    'bloky': [
        {'type': 'nadpis', 'text': 'Nadpis části'},
        {'type': 'text', 'text': 'Odstavec textu. Jde psát **tučně** a vkládat [odkazy](#program).\n\nDalší odstavec.'},
        {'type': 'fotka', 'src': 'img/zahrada-plochy.jpg', 'popisek': 'Fotka s popiskem'},
        {'type': 'tlacitko', 'text': 'Program akcí', 'odkaz': '#program'},
    ],
}


def demo():
    """Ukázková administrace bez přihlášení: obsah repozitáře vložený do stránky (nic se neukládá)."""
    tree = {}
    for base, _, files in os.walk('content'):
        for fn in files:
            node = tree
            for part in os.path.join(base, fn).split(os.sep)[:-1]:
                node = node.setdefault(part, {})
            if not fn.endswith('.json'):
                continue
            with open(os.path.join(base, fn), encoding='utf-8') as f:
                d = json.load(f)
            # Decap umí jen i18n „single_file“: {cs: {...}, en: {...}, de: {...}}
            cs, loc = split(d)
            node[fn] = {'content': json.dumps(dict({'cs': cs}, **loc), ensure_ascii=False, indent=2)}
    # v ukázce jedna vzorová vlastní stránka, ať je vidět, jak se skládá (na web se nedostane)
    st = tree.setdefault('content', {}).setdefault('stranky', {})
    if not st:
        st['ukazkova-stranka.json'] = {'content': json.dumps({'cs': DEMO_STRANKA}, ensure_ascii=False, indent=2)}
    with open('admin/config.yml', encoding='utf-8') as f:
        cfg = json.loads(''.join(l for l in f if not l.startswith('#')))
    cfg['backend'] = {'name': 'test-repo'}
    cfg['locale'] = 'cs'
    if cfg.get('i18n'):
        cfg['i18n']['structure'] = 'single_file'
    # Decap chce řazení jako seznam objektů (Sveltia jako {fields, default})
    for c in cfg['collections']:
        sf = c.get('sortable_fields')
        if isinstance(sf, dict):
            d = sf.get('default') or {}
            c['sortable_fields'] = [dict({'field': f}, **({'default_sort': 'desc' if d.get('direction', '').lower() == 'descending' else 'asc'} if f == d.get('field') else {}))
                                    for f in sf['fields']]
    # Sveltia: required ["cs"] = povinné jen česky; Decap zná jen true/false
    def povinne(v):
        if isinstance(v, dict):
            if isinstance(v.get('required'), list):
                v['required'] = True
            for x in v.values():
                povinne(x)
        elif isinstance(v, list):
            for x in v:
                povinne(x)
    povinne(cfg)
    cfg['load_config_file'] = False
    os.makedirs('admin/demo', exist_ok=True)
    with open('admin/demo/data.js', 'w', encoding='utf-8') as f:
        f.write('window.repoFiles=%s;\n' % json.dumps(tree, ensure_ascii=False))
        # testovací backend Decapu hledá složku kolekce jako jeden klíč ("content/akce")
        f.write('window.repoFiles["content/akce"]=window.repoFiles.content.akce;\n')
        f.write('window.repoFiles["content/stranky"]=window.repoFiles.content.stranky;\n')
    with open('admin/demo/config.js', 'w', encoding='utf-8') as f:
        f.write('window.DEMO_CONFIG=%s;\n' % json.dumps(cfg, ensure_ascii=False, indent=1))



def stamp():
    """Do index.html připíše k data/*.js otisk obsahu (?v=...), aby prohlížeč po změně nevzal starou kopii."""
    import hashlib
    with open('index.html', encoding='utf-8') as f:
        page = f.read()
    def ver(m):
        with open(m.group(1), 'rb') as g:
            return '<script src="%s?v=%s"></script>' % (m.group(1), hashlib.md5(g.read()).hexdigest()[:8])
    new = re.sub(r'<script src="(data/[a-z0-9]+\.js)(?:\?v=[^"]*)?"></script>', ver, page)
    if new != page:
        with open('index.html', 'w', encoding='utf-8') as f:
            f.write(new)


if __name__ == '__main__':
    main()
