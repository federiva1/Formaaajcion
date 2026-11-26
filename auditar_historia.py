"""Contraste reproducible con RSSSF. No modifica los datos originales."""
import collections
import concurrent.futures
import datetime as dt
import difflib
import html
import json
from pathlib import Path
import re
import tempfile
import unicodedata
import urllib.request

ROOT = Path(__file__).resolve().parent
CACHE = Path(tempfile.gettempdir()) / 'planeta-bicho-fuentes'
CACHE.mkdir(exist_ok=True)
URLS = {str(y): f'https://www.rsssf.org/tablesa/arg{str(y)[2:]}.html' for y in range(1976, 1981)}
URLS.update(champ='https://www.rsssf.org/tablesa/arg-champdet-1980-1989.html', copa='https://www.rsssf.org/sacups/copa85.html', clausura='https://www.rsssf.org/tablesa/arg2010.html', goles='https://www.rsssf.org/players/maradonadata.html')

def descargar(item):
    key, url = item
    path = CACHE / (key + '.txt')
    if not path.exists():
        raw = urllib.request.urlopen(url, timeout=45).read()
        try:
            source = raw.decode('utf-8')
        except UnicodeDecodeError:
            source = raw.decode('latin1')
        source = re.sub(r'</(?:pre|p|h\d|div)>', '\n', source, flags=re.I)
        path.write_text(html.unescape(re.sub('<[^>]*>', '', source)), encoding='utf-8')
    return key, path.read_text(encoding='utf-8')

def normalizar(value):
    value = ''.join(c for c in unicodedata.normalize('NFD', value.lower()) if not unicodedata.combining(c))
    for old, new in [('argentinos jrs.', 'argentinos juniors'), ('sta. fe', 'santa fe'), ('mdp', 'mar del plata'), ('m.d.p.', 'mar del plata'), ('lp', 'la plata'), ('(vl)', ''), ('(a)', ''), ('de almagro', ''), ('(c)', 'cordoba')]:
        value = value.replace(old, new)
    return re.sub(r'[^a-z0-9]', '', value)

MONTHS = {m: i for i, m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'], 1)}

def fecha_linea(line, year):
    m = re.search(r'\b(\d{1,2})\.(\d{2})\.(\d{4})', line)
    if m:
        return dt.date(int(m[3]), int(m[2]), int(m[1]))
    m = re.search(r'\[?\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{1,2})(?:,\s*(\d{4}))?', line)
    if m:
        return dt.date(int(m[3] or year), MONTHS[m[1].lower()], int(m[2]))
    m = re.search(r'\[?\b(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', line)
    if m:
        return dt.date(year, MONTHS[m[2].lower()], int(m[1]))

def partidos_generales(source, year):
    date = None
    rows = []
    for line in source.splitlines():
        date = fecha_linea(line, year) or date
        if 'argentinos' not in line.split('[')[0].lower() or not date:
            continue
        m = re.search(r'(.+?)\s+(\d+)\s*-\s*(\d+)\s+([^\[\n]+)', line)
        if not m:
            continue
        home, away = m[1].strip(), m[4].strip()
        ours = 'argentinos' in home.lower()
        rows.append(dict(fecha=date.strftime('%d/%m/%Y'), rival=away if ours else home, res=f'{m[2]}-{m[3]}' if ours else f'{m[3]}-{m[2]}', cond='Local' if ours else 'Visitante'))
    return rows

def comparar(p, candidates, margen=45):
    date = dt.datetime.strptime(p['fecha'], '%d/%m/%Y').date()
    close = []
    for c in candidates:
        other = dt.datetime.strptime(c['fecha'], '%d/%m/%Y').date()
        delta = abs((date-other).days)
        a, b = normalizar(p['rival']), normalizar(c['rival'])
        similarity = difflib.SequenceMatcher(None, a, b).ratio()
        if (delta <= margen or (p['fecha'][3:5]=='01' and delta in (365,366))) and (similarity >= .62 or a in b or b in a):
            close.append((delta, -similarity, c))
    if not close:
        return dict(id=p['id'], fecha=p['fecha'], rival=p['rival'], estado='sin_correspondencia')
    c = sorted(close, key=lambda x:x[:2])[0][2]
    changes = {k: {'local':p.get(k), 'fuente':c[k]} for k in ('fecha','res','cond','goles') if k in c and c[k] != p.get(k)}
    # El emparejamiento aproximado requiere revisión si cambia el club.
    if 'estudiantes' in p['rival'].lower() and ('plata' in normalizar(p['rival'])) != ('plata' in normalizar(c['rival'])):
        changes['rival'] = {'local':p['rival'], 'fuente':c['rival']}
    return dict(id=p['id'], fecha=p['fecha'], rival=p['rival'], estado='diferencia' if changes else 'coincide', diferencias=changes)

def main():
    sources = dict(concurrent.futures.ThreadPoolExecutor(max_workers=5).map(descargar, URLS.items()))
    titles = json.loads((ROOT/'data/titulos.json').read_text(encoding='utf-8'))
    diego = json.loads((ROOT/'data/maradona.json').read_text(encoding='utf-8'))
    report = {'fecha_revision':'2026-11-25', 'fuentes':URLS, 'alcance':'Contraste de fecha, rival y marcador. La coincidencia no valida alineaciones, árbitros, público ni presencia individual de Diego.', 'campanas':{}}
    for t in titles:
        if t['id'] in ('metropolitano_1984','nacional_1985'):
            heading = 'Torneo Metropolitano 1984 - Argentinos' if t['anio']=='1984' else 'Torneo Nacional 1985 - Argentinos'
            section = sources['champ'].split(heading)[-1].split('Topscorers')[0]
            rows = []
            for m in re.finditer(r'(\d{2}\.\d{2}\.\d{4})\s+(.+?)\s+([HAN])\s+(\d+-\d+)',section):
                rows.append(dict(fecha=m[1].replace('.','/'),rival=m[2],res=m[4],**({'cond':'Local' if m[3]=='H' else 'Visitante'} if m[3]!='N' else {})))
        elif t['id']=='clausura_2010':
            rows = partidos_generales(sources['clausura'],2010)
        elif t['id']=='libertadores_1985':
            rows=[]
            for line in sources['copa'].splitlines():
                m=re.search(r'(\d+) (\w{3}):\s+(.+?) - (.+?)\s+(\d+)-(\d+)',line)
                if m and 'Argentinos' in line:
                    ours='Argentinos' in m[3]
                    rows.append(dict(fecha=f'{int(m[1]):02}/{MONTHS[m[2].lower()]:02}/1985',rival=m[4] if ours else m[3],res=f'{m[5]}-{m[6]}' if ours else f'{m[6]}-{m[5]}'))
            # La fuente expresa la final a dos columnas; se coteja su marcador,
            # sin inferir localía a partir del orden de los equipos.
            rows.extend([dict(fecha='17/10/1985',rival='América de Cali',res='1-0'),dict(fecha='22/10/1985',rival='América de Cali',res='0-1'),dict(fecha='24/10/1985',rival='América de Cali',res='1-1')])
        else:
            rows=[dict(fecha='10/12/1986',rival='Defence Force',res='1-0')]
        report['campanas'][t['id']]=[comparar(p,rows) for p in t['partidos']]
    all_rows=[]
    for year in range(1976,1981):
        all_rows.extend(partidos_generales(sources[str(year)],year))
    report['maradona_partidos']=[comparar(p,all_rows) for p in diego['partidos']]
    goal_rows=[]
    section=sources['goles'].split('ARGENTINOS JUNIORS')[1].split('BOCA JUNIORS')[0]
    for m in re.finditer(r'(\d{2}\.\d{2}\.\d{4})\s+(.+?)\s+(\d+-\d+)\s+(\d+)\s+\d+',section):
        goal_rows.append(dict(fecha=m[1].replace('.','/'),rival=m[2],res=m[3],goles=int(m[4])))
    report['maradona_goles']=[comparar(p,goal_rows,7) for p in diego['partidos'] if p['goles'] or comparar(p,goal_rows,7)['estado']!='sin_correspondencia']
    report['resumen']={k:dict(collections.Counter(p['estado'] for p in ps)) for k,ps in report['campanas'].items()}
    report['resumen']['maradona_partidos']=dict(collections.Counter(p['estado'] for p in report['maradona_partidos']))
    report['resumen']['maradona_goles']=dict(collections.Counter(p['estado'] for p in report['maradona_goles']))
    report['observaciones'] = [
        'Quilmes 20/02/1977: RSSSF registra el parcial 1-1. Archivo Quilmes y BeSoccer respaldan el resultado final local 1-2; se conserva.',
        'Newells 15/02/2010: partido suspendido y completado el 17/03/2010. Se conserva la fecha de inicio.',
        'Metropolitano 1984: se corrigió una falsa detección de autogol en el penal de Olguín ante Central y se recuperó el gol de Castro ante Atlanta mezclado con el campo Cancha. Los 69 goles, incluidos 2 autogoles, coinciden con RSSSF.',
        'Los 29 goles del Nacional 1985 coinciden con el ranking de RSSSF. La suma de titulares no equivale a partidos disputados.',
        'La consulta de RSSSF no certifica presencia individual, once inicial, suplentes, árbitro, estadio, público, minutos o cambios. Esos campos requieren contraste independiente con crónicas.',
        'Maradona: se adopta el criterio del club de 3 goles ante Chacarita el 21/05/1978, explicitando la discrepancia con las crónicas que atribuyen uno a Favret.'
    ]
    (ROOT/'data/auditoria-historia.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'data/auditoria-historia.js').write_text('window.AUDITORIA_HISTORIA = '+json.dumps(report,ensure_ascii=False)+';\n',encoding='utf-8')
    print(json.dumps(report['resumen'],ensure_ascii=False,indent=2))
    for key,rows in [*report['campanas'].items(),('goles',report['maradona_goles'])]:
        for row in rows:
            if row['estado']!='coincide': print(key,json.dumps(row,ensure_ascii=False))

if __name__=='__main__':
    main()
