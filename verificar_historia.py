"""Controles de integridad y regresión; no sustituyen el contraste documental."""
import json
from pathlib import Path
from titulos_a_json import leer_incidencias

ROOT = Path(__file__).resolve().parent
titles = json.loads((ROOT / 'data/titulos.json').read_text(encoding='utf-8'))
diego = json.loads((ROOT / 'data/maradona.json').read_text(encoding='utf-8'))

for t in titles:
    ps = t['partidos']
    assert len({p['id'] for p in ps}) == len(ps)
    assert len(ps) == t['resumen']['pj']
    assert sum(p['gf'] for p in ps) == t['resumen']['gf']
    assert sum(p['gc'] for p in ps) == t['resumen']['gc']
    assert sum(g['goles'] for g in t['goleadores']) + t['enContra'] == t['resumen']['gf']
    for p in ps:
        assert p['gf'] == sum(g['nuestro'] for g in p['goles']), (t['id'], p['id'])
        assert p['gc'] == sum(not g['nuestro'] for g in p['goles']), (t['id'], p['id'])
        assert len(p['once']) == 11, (t['id'], p['id'])
        assert len(p['onceRival']) == 11, (t['id'], p['id'], 'rival')
        assert not p['ficha'] or (ROOT / p['ficha']).is_file()

assert len(diego['partidos']) == 166
assert all(len(p['onceRival']) == 11 for p in diego['partidos'])
assert sum(p['goles'] for p in diego['partidos']) == diego['golesTotal'] == 116
for temporada in diego['temporadas']:
    ps = [p for p in diego['partidos'] if p['id'].startswith(temporada['anio'][2:] + '-')]
    assert len(ps) == temporada['partidos']
    assert sum(p['goles'] for p in ps) == temporada['goles']

# Una falta de Kuchen contra Pasculli no convierte un penal en autogol.
_, _, gs = leer_incidencias([['INCIDENCIAS'], ['• 24 m. 1-0 OLGUIN de penal, por falta de Kuchen contra Pasculli']], True, [])
assert len(gs) == 1 and not gs[0]['ec']
metro = titles[0]
assert {g['nombre']:g['goles'] for g in metro['goleadores']}['Olguin'] == 11
assert {g['nombre']:g['goles'] for g in metro['goleadores']}['Castro'] == 8
boca = next(p for p in metro['partidos'] if p['id'] == 'Fecha 31')
assert len(boca['cambios']) == 2
assert 'Lemme' in boca['cambios'][0]['texto']
assert 'Aranda' not in str(boca['cambios'])
print('OK: 84 partidos de campeonatos, 166 de Diego, 116 goles, temporadas, fichas y regresiones de lectura.')
