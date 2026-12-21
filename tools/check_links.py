#!/usr/bin/env python3
"""Проверка ссылок, якорей и локальных assets статического сайта VENTBUREAU.
Запуск из корня репозитория:  python tools/check_links.py [--external]
Код выхода 1 — есть ошибки. Служебный файл: исключить из публикации."""
import re, sys, pathlib, urllib.request, urllib.parse, urllib.error
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {'.git', 'tools'}

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids, self.refs, self.no_alt = [], [], []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); line = self.getpos()[0]
        if a.get('id'): self.ids.append(a['id'])
        if tag == 'a' and a.get('name'): self.ids.append(a['name'])
        for k in ('href', 'src'):
            if a.get(k) is not None: self.refs.append((a[k], line))
        if tag == 'img' and 'alt' not in a: self.no_alt.append(line)

def url_of(f):
    rel = f.relative_to(ROOT).as_posix()
    return '/' + (rel[:-len('index.html')] if rel.endswith('index.html') else rel)

def main():
    check_ext = '--external' in sys.argv
    pages = sorted(f.resolve() for f in ROOT.rglob('*.html')
                   if not SKIP & set(f.relative_to(ROOT).parts))
    parsed, texts = {}, {}
    for f in pages:
        texts[f] = f.read_text(encoding='utf-8-sig')
        p = Page(); p.feed(texts[f]); parsed[f] = p
    errors, warns, ext = [], [], {}

    print('Маршруты (URL -> файл):')
    for f in pages: print(f'  {url_of(f):30} -> {f.relative_to(ROOT).as_posix()}')

    for f, p in parsed.items():
        rel = f.relative_to(ROOT).as_posix()
        for i in sorted({i for i in p.ids if p.ids.count(i) > 1}):
            errors.append(f'{rel}: id="{i}" повторяется')
        for ln in p.no_alt: warns.append(f'{rel}:{ln}: <img> без alt')
        refs = list(p.refs) + [(m.group(1), 0) for m in
               re.finditer(r'url\(\s*[\'"]?([^\'")]+)', texts[f])]
        for val, ln in refs:
            val = val.strip()
            if not val or val == '#' or val.startswith(('mailto:', 'tel:', 'data:')):
                continue
            full = urllib.parse.urljoin(url_of(f), val)
            u = urllib.parse.urlsplit(full)
            if u.scheme in ('http', 'https'):
                own = u.netloc == 'ventbureau.ru' and u.path.startswith(('/solutions/', '/en/'))
                if not own:
                    ext.setdefault(full, set()).add(f'{rel}:{ln}'); continue
                warns.append(f'{rel}:{ln}: {val} — адрес нового сайта, проверен по локальным файлам '
                             f'(на ventbureau.ru появится после запуска)')
            target = (ROOT / urllib.parse.unquote(u.path).lstrip('/')).resolve()
            if target.is_dir():
                if not u.path.endswith('/'): warns.append(f'{rel}:{ln}: {val} — каталог без "/"')
                target = target / 'index.html'
            if not target.is_file():
                errors.append(f'{rel}:{ln}: {val} — файл не найден'); continue
            if u.fragment and u.fragment not in parsed.get(target, Page()).ids:
                errors.append(f'{rel}:{ln}: {val} — нет id="{u.fragment}" '
                              f'в {target.relative_to(ROOT).as_posix()}')

    print(f'\nВнешние ссылки ({len(ext)}):')
    cache = {}
    for url in sorted(ext):
        line = f'  {url}  [{", ".join(sorted(ext[url]))}]'
        if check_ext:
            base, _, frag = url.partition('#')
            try:
                if base not in cache:
                    req = urllib.request.Request(base, headers={'User-Agent': 'Mozilla/5.0 link-check'})
                    with urllib.request.urlopen(req, timeout=20) as r:
                        cache[base] = (r.status, r.read().decode('utf-8', 'replace'))
                status, body = cache[base]; line += f' -> {status}'
                if frag and not re.search(r'\b(?:id|name)=["\']%s["\']' % re.escape(frag), body):
                    errors.append(f'{url} — якорь #{frag} не найден в HTML'); line += ' (якоря нет)'
            except urllib.error.HTTPError as e:
                errors.append(f'{url} -> HTTP {e.code}'); line += f' -> HTTP {e.code}'
            except Exception as e:
                warns.append(f'{url} -> {e}'); line += f' -> ошибка: {e}'
        print(line)

    for w in warns: print('ПРЕДУПРЕЖДЕНИЕ', w)
    for e in errors: print('ОШИБКА', e)
    print(f'\nСтраниц: {len(pages)}, ошибок: {len(errors)}, предупреждений: {len(warns)}')
    sys.exit(1 if errors else 0)

if __name__ == '__main__':
    main()