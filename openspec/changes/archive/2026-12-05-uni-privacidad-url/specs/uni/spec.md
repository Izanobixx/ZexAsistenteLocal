## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Entregas guardadas cuando falla la descarga
El sistema MUST, cuando la descarga falla (sin conexión, error HTTP, tiempo de espera agotado o redirección rechazada) y hubo una descarga correcta anterior, avisar por stderr del fallo y de la fecha de la última descarga correcta, mostrar por stdout las entregas guardadas con el mismo formato y horizonte, y terminar con código 0. Sin ninguna descarga correcta anterior MUST terminar con código 4 sin traceback.

#### Scenario: [CA7] Si falla la descarga se muestran las entregas guardadas
- **WHEN** con zona local `UTC` se ejecuta `zex entregas` con el instante `2027-03-01T09:00:00Z` y una descarga correcta de un feed con dos entregas el 2027-03-04 y el 2027-03-06; después, con el instante `2027-03-02T09:00:00Z`, tres veces con una descarga que lanza respectivamente `urllib.error.URLError`, `urllib.error.HTTPError` con código 500 y `TimeoutError`; y, en otro directorio sin almacén, una vez con una descarga que lanza `urllib.error.URLError`
- **THEN** en las tres ejecuciones con fallo y almacén stderr empieza por `AVISO` y contiene `2027-03-01 09:00`, stdout es idéntico al de la primera ejecución (las dos líneas de entregas, en el mismo orden) y el código de salida es 0; en la del directorio sin almacén stderr empieza por `ERROR`, no contiene `Traceback` y el código de salida es 4
