## Why
Es el punto 1 del MVP (D-004): saber qué hay que entregar sin abrir PoliformaT. No necesita LLM, así que deja algo usable antes que el resto de épicas, y las entregas guardadas serán la base del planificador (E4).

## What Changes
- Nuevo subcomando `zex entregas [--dias N]`: descarga el feed iCal de PoliformaT (solo lectura, un GET), guarda las entregas en `zex.db` y muestra las del horizonte con fecha, asignatura y título, de la más cercana a la más lejana.
- Si la descarga falla o el feed no es iCal, se muestran las entregas de la última descarga correcta con un aviso; sin ninguna, código de salida 4 (nuevo).
- La URL del feed lleva un token: nunca sale entera en un mensaje, como mucho el dominio.
- Nueva capacidad `uni`. Criterios cubiertos: CA1 a CA9 de la petición, un escenario cada uno.
- Impacto en `nucleo`: el almacén pasa a versión 2 con las tablas `entregas` y `estado`. Se modifica el requisito "Almacén SQLite con versión de esquema" para permitir migraciones hacia arriba sin pérdida de datos; `zex config` sigue creando la versión 1 y su escenario no cambia.
- `main` acepta por nombre `descargar`, `ahora` y `zona` para los tests; las llamadas actuales no cambian.
- Dependencias nuevas: `icalendar` y `tzdata`.
