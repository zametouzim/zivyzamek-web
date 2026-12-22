#!/usr/bin/env python3
"""Automatický překlad obsahu z administrace do angličtiny a němčiny (DeepL API).

Spouští ho GitHub Action před tools/build.py. Doplní jen to, co v souboru ještě
přeložené není (prázdné nebo chybějící pole pod klíči "en" a "de"), takže ruční
úpravy překladů zůstanou. Která pole se překládají, čte z admin/config.yml
(i18n: true = přeložit, 'duplicate' = zkopírovat z češtiny).

Klíč DeepL je v proměnné DEEPL_KEY (GitHub secret). Bez klíče nedělá nic.
PREKLAD_TEST=1 místo DeepL jen připíše před text [en]/[de] (pro zkoušku).

Položka s vypnutým "prelozit" (zaškrtávátko v administraci) se do DeepL neposílá.
Po překladu zapíše zbývající kredit DeepL do nápovědy toho zaškrtávátka v admin/config.yml.
"""
import glob, hashlib, html, json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = {'en': 'EN-GB', 'de': 'DE'}
EMPTY = (None, '', [], {})


def slovnik():
    """Pevné překlady názvů (i18n/slovnik.json), např. značka brigád Poznej & pomoz."""
    cesta = os.path.join(ROOT, 'i18n', 'slovnik.json')
    if not os.path.exists(cesta):
        return []
    d = json.load(open(cesta, encoding='utf-8'))
    return [(re.compile(k, re.I), v) for k, v in d.items() if not k.startswith('_')]


SLOVNIK = slovnik()


def config():
    s = open(os.path.join(ROOT, 'admin', 'config.yml'), encoding='utf-8').read()
    return json.loads(s[s.index('{'):])


def soubory(cfg):
    """(cesta, pole) pro každý soubor s obsahem, který má překlady."""
    for col in cfg['collections']:
        if 'folder' in col:
            for p in sorted(glob.glob(os.path.join(ROOT, col['folder'], '*.' + col.get('extension', 'json')))):
                yield p, col['fields']
        for f in col.get('files', []):
            yield os.path.join(ROOT, f['file']), f['fields']


class Preklad:
    """Sbírá texty k překladu, přeloží je najednou a pak je dosadí."""

    def __init__(self):
        self.fronta = {l: [] for l in LANGS}  # l -> [(text, markdown, nastav)]

    def pridej(self, l, text, markdown, nastav):
        # Víceřádkový text se překládá po řádcích: DeepL jinak přesouvá zalomení
        # doprostřed vět a časů („15<br/>:00“). Prázdné řádky a mezery na krajích zůstanou.
        radky = text.split('\n')
        if len(radky) == 1:
            self.fronta[l].append((text, markdown, nastav))
            return
        hotovo = list(radky)
        cekat = [i for i, r in enumerate(radky) if r.strip()]
        zbyva = [len(cekat)]

        def dilci(i):
            def f(v):
                hotovo[i] = v
                zbyva[0] -= 1
                if not zbyva[0]:
                    nastav('\n'.join(hotovo))
            return f
        for i in cekat:
            self.fronta[l].append((radky[i].strip(), markdown, dilci(i)))

    def pocet(self):
        return sum(len(v) for v in self.fronta.values())

    def proved(self, klic, test=False):
        for l, polozky in self.fronta.items():
            for i in range(0, len(polozky), 40):
                davka = polozky[i:i + 40]
                if test:
                    vysledky = ['[%s] %s' % (l, rozbal(zabal(t, False, l), False)) for t, _, _ in davka]
                else:
                    vysledky = deepl([zabal(t, md, l) for t, md, _ in davka], LANGS[l], klic)
                    vysledky = [rozbal(v, md) for v, (_, md, _) in zip(vysledky, davka)]
                if l == 'de':
                    vysledky = [theusing(v) for v in vysledky]
                for v, (_, _, nastav) in zip(vysledky, davka):
                    nastav(v)


def zabal(text, markdown, l=None):
    """Text pro DeepL v XML: adresy odkazů, zalomení řádků a názvy ze slovníku se nepřekládají."""
    for vzor, preklad in SLOVNIK:
        if l in preklad:
            text = vzor.sub('\x01%s\x02' % preklad[l], text)
    t = html.escape(text, quote=False)
    t = t.replace('\x01', '<k>').replace('\x02', '</k>')
    if markdown:
        t = re.sub(r'\]\(([^)\s]+)\)', lambda m: ']<k>(%s)</k>' % m.group(1), t)
    # časy (14:00, 9:30) DeepL nepřevádí na „2.00 pm“, aby byl program jednotný
    t = re.sub(r'(?<![\d:])(\d{1,2}:\d{2})(?![\d:])', r'<k>\1</k>', t)
    return t.replace('\n', '<br/>')


def rozbal(text, markdown):
    t = re.sub(r'\s*<br\s*/>\s?', '\n', text)
    t = re.sub(r'\]\s*<k>(.*?)</k>', r']\1', t)
    t = re.sub(r'<k>(.*?)</k>', r'\1', t)
    return html.unescape(t)


def theusing(t):
    """V němčině se Toužim jmenuje Theusing (Michal 28. 10. 2026). Beze změny zůstane název spolku
    (Živý zámek Toužim), poštovní adresa (364 01 Toužim) a české zkratky institucí (ZUŠ Toužim, SDH Toužim)."""
    if 'Toužim' not in t:
        return t
    drz = []

    def schovej(m):
        drz.append(m.group(0))
        return '\x00%d\x00' % (len(drz) - 1)
    t = t.replace('Toužim (Theusing)', 'Theusing (Toužim)')
    t = re.sub(r'Theusing \(Toužim\)|[Žž]ivý zámek Toužim|\d{3} ?\d{2} Toužim|\b[A-ZČŘŠŽÚŮ]{2,5} Toužim\b|\([^()\s]*Toužim[^()\s]*\)', schovej, t)
    t = t.replace('Toužim', 'Theusing')
    return re.sub('\x00(\\d+)\x00', lambda m: drz[int(m.group(1))], t)


def deepl(texty, cil, klic):
    url = 'https://api-free.deepl.com/v2/translate' if klic.endswith(':fx') else 'https://api.deepl.com/v2/translate'
    data = [('text', t) for t in texty] + [('source_lang', 'CS'), ('target_lang', cil), ('tag_handling', 'xml'),
                                           ('ignore_tags', 'k'), ('preserve_formatting', '1')]
    req = urllib.request.Request(url, urllib.parse.urlencode(data).encode(),
                                 {'Authorization': 'DeepL-Auth-Key ' + klic})
    with urllib.request.urlopen(req, timeout=60) as r:
        return [x['text'] for x in json.load(r)['translations']]


class Nic:
    """Sběrač pro položky s vypnutým automatickým překladem: nic nepřekládá."""

    def pridej(self, *a):
        pass


def zbyva(klic):
    """(použito, limit) znaků podle DeepL, nebo None."""
    url = 'https://api-free.deepl.com/v2/usage' if klic.endswith(':fx') else 'https://api.deepl.com/v2/usage'
    req = urllib.request.Request(url, headers={'Authorization': 'DeepL-Auth-Key ' + klic})
    with urllib.request.urlopen(req, timeout=30) as r:
        u = json.load(r)
    if 'character_count' in u and u.get('character_limit'):
        return u['character_count'], u['character_limit']
    return None


def cislo(n):
    return '{:,}'.format(n).replace(',', '\u00a0')


def zapis_kredit(pouzito, limit):
    """Zbývající kredit do nápovědy pole "prelozit" v admin/config.yml (jen když se změnil)."""
    cesta = os.path.join(ROOT, 'admin', 'config.yml')
    s = open(cesta, encoding='utf-8').read()
    i = s.index('{')
    cfg = json.loads(s[i:])
    stav = 'Zbývá %s z %s znaků' % (cislo(limit - pouzito), cislo(limit))
    zmena = False
    for col in cfg['collections']:
        for f in col.get('fields', []):
            if f.get('name') == 'prelozit':
                zaklad = f.get('hint', '').split(' Kredit DeepL: ')[0]
                if stav not in f.get('hint', ''):
                    f['hint'] = '%s Kredit DeepL: %s (stav %s).' % (zaklad, stav, time.strftime('%-d. %-m. %Y'))
                    zmena = True
    if zmena:
        open(cesta, 'w', encoding='utf-8').write(s[:i] + json.dumps(cfg, ensure_ascii=False, indent=1) + '\n')
    print('překlad: kredit DeepL %s' % stav)


def i18n(f):
    v = f.get('i18n', False)
    return 'duplicate' if v == 'duplicate' else bool(v)


def klic_polozky(f, item):
    if not isinstance(item, dict):
        return None
    k = tuple((s['name'], json.dumps(item.get(s['name']))) for s in f.get('fields', [])
              if s.get('i18n') == 'duplicate' and item.get(s['name']) not in EMPTY)
    return k or None


def h(v):
    return hashlib.sha1(json.dumps(v, ensure_ascii=False).encode()).hexdigest()[:12]


def radky_pary(cs, tr):
    """Dvojice český řádek -> přeložený řádek, když mají oba texty stejný počet neprázdných řádků."""
    a = [r.strip() for r in cs.split('\n') if r.strip()]
    b = [r.strip() for r in tr.split('\n') if r.strip()]
    return {h(x): y for x, y in zip(a, b)} if len(a) == len(b) else {}


def dopln(fields, cs, tr, l, p, cesta, stav, pref=''):
    """Doplní do slovníku tr (překlad jednoho jazyka) chybějící pole podle češtiny cs.

    stav (content/preklad-stav.json) si u každého přeloženého pole pamatuje otisk češtiny
    a překladu. Když se změní čeština a překlad je pořád strojový (nikdo ho neupravil),
    přeloží se znovu. Ručně upravený překlad se nepřepisuje nikdy; o nový překlad
    se dá požádat vymazáním pole v EN/DE.
    """
    for f in fields:
        k, mode = f['name'], i18n(f)
        if not mode or cs.get(k) in EMPTY:
            continue
        v = cs[k]
        if mode == 'duplicate':
            tr[k] = v
            continue
        w = f.get('widget', 'string')
        if w in ('string', 'text', 'markdown') and isinstance(v, str):
            klic = '%s|%s|%s%s' % (cesta, l, pref, k)
            z = stav.get(klic)
            t = tr.get(k)
            if t in EMPTY:
                prelozit = True
            elif z is None:  # pole přeložené dřív, než se stav začal vést: vezme se, jak je
                z = stav[klic] = {'cs': h(v), 'out': h(t)}
                prelozit = False
            elif h(t) != z['out']:  # někdo překlad upravil ručně
                z = stav[klic] = {'cs': h(v), 'out': h(t), 'rucne': True}
                prelozit = False
            elif h(v) != z['cs'] and not z.get('rucne'):  # změnila se čeština
                prelozit = True
            else:
                if h(v) != z['cs']:
                    z['cs'] = h(v)
                prelozit = False
            if not prelozit:
                if 'radky' not in z and not z.get('rucne') and z['cs'] == h(v):
                    z['radky'] = radky_pary(v, t)
                continue
            # Překládají se jen řádky, které v překladu ještě nejsou (podle otisku českého řádku);
            # nezměněné řádky si nechají dosavadní překlad.
            stare = (z or {}).get('radky') or {}
            radky = v.split('\n')
            hotovo = list(radky)
            nove = {}
            cekat = []
            for i, r in enumerate(radky):
                if not r.strip():
                    continue
                if h(r.strip()) in stare:
                    hotovo[i] = stare[h(r.strip())]
                    nove[h(r.strip())] = hotovo[i]
                else:
                    cekat.append(i)

            def dokonci(tr=tr, k=k, klic=klic, v=v, hotovo=hotovo, nove=nove):
                x = '\n'.join(hotovo)
                tr[k] = x
                stav[klic] = {'cs': h(v), 'out': h(x), 'radky': nove}
            if not cekat:
                dokonci()
            zbyva_radku = [len(cekat)]
            for i in cekat:
                def nastav(x, i=i, hotovo=hotovo, nove=nove, radky=radky, dokonci=dokonci, zbyva_radku=zbyva_radku):
                    hotovo[i] = x
                    nove[h(radky[i].strip())] = x
                    zbyva_radku[0] -= 1
                    if not zbyva_radku[0]:
                        dokonci()
                p.pridej(l, radky[i].strip(), w == 'markdown', nastav)
        elif w == 'list' and isinstance(v, list):
            cil = tr.get(k)
            if not isinstance(cil, list) or len(cil) != len(v):
                # nový seznam nebo změněný počet položek: položky, které se dají poznat
                # podle nepřekládaných polí (odkaz, logo, fotka…), si překlad ponechají
                stare = {klic_polozky(f, x): x for x in (cil if isinstance(cil, list) else [])}
                cil = tr[k] = [stare.get(klic_polozky(f, x)) for x in v]
            for i, item in enumerate(v):
                if 'field' in f or not isinstance(item, dict):
                    cil[i] = item  # seznam fotek apod., nepřekládá se
                    continue
                if not isinstance(cil[i], dict):
                    cil[i] = {}
                sub = f.get('fields')
                if 'types' in f:
                    typ = next((t for t in f['types'] if t['name'] == item.get('type')), None)
                    sub = typ.get('fields', []) if typ else []
                    cil[i]['type'] = item.get('type')
                dopln([dict(s, i18n=s.get('i18n', 'duplicate')) for s in sub or []],
                      item, cil[i], l, p, cesta, stav, '%s%s.%d.' % (pref, k, i))
        elif w == 'object' and isinstance(v, dict):
            if not isinstance(tr.get(k), dict):
                tr[k] = {}
            dopln([dict(s, i18n=s.get('i18n', 'duplicate')) for s in f.get('fields', [])],
                  v, tr[k], l, p, cesta, stav, '%s%s.' % (pref, k))
        elif tr.get(k) in EMPTY:
            tr[k] = v


def main():
    klic = os.environ.get('DEEPL_KEY', '').strip()
    test = os.environ.get('PREKLAD_TEST') == '1'
    if not klic and not test:
        print('překlad: chybí DEEPL_KEY, nic nepřekládám')
        return
    stav_cesta = os.path.join(ROOT, 'content', 'preklad-stav.json')
    stav = json.load(open(stav_cesta, encoding='utf-8')) if os.path.exists(stav_cesta) else {}
    stav_pred = json.dumps(stav, sort_keys=True)
    p, zmeny = Preklad(), []
    for cesta, fields in soubory(config()):
        if not os.path.exists(cesta):
            continue
        surovy = open(cesta, encoding='utf-8').read()
        d = json.loads(surovy)
        cs = {k: v for k, v in d.items() if k not in LANGS}
        pred = json.dumps(d, sort_keys=True)
        sber = Nic() if cs.get('prelozit') is False else p
        for l in LANGS:
            tr = d.get(l) if isinstance(d.get(l), dict) else {}
            dopln(fields, cs, tr, l, sber, os.path.relpath(cesta, ROOT), stav)
            d[l] = tr
        zmeny.append((cesta, d, pred, 1 if surovy.startswith('{\n "') else 2))
    n = p.pocet()
    if n:
        try:
            p.proved(klic, test)
        except Exception as e:  # výpadek nebo vyčerpaný limit DeepL nesmí zastavit sestavení webu
            print('překlad: DeepL selhal (%s), texty zůstanou česky a přeloží se příště' % e)
            return
    ulozeno = 0
    for cesta, d, pred, odsazeni in zmeny:
        for l in LANGS:
            if d.get(l) in EMPTY:
                d.pop(l, None)
        if json.dumps(d, sort_keys=True) != pred:
            open(cesta, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=odsazeni) + '\n')
            ulozeno += 1
    if json.dumps(stav, sort_keys=True) != stav_pred:
        open(stav_cesta, 'w', encoding='utf-8').write(json.dumps(stav, ensure_ascii=False, indent=0, sort_keys=True) + '\n')
    print('překlad: %d textů, upraveno %d souborů' % (n, ulozeno))
    if klic and not test:
        try:
            u = zbyva(klic)
            if u:
                zapis_kredit(*u)
        except Exception as e:
            print('překlad: stav kreditu DeepL nezjištěn (%s)' % e)


if __name__ == '__main__':
    sys.exit(main())
