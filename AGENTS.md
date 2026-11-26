# Trabajo en Planeta Bicho

- Conversar en español rioplatense con Federico. Priorizar cambios concretos y verificables.
- Leer `README.md` y `PLANETA_BICHO.md`. Las decisiones más recientes del documento reemplazan pruebas visuales anteriores.
- La entrada en desarrollo es `planeta.html`; `index.html` es la aplicación existente. No reemplazar ni desplegar `main` salvo que el usuario lo pida. Trabajar en una rama `codex/`.
- Mantener la pantalla inicial y los trofeos aprobados. Las formaciones deben ser texto accesible con un color liso por club, diferenciando ambos equipos. La prueba de imagen del once de Argentinos fue rechazada.
- Los planteles abren ordenados por arqueros, defensores, volantes y delanteros, con etiquetas junto al nombre. Conservar los filtros y órdenes alternativos.
- Mostrar autores y minutos de los goles de ambos equipos cuando estén documentados. No mostrar el dato de público. Identificar a Diego con el 10 sin convertir un ingreso desde el banco en titularidad.
- No inventar datos históricos. Documentar correcciones en `data/revisiones-historia.json` y ajustar los conversores cuando corresponda. Mantener sincronizados JSON y JS de datos.
- Ejecutar `python verificar_historia.py` tras cambios en datos o conversores. Para cambios visuales comprobar la vista afectada y móvil cuando corresponda.
- La selección de fotos está en `maradona-seleccion.html`. No restaurar ni integrar definitivamente las diez imágenes hasta que Federico elija; preservar fuentes y aclaraciones de fecha.
- Evitar subir cachés, credenciales o archivos personales ajenos al proyecto. No incluir todos los cambios del directorio sin revisar su alcance.
