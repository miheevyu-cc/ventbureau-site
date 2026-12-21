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
STRICT_IMG = ['proektirovanie/index.html']  # страницы, где у каждого <img> обязательны alt, width, height

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.anchors, self.imgs, self._a = [], [], None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a': self._a = [a.get('href', ''), '', self.getpos()[0]]
        elif tag == 'img': self.imgs.append((a, self.getpos()[0]))
    def handle_endtag(self, tag):
        if tag == 'a' and self._a:
            self.anchors.append((self._a[0], ' '.join(self._a[1].split()), self._a[2])); self._a = None
    def handle_data(self, d):
        if self._a: self._a[1] += d

def load(rel):
    f = ROOT / rel
    if not f.is_file(): return None
    p = Page(); p.feed(f.read_text(encoding='utf-8-sig')); return p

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
        if p is None: continue
        for a, ln in p.imgs:
            miss = [k for k in ('alt', 'width', 'height') if not (a.get(k) or '').strip()]
            if miss: errors.append(f'{rel}:{ln}: <img src="{a.get("src")}"> без {", ".join(miss)}')
        ok.append(f'{rel}: изображений проверено {len(p.imgs)}')
    for s in ok: print('OK  ', s)
    for e in errors: print('ОШИБКА', e)
    print(f'\nошибок: {len(errors)}')
    sys.exit(1 if errors else 0)

if __name__ == '__main__':
    main()