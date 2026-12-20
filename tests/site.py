"""Verify the built site, including installations under a /jsh/ base URL."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import platform
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'out/site/dist'
URL = 'https://jihoop-lang.github.io/jsh/'
BINARY = ROOT / 'out/jsh'
VERSION = re.search(r'version "([^"]+)"', (ROOT / 'jihoop.jihoop').read_text())[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
        self.headings = []
        self.samples = []
        self.sample = None
        self.locale = None
        self.translated = None
        text = (SITE / path).read_text()
        assert '{{' not in text, path
        self.feed(text)
        self.close()
        assert self.headings.count('h1') == 1, path

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.locale = a.get('lang')
        if tag in ('h1', 'h2', 'h3'):
            self.headings.append(tag)
        if 'id' in a:
            assert a['id'] not in self.ids, (self.path, a['id'])
            self.ids.add(a['id'])
        if tag in ('a', 'link', 'use'):
            self.links.append(a['href'])
        if 'src' in a:
            self.links.append(a['src'])
        if a.get('rel') == 'alternate':
            self.translated = a['href']
        if tag == 'code' and ('class' in a or a.get('id') == 'install-code'):
            self.sample = [a.get('class', 'language-sh').removeprefix('language-'), '']

    def handle_data(self, data):
        if self.sample:
            self.sample[1] += data

    def handle_endtag(self, tag):
        if tag == 'code' and self.sample:
            self.sample[1] = self.sample[1].rstrip()
            self.samples.append(self.sample)
            self.sample = None


pages = {path.relative_to(SITE): Page(path.relative_to(SITE)) for path in SITE.rglob('*.html')}


def target(path, href):
    assert href, path
    full = urljoin(URL + str(path.parent) + '/', href)
    assert full.startswith('https://'), (path, full)
    github = 'https://github.com/jihoop-lang/jsh/blob/main/'
    if full.startswith(github):
        assert (ROOT / full.removeprefix(github)).is_file(), (path, full)
    if not full.startswith(URL):
        assert not href.startswith('/'), (path, href)
        return None
    parts = urlsplit(full)
    rel = Path(unquote(parts.path.removeprefix('/jsh/')))
    if parts.path.endswith('/'):
        rel /= 'index.html'
    assert (SITE / rel).is_file(), (path, href, rel)
    if parts.fragment:
        assert unquote(parts.fragment) in pages[rel].ids, (path, href)
    return rel


for path, page in pages.items():
    for link in page.links:
        target(path, link)

docs = ROOT / 'docs'
source = {p.name for p in docs.glob('*.md')}
assert source == {p.name for p in (docs / 'ko').glob('*.md')}
assert len(pages) == 2 * len(source) + 1
for filename in source:
    chapter = '' if filename == 'README.md' else Path(filename).stem
    en = pages[Path('docs') / chapter / 'index.html']
    ko = pages[Path('docs/ko') / chapter / 'index.html']
    assert (en.locale, ko.locale) == ('en', 'ko')
    assert en.headings == ko.headings and en.samples == ko.samples, chapter
    for current, other in [(en, ko), (ko, en)]:
        assert target(current.path, current.translated) == other.path, chapter

for language in ['docs', 'docs/ko']:
    index = json.loads((SITE / language / 'search.json').read_text())
    references = {target(Path(language) / 'index.html', row['url']) for row in index}
    assert len(references) == len(source), references
    assert all(path.parent.is_relative_to(language) for path in references)

home = pages[Path('index.html')]
assert home.samples[0] == pages[Path('docs/install/index.html')].samples[0]
assert 'v' + VERSION in (SITE / 'index.html').read_text()
for style in SITE.glob('*.css'):
    for ref in re.findall(r'url\(([^)]+)\)', style.read_text()):
        target(Path(style.name), ref.strip('\'"'))

with TemporaryDirectory(prefix='jsh-site-') as tmp:
    def run(*args, **options):
        return subprocess.run(args, cwd=tmp, capture_output=True, text=True,
                              check=True, timeout=5, **options).stdout

    assert run(BINARY, '--version') == 'jsh ' + VERSION + '\n'
    checked = 0
    for page in pages.values():
        for lang, script in page.samples:
            if lang == 'jsh':
                run(BINARY, '-n', input=script)
                checked += 1
            if lang == 'sh':
                run('sh', '-n', input=script)
    assert checked > 0
    for file in (ROOT / 'examples').glob('*.jsh'):
        run(BINARY, '--check', file)
    assert run(BINARY, ROOT / 'examples/greet.jsh', 'Ada', 'Grace Hopper') == 'Hello, Ada!\nHello, Grace Hopper!\n'
    assert run(BINARY, '-c', 'source "$1"; lines "$2"', 'demo',
               ROOT / 'examples/config.jsh', ROOT / 'examples/greet.jsh').strip() == str(
                   len((ROOT / 'examples/greet.jsh').read_text().splitlines()))
    downloads = SITE / 'downloads'
    hashes = {line.split()[1]: line.split()[0] for line in (downloads / 'SHA256SUMS').read_text().splitlines()}
    assert set(hashes) == {'jsh-x86_64-linux', 'jsh-aarch64-linux'}
    for arch, machine in [('x86_64', 62), ('aarch64', 183)]:
        name = 'jsh-' + arch + '-linux'
        data = (downloads / name).read_bytes()
        assert data[:6] == b'\x7fELF\x02\x01' and int.from_bytes(data[18:20], 'little') == machine
        assert hashlib.sha256(data).hexdigest() == hashes[name]
        assert 'downloads/' + name in home.links
        if arch == platform.machine():
            exe = Path(tmp) / name
            exe.write_bytes(data)
            exe.chmod(0o700)
            assert run(exe, '--version') == 'jsh ' + VERSION + '\n'
            assert run(exe, '-c', 'echo hello | tr a-z A-Z') == 'HELLO\n'

print(f'{len(pages)} pages, {sum(len(p.links) for p in pages.values())} links, '
      f'{checked} jsh blocks, examples and both downloads checked.')
