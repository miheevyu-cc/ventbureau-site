#!/usr/bin/env python3
"""Проверка содержимого страниц VENTBUREAU (только стандартная библиотека).
Запуск из корня репозитория:  python -X utf8 tools/check_pages.py
ОШИБКА — код выхода 1. ПРЕДУПРЕЖДЕНИЕ — нужна решение владельца, код выхода 0.
Служебный файл: исключить из публикации."""
import re, sys, pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {'.git', 'tools'}
PHONES = {'+79114770784'}                       # ventbureau.ru/kontakty/
EMAILS = {'info@ventbureau.ru'}                 # общие обращения
EMAILS_BY_PAGE = {'privacy.html': {'info@ventbureau.ru', 'hello@ventbureau.ru'}}  # hello@ — только вопросы ПДн
OLD_ROUTES = ('/uslugi/', '/basseyny/')         # старые маршруты, в новом проекте их нет
FAKE = [r'onsubmit\s*=', r'[Сс]пасибо!', r'class="success"']          # имитация отправки формы
CLAIMS = [r'360\s*°', r'ответственная команда',
          r'2\s*[–-]\s*3\s+(?:реализуемых\s+)?(?:сценари|решени)', r'двумя-тремя',
          r'[Ээ]ффективное отопление']                                 # ждут решения владельца

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None; self.h1 = 0; self.title = ''; self.desc = None
        self.links, self.forms, self.text = [], [], []
        self._title = False; self._skip = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); ln = self.getpos()[0]
        if tag == 'html': self.lang = a.get('lang')
        elif tag == 'h1': self.h1 += 1
        elif tag == 'title': self._title = True
        elif tag == 'meta' and a.get('name') == 'description': self.desc = (a.get('content') or '').strip()
        elif tag == 'a' and a.get('href'): self.links.append((a['href'].strip(), ln))
        elif tag == 'form': self.forms.append((a, ln))
        if tag in ('script', 'style'): self._skip += 1
    def handle_endtag(self, tag):
        if tag == 'title': self._title = False
        if tag in ('script', 'style') and self._skip: self._skip -= 1
    def handle_data(self, d):
        if self._title: self.title += d
        elif not self._skip: self.text.append(d)

def main():
    pages = sorted(f for f in ROOT.rglob('*.html') if not SKIP & set(f.relative_to(ROOT).parts))
    errors, warns, titles = [], [], {}
    for f in pages:
        rel = f.relative_to(ROOT).as_posix()
        raw = f.read_text(encoding='utf-8-sig')
        p = Page(); p.feed(raw)
        text = re.sub(r'\s+', ' ', ' '.join(p.text))
        want = 'en' if rel.startswith('en/') else 'ru'
        if p.lang != want: errors.append(f'{rel}: lang="{p.lang}", ожидается "{want}"')
        if p.h1 != 1: errors.append(f'{rel}: <h1> на странице: {p.h1}, ожидается 1')
        if not p.title.strip(): errors.append(f'{rel}: пустой <title>')
        titles.setdefault(p.title.strip(), []).append(rel)
        if not p.desc: errors.append(f'{rel}: нет meta description')

        allowed = EMAILS_BY_PAGE.get(rel, EMAILS)
        for href, ln in p.links:
            low = href.lower()
            if low.startswith('tel:'):
                num = '+' + re.sub(r'\D', '', href)
                if num not in PHONES: errors.append(f'{rel}:{ln}: неподтверждённый телефон {href}')
            elif low.startswith('mailto:'):
                addr = low[7:].split('?')[0]
                if addr not in allowed: errors.append(f'{rel}:{ln}: адрес {addr} не разрешён на этой странице')
            else:
                path = re.sub(r'^https?://(www\.)?ventbureau\.ru', '', href)
                if path.startswith(OLD_ROUTES): errors.append(f'{rel}:{ln}: ссылка на старый маршрут {href}')
        for addr in sorted(set(re.findall(r'[\w.+-]+@ventbureau\.ru', raw, re.I))):
            if addr.lower() not in allowed: errors.append(f'{rel}: в тексте адрес {addr}, не разрешён на этой странице')

        for a, ln in p.forms:
            if rel == 'kontakty/index.html':
                if a.get('id') != 'zayavka-form': errors.append(f'{rel}:{ln}: ожидается форма id="zayavka-form"')
                if a.get('action') != '/api/request.php': errors.append(f'{rel}:{ln}: action должен быть /api/request.php')
                if (a.get('method') or '').lower() != 'post': errors.append(f'{rel}:{ln}: method формы должен быть post')
                if (a.get('enctype') or '').lower() != 'multipart/form-data': errors.append(f'{rel}:{ln}: требуется multipart/form-data')
            elif rel == 'index.html' and 'hidden' in a and not a.get('action'):
                pass  # Скрытая форма главной — макет, не отправляет данные.
            else:
                errors.append(f'{rel}:{ln}: форма вне разрешённых страниц/режимов')
        if rel == 'kontakty/index.html':
            for required in ('name="name"', 'name="contact"', 'name="objekt"', 'name="zadacha"',
                             'name="plan"', 'name="comment"', 'name="consent"', 'name="website"'):
                if required not in raw: errors.append(f'{rel}: отсутствует поле {required}')
            if not re.search(r'<input\b(?=[^>]*name=["\']consent["\'])(?=[^>]*required)[^>]*>', raw, re.I):
                errors.append(f'{rel}: чекбокс согласия должен быть обязательным')
        for pat in FAKE:
            for m in re.finditer(pat, raw):
                errors.append(f'{rel}:{raw.count(chr(10), 0, m.start()) + 1}: признак фиктивной отправки «{m.group(0)}»')
        for pat in CLAIMS:
            for m in re.finditer(pat, text):
                warns.append(f'{rel}: «{m.group(0)}» — формулировка ждёт решения владельца')

    for t, rels in titles.items():
        if t and len(rels) > 1: errors.append(f'одинаковый <title> «{t}»: {", ".join(rels)}')
    print('Страницы:', ', '.join(f.relative_to(ROOT).as_posix() for f in pages))
    for w in warns: print('ПРЕДУПРЕЖДЕНИЕ', w)
    for e in errors: print('ОШИБКА', e)
    print(f'\nСтраниц: {len(pages)}, ошибок: {len(errors)}, предупреждений: {len(warns)}')
    sys.exit(1 if errors else 0)

if __name__ == '__main__':
    main()