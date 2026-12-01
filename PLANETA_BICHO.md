# Planeta Bicho — estado completo del proyecto

Documento de traspaso para continuar Planeta Bicho con otra IA o desde otro entorno sin depender del historial de este chat.

> **Última actualización: 01/12/2026.** Las decisiones de este documento reemplazan pruebas visuales y notas anteriores. Antes de cambiar código, leer también `AGENTS.md` y `README.md`.

---

## 1. Objetivo del proyecto

Planeta Bicho es la evolución de **Formaaajción** hacia un portal integral de Argentinos Juniors. La primera etapa se concentra en:

1. una entrada visual con el planeta, las cinco estrellas y la galaxia de Maradona;
2. el archivo interactivo de las cinco campañas campeonas;
3. el archivo de los 166 partidos de Diego Maradona en Argentinos;
4. una base histórica verificada sobre la cual sumar después noticias, plantel actual, estadísticas y juegos.

La idea de un planeta o recorrido en 3D sigue vigente, pero **no es prioridad ahora**. Primero hay que terminar de modelar y pulir títulos, Maradona y el portal interno.

---

## 2. Repositorio, rama y publicación

- Repositorio: `federiva1/Formaaajcion`
- Rama de trabajo: `codex/planeta-bicho-cloud`
- Entrada de Planeta Bicho: `planeta.html`
- Aplicación anterior de formaciones: `index.html`
- No reemplazar `index.html`, no mezclar con `main` y no desplegar `main` salvo pedido explícito de Federico.
- Último commit del carrusel: `d9dc116 Add Maradona original photo carousel`

Vista pública actual de Planeta Bicho:

- `https://formaaajcion-git-codex-planeta-bi-1fbe92-formaaajcions-projects.vercel.app/planeta.html`

Carrusel vigente para elegir fotos de Diego:

- `https://formaaajcion-git-codex-planeta-bi-1fbe92-formaaajcions-projects.vercel.app/maradona-carrusel-10.html`

La URL de Vercel corresponde a la rama de trabajo. Un servidor en `127.0.0.1` sólo es visible en la computadora que lo ejecuta y no sirve como enlace para el celular.

### Abrir localmente

La página funciona por doble clic porque los datos tienen una versión `.js`, pero para probar todo conviene usar servidor:

```powershell
python -m http.server 8899 --bind 0.0.0.0
```

Después abrir:

```text
http://127.0.0.1:8899/planeta.html
```

Si no aparecen cambios recientes, hacer una recarga completa con `Ctrl+F5`.

---

## 3. Regla principal de continuidad

La pantalla inicial está aprobada y **no debe rediseñarse**. También deben conservarse los trofeos aprobados.

El trabajo siguiente debe concentrarse en:

- terminar las secciones internas;
- mantener coherencia entre las cinco campañas;
- completar y seleccionar las fotos de Maradona;
- mejorar información e interacción sin inventar datos;
- comprobar escritorio y móvil después de cualquier cambio visual.

---

## 4. Arquitectura actual

El proyecto es una web estática sin proceso de compilación.

```text
planeta.html                         entrada, hub, títulos y archivo de Maradona
index.html                           armador de formaciones preexistente
maradona-seleccion.html              primera selección remota de diez fotos
maradona-restauradas-seleccion.html  prueba anterior con veinte restauraciones
maradona-carrusel-10.html             selección vigente de diez originales

titulos_a_json.py                    Excel de títulos -> JSON + JS
maradona_a_json.py                   Excel de Maradona -> JSON + JS
verificar_historia.py                controles de consistencia
auditar_historia.py                  contraste externo, requiere Internet

data/titulos.json + .js              cinco campañas y 84 partidos
data/maradona.json + .js             166 partidos de Diego
data/revisiones-historia.json         correcciones históricas justificadas
data/editorial-historia.js            contenido visual/editorial no generado por Excel
data/editorial-historia-fuentes.txt   fuentes del contenido editorial
data/maradona-carrusel-10.json        las diez originales del carrusel vigente

assets/trofeos/                       trofeos de portada y fichas
assets/escudos-historia/              escudos y registro de fuentes
assets/Titulos/                       planillas originales de títulos
assets/maradona/                      planillas, previews y material fotográfico
fotosTitulos/                         fotos de las campañas campeonas
```

Los `.json` son útiles para auditoría y herramientas. Los `.js` asignan los mismos datos a variables globales para que la web también funcione desde `file://`, donde el navegador suele bloquear `fetch()`.

Cuando cambian datos o conversores, **JSON y JS deben quedar sincronizados**.

---

## 5. Pantalla inicial aprobada

### Planeta

- `assets/planeta-bicho.png` ocupa la pantalla; la imagen es la experiencia, no un fondo dentro de una tarjeta.
- El planeta, las estrellas y el 10 están posicionados en porcentajes de un cuadrado responsivo.
- Una máscara suaviza los bordes del render.
- Tocar el planeta abre el hub.
- Existe un planeta-vaquita en CSS como respaldo si falla la imagen.

### Cinco estrellas y trofeos

Las estrellas representan:

1. Metropolitano 1984
2. Nacional 1985
3. Copa Libertadores 1985
4. Copa Interamericana 1986
5. Clausura 2010

En escritorio, al pasar el mouse aparece el trofeo. En celular se mantienen sólo las estrellas, porque no hay hover. Los trofeos actuales fueron aprobados; no volver a las siluetas pixeladas ni a versiones improvisadas.

Archivos relevantes:

- miniaturas de la entrada: `assets/trofeos/*.png`
- versiones grandes: `assets/trofeos/*-fiel.png`
- registro de generación: `assets/trofeos/generacion-trofeos.json`
- la Libertadores tiene además `libertadores-vector.svg`

Las versiones grandes recreadas son **recursos decorativos**, no reproducciones documentales certificadas de todas las inscripciones del trofeo.

### Galaxia del 10

- El `10` aparece suavemente sobre la galaxia superior derecha.
- Con hover queda visible.
- Al tocarlo abre el archivo de Maradona.
- No agregar una leyenda debajo: se decidió que el número se perciba a la distancia.

---

## 6. Hub del planeta

El hub se abre tocando el planeta.

- **Armá tu formación:** activo, enlaza a `index.html`.
- **Historia:** activo, vuelve a las estrellas.
- **El 10:** activo, abre el archivo Maradona.
- **Noticias, Plantel, Estadísticas, Contenido, Juegos y El Predio:** siguen como próximas etapas.

La visión para esas etapas es:

- noticias del club;
- plantel y estadísticas del equipo actual;
- formación de cara al próximo partido o temporada;
- trivias y juegos;
- contenido táctico;
- eventualmente un mapa, recorrido 360° o experiencia 3D.

---

## 7. Datos históricos validados

### Cinco campañas campeonas

| Título | PJ | G-E-P | GF-GC | DT |
|---|---:|---:|---:|---|
| Metropolitano 1984 | 36 | 20-11-5 | 69-36 | Roberto Saporiti |
| Nacional 1985 | 14 | 8-5-1 | 29-11 | José Yudica |
| Libertadores 1985 | 14 | 8-4-2 | 20-12 | José Yudica |
| Interamericana 1986 | 1 | 1-0-0 | 1-0 | Roberto Saporiti |
| Clausura 2010 | 19 | 12-5-2 | 35-23 | Claudio Borghi |

Total: **84 partidos**.

Notas importantes:

- En el Metropolitano 1984 Argentinos quedó libre en las fechas 2 y 21.
- El título de 2010 es el **Clausura**, disputado del 31/01 al 16/05/2010.
- De 154 goles a favor se identificó autor en 153. Algunas diferencias entre GF y suma de goleadores corresponden a goles en contra del rival.
- Las correcciones específicas de fechas, cancha y atribuciones están en `data/revisiones-historia.json`.

### Diego Maradona en Argentinos

- **166 partidos**.
- **116 goles**, total reconocido por el club y adoptado por el proyecto.
- Temporadas:

| Temporada | Partidos | Goles |
|---|---:|---:|
| 1976 | 11 | 2 |
| 1977 | 49 | 19 |
| 1978 | 35 | 26 |
| 1979 | 26 | 26 |
| 1980 | 45 | 43 |

- Se recuperaron incidencias, técnicos, cambios y goles de ambos equipos a partir de las planillas.
- Los **495 goles detallados** de esos encuentros cuadran con los marcadores.
- Diego se identifica visualmente con el **10** en todos los partidos, pero esto no debe convertir un ingreso desde el banco en titularidad: hay 161 titularidades y cinco ingresos.
- La suma de goles explicitados hoja por hoja originalmente daba 113 porque 72 fichas no detallaban incidencias. El total histórico adoptado sigue siendo 116.
- Se conserva la discusión sobre el tercer gol ante Chacarita: el proyecto sigue el criterio del Departamento de Historia del club y deja la atribución documentada.
- Cuatro goles anotados en segundos que faltaban en las incidencias se recuperaron desde fuentes originales.

### Regla de datos

No inventar ni “completar de memoria”. Toda corrección debe:

1. tener fuente;
2. registrarse en `data/revisiones-historia.json`;
3. aplicarse en el conversor correspondiente;
4. regenerar `.json` y `.js`;
5. pasar `python verificar_historia.py`.

---

## 8. Diseño aprobado para las campañas

Las cinco campañas comparten una misma orientación visual roja y blanca, con personalidad del torneo y del club. La Libertadores fue la referencia de diseño y luego se llevó la plantilla al resto.

### Portada de cada título

- año, título y dirección técnica;
- foto del equipo integrada a la portada;
- trofeo grande aprobado como recurso visual;
- borde exterior continuo;
- métricas separadas: partidos, victorias, goles a favor y goles recibidos;
- epígrafe de la foto integrado, no flotando sin relación con la imagen;
- fondo general con la banda de Argentinos en la orientación correcta y rojo visible en ambos extremos.

### Consagración o final

- Las copas usan el título **La final**.
- Las ligas usan **La consagración**.
- Se muestran ambos escudos, nombres, marcador, sede y goleadores cuando están documentados.
- Libertadores: Argentinos 1-1 América de Cali y campeón 5-4 por penales.
- Nacional 1985: la definición contra Vélez incluye también el escudo de Vélez.

### Campaña en números

La tarjeta aprobada tiene sólo tres columnas:

- victorias con fondo verde;
- empates con fondo amarillo/mostaza;
- derrotas con fondo rojo;
- cifras blancas.

Se retiraron de esa tarjeta los promedios, los goles recibidos repetidos y la diferencia de gol.

### Plantel campeón

- Una sola tabla con todos los jugadores.
- Orden inicial: arqueros, defensores, volantes y delanteros.
- La etiqueta de posición aparece pegada al nombre.
- Colores de etiquetas: arquero amarillo, defensor azul, volante verde, delantero rojo.
- Se conservan filtro de posición y órdenes alternativos por nombre, titularidades y goles.
- Las posiciones representan la función habitual, no el esquema puntual de cada partido.

---

## 9. Fichas de partidos y formaciones

Las tablas largas se reemplazaron por desplegables. Las fichas se construyen recién al abrirse para no cargar de golpe las 250 planillas.

### Organización

- Libertadores y Nacional 1985 se agrupan por fases.
- Metropolitano 1984 y Clausura 2010 muestran directamente las fechas.
- Maradona se agrupa por año.
- Cada fila muestra instancia, rival, local/visitante y resultado.

### Contenido de cada ficha

- escudos y marcador en la parte superior;
- autores y minutos de los goles de ambos equipos cuando están documentados;
- formaciones cerca del marcador;
- árbitro, estadio y DT en la zona inferior;
- cambios y planilla original ampliable;
- **no mostrar el dato de público** en ninguna sección.

### Goles

- Si un equipo no hizo goles, no se muestra una fila vacía ni un texto “sin goles”.
- Un 0-0 omite por completo el bloque de goleadores.
- Los goleadores se presentan debajo de cada equipo con nombre y minuto.
- En el centro se usa un balón clásico blanco y negro en SVG.
- No usar emojis de pelota.

### Formaciones: decisión definitiva

- Deben ser **texto accesible**, no imágenes.
- Cada equipo usa un único color liso predominante.
- Los dos equipos deben distinguirse incluso si comparten colores históricos.
- Ejemplos: Argentinos rojo, Ferro verde, Newell’s negro, Independiente rojo; frente a otro rojiblanco se puede usar blanco para el rival.
- Escudo, cabecera y lista deben mantener el mismo color de club.
- Se puede conservar una franja decorativa en cabeceras si no perjudica el contraste, pero el cuerpo debe seguir siendo legible.

La prueba de convertir el once de Argentinos en una imagen con banda blanca fue **rechazada** y se retiró. No repetir ese camino.

### Escudos

- Hay cobertura local para los rivales de los 250 partidos de títulos y Maradona.
- Alias, fuentes y procedencia: `assets/escudos-historia/fuentes.json`.
- Los escudos identifican al club; no se afirma que cada archivo corresponda exactamente a la versión usada en el año histórico.

---

## 10. Archivo Maradona en la web

La sección del 10 incluye:

1. cabecera con años en el club;
2. debut, edad, partidos y goles;
3. texto introductorio;
4. tabla por temporada;
5. archivo fotográfico;
6. los 166 partidos agrupados por año;
7. ficha completa de cada partido con goles, cambios, técnicos, formaciones y planilla.

Las fichas de Maradona usan la misma lógica que las campañas: colores lisos por club, escudos, goles de ambos equipos y sin público.

---

## 11. Fotos de Maradona: decisión vigente

Se hicieron varias búsquedas y pruebas. La decisión más reciente de Federico es **cerrar el alcance en diez fotos originales, sin restaurarlas todavía**.

### Interfaz vigente

- Página: `maradona-carrusel-10.html`
- Datos: `data/maradona-carrusel-10.json`
- Permite avanzar y retroceder, usar teclado, deslizar en móvil, marcar favoritas y copiar la selección.
- Fue comprobada en escritorio y a 390 × 844 px.
- La selección se guarda en `localStorage` del navegador.

### Las diez originales actuales

| ID | Foto / momento | Partido asociado |
|---|---|---|
| M03 | Primera aparición en el debut | 76-01 · Argentinos 0-1 Talleres · 20/10/1976 |
| M19 | El caño a Cabrera en el debut | 76-01 · Argentinos 0-1 Talleres · 20/10/1976 |
| M34 | Primer gol en Primera | 76-05 · San Lorenzo (MdP) 2-5 Argentinos · 14/11/1976 |
| M48 | Primer gol como local | 77-09 · Argentinos vs. Atlanta · 22/05/1977 |
| M57 | Partido ante Rosario Central | 78-07 · Rosario Central 0-0 Argentinos · 02/07/1978 |
| M47 | Victoria ante Gimnasia | 79-09 · Argentinos 3-0 Gimnasia · 29/04/1979 |
| M51 | Triunfo en cancha de River | 80-16 · River 0-2 Argentinos · 04/05/1980 |
| M59 | Gol número 100 | 80-33 · vs. San Lorenzo (MdP) · 14/09/1980 |
| M62 | Diego en el barro, mismo partido | 80-33 · vs. San Lorenzo (MdP) · 14/09/1980 |
| M56 | Tiro libre en la tarde de Boca | 80-43 · Boca 3-5 Argentinos · 09/11/1980 |

Las fuentes, créditos, aclaraciones y rutas exactas están en `data/maradona-carrusel-10.json`.

### Material anterior que no define la selección final

- `maradona-seleccion.html` y `data/maradona-seleccion-fotos.json`: primera curaduría remota de diez imágenes, incluida la visita de 2019.
- `maradona-restauradas-seleccion.html`: prueba previa con veinte imágenes restauradas en Full HD.
- `assets/maradona/restauracion-20/restauradas/`: esas veinte pruebas existen en Git, pero **no están aprobadas para integrar en la web**.

La restauración masiva se descartó por costo y porque no hacía falta. **No generar ni integrar más restauraciones hasta que Federico elija fotos del carrusel vigente.**

### Archivos locales no integrados

Hay una búsqueda fotográfica más amplia y pruebas locales sin seguimiento de Git en `assets/maradona/archivo-fotografico/`, además de páginas y capturas de trabajo. No agregarlas en bloque ni publicarlas automáticamente. Sólo rescatar alguna si Federico lo pide explícitamente.

---

## 12. Trabajo histórico y fuentes

Archivos centrales:

- `data/revisiones-historia.json`: cambios puntuales y sus fuentes.
- `data/auditoria-historia.json` y `.js`: contraste general.
- `data/editorial-historia.js`: fotos, textos y metadatos visuales que no deben desaparecer al regenerar datos.
- `data/editorial-historia-fuentes.txt`: fuentes editoriales.
- `assets/escudos-historia/fuentes.json`: origen de los escudos.

Correcciones destacadas ya documentadas:

- fechas del Nacional 1977 disputadas en enero de 1978;
- Estudiantes de Buenos Aires y resultado 2-0 en el partido 78-15;
- atribución discutida de tres goles de Diego ante Chacarita;
- goles anotados en los primeros segundos y omitidos por el Excel;
- fechas y cancha corregidas en campañas de 1984 y 1985;
- autogol de Fantaguzzi en la Libertadores 1985.

No presentar una imagen periodística como si su fecha exacta estuviera confirmada cuando la fuente no lo demuestra.

---

## 13. Conversores y verificación

Instalar dependencias:

```powershell
python -m pip install -r requirements-historia.txt
```

Regenerar títulos:

```powershell
python titulos_a_json.py
```

Regenerar Maradona:

```powershell
python maradona_a_json.py
```

Verificar consistencia:

```powershell
python verificar_historia.py
```

Auditoría externa, sólo si se necesita repetir el contraste y hay Internet:

```powershell
python auditar_historia.py
```

Trampas ya resueltas en los conversores:

- columnas variables en las planillas;
- tandas de penales que no cuentan como goles del partido;
- goles en contra;
- atribución según evolución del marcador;
- nombres en mayúsculas o con variantes;
- separador `·` en las instancias;
- jugadores que ingresaron desde el banco;
- incidencias superpuestas con otros campos del Excel.

---

## 14. Pruebas mínimas antes de entregar cambios

### Si se tocaron datos o conversores

1. regenerar JSON y JS;
2. ejecutar `python verificar_historia.py`;
3. comprobar que los totales sigan siendo 84 partidos de títulos y 166/116 para Diego;
4. revisar una ficha afectada en el navegador.

### Si se tocó diseño

1. revisar la sección exacta modificada en escritorio;
2. revisar a aproximadamente 390 px de ancho;
3. probar desplegables, filtros, galería y navegación;
4. verificar que no haya desbordamiento horizontal ni errores de consola;
5. no alterar la entrada ni los trofeos sin aprobación.

### Si se publicó

1. confirmar que el HTML público devuelve 200;
2. abrir las imágenes y JSON nuevos desde la URL pública;
3. hacer una recarga sin caché;
4. comprobar desde el celular.

---

## 15. Git y archivos que no deben mezclarse

El directorio de trabajo contiene material del usuario y experimentos no relacionados. Antes de cada commit:

```powershell
git status --short
git diff -- nombre-del-archivo
```

Agregar sólo archivos concretos. No usar un `git add .` indiscriminado.

No subir:

- `__pycache__/`;
- credenciales o claves;
- planillas personales no relacionadas;
- capturas de prueba salvo que sean una entrega deliberada;
- la búsqueda fotográfica amplia o restauraciones locales sin aprobación;
- cambios de Formaaajción que no pertenezcan a Planeta Bicho.

Trabajar siempre en una rama `codex/`. El estado estable actual está en `codex/planeta-bicho-cloud`.

---

## 16. Intentos descartados que no deben repetirse

- Rehacer la pantalla inicial con un planeta CSS o una interpretación distinta de la imagen.
- Reemplazar los trofeos aprobados por siluetas pixeladas o falsas.
- Dejar las estrellas doradas todo el tiempo.
- Agregar una leyenda debajo del 10 de la galaxia.
- Volver a un visor lineal con flechas para los 250 partidos; los desplegables son más claros.
- Mostrar una copa permanente en celular.
- Usar una imagen para el once de Argentinos; debe seguir siendo texto accesible.
- Usar emojis de pelota.
- Mostrar “sin goles” o bloques vacíos.
- Mostrar público.
- Restaurar decenas de fotos antes de que Federico elija.
- Tratar como definitivas fotos cuya fecha o partido no estén confirmados.

---

## 17. Próximos pasos acordados

Orden recomendado:

1. **Federico elige algunas de las diez originales** en `maradona-carrusel-10.html`.
2. Restaurar únicamente las elegidas, preservar el original y documentar fuente/fecha.
3. Decidir cuáles se incorporan a la cabecera, galería general o ficha de un partido concreto.
4. Hacer una última revisión coherente de títulos y archivo Maradona en escritorio y móvil.
5. Empezar la parte interna del planeta: noticias, plantel actual y estadísticas.
6. Mejorar el armador y sumar juegos cuando el archivo histórico esté cerrado.
7. Evaluar 3D o recorrido del estadio/predio más adelante.

No hace falta ampliar ahora la búsqueda fotográfica: Federico indicó que con el material actual es suficiente.

---

## 18. Resumen ejecutivo para otra IA

Continuar desde `codex/planeta-bicho-cloud`. No tocar `main` ni sustituir `index.html`. La entrada y los trofeos están aprobados. Los archivos históricos contienen cinco títulos/84 partidos y Maradona 166 partidos/116 goles. Mantener las formaciones como texto accesible con un color liso por club, planteles ordenados inicialmente por posición, goles con autor y minuto, y nunca mostrar público. Toda corrección histórica va en `data/revisiones-historia.json` y debe pasar `verificar_historia.py`. La tarea inmediata no es buscar más fotos: hay que esperar la elección de Federico entre las diez originales de `maradona-carrusel-10.html` y recién entonces restaurar e integrar sólo las elegidas.
