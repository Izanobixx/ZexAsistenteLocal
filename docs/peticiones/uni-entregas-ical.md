# uni-entregas-ical

Épica: E2 Universidad.

## Qué
`zex entregas` descarga el feed iCal de PoliformaT, guarda las entregas en el almacén local y muestra las próximas con fecha, asignatura y título, ordenadas de la más cercana a la más lejana.

## Por qué
Es el punto 1 del MVP (D-004): saber qué hay que entregar sin abrir PoliformaT. No necesita LLM, así que deja algo usable antes que el resto de épicas, y las entregas guardadas serán la base del planificador (E4).

## Criterios de aceptación
- CA1: Dado un config.toml con `[poliformat] ical_url = ""` (o sin la clave), cuando ejecuto `zex entregas`, entonces stderr explica qué clave rellenar y en qué fichero, el código de salida es 2, no hay traceback y no se intenta ninguna descarga.
- CA2: Dado un `ical_url` que no empieza por `https://`, cuando ejecuto `zex entregas`, entonces stderr dice que la URL tiene que ser https, el código de salida es 2 y no se intenta ninguna descarga.
- CA3: Dado un feed con entregas pasadas, entregas dentro de los próximos 14 días y entregas más lejanas, cuando ejecuto `zex entregas`, entonces stdout muestra solo las de los próximos 14 días, una por línea con fecha, asignatura y título, ordenadas por fecha, y el código de salida es 0. Con `--dias 30` el horizonte pasa a 30 días.
- CA4: Dado un evento con hora y zona horaria (por ejemplo `TZID=Europe/Madrid`) y otro de día completo, cuando ejecuto `zex entregas` con una zona horaria local inyectada, entonces el primero sale con su hora convertida a la zona local y el segundo sale solo con la fecha.
- CA5: Dado un evento del que no se puede sacar la asignatura, cuando ejecuto `zex entregas`, entonces sale igual, con `(sin asignatura)` en su lugar.
- CA6: Dado un feed sin entregas en el horizonte, cuando ejecuto `zex entregas`, entonces stdout dice `No hay entregas en los próximos 14 días` (con el número de días usado) y el código de salida es 0.
- CA7: Dado que la descarga falla (sin red, error HTTP o tiempo de espera agotado) y el almacén tiene entregas de una descarga anterior, cuando ejecuto `zex entregas`, entonces stderr avisa del fallo y de la fecha de la última descarga correcta, stdout muestra las entregas guardadas con el mismo formato y el código de salida es 0. Si el almacén no tiene entregas, el código de salida es 4.
- CA8: Dado que la descarga devuelve algo que no es un iCal válido, cuando ejecuto `zex entregas`, entonces stderr lo indica, no hay traceback, las entregas guardadas no se borran ni se modifican y el código de salida es 4 (o 0 con aviso si hay entregas guardadas, como en CA7).
- CA9: Dado cualquier fallo de los anteriores, cuando se escribe un mensaje en stdout o stderr, entonces la URL del feed nunca aparece entera: como mucho el dominio, porque el resto lleva un token personal.

## Comportamiento del LLM (si aplica)
No aplica.

## Permisos y datos
- Conectores: uni (PoliformaT) con nivel lectura. Solo un GET al feed; nada se envía ni se modifica en PoliformaT (D-001).
- Datos personales: la URL del feed, que contiene un token que da acceso al calendario de la persona, y sus entregas (asignaturas, títulos y fechas). Las entregas se guardan en el almacén SQLite local (zex.db, permisos 600 según la plataforma). La URL solo vive en config.toml.
- Plataformas (D-006): descarga con la biblioteca estándar o una dependencia multiplataforma; nada de `curl` ni comandos del sistema. Zona horaria local obtenida de forma portable e inyectable para los tests.

## Notas para el arquitecto
- Los tests nunca acceden a la red: la descarga va detrás de una función inyectable y los feeds de prueba son fixtures en tests/fixtures/.
- La hora actual y la zona horaria local se inyectan, como ya se inyectan plataforma y entorno en `main`.
- Códigos de salida: se mantienen 0, 2 y 3 de `nucleo-robustez`; 4 es nuevo (no se pudo obtener ningún dato de entregas). Documentarlo en design.md.
- El esquema del almacén sube de versión para la tabla de entregas; un almacén de versión 1 se migra sin perder nada.
- Elegir de qué campo del evento sale la asignatura según el formato del feed de PoliformaT y dejarlo escrito en design.md; si hay dudas sobre el formato real, que la elección quede aislada en una función para poder cambiarla.

## Fuera de alcance
- Enmascarar `ical_url` en `zex config` (hoy sale porque su nombre no contiene una palabra de secreto). Cambia un requisito de `nucleo` y va en su propio change.
- Scraping de PoliformaT, notas o estado de entrega (D-004).
- Marcar entregas como hechas, recordatorios o notificaciones.
- Ranking o plan del día (E4) y uso de LLM.
- Varios feeds o varias universidades.
