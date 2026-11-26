"""Revisiones documentadas posteriores a los Excel, conservando el dato original."""
import json
from pathlib import Path

def aplicar_revisiones(partidos, seccion):
    ruta = Path(__file__).resolve().parent / 'data/revisiones-historia.json'
    revisiones = json.loads(ruta.read_text(encoding='utf-8')).get(seccion, {})
    for partido in partidos:
        revision = revisiones.get(partido['id'])
        if revision:
            partido['original'] = {k: partido.get(k) for k in revision['cambios']}
            partido.update(revision['cambios'])
            partido['revision'] = {'nota': revision['nota'], 'fuente': revision['fuente']}
