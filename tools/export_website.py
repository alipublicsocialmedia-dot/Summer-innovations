"""Export a self-contained website HTML and a clean source ZIP."""
from pathlib import Path
import base64
import json
import re
import sys
import zipfile
from content import POLICY_PAGES

ROOT = Path(__file__).resolve().parents[1]


def safe_json(value):
    return json.dumps(value, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e')


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    css = (ROOT / 'assets/styles.css').read_text(encoding='utf-8')
    for font in (ROOT / 'assets/fonts').glob('*.woff2'):
        data = base64.b64encode(font.read_bytes()).decode()
        css = css.replace('fonts/' + font.name, 'data:font/woff2;base64,' + data)
    script = (ROOT / 'assets/script.js').read_text(encoding='utf-8')
    files = [ROOT / 'index.html', ROOT / 'products.html', ROOT / 'books.html', *(ROOT / name for name in POLICY_PAGES), *sorted((ROOT / 'services').glob('*.html'))]
    pages = {}
    favicon = 'data:image/svg+xml;base64,' + base64.b64encode((ROOT / 'assets/alifex-tab.svg').read_bytes()).decode()
    logo = 'data:image/webp;base64,' + base64.b64encode((ROOT / 'assets/alifex-wordmark.webp').read_bytes()).decode()
    for file in files:
        html = re.sub(r'<link rel="stylesheet"[^>]+>', '', file.read_text(encoding='utf-8'))
        html = re.sub(r'<script src="(?:\.\./)?assets/script\.js"></script>', '', html)
        html = re.sub(r'<link rel="icon"[^>]+>', '<link rel="icon" href="' + favicon + '">', html)
        html = re.sub(r'src="(?:\.\./)?assets/alifex-wordmark\.webp"', 'src="__BRAND_LOGO__"', html)
        html = html.replace('href="assets/alifex-wordmark.webp"', 'href="__BRAND_LOGO__"')
        images_dir = {'index.html': 'assets/services', 'books.html': 'assets/books'}.get(file.name)
        if images_dir:
            for image in (ROOT / images_dir).glob('*.webp'):
                encoded = base64.b64encode(image.read_bytes()).decode()
                html = html.replace(image.relative_to(ROOT).as_posix(), 'data:image/webp;base64,' + encoded)
        pages[file.relative_to(ROOT).as_posix()] = html
    bridge = '''
const portablePages = new Set(PAGE_NAMES);
const shellUrl = new URL(document.body.dataset.shellUrl);
for (const anchor of document.querySelectorAll('a[href]')) {
  const raw = anchor.getAttribute('href');
  if (anchor.hasAttribute('download') || /^(?:[a-z][a-z0-9+.-]*:|\\/\\/)/i.test(raw)) continue;
  const url = new URL(raw, 'https://alifex.local/' + document.body.dataset.pagePath);
  const page = url.pathname.slice(1);
  if (!portablePages.has(page)) continue;
  const section = decodeURIComponent(url.hash.slice(1));
  shellUrl.hash = '#/' + page + (section ? '?section=' + encodeURIComponent(section) : '');
  anchor.href = shellUrl.href;
  anchor.target = '_top';
  anchor.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    parent.postMessage({type:'alifex-navigate', page, section}, '*');
  });
}
'''.replace('PAGE_NAMES', safe_json(list(pages)))
    data = {'logo': logo, 'pages': pages, 'css': css, 'script': script + '\n' + bridge}
    data['books'] = {pdf.relative_to(ROOT).as_posix(): base64.b64encode(pdf.read_bytes()).decode()
                     for pdf in sorted((ROOT / 'assets/books').glob('*.pdf'))}
    license_text = {p.name: p.read_text(encoding='utf-8') for p in (ROOT / 'assets/fonts').glob('*LICENSE.txt')}
    shell = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#4b1e4b"><title>Alifex Innovations</title><link rel="icon" type="image/svg+xml" href="__FAVICON__">
<style>html,body{margin:0;height:100%;background:#4b1e4b}iframe{display:block;width:100%;height:100%;border:0}noscript{color:#d4af7f;font:18px sans-serif;padding:2rem;display:block}</style></head><body>
<noscript>Enable JavaScript to view this portable website, or open index.html from the source ZIP.</noscript>
<iframe id="website" title="Alifex Innovations complete website"></iframe>
<script id="website-data" type="application/json">__DATA__</script>
<script id="font-licenses" type="application/json">__LICENSES__</script>
<script>
'use strict';
const bundle = JSON.parse(document.getElementById('website-data').textContent);
const frame = document.getElementById('website');
let activePage = '', requestedSection = '';
let booksHtml;
function pageHtml(page) {
  if (page !== 'books.html') return bundle.pages[page].replaceAll('__BRAND_LOGO__', bundle.logo);
  if (!booksHtml) {
    booksHtml = bundle.pages[page].replaceAll('__BRAND_LOGO__', bundle.logo);
    for (const [path, encoded] of Object.entries(bundle.books)) {
      const bytes = Uint8Array.from(atob(encoded), char => char.charCodeAt(0));
      const url = URL.createObjectURL(new Blob([bytes], {type:'application/pdf'}));
      booksHtml = booksHtml.replaceAll(path, url);
    }
  }
  return booksHtml;
}
function scrollToSection() {
  const doc = frame.contentDocument;
  if (!doc) return;
  const section = requestedSection && doc.getElementById(requestedSection);
  if (section) section.scrollIntoView();
  else frame.contentWindow.scrollTo(0, 0);
}
function render() {
  const route = location.hash.slice(1).replace(/^\\//, '') || 'index.html';
  const [candidate, query = ''] = route.split('?');
  const page = Object.hasOwn(bundle.pages, candidate) ? candidate : 'index.html';
  requestedSection = new URLSearchParams(query).get('section') || '';
  if (page === activePage) {scrollToSection(); return;}
  activePage = page;
  const shellUrl = new URL(location.href);
  shellUrl.hash = '';
  const html = pageHtml(page).replace('<body ', () => '<body data-shell-url="' + shellUrl.href.replaceAll('&', '&amp;').replaceAll('"', '&quot;') + '" ');
  frame.srcdoc = html.replace('</head>', () => '<style>' + bundle.css + '</style></head>').replace('</body>', () => '<script>' + bundle.script + '<' + '/script></body>');
}
frame.addEventListener('load', () => {
  if (frame.contentDocument) document.title = frame.contentDocument.title;
  scrollToSection();
});
window.addEventListener('message', event => {
  if (event.source !== frame.contentWindow || event.data?.type !== 'alifex-navigate' || !Object.hasOwn(bundle.pages, event.data.page)) return;
  const hash = '#/' + event.data.page + (event.data.section ? '?section=' + encodeURIComponent(event.data.section) : '');
  if (location.hash === hash) scrollToSection(); else location.hash = hash;
});
window.addEventListener('hashchange', render);
render();
</script></body></html>'''
    standalone = output / 'Alifex-Innovations.html'
    standalone.write_text(shell.replace('__FAVICON__', favicon).replace('__DATA__', safe_json(data)).replace('__LICENSES__', safe_json(license_text)), encoding='utf-8')
    archive = output / 'Alifex-Innovations-Website.zip'
    source_files = [ROOT / 'README.md', ROOT / '.gitignore', ROOT / 'index.html', ROOT / 'products.html', ROOT / 'books.html', *(ROOT / name for name in POLICY_PAGES)]
    for directory in ['assets', 'services', 'products', 'templates', 'tools']:
        source_files.extend(p for p in (ROOT / directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as zip_file:
        for file in sorted(source_files):
            zip_file.write(file, 'Alifex-Innovations/' + file.relative_to(ROOT).as_posix())
    print(f'Exported {standalone} ({standalone.stat().st_size:,} bytes)')
    print(f'Exported {archive} ({archive.stat().st_size:,} bytes)')


if __name__ == '__main__':
    export(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'dist')
