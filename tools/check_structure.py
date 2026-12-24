#!/usr/bin/env python3
"""Структурные проверки VENTBUREAU (только стандартная библиотека).
Дополняет check_links.py и check_pages.py, не дублирует их.
Запуск из корня репозитория:  python -X utf8 tools/check_structure.py
Код выхода 1 — есть ошибки. Служебный файл: исключить из публикации."""
import sys, pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
CALCS = [  # порядок как на ventbureau.ru/proektirovanie/
    'https://calc.ventbureau.ru/air_balance.html',
    'https://calc.ventbureau.ru/pool.html',
    'https://calc.ventbureau.ru/duct.html',
    'https://calc.ventbureau.ru/insulation.html',
    'https://calc.ventbureau.ru/id-diagramm.html',
    'https://calc.ventbureau.ru/ventilation.html',
    'https://calc.ventbureau.ru/service_pressure.html',
]
# Страницы, где у каждого <img> обязательны alt, width и height.
STRICT_IMG = ['proektirovanie/index.html', 'o-buro/index.html', 'dizaineram/index.html']
BANNED_WORD = 'Иллюстрация'

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors, self.imgs, self.figures = [], [], []
        self._a = None; self._fig = None; self._cap = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a': self._a = [a.get('href', ''), '', self.getpos()[0]]
        elif tag == 'img':
            self.imgs.append((a, self.getpos()[0], self._fig is not None))
            if self._fig is not None: self._fig['imgs'].append(a.get('src', ''))
        elif tag == 'figure': self._fig = {'imgs': [], 'cap': ''}
        elif tag == 'figcaption': self._cap = True
    def handle_endtag(self, tag):
        if tag == 'a' and self._a:
            self.anchors.append((self._a[0], ' '.join(self._a[1].split()), self._a[2])); self._a = None
        elif tag == 'figcaption': self._cap = False
        elif tag == 'figure' and self._fig is not None:
            self.figures.append(self._fig); self._fig = None
    def handle_data(self, d):
        if self._a: self._a[1] += d
        if self._cap and self._fig is not None: self._fig['cap'] += d

def load(rel):
    f = ROOT / rel
    if not f.is_file(): return None
    p = Page(); p.feed(f.read_text(encoding='utf-8-sig')); return p

def is_gen(src):
    return pathlib.PurePosixPath(src or '').name.startswith('gen-')

def main():
    errors, ok = [], []
    p = load('proektirovanie/index.html')
    if p is None:
        errors.append('proektirovanie/index.html не найден')
    else:
        calc = [h for h, t, _ in p.anchors if t == 'Открыть расчёт →']
        if calc == CALCS: ok.append('proektirovanie: 7 ссылок «Открыть расчёт →» в исходном порядке')
        else: errors.append(f'proektirovanie: «Открыть расчёт →» найдено {len(calc)}, ожидается 7 по списку; найдено: {calc}')
        allc = [h for h, t, _ in p.anchors if t == 'Все калькуляторы →']
        if allc == ['https://calc.ventbureau.ru/']: ok.append('proektirovanie: «Все калькуляторы →» на месте')
        else: errors.append(f'proektirovanie: «Все калькуляторы →» найдено {allc}')
    for rel in STRICT_IMG:
        p = load(rel)
        if p is None:
            errors.append(f'{rel} не найден'); continue
        for a, ln, in_fig in p.imgs:
            miss = [k for k in ('alt', 'width', 'height') if not (a.get(k) or '').strip()]
            if miss: errors.append(f'{rel}:{ln}: <img src="{a.get("src")}"> без {", ".join(miss)}')
            if is_gen(a.get('src')) and not in_fig:
                errors.append(f'{rel}:{ln}: {a.get("src")} — сгенерированное изображение вне <figure> с подписью')
        gen = 0
        for fig in p.figures:
            for src in fig['imgs']:
                if is_gen(src):
                    gen += 1
        ok.append(f'{rel}: изображений проверено {len(p.imgs)}, из них сгенерированных {gen}')
    # Во всех HTML запрещено слово «Иллюстрация»; формы проверяются только на новой странице дизайнеров.
    for page in sorted(ROOT.rglob('*.html')):
        rel = page.relative_to(ROOT).as_posix()
        if {'.git', 'tools'} & set(page.relative_to(ROOT).parts): continue
        raw = page.read_text(encoding='utf-8-sig')
        if BANNED_WORD.casefold() in raw.casefold():
            errors.append(f'{rel}: запрещено слово «{BANNED_WORD}»')
        if rel == 'dizaineram/index.html':
            import re
            for pat, msg in ((r'<form\b', 'тег form'), (r'<input\b[^>]*\btype\s*=\s*["\']?file', 'загрузка файла'), (r'/api/request\.php', 'обработчик /api/request.php')):
                for m in re.finditer(pat, raw, re.I):
                    errors.append(f'{rel}:{raw.count(chr(10), 0, m.start()) + 1}: запрещено — {msg}')
    if any('запрещено слово' in e for e in errors): pass
    else: ok.append('во всех HTML нет запрещённого слова «Иллюстрация»')
    if (ROOT / 'dizaineram/index.html').is_file():
        if any(e.startswith('dizaineram/index.html:') for e in errors): pass
        else: ok.append('dizaineram: нет формы, загрузки файла и /api/request.php')
    # /kontakty/: контакты, карта и отсутствие формы сверяются с согласованным источником.
    import re
    MAP_SRC = 'https://yandex.ru/map-widget/v1/?text=%D0%9A%D0%B0%D0%BB%D0%B8%D0%BD%D0%B8%D0%BD%D0%B3%D1%80%D0%B0%D0%B4%2C%20%D1%83%D0%BB.%20%D0%AE%D1%80%D0%B8%D1%8F%20%D0%93%D0%B0%D0%B3%D0%B0%D1%80%D0%B8%D0%BD%D0%B0%2C%2011&z=16'
    kp = ROOT / 'kontakty' / 'index.html'
    if not kp.is_file():
        errors.append('kontakty/index.html не найден')
    else:
        kr = kp.read_text(encoding='utf-8-sig')
        for need in ('src="' + MAP_SRC + '"', 'href="tel:+79114770784"',
                     'href="mailto:info@ventbureau.ru"', 'href="https://vk.com/ventbureau"',
                     '236000, г. Калининград, ул. Ю. Гагарина, д. 11',
                     'href="#zayavka"'):
            if need not in kr:
                errors.append(f'kontakty: не найдено {need[:70]}')
        form_match = re.search(r'<form\b([^>]*)>(.*?)</form>', kr, re.I | re.S)
        if not form_match:
            errors.append('kontakty: заявочная форма не найдена')
        else:
            attrs, body = form_match.group(1), form_match.group(2)
            for attr in ('id="zayavka-form"', 'action="/api/request.php"', 'method="post"', 'enctype="multipart/form-data"'):
                if attr not in attrs.casefold(): errors.append(f'kontakty: в форме отсутствует {attr}')
            for field in ('name="name"', 'name="contact"', 'name="objekt"', 'name="zadacha"',
                          'name="plan"', 'name="comment"', 'name="consent"', 'name="website"'):
                if field not in body: errors.append(f'kontakty: в форме отсутствует {field}')
            if not re.search(r'<input\b(?=[^>]*name=["\']consent["\'])(?=[^>]*required)[^>]*>', body, re.I):
                errors.append('kontakty: согласие должно быть обязательным чекбоксом')
        if 'hello@' in kr:
            errors.append('kontakty: hello@ допустим только в политике')
        if kr.count('href="mailto:info@ventbureau.ru"') < 2:
            errors.append('kontakty: ожидаются ссылка info@ в контактах и в подвале')
        ok.append('kontakty: карта, телефон, info@, VK, адрес и контракт формы проверены')

    # Согласие cookie и отложенная аналитика должны быть подключены на всех RU-страницах.
    consent_pages = ['index.html', 'solutions/index.html', 'solutions/heat-pumps/index.html',
                     'solutions/pools/index.html', 'proektirovanie/index.html',
                     'dizaineram/index.html', 'o-buro/index.html', 'kontakty/index.html', 'privacy.html']
    for rel in consent_pages:
        page = ROOT / rel
        if not page.is_file():
            errors.append(f'{rel} не найден для проверки cookie consent'); continue
        raw = page.read_text(encoding='utf-8-sig')
        for token in ('id="cookie"', 'id="cookie-ok"', 'id="cookie-min"',
                      '/assets/js/site.js', '/assets/css/cookie-consent.css'):
            if token not in raw: errors.append(f'{rel}: нет элемента/подключения {token}')
    js = ROOT / 'assets/js/site.js'
    if not js.is_file(): errors.append('assets/js/site.js не найден')
    else:
        jr = js.read_text(encoding='utf-8-sig')
        for token in ('vb_cookie_ok', 'vb_metrika', '113732078', 'mc.yandex.ru/metrika/tag.js'):
            if token not in jr: errors.append(f'assets/js/site.js: отсутствует {token}')
        if not re.search(r"setCookie\(['\"]vb_metrika['\"],['\"]1['\"]\).*?loadMetrika\(\)", jr, re.S):
            errors.append('assets/js/site.js: загрузка Метрики должна происходить после принятия cookie')

    # Общая шапка на всех RU-страницах: локальные разделы и телефон вместо текстового CTA.
    header_pages = ['index.html', 'solutions/index.html', 'solutions/heat-pumps/index.html',
                    'solutions/pools/index.html', 'proektirovanie/index.html',
                    'dizaineram/index.html', 'o-buro/index.html', 'kontakty/index.html', 'privacy.html']
    expected_nav = ['href="/solutions/"', 'href="/proektirovanie/"', 'href="/dizaineram/"',
                    'href="/o-buro/"', 'href="/kontakty/"']
    for rel in header_pages:
        hp = ROOT / rel
        if not hp.is_file():
            errors.append(f'{rel} не найден для проверки общей шапки'); continue
        hr = hp.read_text(encoding='utf-8-sig')
        hm = re.search(r'<header\b.*?</header>', hr, re.I | re.S)
        if not hm:
            errors.append(f'{rel}: шапка не найдена'); continue
        h = hm.group(0)
        for token in expected_nav:
            if token not in h: errors.append(f'{rel}: в шапке нет {token}')
        if 'href="tel:+79114770784"' not in h:
            errors.append(f'{rel}: в шапке нет кликабельного номера телефона')
        if 'Обсудить проект' in h or 'Пришлите планировку' in h:
            errors.append(f'{rel}: в шапке остался текстовый CTA вместо номера')
        if '/assets/css/site-header.css' not in hr:
            errors.append(f'{rel}: не подключён общий site-header.css')
    js_header = ROOT / 'assets' / 'js' / 'site.js'
    if not js_header.is_file() or 'Shared sitewide header menu' not in js_header.read_text(encoding='utf-8-sig'):
        errors.append('assets/js/site.js: не найден общий обработчик мобильной шапки')

    # Во всех HTML исключить утечки Cloudflare-обвязки из скопированных страниц.
    for page in sorted(ROOT.rglob('*.html')):
        if {'.git', 'tools'} & set(page.relative_to(ROOT).parts):
            continue
        raw = page.read_text(encoding='utf-8-sig')
        for bad in ('/cdn-cgi/', 'email-protection', 'data-cfemail', '__cf_email__',
                    'cloudflareinsights.com', 'email-decode.min.js', '__CF$cv'):
            if bad.casefold() in raw.casefold():
                errors.append(f'{page.relative_to(ROOT).as_posix()}: след Cloudflare «{bad}»')
    ok.append('все HTML проверены на следы Cloudflare')
    for s in ok: print('OK  ', s)
    for e in errors: print('ОШИБКА', e)
    print(f'\nошибок: {len(errors)}')
    sys.exit(1 if errors else 0)

if __name__ == '__main__':
    main()