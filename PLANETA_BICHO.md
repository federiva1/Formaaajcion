# Planeta Bicho

Reconversión de **Formaaajción** (armador de formación + puntajes) en un portal de Argentinos Juniors. Este documento resume todo lo construido hasta ahora, cómo está armado y qué falta.

> Estado al 25/11/2026: la **entrada** (planeta + 5 estrellas + el 10) y las **secciones de los títulos y de Maradona** funcionan en `planeta.html`. La entrega para continuar en nube se guarda en `codex/planeta-bicho-cloud`, dentro de `federiva1/Formaaajcion`. Esto no cambia la entrada de producción ni implica que este chat local haya sido trasladado. Ver `README.md` y las últimas entradas de este documento.

---

## 1. Cómo abrirlo

- **Doble clic en `planeta.html`** funciona. Los datos se cargan como `<script>` (ver §6), así que no hace falta servidor.
- La carpeta `data/` tiene que estar siempre al lado de `planeta.html`.
- Si después de un cambio no se ve nada nuevo: **Ctrl+F5** (el navegador cachea el HTML).
- Para probar con servidor: `python -m http.server 8899` y abrir `http://localhost:8899/planeta.html`.

---

## 2. Archivos del proyecto

```
planeta.html                 la página (entrada + hub + títulos + Maradona), ~1130 líneas
titulos_a_json.py            Excel de los títulos  -> data/titulos.json + data/titulos.js
maradona_a_json.py           Excel de Maradona     -> data/maradona.json + data/maradona.js

assets/
  planeta-bicho.png          el render del planeta (1254x1254), es la pantalla de entrada
  trofeos/*.png              miniaturas oficiales de los 5 trofeos (ver §4.3)
  Titulos/<titulo>/          un Excel por título + previews/Partido_XX.png (planillas)   22 MB
  maradona/.../              Excel de los 166 partidos + previews/ (planillas)            32 MB
  Copa Libertadores.jpg      foto de referencia (no se usa en la página)

data/
  titulos.json / .js         los 5 títulos con sus 84 partidos
  maradona.json / .js        los 166 partidos de Diego
  maradona.ejemplo.json      plantilla del formato

fotosTitulos/
  1984.png, 1984-2.png, 1985.png, 1986.png, 2010.png,
  libertadores.png, libertadores-2.png        fotos de los planteles campeones
  Trofeos.jpeg                                foto de los 5 trofeos en la cancha (referencia)
  todos los titulos.jpg                       placa del club de donde salieron las miniaturas
```

`index.html` (el armador de formación) **no se tocó**. El hub de Planeta Bicho enlaza a él.

---

## 3. Decisiones de arquitectura

| Tema | Decisión | Por qué |
|---|---|---|
| Estructura | Multipágina estática, sin build, en Vercel | `index.html` ya pesa ~197 KB; seguir apilando secciones lo volvía inmanejable y lento en mobile |
| Entrada | `planeta.html`, separado del `index.html` actual | Se puede iterar sin tocar producción. Cuando esté aprobado: `planeta.html` → `index.html` y el actual → `formacion.html` (se cambia la constante `URL_FORMACION`) |
| Datos históricos | Excel → JSON con scripts Python, nunca editados a mano | Los Excel son la fuente; los JSON se regeneran |
| Noticias / videos (futuro) | Supabase + `admin.html` con Supabase Auth | Publicar desde el celular sin esperar un deploy |
| Vínculo con TribunApp (futuro) | Doble escritura: cada formación/puntaje se guarda también en la base de TribunApp con `club: 'argentinosjuniors'` y `device_id` con prefijo `pb_` | Contabilizar en TribunApp a los usuarios que llegan por Planeta Bicho |

Sobre TribunApp: son **dos proyectos Supabase distintos** (Formaaajción `igfencxde…`, TribunApp `ieujdkth…`). El esquema de `formaciones` de TribunApp es un superconjunto del nuestro, así que un envío nuestro entra tal cual agregando `club`. Condiciones para que sume bien: el string `rival` tiene que ser idéntico al que usa TribunApp, y un mismo hincha que use las dos páginas cuenta dos veces (el `localStorage` no se comparte entre dominios). **Todavía no está implementado.**

---

## 4. La entrada

### 4.1 El planeta

- La foto **es** la pantalla: `assets/planeta-bicho.png` a pantalla completa, sin recuadro.
- Va dentro de un cuadrado `#hero` de `min(100vh, 130vw)`. Todas las estrellas y el 10 se posicionan **en porcentaje de ese cuadrado**, así quedan clavados al planeta en cualquier pantalla. En celular el cuadrado es más ancho que la pantalla y recorta espacio vacío a los costados, no el planeta.
- Los bordes de la foto se difuminan con una máscara: el fondo del render no es negro puro y sin eso se veía la costura del rectángulo.
- Tocar el planeta abre el hub (§5).
- Si la imagen no carga, hay un planeta-vaquita dibujado en CSS de respaldo.

### 4.2 Las cinco estrellas

Posiciones simétricas de a pares (para que los trofeos queden alineados al aparecer):

```js
const POS_ESTRELLAS = [
  { x: 24, y: 23.5 },  // 1984 Metropolitano
  { x: 35, y: 14   },  // 1985 Nacional
  { x: 50, y: 9.5  },  // 1985 Libertadores
  { x: 65, y: 14   },  // 1986 Interamericana
  { x: 76, y: 23.5 },  // 2010 Clausura
];
```

Comportamiento:

- **En reposo:** las cinco en blanco → rojo (paleta de la página), sin contorno, con el año abajo.
- **Hover (desktop):** sólo la estrella tocada se achica (72%), pasa a **dorado con contorno oscuro**, el año se desvanece y aparece detrás **la miniatura de su trofeo**. El dorado existe para que la estrella no se funda con el trofeo, que es blanco.
- **Celular:** sin trofeos y sin dorado, sólo las estrellas (decisión explícita: en touch no hay hover y el toque abre la ficha directo).
- Cada estrella tiene su propio degradé SVG (`estrella0`…`estrella4`). Si compartieran `id`, el cambio de color de una se contagiaba a las cinco.

### 4.3 Los trofeos

Son las **miniaturas oficiales del club**, recortadas de la placa "Campeón 5 estrellas" (`fotosTitulos/todos los titulos.jpg`):

| Archivo | Título | Apoyo de la estrella (`trofeoY`) |
|---|---|---|
| `assets/trofeos/metro84.png` | Metropolitano 1984 | -49% |
| `assets/trofeos/nacional85.png` | Nacional 1985 | -45% |
| `assets/trofeos/libertadores.png` | Libertadores 1985 | -16% |
| `assets/trofeos/interamericana.png` | Interamericana 1986 | -45% |
| `assets/trofeos/clausura2010.png` | Clausura 2010 | -49% |

- Los cinco PNG comparten **lienzo de 200×380 con la base apoyada en y=370**. Por eso las bases quedan alineadas solas: las dos puntas a la misma altura, las dos del medio a la misma altura, y la Libertadores más arriba (es la estrella principal y el trofeo más alto).
- `trofeoY` es el punto del alto del trofeo donde se apoya la estrella; se aplica como variable CSS `--tro-y`.
- Los SVG dibujados a mano en sesiones anteriores quedaron como `TROFEOS_SVG`: si un PNG no carga, se dibuja la silueta.
- **Cómo se extrajeron** (el script era temporal y ya no está): se tomaron sólo los píxeles blancos casi puros y sin tinte (descarta brillos de piel y camiseta), se agruparon por regiones conectadas, se descartaron los trozos chicos salvo en la Libertadores (para no perder la figurita de arriba), y se escalaron todos con la misma escala sobre el lienzo común. La fuente es de baja resolución (íconos de 60–110 px): a tamaño real en pantalla se ven bien, pero para usarlos grandes habría que pedirle los vectores al club.

### 4.4 El 10 sobre la galaxia

- Un "10" sobre la galaxia de arriba a la derecha del render (`MARADONA_POS = { x: 89, y: 9 }`).
- Arranca **invisible** y hace un ciclo de 9 s: sólo la galaxia → aparece el 10 (hasta 55% de opacidad) → se va. Casi la mitad del ciclo está en cero.
- Con el mouse encima, el ciclo se corta y queda fijo al 100%.
- Tocarlo abre la sección de Maradona (§7).

---

## 5. El hub

Se abre tocando el planeta. Nueve tarjetas:

| Sección | Estado |
|---|---|
| Armá tu formación | Activa, enlaza a `index.html` |
| Historia | Activa, vuelve al planeta (las estrellas) |
| El 10 | Activa, abre Maradona |
| Noticias, Plantel, Estadísticas, Contenido, Juegos, El Predio | Sello "PRONTO" |

Esta es la **segunda etapa** del proyecto: cuando las secciones de la entrada estén cerradas, el planeta va a llevar al portal propiamente dicho (noticias, formación, puntajes, contenido táctico, etc.).

---

## 6. Datos: de los Excel a la página

### 6.1 Títulos — `titulos_a_json.py`

```bash
python titulos_a_json.py
```

Lee `assets/Titulos/<carpeta>/*.xlsx` (una hoja por partido) y genera `data/titulos.json` y `data/titulos.js`. De cada partido saca: fecha, instancia, rival, local/visitante, resultado, árbitro, cancha, público, DT, el 11 de Argentinos, los cambios y los goles con autor. Por título calcula: resumen (PJ/G/E/P/GF/GC), el 11 más repetido, goleadores, plantel con partidos y goles, y el partido destacado (la final, o el último partido si no hubo final).

| Título | PJ | G-E-P | Goles | DT |
|---|---|---|---|---|
| Metropolitano 1984 | 36 | 20-11-5 | 69:36 | Roberto Saporiti |
| Nacional 1985 | 14 | 8-5-1 | 29:11 | José Yudica |
| Libertadores 1985 | 14 | 8-4-2 | 20:12 | José Yudica |
| Interamericana 1986 | 1 | 1-0-0 | 1:0 | Roberto Saporiti |
| Clausura 2010 | 19 | 12-5-2 | 35:23 | Claudio Borghi |

Notas:
- Las fechas 2 y 21 del 84 no están porque Argentinos quedó **libre**.
- El 2010 es **Clausura** (confirmado: 31/01 al 16/05/2010).
- De 154 goles a favor se identificó autor en 153; las diferencias entre goles a favor y suma de goleadores son goles en contra del rival (3 en 1984, 1 en la Libertadores, 4 en 2010).

### 6.2 Maradona — `maradona_a_json.py`

```bash
python maradona_a_json.py
```

Lee el Excel de 166 hojas + la hoja `Resumen` y genera `data/maradona.json` y `data/maradona.js`. Por partido: fecha, torneo, fecha del torneo, rival, condición, resultado, goles de Diego, si fue titular o entró, árbitro, cancha, público, el 11 y la planilla escaneada.

- **166 partidos, 116 goles.** Por temporada: 1976 (11 PJ, 2 G), 1977 (49, 19), 1978 (35, 26), 1979 (26, 26), 1980 (45, 43).
- Sumando gol por gol las planillas dan **113**: 72 fichas de la época no registran incidencias. El total oficial sale del resumen por temporada, y la página muestra una aclaración debajo de los partidos.

### 6.3 Trampas del parseo ya resueltas

Si se reescriben los scripts, tener en cuenta:

1. **Columnas variables:** en algunas planillas hay una columna separadora y el 11 del visitante está en la columna 4, no en la 3. Se detecta por el encabezado "Titulares · Local/Visitante", nunca por índice fijo.
2. **Tanda de penales:** la línea "Definición por penales… 5-4" trae marcadores que no son goles del partido. Se saltea.
3. **Goles en contra:** se detectan ("en propia", "en contra") y no suman al ranking de goleadores nuestros.
4. **Atribución de goles:** se decide por cómo avanza el marcador (1-0, 1-1…), no por el nombre; el nombre sólo se usa si la viñeta no trae marcador.
5. **Apellidos gritados:** las planillas escriben "Carlos Alberto MUNUTTI"; se normalizan.
6. **Separador de instancia:** el Excel usa "·", no guiones.

### 6.4 Por qué hay `.json` y `.js`

Abriendo `planeta.html` con doble clic (`file://`), el navegador **bloquea `fetch()`** pero permite cargar un `<script>` local. Por eso cada script genera un gemelo `.js` (`window.TITULOS_DATA = …` / `window.MARADONA_DATA = …`) que la página carga con `<script>`. El `fetch` al `.json` queda como respaldo. Este fue el motivo de que en un momento "no se vieran los cambios": la página caía al contenido cargado a mano porque no podía leer los JSON.

---

## 7. Las secciones

### 7.1 Ficha de cada título (cada estrella)

En orden:

1. **Cabecera:** año, nombre del título, torneo.
2. **Chips:** Técnico · Partidos · G-E-P · Goles.
3. **La final** (o el último partido): rival, resultado, instancia, fecha, cancha, y los goles línea por línea. En la Libertadores incluye la secuencia completa de la tanda contra América de Cali.
4. **El 11 más repetido** con partidos jugados.
5. **Goleadores**, más "En contra del rival" cuando corresponde.
6. **Fotos:** la primera grande, el resto en grilla; todas se amplían al tocarlas. Se cargan en `TITULOS[].fotos`.
7. **Todos los partidos**, en desplegables (§7.3).
8. **El plantel campeón** con partidos y goles de cada jugador.

Los datos del JSON pisan a los cargados a mano en la constante `TITULOS` (que tienen `borrador: true` y muestran "⚠ datos a confirmar"). Cuando el JSON carga, el cartel desaparece.

### 7.2 Sección de Maradona (el 10)

1. Cabecera con el 10, nombre y años en el club.
2. Chips: debut, edad, partidos, goles.
3. La historia (texto introductorio).
4. Temporada por temporada (tabla).
5. Fotos (todavía vacía).
6. Todos los partidos, en desplegables por año (§7.3).

### 7.3 Los desplegables de partidos

Reemplazaron a las tablas por pedido explícito: "si no, no se entiende".

- **Títulos con fases** (Libertadores, Nacional 85): se agrupan por fase, que sale del propio dato (`"Fase de grupos | Grupo 1 | Fecha 3"` → fase = primer tramo). La Libertadores queda: Fase de grupos (6) · Desempate por el primer puesto del Grupo 1 (1) · Semifinales (4) · Final (3).
- **Torneos de fecha corrida** (Metropolitano 84, Clausura 2010): van las fechas directo, sin nivel de fase. El código lo decide solo: si cada "fase" tendría un único partido, saltea ese nivel.
- **Maradona:** por año (1976 · 11 partidos · 2 goles, etc.). Los partidos donde convirtió llevan una pelotita.
- Cada línea muestra instancia, rival, (L)/(V) y el resultado en verde/rojo/gris.
- Al abrir un partido se despliega su **ficha completa**: duelo y resultado, árbitro, cancha, público, DT (o titular/suplente en el caso de Diego), goles con minuto y autor (los del rival atenuados, los en contra marcados), el 11 con dorsales, los cambios con minuto y la **planilla original escaneada**, que se amplía al tocarla.
- Las fichas se arman **recién al abrirlas**: son 250 planillas entre títulos y Maradona, y meterlas todas al cargar haría la página lentísima en el celular.

En total son **250 partidos recorribles** (84 de los títulos + 166 de Diego).

---

## 8. Lo que se intentó y se descartó

Para no repetir caminos:

- **Diseño "inspirado en" la foto del planeta** (planeta CSS, nebulosas propias): descartado, la foto tiene que *ser* la pantalla.
- **Siluetas de trofeos dibujadas a mano en SVG:** varias rondas, sobre todo la Interamericana (cuatro hojas: dos laterales que suben en punta y dos centrales) y la del 2010 (cuerpo grueso con aletas horizontales). Quedaron de respaldo al aparecer las miniaturas oficiales.
- **Estrellas doradas siempre:** se probó; quedaron blanco→rojo en reposo y dorado sólo en el hover.
- **Leyenda "La historia del 10"** debajo del número: se sacó, el 10 tiene que verse "a lo lejos".
- **Visor con flechas ‹ ›** para recorrer partidos: reemplazado por los desplegables.
- **Copa tenue permanente en celular:** se sacó, en touch sólo estrellas.

---

## 9. Pendientes

### Para cerrar la primera etapa (entrada + secciones)
- [ ] **Fotos de Diego** para la galería y la cabecera (`assets/maradona/hero.jpg`).
- [ ] **Más fotos de cada título** → `fotosTitulos/` y sumarlas a `TITULOS[].fotos`.
- [ ] **Nombres en orden de las fotos de plantel** (fila de arriba de izquierda a derecha, después la de abajo) para marcar a los jugadores con hotspots. El mecanismo ya existe (`TITULOS[].hotspots`).
- [ ] Revisar textos cargados a mano (intro de Maradona, etc.).

### Segunda etapa
- [ ] Planeta → portal: noticias, armá tu formación, puntajes, contenido de análisis.
- [ ] Refactor a multipágina: `planeta.html` → `index.html`, `index.html` → `formacion.html`, `assets/base.css` y `assets/base.js` compartidos.
- [ ] Noticias y videos con Supabase + `admin.html` protegido.
- [ ] Doble escritura a la base de TribunApp (§3).
- [ ] Juegos (trivia diaria, adiviná el jugador, Wordle de apellidos, 11 ideal histórico).
- [ ] Recorrido del predio/estadio: mapa 2D con hotspots, o tour 360° con Pannellum si se consiguen fotos 360.

### Antes de publicar
- [ ] Todo lo nuevo está **sin commitear**. Agregar explícitamente: `git add planeta.html data/ assets/ fotosTitulos/ titulos_a_json.py maradona_a_json.py` (las carpetas de fotos nuevas no entran solas, ver CLAUDE.md).
- [ ] Decidir qué hacer con el peso: `assets/maradona` (32 MB) y `assets/Titulos` (22 MB) son mayormente planillas escaneadas. Funcionan en Vercel, pero conviene evaluar comprimirlas antes de subirlas.
- [ ] `data/titulos.js` y `data/maradona.js` (~270 KB) se cargan siempre al abrir la página. Aceptable hoy (el PNG del planeta pesa 1,7 MB), pero en producción se podría volver a cargarlos sólo al abrir cada sección.
- [ ] Verificar después del deploy: `curl -s URL | tail -c 100` para el cierre del HTML y que las imágenes nuevas den 200.


## Ajuste visual de Libertadores — 25/11/2026

- Portada con borde continuo y métricas divididas; trofeo vectorial propio en el interior.
- Foto del once del desempate con epígrafe documentado y mayor resolución.
- Final con escudos, 1–1, penales 5–4, goles y sede. Balance con +8 y cuatro cifras.
- Fichas con escudos solo en el marcador, fondos de club en todo el once y estadio/árbitro al pie.
- Libertadores: plantel agrupado por posiciones, filtro de posición y orden por nombre, titularidades o goles.
- Galería de cinco fotos, con tres nuevas escenas de la final y créditos visibles.
- La pestaña Fuentes se retiró de los títulos; la auditoría sigue en data/. No es un área privada.
- El contenido editorial vive en data/editorial-historia.js y sus referencias en data/editorial-historia-fuentes.txt, separado de los JSON regenerados desde Excel.
- Verificado en Chrome de escritorio y a 390 px: navegación, filtros combinados, orden, galería y contraste. No hubo errores de consola.

Ajuste posterior: trofeo con detalle fotográfico generado desde la referencia local, epígrafe oscuro integrado, banda blanca descendente con rojo en ambos extremos, balance verde/amarillo/rojo, camisetas de Argentinos y Vasco con sus bandas y alto contraste. Se corrigió además la ubicación de los elementos del resumen de partido en móvil.


## Balance y goleadores — ajuste final 25/11/2026

- Balance común de los cinco títulos: tres columnas (victorias, empates, derrotas), fondos verde/amarillo mostaza/rojo y cifras blancas. Se retiró la diferencia de gol de esta tarjeta.
- Fichas compartidas: tarjetas de goleadores con nombre destacado, minuto separado e ícono de pelota SVG. Sin mensajes ni iconos para equipos sin goles; 0–0 no genera sección de goles.
- Once de Argentinos: cabecera con banda blanca, lateral rojo/blanco y lista clara; mantiene identidad y contrasta frente a América de Cali, que conserva el rojo.
- Trofeos de Metropolitano, Nacional, Interamericana y Clausura recreados desde la foto local Trofeos.jpeg con image_gen integrada. Son recursos decorativos, no imágenes documentales ni reproducción certificada de inscripciones. La Libertadores aprobada se conserva.
- Archivos finales y prompts: assets/trofeos/generacion-trofeos.json. No se modificaron las imágenes de la pantalla inicial.
- Verificación: cinco portadas en Chrome, un partido 1–0 con goles sólo de un equipo, 1–1 con ambas tarjetas, escritorio y 390 px sin desbordamiento. Sin cambios en los datos deportivos.
## Plantilla común, planteles y prueba gráfica — 25/11/2026

- Las cinco campañas usan una misma tarjeta de consagración con ambos escudos, resultado, goleadores y estadio; las ligas se titulan «La consagración», las copas «La final». Nacional 1985 incluye Vélez.
- Catálogo de clubes ampliado con diez escudos descargados y alias para nombres de las planillas; colores, franjas y fondos de las formaciones nacionales. Procedencia en assets/escudos-historia/fuentes.json. Los escudos identifican clubes y no pretenden reproducir cada versión histórica.
- Una tabla por plantel, etiquetas de posición amarillo/azul/verde/rojo, filtro de posición y orden global por titularidades, goles o nombre. Las etiquetas indican posición habitual, no el esquema de cada encuentro.
- Goleadores discretos bajo cada equipo: nombre y minuto, sin encabezado ni tarjeta; balón clásico SVG blanco/negro en el centro. Equipos sin goles no muestran texto; los 0–0 omiten el bloque.
- Prueba solicitada exclusivamente en Libertadores, Argentinos 0–1 Ferro, 26/07/1985: lámina generada del once con fondo rojo y banda blanca, sin modificar las otras formaciones. Texto equivalente disponible para lectores de pantalla. Imagen y prompt en assets/formaciones/argentinos-ferro-1985-prueba.*.
- Verificado: cobertura de escudos de los 84 partidos y posiciones de los 78 registros de plantel; sintaxis JS; final con Vélez, filtros combinados y orden; ficha de Ferro y tabla a 390 px sin desbordamiento. Sin errores de consola observados. No implica una nueva auditoría integral de datos deportivos.
- Captura de la prueba móvil: planeta-ferro-prueba-movil.jpg. La pantalla inicial y los trofeos aprobados se conservaron.


## Formaciones lisas y archivo de Diego — 25/11/2026

- Retirada la prueba de imagen del once de Argentinos. Todas las fichas vuelven a texto con un único fondo por equipo; Argentinos rojo, Ferro verde, Newell’s negro y rivales rojiblancos en blanco para distinguirlos. Escudos y onces comparten color.
- Los cinco planteles abren ordenados por arquero, defensor, volante y delantero; etiquetas junto al nombre. Se conservan filtros y órdenes por nombre, titularidades y goles.
- Recuperadas las incidencias de las planillas de los 166 partidos de Diego. Se agregan goles de ambos equipos, técnicos y cambios. Cuatro tantos anotados en segundos se completaron desde los PDF originales (revisiones-historia.json); se conserva la atribución discutida ante Chacarita. No constituye una auditoría independiente de cada minuto o autor del archivo.
- Los 495 goles detallados cuadran con los marcadores y los 116 de Diego. Su identificación visual es el 10: 161 onces y cinco ingresos desde el banco. La nota aclara que los demás números son orden de lista.
- Completados los escudos de los rivales históricos: cobertura local de los 250 partidos entre títulos y Maradona. Fuentes en assets/escudos-historia/fuentes.json; identifican clubes, no todas sus versiones históricas.
- Selección de diez fotografías reales en maradona-seleccion.html y data/maradona-seleccion-fotos.json, con ampliación, favoritos y procedencia. Fotos remotas en resolución encontrada; sin restauración ni ampliación 4K. Se señalan tomas de fecha exacta no confirmada. La visita de 2019 está incluida.
