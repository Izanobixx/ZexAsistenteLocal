# uni Specification

## Purpose

TBD - created by archiving change uni-entregas-ical. Update Purpose after archive.

## Requirements

### Requirement: URL del feed configurada
El sistema MUST, al ejecutar `zex entregas` con `poliformat.ical_url` ausente, vacía o solo con espacios en `config.toml`, escribir por stderr qué clave rellenar (`poliformat.ical_url`) y la ruta de `config.toml`, terminar con código 2 sin traceback y no intentar ninguna descarga.

#### Scenario: [CA1] Sin ical_url se explica qué rellenar y no se descarga nada
- **WHEN** se ejecuta `zex entregas` dos veces con una función de descarga inyectada que registra cada llamada: una con `config.toml` que tiene `[poliformat]` con `ical_url = ""` y otra con un `config.toml` sin la clave `ical_url`
- **THEN** en las dos stderr contiene `poliformat.ical_url` y la ruta de `config.toml`, stderr no contiene `Traceback`, el código de salida es 2 y la función de descarga no se ha llamado ninguna vez

### Requirement: URL del feed en https
El sistema MUST, cuando `poliformat.ical_url` no es una cadena que empieza por `https://` (sin distinguir mayúsculas) seguida de un dominio, escribir por stderr que la URL tiene que ser https, terminar con código 2 sin traceback y no intentar ninguna descarga.

#### Scenario: [CA2] Una URL que no es https da error sin descargar
- **WHEN** `config.toml` tiene `poliformat.ical_url = "http://poliformat.ejemplo.es/calendario.ics"` y se ejecuta `zex entregas` con una función de descarga inyectada que registra cada llamada
- **THEN** stderr contiene `https` y `poliformat.ical_url`, stderr no contiene `Traceback`, el código de salida es 2 y la función de descarga no se ha llamado ninguna vez

### Requirement: Próximas entregas del feed
El sistema MUST, con una URL https válida, descargar el feed con un GET, guardarlo en el almacén (versión 2, migrando sin pérdida desde la 1) en lugar de la descarga anterior y mostrar por stdout las entregas entre ahora y el horizonte (14 días o `--dias N`), una por línea con fecha, asignatura y título, de la más cercana a la más lejana, con código 0.

#### Scenario: [CA3] Solo salen las entregas del horizonte, ordenadas por fecha
- **WHEN** existe un `zex.db` de versión 1 creado por `zex config` al que se ha añadido una tabla de prueba con una fila, la descarga inyectada devuelve un feed con una entrega de hace 3 días, dos entregas a 10 y a 2 días del instante inyectado (en ese orden en el fichero) y una a 20 días, y se ejecuta `zex entregas` y después `zex entregas --dias 30`
- **THEN** en la primera ejecución stdout tiene exactamente dos líneas con el formato del design, la de 2 días antes que la de 10, cada una con su fecha, asignatura y título; en la segunda tiene tres líneas, la de 20 días la última; ninguna contiene la entrega pasada; las dos terminan con código 0; y `zex.db` tiene una sola fila en `schema_version` con versión 2, la tabla `entregas` y la fila de prueba intacta

### Requirement: Fecha y hora en la zona local
El sistema MUST mostrar las entregas con hora convertidas a la zona horaria local, con fecha y hora, y las entregas de día completo solo con la fecha. La zona local MUST obtenerse de forma portable y poder inyectarse.

#### Scenario: [CA4] Un evento con TZID se convierte a la zona local y uno de día completo sale sin hora
- **WHEN** el instante inyectado es `2027-03-01T12:00:00Z`, la zona local inyectada es `Asia/Tokyo`, el feed tiene un evento con `DTSTART;TZID=Europe/Madrid:20270305T235500` y otro con `DTSTART;VALUE=DATE:20270308`, y se ejecuta `zex entregas`
- **THEN** stdout tiene una línea que empieza por `2027-03-06 07:55 | ` y otra que empieza por `2027-03-08 | `, en ese orden, y el código de salida es 0

### Requirement: Entregas sin asignatura
El sistema MUST mostrar igualmente una entrega de la que no se puede sacar la asignatura, con `(sin asignatura)` en el lugar de la asignatura.

#### Scenario: [CA5] Un evento sin asignatura sale con (sin asignatura)
- **WHEN** el feed tiene, dentro del horizonte, un evento con título `Memoria final` y sin el campo del que sale la asignatura según el design, y se ejecuta `zex entregas`
- **THEN** stdout tiene una línea con `| (sin asignatura) | Memoria final` y el código de salida es 0

### Requirement: Sin entregas en el horizonte
El sistema MUST, cuando no hay ninguna entrega en el horizonte, escribir por stdout `No hay entregas en los próximos N días`, con N el número de días usado, y terminar con código 0.

#### Scenario: [CA6] Un feed sin entregas en el horizonte lo dice con el número de días
- **WHEN** el feed solo tiene entregas pasadas y entregas a más de 40 días del instante inyectado, y se ejecuta `zex entregas` y después `zex entregas --dias 30`
- **THEN** stdout es exactamente `No hay entregas en los próximos 14 días` en la primera y `No hay entregas en los próximos 30 días` en la segunda, y las dos terminan con código 0

### Requirement: Entregas guardadas cuando falla la descarga
El sistema MUST, cuando la descarga falla (sin conexión, error HTTP, tiempo de espera agotado o redirección rechazada) y hubo una descarga correcta anterior, avisar por stderr del fallo y de la fecha de la última descarga correcta, mostrar por stdout las entregas guardadas con el mismo formato y horizonte, y terminar con código 0. Sin ninguna descarga correcta anterior MUST terminar con código 4 sin traceback.

#### Scenario: [CA7] Si falla la descarga se muestran las entregas guardadas
- **WHEN** con zona local `UTC` se ejecuta `zex entregas` con el instante `2027-03-01T09:00:00Z` y una descarga correcta de un feed con dos entregas el 2027-03-04 y el 2027-03-06; después, con el instante `2027-03-02T09:00:00Z`, tres veces con una descarga que lanza respectivamente `urllib.error.URLError`, `urllib.error.HTTPError` con código 500 y `TimeoutError`; y, en otro directorio sin almacén, una vez con una descarga que lanza `urllib.error.URLError`
- **THEN** en las tres ejecuciones con fallo y almacén stderr empieza por `AVISO` y contiene `2027-03-01 09:00`, stdout es idéntico al de la primera ejecución (las dos líneas de entregas, en el mismo orden) y el código de salida es 0; en la del directorio sin almacén stderr empieza por `ERROR`, no contiene `Traceback` y el código de salida es 4

### Requirement: Feed que no es iCal
El sistema MUST, cuando lo descargado no es un iCal válido, indicarlo por stderr sin traceback, no borrar ni modificar las entregas guardadas ni la fecha de la última descarga correcta, y terminar con código 4 si no hubo una descarga correcta anterior o con código 0 y aviso, mostrando las guardadas, si la hubo.

#### Scenario: [CA8] Un feed no válido no toca las entregas guardadas
- **WHEN** se ejecuta `zex entregas` con una descarga correcta y después con una descarga que devuelve una página HTML; y, en otro directorio sin almacén, una vez con una descarga que devuelve una página HTML
- **THEN** en la segunda ejecución stderr empieza por `AVISO` y dice que no es un calendario iCal válido, el contenido de las tablas `entregas` y `estado` de `zex.db` es idéntico al que había tras la primera y el código de salida es 0; en la del directorio sin almacén stderr empieza por `ERROR`, dice que no es un calendario iCal válido, no contiene `Traceback` y el código de salida es 4

### Requirement: La URL del feed no sale en los mensajes
El sistema MUST NOT escribir por stdout ni stderr la URL del feed ni ninguna parte suya distinta del dominio, porque su ruta lleva un token personal.

#### Scenario: [CA9] Ningún mensaje de fallo contiene el token de la URL
- **WHEN** la URL configurada es `https://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics` y se ejecuta `zex entregas` con una descarga que lanza `urllib.error.URLError` cuyo motivo contiene la URL entera, con una que lanza `urllib.error.HTTPError` con esa URL y código 403, con una que lanza `TimeoutError`, con una que devuelve una página HTML que contiene la URL entera, y una vez más con la URL `http://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics`
- **THEN** en ninguna ejecución stdout ni stderr contienen `tok-SECRETO-123`, `/access/calendar` ni `opaq`, y en las cuatro primeras stderr contiene `poliformat.ejemplo.es`

### Requirement: Redirecciones del feed
El sistema MUST seguir como mucho 3 redirecciones del feed (301, 302, 303, 307 o 308 con `Location`, resuelta respecto a la URL pedida), solo hacia `https://` y al dominio de `poliformat.ical_url`. Cualquier otra redirección MUST NOT pedirse y cuenta como fallo de descarga, con su motivo en stderr y, de la URL de destino, solo el dominio.

#### Scenario: [CA3] Una redirección a http no se sigue y cuenta como fallo de descarga
- **WHEN** con zona local `UTC` y la URL `https://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics` se ejecuta `zex entregas` con el instante `2027-03-01T09:00:00Z` y una descarga correcta de un feed con dos entregas el 2027-03-04 y el 2027-03-06; después, con el instante `2027-03-02T09:00:00Z`, con una descarga que registra cada llamada y, para esa URL, lanza `urllib.error.HTTPError` con código 302 y cabecera `Location: http://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics`; y, en otro directorio sin almacén, una vez con esa misma descarga
- **THEN** en las dos ejecuciones con la redirección la descarga no se ha llamado con ninguna URL que empiece por `http://`, stderr contiene `conexión sin cifrar` y no contiene `Traceback` ni `tok-SECRETO-123`; con almacén stderr empieza por `AVISO`, stdout es idéntico al de la primera ejecución y el código de salida es 0; sin almacén stderr empieza por `ERROR` y el código de salida es 4

#### Scenario: [CA4] Una redirección a https del mismo dominio se sigue
- **WHEN** con la URL `https://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics` se ejecuta `zex entregas` con una descarga que registra cada llamada, lanza para esa URL `urllib.error.HTTPError` con código 301 y cabecera `Location: https://poliformat.ejemplo.es/calendario/nuevo.ics` y para esta segunda URL devuelve un feed con dos entregas dentro del horizonte
- **THEN** la descarga se ha llamado exactamente dos veces, la segunda con `https://poliformat.ejemplo.es/calendario/nuevo.ics`, stdout tiene las dos líneas de entregas, stderr no tiene ninguna línea que empiece por `AVISO` ni por `ERROR` y el código de salida es 0

#### Scenario: [CA5] Una redirección a otro dominio no se sigue y solo se muestra ese dominio
- **WHEN** con zona local `UTC` y la URL `https://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics` se ejecuta `zex entregas` con el instante `2027-03-01T09:00:00Z` y una descarga correcta de un feed con dos entregas el 2027-03-04 y el 2027-03-06; después, con el instante `2027-03-02T09:00:00Z`, con una descarga que registra cada llamada y, para esa URL, lanza `urllib.error.HTTPError` con código 302 y cabecera `Location: https://otro.ejemplo.net/robar/tok-SECRETO-123/main.ics`
- **THEN** en la segunda ejecución la descarga se ha llamado una sola vez, con la URL configurada, stderr empieza por `AVISO`, contiene `otro dominio` y `otro.ejemplo.net` y no contiene `Traceback`, `/robar` ni `tok-SECRETO-123`, stdout es idéntico al de la primera ejecución y el código de salida es 0

#### Scenario: [CA6] Más de 3 redirecciones se cortan
- **WHEN** en un directorio sin almacén, con la URL `https://poliformat.ejemplo.es/r/0`, se ejecuta `zex entregas` con una descarga que registra cada llamada y, para cada `https://poliformat.ejemplo.es/r/N`, lanza `urllib.error.HTTPError` con código 302 y cabecera `Location: https://poliformat.ejemplo.es/r/N+1` (con N+1 calculado); y, en otro directorio sin almacén, con una descarga igual salvo que `https://poliformat.ejemplo.es/r/3` devuelve un feed con una entrega dentro del horizonte
- **THEN** en la primera ejecución la descarga se ha llamado exactamente cuatro veces, de `r/0` a `r/3`, stderr empieza por `ERROR`, contiene `más de 3 redirecciones` y no contiene `Traceback`, y el código de salida es 4; en la segunda la descarga se ha llamado cuatro veces, stdout tiene la línea de la entrega y el código de salida es 0
