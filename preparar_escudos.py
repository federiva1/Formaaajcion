"""Descarga escudos sin alterar las imágenes y registra su procedencia."""
import concurrent.futures
import html
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request

DEST = Path(__file__).resolve().parent / 'assets/escudos-historia'
PAGES = {'ferro':'Ferro_Carril_Oeste','vasco':'CR_Vasco_da_Gama','fluminense':'Fluminense_FC','blooming':'Club_Blooming','america':'América_de_Cali'}

def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'PlanetaBicho/1.0 (local historical football archive)'}), timeout=30).read()

def descargar(item):
    key, page = item
    url = 'https://en.wikipedia.org/wiki/' + urllib.parse.quote(page)
    source = fetch(url).decode('utf-8')
    start = re.search(r'<table\b[^>]*class="[^"]*infobox', source).start()
    tag = re.search(r'<img\b[^>]+>', source[start:])[0]
    src = html.unescape(re.search(r'\bsrc="([^"]+)"', tag)[1]).split('?')[0]
    src = 'https:' + src if src.startswith('//') else src
    # Guardar el original vectorial, sin la miniatura PNG de Wikimedia.
    if '/thumb/' in src:
        src = src.replace('thumb.wikimedia.org','upload.wikimedia.org').replace('/thumb/','/').rsplit('/',1)[0]
    data = fetch(src)
    ext = Path(urllib.parse.unquote(urllib.parse.urlparse(src).path)).suffix
    if ext not in ('.svg','.png','.jpg'):
        raise ValueError(src)
    if ext == '.svg' and (b'<script' in data.lower() or b'<svg' not in data.lower()):
        raise ValueError('SVG inesperado')
    (DEST / (key+ext)).write_bytes(data)
    return key, {'archivo':key+ext,'pagina':url,'original':src}

if __name__ == '__main__':
    DEST.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        sources = dict(pool.map(descargar,PAGES.items()))
    (DEST/'fuentes.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(sources,ensure_ascii=True,indent=2))
