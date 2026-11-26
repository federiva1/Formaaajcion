# -*- coding: utf-8 -*-
"""
Convierte los Excel de assets/Titulos/ (uno por título) en data/titulos.json,
que es lo que leen las fichas de las 5 estrellas en planeta.html.

De cada partido saca: fecha, rival, condición, resultado, árbitro, cancha,
público, el 11 de Argentinos, los cambios, el DT y los goles con su autor.
Después calcula, por título: resumen (PJ/G/E/P/GF/GC), once más repetido,
goleadores y plantel con partidos jugados.

Uso:  python titulos_a_json.py
"""
import io, json, os, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import datetime

import openpyxl
from revisiones_historia import aplicar_revisiones

BASE = 'assets/Titulos'
SALIDA = 'data/titulos.json'
AAAJ = 'argentinos juniors'

# carpeta -> cómo se muestra el título (el orden es el de las estrellas)
TITULOS = [
    {'carpeta': 'metropolitano_1984_argentinos', 'id': 'metropolitano_1984',
     'anio': '1984', 'nombre': 'Campeón Metropolitano', 'torneo': 'Torneo Metropolitano'},
    {'carpeta': 'nacional_1985_argentinos', 'id': 'nacional_1985',
     'anio': '1985', 'nombre': 'Campeón Nacional', 'torneo': 'Torneo Nacional'},
    {'carpeta': 'libertadores_1985_argentinos', 'id': 'libertadores_1985',
     'anio': '1985', 'nombre': 'Copa Libertadores', 'torneo': 'Copa Libertadores de América'},
    {'carpeta': 'interamericana_1986_argentinos', 'id': 'interamericana_1986',
     'anio': '1986', 'nombre': 'Copa Interamericana', 'torneo': 'Copa Interamericana'},
    {'carpeta': 'clausura_2010_argentinos', 'id': 'clausura_2010',
     'anio': '2010', 'nombre': 'Campeón Clausura', 'torneo': 'Torneo Clausura'},
]


def limpiar(txt):
    if txt is None:
        return ''
    t = str(txt)
    for malo, bueno in [('′', "'"), ('’', "'"), ('–', '-'), ('—', '-'), ('·', '|')]:
        t = t.replace(malo, bueno)
    return re.sub(r'\s+', ' ', t).strip()


def sin_tildes(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower())
                   if unicodedata.category(c) != 'Mn')


def capitalizar(nombre):
    """'Enrique Bernardo VIDALLE' -> 'Enrique Bernardo Vidalle' (algunas planillas gritan)."""
    partes = []
    for p in nombre.split():
        partes.append(p if (p.isupper() and len(p) <= 3) else p.capitalize() if p.isupper() else p)
    return ' '.join(partes)


def limpiar_autor(txt):
    """'Olguin de penal' -> 'Olguin'; 'Dely Valdes (Argentinos Juniors)' -> 'Dely Valdes'."""
    t = re.sub(r"\([^)]*\)", "", txt)
    t = re.split(r"\s+[-|,;:]", t)[0]
    t = re.sub(r"(?i)\s+(de penal|penal|en contra|contra|de tiro libre|de cabeza|de volea|en propia|autogol).*$", "", t)
    t = re.sub(r"^\s*\d+\s*", "", t)
    return t.strip(" .,·|")


def apellido(nombre):
    """Se queda con la última palabra larga: sirve para cruzar goleadores con el plantel."""
    ps = [p for p in sin_tildes(nombre).split() if len(p) > 2]
    return ps[-1] if ps else sin_tildes(nombre)


def valor_de(grid, etiqueta):
    et = sin_tildes(etiqueta)
    for fila in grid:
        for i, celda in enumerate(fila):
            if celda is None:
                continue
            if sin_tildes(limpiar(celda)).startswith(et):
                base = limpiar(celda)
                for j in range(i + 1, len(fila)):
                    if fila[j] is not None and limpiar(fila[j]) != base:
                        return limpiar(fila[j])
    return ''


def partir_marcador(txt):
    t = limpiar(txt)
    m = re.match(r'^(\d+)\s+(.*)$', t)
    if m:
        return m.group(2).strip(), int(m.group(1))
    m = re.match(r'^(.*?)\s+(\d+)$', t)
    if m:
        return m.group(1).strip(), int(m.group(2))
    return t, None


def leer_incidencias(grid, es_local, nuestros):
    """Devuelve (goles_nuestros, goles_rival, lista de goles) leyendo las viñetas.

    Los goles se asignan mirando cómo avanza el marcador (1-0, 1-1, ...), que es
    más confiable que el nombre; si la viñeta no trae marcador, se cruza el
    apellido contra nuestro plantel.
    """
    bullets, dentro = [], False
    for fila in grid:
        celdas = [limpiar(c) for c in fila if c is not None]
        if not celdas:
            continue
        if sin_tildes(celdas[0]).startswith('incidencias'):
            dentro = True
            continue
        if dentro and celdas[0].startswith('•'):
            bullets.append(celdas[0])

    apellidos = {apellido(p['nombre']) for p in nuestros}
    goles, gl, gv = [], 0, 0
    for b in bullets:
        plano = sin_tildes(b)
        # la tanda de penales trae marcadores (5-4, 1:2...) que no son goles del partido
        if 'penales' in plano and ('definicion' in plano or 'secuencia' in plano or 'gano' in plano):
            continue
        m = re.search(r'(\d+)\s*[:\-]\s*(\d+)', b)
        nuevo_l, nuevo_v = (int(m.group(1)), int(m.group(2))) if m else (None, None)

        # el autor: lo que va después de "Gol x:y:" o después del marcador
        autor = ''
        m2 = re.search(r'Gol\s*\d+\s*[:\-]\s*\d+\s*:\s*([^,\.]+)', b)
        if m2:
            autor = m2.group(1).strip()
        else:
            m3 = re.search(r'\d+\s*[:\-]\s*\d+\s+([A-ZÁÉÍÓÚÑ][^,\.·|]*)', b)
            if m3:
                autor = m3.group(1).strip()
        if not autor:
            continue

        if nuevo_l is not None:
            if nuevo_l > gl:
                lado, gl = 'local', nuevo_l
            elif nuevo_v > gv:
                lado, gv = 'visitante', nuevo_v
            else:
                continue            # tarjeta, expulsión, penales: no es gol
        else:
            if apellido(autor) not in apellidos:
                continue
            lado = 'local' if es_local else 'visitante'

        nuestro = (lado == 'local') == es_local
        autor = limpiar_autor(autor)
        if not autor:
            continue
        en_contra = bool(re.search(r'\b(en propia|en contra|autogol)\b', plano))
        goles.append({
            'ec': en_contra,
            'min': (re.search(r'(\d+)\s*[\'m]', b).group(1) if re.search(r'(\d+)\s*[\'m]', b) else ''),
            'autor': capitalizar(autor),
            'nuestro': nuestro,
            'detalle': b.lstrip('• ').strip(),
        })

    return sum(1 for g in goles if g['nuestro']), sum(1 for g in goles if not g['nuestro']), goles


def leer_partido(ws, hoja, carpeta):
    grid = [list(f) for f in ws.iter_rows(values_only=True)]
    if not grid:
        return None

    titulo = limpiar(grid[0][0]) if grid[0] and grid[0][0] else ''
    ronda = ''
    fecha = ''
    for fila in grid:
        if fila and fila[0] is not None and sin_tildes(limpiar(fila[0])) == 'fecha':
            v = fila[1]
            fecha = v.strftime('%d/%m/%Y') if isinstance(v, datetime) else limpiar(v)
            for c in fila[2:]:
                if c is not None:
                    ronda = limpiar(c)
                    break
            break
    if not ronda:
        m = re.search(r'\|\s*([^|]+)$', titulo)
        ronda = m.group(1).strip() if m else ''

    # marcador
    local = visitante = ''
    gl = gv = None
    for fila in grid[:6]:
        if not fila or fila[0] is None:
            continue
        izq = limpiar(fila[0])
        if not re.search(r'\d', izq) or sin_tildes(izq).startswith('fecha'):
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

    es_local = AAAJ in sin_tildes(local)
    rival = visitante if es_local else local
    gf, gc = (gl, gv) if es_local else (gv, gl)

    # El 11 nuestro. La columna cambia entre planillas (a veces hay una columna
    # separadora), asi que se busca por el encabezado en vez de asumir un indice.
    col_local = col_visit = None
    for fila in grid[:8]:
        for i, celda in enumerate(fila):
            if celda is None:
                continue
            t = sin_tildes(limpiar(celda))
            if t.startswith('titulares') and 'local' in t and col_local is None:
                col_local = i
            elif t.startswith('titulares') and 'visitante' in t and col_visit is None:
                col_visit = i
        if col_local is not None and col_visit is not None:
            break
    col = (col_local if col_local is not None else 1) if es_local else (col_visit if col_visit is not None else 3)
    once = []
    for fila in grid:
        if not fila or fila[0] is None:
            continue
        n = limpiar(fila[0])
        if n.isdigit() and 1 <= int(n) <= 11 and len(fila) > col and fila[col]:
            once.append({'n': int(n), 'nombre': capitalizar(limpiar(fila[col]))})
        if len(once) == 11:
            break

    # cambios de nuestro lado
    cambios, dentro, col_cambios = [], False, None
    for fila in grid:
        celdas = [limpiar(c) if c is not None else '' for c in fila]
        if celdas and sin_tildes(celdas[0]).startswith('cambios'):
            dentro = True
            lado = 'local' if es_local else 'visitante'
            col_cambios = next((i for i, c in enumerate(celdas)
                                if sin_tildes(c).startswith('cambios') and lado in sin_tildes(c)), None)
            continue
        if dentro and col_cambios is not None and len(celdas) > col_cambios and re.match(r"^\d+'?$", celdas[col_cambios].replace('m', '').strip()):
            texto = celdas[col_cambios + 1] if len(celdas) > col_cambios + 1 else ''
            if texto:
                cambios.append({'min': re.sub(r'\D', '', celdas[col_cambios]), 'texto': capitalizar(texto)})
        if dentro and celdas and sin_tildes(celdas[0]).startswith('suplentes'):
            break

    # DT: la fila arranca con "DT"; el nuestro es el primero si fuimos local
    dts = []
    for fila in grid:
        celdas = [limpiar(c) if c is not None else '' for c in fila]
        if celdas and celdas[0].upper() == 'DT':
            dts = [c for c in celdas[1:] if c and c.upper() != 'DT']
            break
    dt = ''
    if dts:
        dt = capitalizar(dts[0] if es_local else (dts[-1] if len(dts) > 1 else dts[0]))

    # La ficha visual conserva ambos equipos, en el mismo orden que la planilla.
    col_rival = (col_visit if col_visit is not None else 3) if es_local else (col_local if col_local is not None else 1)
    once_rival = []
    for fila in grid:
        if len(fila) <= col_rival or not fila[col_rival]:
            continue
        n = limpiar(fila[col_rival - 1])
        if n.isdigit() and 1 <= int(n) <= 11:
            once_rival.append({'n': int(n), 'nombre': capitalizar(limpiar(fila[col_rival]))})
        if len(once_rival) == 11:
            break
    cambios_rival, col_cr = [], None
    for fila in grid:
        cs = [limpiar(c) for c in fila]
        if cs and sin_tildes(cs[0]).startswith('cambios'):
            lado = 'visitante' if es_local else 'local'
            col_cr = next((i for i,c in enumerate(cs) if sin_tildes(c).startswith('cambios') and lado in sin_tildes(c)), None)
            continue
        if cs and sin_tildes(cs[0]).startswith('suplentes'):
            break
        if col_cr is not None and len(cs) > col_cr + 1 and re.match(r"^\d+'?$", cs[col_cr].replace('m','').strip()):
            if cs[col_cr+1]:
                cambios_rival.append({'min':re.sub(r'\D','',cs[col_cr]), 'texto':capitalizar(cs[col_cr+1])})
    dt_rival = capitalizar(dts[-1] if es_local else dts[0]) if len(dts) > 1 else ''

    gf_inc, gc_inc, goles = leer_incidencias(grid, es_local, once)

    ficha = f'{BASE}/{carpeta}/previews/{hoja.replace(" ", "_").replace("Fecha", "Partido")}.png'
    if not os.path.exists(ficha):
        alt = f'{BASE}/{carpeta}/previews/{hoja.replace(" ", "_")}.png'
        ficha = alt if os.path.exists(alt) else ''

    return {
        'id': hoja,
        'fecha': fecha,
        'ronda': ronda,
        'rival': rival,
        'cond': 'Local' if es_local else 'Visitante',
        'res': f'{gf}-{gc}' if gf is not None and gc is not None else '',
        'gf': gf, 'gc': gc,
        'pts': 'G' if (gf or 0) > (gc or 0) else ('P' if (gf or 0) < (gc or 0) else 'E'),
        'dt': dt,
        'arbitro': valor_de(grid, 'Arbitro'),
        'cancha': valor_de(grid, 'Estadio') or valor_de(grid, 'Cancha'),
        'publico': valor_de(grid, 'Espectadores') or valor_de(grid, 'Entradas'),
        'once': once,
        'onceRival': once_rival,
        'dtRival': dt_rival,
        'cambiosRival': cambios_rival,
        'cambios': cambios,
        'goles': goles,
        'ficha': ficha.replace('\\', '/'),
    }


def armar_titulo(meta):
    carpeta = os.path.join(BASE, meta['carpeta'])
    xlsx = [f for f in os.listdir(carpeta) if f.endswith('.xlsx')]
    if not xlsx:
        return None
    wb = openpyxl.load_workbook(os.path.join(carpeta, xlsx[0]), read_only=True, data_only=True)

    partidos = []
    for hoja in wb.sheetnames:
        p = leer_partido(wb[hoja], hoja, meta['carpeta'])
        if p and p['rival']:
            partidos.append(p)

    aplicar_revisiones(partidos, meta['id'])
    pj = len(partidos)
    g = sum(1 for p in partidos if p['pts'] == 'G')
    e = sum(1 for p in partidos if p['pts'] == 'E')
    der = sum(1 for p in partidos if p['pts'] == 'P')
    gf = sum(p['gf'] or 0 for p in partidos)
    gc = sum(p['gc'] or 0 for p in partidos)

    # plantel: partidos como titular
    apariciones = Counter()
    dorsales = defaultdict(Counter)
    for p in partidos:
        for j in p['once']:
            apariciones[j['nombre']] += 1
            dorsales[j['nombre']][j['n']] += 1

    goleadores = Counter()
    for p in partidos:
        for gol in p['goles']:
            if gol['nuestro'] and not gol.get('ec'):
                goleadores[gol['autor']] += 1

    once_habitual = [{'nombre': n, 'pj': c, 'n': dorsales[n].most_common(1)[0][0]}
                     for n, c in apariciones.most_common(11)]
    # Vincular nombres abreviados en incidencias con el nombre del once.
    # Solo se atribuye cuando hay una única coincidencia de palabras completas.
    goles_por_jugador = Counter()
    for autor, cantidad in goleadores.items():
        palabras = set(sin_tildes(autor).split())
        candidatos = [n for n in apariciones
                      if palabras <= set(sin_tildes(n).split())
                      or set(sin_tildes(n).split()) <= palabras]
        if len(candidatos) == 1:
            goles_por_jugador[candidatos[0]] += cantidad
    plantel = [{'nombre': n, 'pj': c, 'goles': goles_por_jugador.get(n, 0)}
               for n, c in apariciones.most_common()]

    dt = Counter(p['dt'] for p in partidos if p['dt']).most_common(1)
    destacado = partidos[-1] if partidos else None

    return {
        **{k: meta[k] for k in ('id', 'anio', 'nombre', 'torneo')},
        'dt': dt[0][0] if dt else '',
        'resumen': {'pj': pj, 'g': g, 'e': e, 'p': der, 'gf': gf, 'gc': gc},
        'onceHabitual': once_habitual,
        'goleadores': [{'nombre': n, 'goles': c} for n, c in goleadores.most_common()],
        'enContra': sum(1 for p in partidos for g in p['goles'] if g['nuestro'] and g.get('ec')),
        'plantel': plantel,
        'destacado': ({'que': ('La final' if 'final' in sin_tildes(destacado['ronda']) else 'El ultimo partido'),
                       'titulo': f"{destacado['rival']} · {destacado['res']}",
                       'meta': ' · '.join(x for x in [destacado['ronda'], destacado['fecha'],
                                                      destacado['cancha']] if x),
                       'lineas': [gol['detalle'] for gol in destacado['goles']],
                       'txt': ''}
                      if destacado else None),
        'partidos': partidos,
    }


def main():
    salida = []
    for meta in TITULOS:
        t = armar_titulo(meta)
        if not t:
            sys.stdout.write(f"  (sin datos) {meta['carpeta']}\n")
            continue
        salida.append(t)
        r = t['resumen']
        sys.stdout.write(f"{t['anio']} {t['nombre']:24s} PJ {r['pj']:3d}  "
                         f"{r['g']}-{r['e']}-{r['p']}  GF {r['gf']:3d} GC {r['gc']:3d}  "
                         f"DT {t['dt']}\n")

    os.makedirs('data', exist_ok=True)
    with io.open(SALIDA, 'w', encoding='utf-8') as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)

    # Gemelo .js: abriendo planeta.html con doble clic (file://) el navegador
    # bloquea fetch(), pero si deja cargar un <script> local.
    with io.open(SALIDA.replace('.json', '.js'), 'w', encoding='utf-8') as f:
        f.write('window.TITULOS_DATA = ')
        json.dump(salida, f, ensure_ascii=False)
        f.write(";\n")
    sys.stdout.write(f'\nOK -> {SALIDA}\n')


if __name__ == '__main__':
    main()
