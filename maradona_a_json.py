# -*- coding: utf-8 -*-
"""
Convierte el Excel de los 166 partidos de Maradona en Argentinos a data/maradona.json,
que es lo que lee la pantalla del 10 en planeta.html.

Uso:  python maradona_a_json.py
"""
import io, json, re, os, sys
from datetime import datetime
import openpyxl
from revisiones_historia import aplicar_revisiones

XLSX = 'assets/maradona/maradona_argentinos_1976_1980/Diego_Maradona_Argentinos_Juniors_166_partidos.xlsx'
PREVIEWS = 'assets/maradona/maradona_argentinos_1976_1980/previews'
SALIDA = 'data/maradona.json'

AAAJ = 'argentinos juniors'


def limpiar(txt):
    """Normaliza los guiones raros del Excel y aplasta espacios."""
    if txt is None:
        return ''
    t = str(txt)
    for malo, bueno in [('′', "'"), ('’', "'"), ('–', '-'), ('—', '-'), ('�', '')]:
        t = t.replace(malo, bueno)
    return re.sub(r'\s+', ' ', t).strip()


def capitalizar(nombre):
    """'Carlos Alberto MUNUTTI' -> 'Carlos Alberto Munutti' (las planillas gritan el apellido)."""
    partes = []
    for w in nombre.split():
        partes.append(w if (w.isupper() and len(w) <= 3) else (w.capitalize() if w.isupper() else w))
    return ' '.join(partes)


def buscar_etiqueta(grid, etiqueta):
    """Devuelve el valor de la celda que sigue a una etiqueta ('Entradas', 'Cancha', ...)."""
    et = etiqueta.lower()
    for fila in grid:
        for i, celda in enumerate(fila):
            if celda is not None and limpiar(celda).lower().startswith(et):
                for j in range(i + 1, len(fila)):
                    if fila[j] is not None and limpiar(fila[j]) != limpiar(celda):
                        return limpiar(fila[j])
    return ''


def partir_marcador(txt):
    """'Argentinos Juniors  0' -> ('Argentinos Juniors', 0) / '1  Talleres' -> ('Talleres', 1)"""
    t = limpiar(txt)
    m = re.match(r'^(\d+)\s+(.*)$', t)          # el número va adelante (visitante)
    if m:
        return m.group(2).strip(), int(m.group(1))
    m = re.match(r'^(.*?)\s+(\d+)$', t)          # el número va atrás (local)
    if m:
        return m.group(1).strip(), int(m.group(2))
    return t, None


def leer_partido(ws, hoja):
    grid = [list(f) for f in ws.iter_rows(values_only=True)]
    if not grid:
        return None

    titulo = limpiar(grid[0][0]) if grid[0] else ''

    # fecha + torneo
    fecha, torneo = '', ''
    for fila in grid:
        if fila and fila[0] is not None and limpiar(fila[0]).lower() == 'fecha':
            val = fila[1]
            if isinstance(val, datetime):
                fecha = val.strftime('%d/%m/%Y')
            else:
                fecha = limpiar(val)
            for c in fila[2:]:
                if c is not None:
                    torneo = limpiar(c)
                    break
            break

    # marcador: una punta es Argentinos, la otra el rival
    local = visitante = ''
    gl = gv = None
    for fila in grid[:6]:
        if not fila or fila[0] is None:
            continue
        izq = limpiar(fila[0])
        if not re.search(r'\d', izq):
            continue
        der = ''
        for c in fila[1:]:
            if c is not None and limpiar(c) != izq:
                der = limpiar(c)
                break
        if not der or not re.search(r'\d', der):
            continue
        local, gl = partir_marcador(izq)
        visitante, gv = partir_marcador(der)
        break

    es_local = AAAJ in local.lower()
    rival = visitante if es_local else local
    if es_local:
        goles_aaaj, goles_rival = gl, gv
    else:
        goles_aaaj, goles_rival = gv, gl

    res = f'{goles_aaaj}-{goles_rival}' if goles_aaaj is not None and goles_rival is not None else ''
    if goles_aaaj is None or goles_rival is None:
        resultado = ''
    elif goles_aaaj > goles_rival:
        resultado = 'G'
    elif goles_aaaj < goles_rival:
        resultado = 'P'
    else:
        resultado = 'E'

    rol = buscar_etiqueta(grid, 'Diego')
    goles_txt = buscar_etiqueta(grid, 'Goles en la ficha')
    try:
        goles = int(re.sub(r'\D', '', goles_txt) or 0)
    except ValueError:
        goles = 0

    # El 11 de Argentinos. La columna del visitante cambia segun la planilla
    # (a veces hay una columna separadora), asi que se busca por el encabezado.
    col_local = col_visit = None
    for fila in grid[:8]:
        for i, celda in enumerate(fila):
            if celda is None:
                continue
            t = limpiar(celda).lower()
            if t.startswith('titulares') and 'local' in t and col_local is None:
                col_local = i
            elif t.startswith('titulares') and 'visitante' in t and col_visit is None:
                col_visit = i
        if col_local is not None and col_visit is not None:
            break
    once = []
    col = (col_local if col_local is not None else 1) if es_local else (col_visit if col_visit is not None else 3)
    for fila in grid:
        if not fila or fila[0] is None:
            continue
        n = limpiar(fila[0])
        if n.isdigit() and 1 <= int(n) <= 11 and len(fila) > col and fila[col]:
            once.append({'n': int(n), 'nombre': capitalizar(limpiar(fila[col]))})
        if len(once) == 11:
            break

    ficha = f'{PREVIEWS}/{hoja}.png'
    col_rival = (col_visit if col_visit is not None else 3) if es_local else (col_local if col_local is not None else 1)
    once_rival = []
    for fila in grid:
        if len(fila) <= col_rival or not fila[col_rival]:
            continue
        n = limpiar(fila[col_rival-1])
        if n.isdigit() and 1 <= int(n) <= 11:
            once_rival.append({'n':int(n), 'nombre':capitalizar(limpiar(fila[col_rival]))})
        if len(once_rival) == 11:
            break
    # Incidencias: el marcador incremental indica quién convirtió (local/visitante).
    detalle_goles = []
    anterior = (0, 0)
    cambios_local, cambios_visitante = [], []
    en_cambios = False
    dt_local = dt_visitante = ''
    for fila in grid:
        if not fila:
            continue
        texto = limpiar(fila[0])
        if texto.startswith('CAMBIOS'):
            en_cambios = True
            continue
        if texto.startswith('SUPLENTES'):
            en_cambios = False
        if en_cambios:
            for col_nombre, destino in [(col_local, cambios_local), (col_visit, cambios_visitante)]:
                if col_nombre is not None and len(fila)>col_nombre and str(fila[col_nombre] or '').startswith('Entra '):
                    destino.append({'min':limpiar(fila[col_nombre-1]).replace("'",''),'texto':capitalizar(limpiar(fila[col_nombre])).replace(' · Sale ',' | Sale ')})
        if texto == 'DT':
            dt_local = limpiar(fila[col_local]) if col_local is not None else ''
            dt_visitante = limpiar(fila[col_visit]) if col_visit is not None else ''
        gol = re.match(r'^•?\s*(\d+(?:\s*\+\s*\d+)?)\s*m\.?\s*(\d+)-(\d+)\s+(.+)', texto)
        if not gol:
            continue
        minuto, g_local, g_visitante, resto = gol.groups()
        marcador = (int(g_local), int(g_visitante))
        delta = (marcador[0]-anterior[0], marcador[1]-anterior[1])
        # Las descripciones posteriores no forman parte del nombre del goleador.
        autor = re.split(r'\s+(?:de |en |tras |luego |al |con |a los )|\s*,',resto,maxsplit=1)[0].strip()
        autor = re.split(r'\s+(?:Interzonal\b|Suspendido\b|Finalizado\b|Tras\b|El\s+\d|\d|\()',autor,maxsplit=1,flags=re.IGNORECASE)[0].strip()
        if delta in [(1,0),(0,1)]:
            nuestro = (delta[0]==1)==es_local
        else:
            # Algunas fichas omiten incidencias previas: identificar al autor sin inventarlas.
            import unicodedata
            normal = lambda s: ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
            en_propio = any(normal(autor) in normal(j['nombre']) for j in once) or normal(autor)=='maradona'
            en_rival = any(normal(autor) in normal(j['nombre']) for j in once_rival)
            if en_propio == en_rival:
                anterior = marcador
                continue
            nuestro = en_propio != ('en contra' in resto.lower())
        detalle_goles.append({'min':minuto.replace(' ',''),'autor':capitalizar(autor),'nuestro':nuestro,'ec':'en contra' in resto.lower(),'penal':'penal' in resto.lower()})
        anterior = marcador
    return {
        'id': hoja,
        'fecha': fecha,
        'torneo': re.sub(r'\s*[·\-]\s*Fecha.*$', '', torneo).strip() or titulo,
        'ronda': (re.search(r'Fecha\s*\d+', torneo).group(0) if re.search(r'Fecha\s*\d+', torneo) else ''),
        'rival': rival,
        'cond': 'Local' if es_local else 'Visitante',
        'res': res,
        'pts': resultado,
        'goles': goles,
        'detalleGoles': detalle_goles,
        'dt': dt_local if es_local else dt_visitante,
        'dtRival': dt_visitante if es_local else dt_local,
        'cambios': cambios_local if es_local else cambios_visitante,
        'cambiosRival': cambios_visitante if es_local else cambios_local,
        'rol': rol,
        'arbitro': buscar_etiqueta(grid, 'Arbitro') or buscar_etiqueta(grid, 'Árbitro'),
        'cancha': buscar_etiqueta(grid, 'Cancha'),
        'publico': buscar_etiqueta(grid, 'Entradas'),
        'once': once,
        'onceRival': once_rival,
        'ficha': ficha if os.path.exists(ficha) else '',
    }


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)

    # resumen por temporada
    temporadas = []
    if 'Resumen' in wb.sheetnames:
        for fila in wb['Resumen'].iter_rows(values_only=True):
            if not fila or fila[0] is None:
                continue
            a = limpiar(fila[0])
            if re.fullmatch(r'19\d\d', a):
                temporadas.append({
                    'anio': a,
                    'partidos': fila[1], 'goles': fila[2],
                    'titular': fila[3], 'banco': fila[4],
                    'torneos': limpiar(fila[5]) if len(fila) > 5 else '',
                })

    partidos = []
    for hoja in wb.sheetnames:
        if hoja == 'Resumen':
            continue
        p = leer_partido(wb[hoja], hoja)
        if p:
            partidos.append(p)

    aplicar_revisiones(partidos, 'maradona')
    goles_ficha = sum(p['goles'] for p in partidos)
    goles_total = sum(int(t['goles'] or 0) for t in temporadas) or goles_ficha
    debut = partidos[0]['fecha'] if partidos else ''

    data = {
        'nombre': 'Diego Armando Maradona',
        'bajada': 'Argentinos Juniors · Temporadas 1976–1980',
        'hero': 'assets/maradona/hero.jpg',
        'chips': [
            {'k': 'Debut', 'v': debut},
            {'k': 'Edad', 'v': '15 anios'},
            {'k': 'Partidos', 'v': len(partidos)},
            {'k': 'Goles', 'v': goles_total},
        ],
        'intro': 'Aca empezo todo. En La Paternal, con 15 anios, Diego debuto en Primera y jugo '
                 f'{len(partidos)} partidos oficiales con la camiseta del Bicho, con {goles_total} goles. '
                 'El estadio del club lleva su nombre.',
        'golesTotal': goles_total,
        'golesFicha': goles_ficha,
        'nota': '166 partidos y 116 goles según Argentinos Juniors. El detalle incorpora revisiones documentadas. '
                'Ante Chacarita en 1978 se adopta la atribución del club; otras crónicas adjudican un gol a Favret. '
                'Las temporadas se agrupan por torneo, incluido el cierre del Nacional 1977 en enero de 1978.',
        'temporadas': temporadas,
        'hitos': [],
        'fotos': [],
        'partidos': partidos,
        'fuente': 'Fichas de historicos / planilla propia',
        'borrador': False,
    }

    os.makedirs('data', exist_ok=True)
    with io.open(SALIDA, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    # Gemelo .js: abriendo planeta.html con doble clic (file://) el navegador
    # bloquea fetch(), pero si deja cargar un <script> local.
    with io.open(SALIDA.replace('.json', '.js'), 'w', encoding='utf-8') as f:
        f.write('window.MARADONA_DATA = ')
        json.dump(data, f, ensure_ascii=False)
        f.write(";\n")

    sys.stdout.write(f'OK: {len(partidos)} partidos, {goles_total} goles ({goles_ficha} en fichas) -> {SALIDA}\n')
    sin_rival = [p['id'] for p in partidos if not p['rival']]
    sin_fecha = [p['id'] for p in partidos if not p['fecha']]
    if sin_rival:
        sin = ' '.join(sin_rival[:10])
        sys.stdout.write(f'   sin rival: {len(sin_rival)} ({sin})\n')
    if sin_fecha:
        sin = ' '.join(sin_fecha[:10])
        sys.stdout.write(f'   sin fecha: {len(sin_fecha)} ({sin})\n')


if __name__ == '__main__':
    main()
