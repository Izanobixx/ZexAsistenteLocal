## Interfaz
- `zex entregas [--dias N]`, N entero >= 1 (14 por defecto); otro valor es uso incorrecto (2). El parser pasa a subcomandos `config` y `entregas`; `--version` y `zex` sin subcomando no cambian.
- `main(argv, entorno, plataforma, home, stdout, stderr, *, descargar=None, ahora=None, zona=None)`. `descargar(url, timeout) -> bytes` lanza `OSError` (o subclases) si falla; por defecto, `descargar_https` con urllib, un GET, `User-Agent: zex`, 20 s. `ahora`: datetime con zona (por defecto `datetime.now(UTC)`). `zona`: tzinfo; con `None`, la del sistema vía `datetime.astimezone()`, portable en Linux y Windows.
- `src/zex/uni/`: `descarga.py` (`descargar_https`, `motivo_fallo(exc)`, `dominio(url)`), `ical.py` (`leer_feed(datos, zona) -> list[Entrega]`, `FeedInvalido`, `asignatura_de(evento)`), `entregas.py` (`obtener_entregas(...) -> Resultado` con entregas, fallo y última descarga correcta; `proximas(entregas, ahora, dias, zona)`). La CLI solo formatea (D-005).
- Línea: `AAAA-MM-DD HH:MM | <asignatura> | <título>`; día completo: `AAAA-MM-DD | <asignatura> | <título>`. Orden por instante (día completo a las 00:00 locales), luego título. Sin entregas: `No hay entregas en los próximos N días`.
- Horizonte: con hora, `ahora <= inicio <= ahora + N días`; día completo, `hoy <= fecha < hoy + N`, con `hoy` la fecha local de `ahora`.
- Fechas: `TZID` se resuelve con zoneinfo; `Z` es UTC; hora flotante, zona local. Sin `DTSTART` válido el evento se ignora; sin `SUMMARY`, título `(sin título)`. Recurrencias: solo `DTSTART`.
- Asignatura: primer valor no vacío de `CATEGORIES`; si no hay, `(sin asignatura)`. El formato real de PoliformaT está sin confirmar, así que la regla vive solo en `asignatura_de` y los fixtures la siguen.
- Feed no válido: no es UTF-8, no tiene `BEGIN:VCALENDAR` ... `END:VCALENDAR` o el parser falla. Un calendario sin eventos es válido.
- Motivo del fallo: `HTTPError` da `HTTP <código>`; `TimeoutError` (o `URLError` con ese motivo), `tiempo de espera agotado`; otro `OSError`, `sin conexión`. Nunca `str(exc)`.
- Mensajes, con `<dominio>` = `urlsplit(url).hostname`: `ERROR: falta la URL del calendario de PoliformaT. Rellena poliformat.ical_url en <ruta>.`; `ERROR: poliformat.ical_url tiene que ser una URL https. Corrígela en <ruta>.`; `AVISO: no se pudo descargar el calendario de <dominio> (<motivo>). Se muestran las entregas de la última descarga correcta, del AAAA-MM-DD HH:MM.`; `AVISO: lo descargado de <dominio> no es un calendario iCal válido; revisa poliformat.ical_url. Se muestran ...` (igual). Sin descarga correcta anterior, `ERROR:` con la misma primera frase y `No hay entregas guardadas.` en lugar de la segunda.
- Códigos: 0 correcto o con datos guardados, 2 configuración o uso, 3 entorno (de `nucleo-robustez`), 4 nuevo: no hay ningún dato de entregas.

## Permisos y datos
- Conector uni, nivel lectura: un GET al feed y nada más (D-001, D-004). Sin `curl` ni comandos del sistema (D-006).
- La URL lleva un token: solo vive en `config.toml`, no se guarda en `zex.db` y ningún mensaje la contiene; solo `dominio()` deriva texto de ella.
- `zex.db` (600 fuera de Windows) versión 2: `entregas(uid, inicio, dia_completo, asignatura, titulo)`, inicio en ISO UTC o fecha ISO, y `estado(clave, valor)` con `uni.ultima_descarga`. Cada descarga válida sustituye todas las entregas en una transacción; un fallo no toca nada. Se conservan hasta la siguiente descarga válida.
- "4 sin datos" significa que nunca hubo una descarga correcta; una correcta con el calendario vacío cuenta como dato.

## Orden de validación
1. Argumentos (2). 2. Directorios (3). 3. `config.toml`: si no existe se crea por defecto, sin nada en stdout, y se sigue; ilegible o mal formado, 2 como en `zex config`. 4. `ical_url` ausente, `""` o solo espacios (CA1, 2); no cadena o no https (CA2, 2). Sin `[poliformat]` cuenta como ausente. 5. Descarga. 6. Lectura del feed. 7. Almacén: abrir, migrar a 2, guardar o leer lo guardado. 8. Filtrar y mostrar.

## Uso de LLM
No.

## Arnés de test
- En proceso con `main` y `tmp_path`, inyectando `descargar`, `ahora` y `zona` (ZoneInfo) siempre. Sin red real. Los fallos se simulan lanzando `URLError`, `HTTPError` y `TimeoutError` desde el doble. Feeds de prueba en `tests/fixtures/uni/*.ics` con fechas fijas.

## Decisiones
- D-001, D-004, D-005, D-006 y D-008. Dependencias nuevas: `icalendar>=6` (pura Python) y `tzdata` (zoneinfo en Windows no trae base de zonas).
- Requisito MODIFIED en nucleo, "Almacén SQLite con versión de esquema": la migración es perezosa. `abrir_almacen(ruta_db, plataforma, version=1)` crea en 1 y migra hasta `version`; `zex config` sigue en 1. Escenario [CA7] copiado tal cual (D-007): `test_ca7` de test_nucleo_config_cli.py y `test_ca5` de test_nucleo_robustez.py no cambian y siguen pasando. La migración se comprueba en el [CA3] de uni.

## Fuera de alcance
- Enmascarar `ical_url` en `zex config`, scraping, notas o estado de entrega, marcar hechas, recordatorios, planificador, LLM, varios feeds y recurrencias.
