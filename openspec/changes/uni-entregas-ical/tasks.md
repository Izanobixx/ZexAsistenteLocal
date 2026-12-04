## 1. Proyecto
- [ ] 1.1 Añadir `icalendar>=6` y `tzdata` a las dependencias de pyproject.toml y actualizar uv.lock

## 2. Núcleo
- [ ] 2.1 `abrir_almacen(ruta_db, plataforma, version=1)` en src/zex/nucleo/almacen.py: crea en versión 1 como ahora y aplica en una transacción las migraciones pendientes hasta `version`, dejando una sola fila en `schema_version`; nunca baja la versión
- [ ] 2.2 Migración 2: tablas `entregas(uid, inicio, dia_completo, asignatura, titulo)` y `estado(clave, valor)`, sin tocar lo que ya había

## 3. Universidad
- [ ] 3.1 src/zex/uni/descarga.py: `descargar_https(url, timeout)` con urllib (un GET, `User-Agent: zex`, 20 s), `motivo_fallo(exc)` y `dominio(url)` según el design
- [ ] 3.2 src/zex/uni/ical.py: `leer_feed(datos, zona)` devuelve las entregas con las reglas de fechas del design y lanza `FeedInvalido` si no es UTF-8, no es un VCALENDAR o el parser falla
- [ ] 3.3 `asignatura_de(evento)` en src/zex/uni/ical.py: primer valor no vacío de `CATEGORIES` o `None`
- [ ] 3.4 src/zex/uni/entregas.py: guardar las entregas y `uni.ultima_descarga` sustituyendo las anteriores en una transacción, y leer las guardadas
- [ ] 3.5 `proximas(entregas, ahora, dias, zona)`: horizonte y orden del design
- [ ] 3.6 `obtener_entregas(url, descargar, con, ahora, zona)`: descarga, lectura y, si algo falla, entregas guardadas con el motivo y la fecha de la última descarga correcta, sin modificar el almacén

## 4. CLI
- [ ] 4.1 Subcomandos `config` y `entregas --dias N` (entero >= 1) en src/zex/cli.py, sin cambiar `--version` ni el uso incorrecto
- [ ] 4.2 Parámetros `descargar`, `ahora` y `zona` solo por nombre en `main`, con los valores por defecto del design; `principal()` no los pasa
- [ ] 4.3 `zex entregas`: config por defecto si falta, validación de `poliformat.ical_url` (CA1 y CA2) antes de descargar y apertura del almacén con `version=2`
- [ ] 4.4 Salida: líneas de entregas, mensaje sin entregas, avisos y errores del design con solo el dominio de la URL, y códigos 0, 2 y 4
- [ ] 4.5 `uv run ruff check src` pasa (D-008)
