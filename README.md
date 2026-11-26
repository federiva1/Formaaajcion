# Planeta Bicho

Portal de Argentinos Juniors con archivo de campeonatos y los 166 partidos de Diego Maradona en el club.

El desarrollo de Planeta Bicho está en la rama `codex/planeta-bicho-cloud`. La entrada es **`planeta.html`**. `index.html` es el armador de formaciones existente: no reemplazarlo ni publicar cambios en `main` sin una indicación del usuario.

## Ejecutar

No necesita compilación ni dependencias para mostrar la web. Desde la raíz:

```sh
python -m http.server 8899 --bind 0.0.0.0
```

Abrir `/planeta.html`. La selección de diez fotos de Diego está en `/maradona-seleccion.html`.

`http://127.0.0.1:8899` funciona únicamente en la máquina que ejecuta el servidor. Para abrirlo desde el celular se necesita la vista previa que exponga el entorno o un despliegue con una URL accesible. Subir el código a GitHub no equivale a publicar la web.

## Verificar el archivo histórico

```sh
python -m pip install -r requirements-historia.txt
python verificar_historia.py
```

Los JSON y scripts JS de datos ya están generados y versionados. Si se modifican planillas o revisiones:

```sh
python titulos_a_json.py
python maradona_a_json.py
python verificar_historia.py
```

Planillas fuente: `assets/Titulos/` y `assets/maradona/`. Correcciones documentadas: `data/revisiones-historia.json`. El contraste externo se ejecuta con `python auditar_historia.py` y requiere Internet.

## Continuar desde Codex Cloud

1. Seleccionar un entorno de nube con acceso a `federiva1/Formaaajcion`.
2. Clonar el repositorio y usar `codex/planeta-bicho-cloud`.
3. Leer `AGENTS.md` y `PLANETA_BICHO.md` antes de cambiar archivos.
4. Instalar `requirements-historia.txt` y ejecutar la verificación.
5. Guardar los avances en GitHub para que puedan retomarse desde otro entorno.

El entorno predeterminado de Codex puede clonar repositorios accesibles con la conexión de GitHub. Un entorno propio también puede prepararse desde la configuración de Codex Cloud. La creación de un chat en nube no traslada automáticamente el historial ni los cambios locales de otro chat.

## Estado de la entrega — 25/11/2026

- Cinco campañas, 84 partidos, planteles con posiciones y ordenación.
- Archivo de Diego con 166 partidos, detalle de goleadores y 116 goles reconocidos por el club. Se conserva la nota de atribución discutida ante Chacarita.
- Formaciones en texto con fondos lisos por club; escudos para todos los rivales del archivo.
- Diez fotos de Maradona para elegir; todavía sin restauración ni ampliación 4K. Sus enlaces y fuentes están en `data/maradona-seleccion-fotos.json`.
- Próximas etapas a definir con Federico: fotos elegidas, secciones del planeta, noticias, equipo actual, estadísticas y juegos de formaciones. El 3D no es la prioridad actual.

Los créditos de fotos, escudos y fuentes históricas se conservan en los archivos correspondientes. Algunas fotos de la selección se cargan desde sus publicaciones originales.
