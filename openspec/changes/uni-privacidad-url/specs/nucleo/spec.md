## ADDED Requirements

### Requirement: Enmascarar URLs con token
El sistema MUST mostrar sin aviso cada clave de URL (nombre `url` o terminado en `_url`, sin distinguir mayúsculas, que no es `_env` ni secreto) como `<esquema>://<dominio>/****`, en minúsculas y sin puerto, usuario, ruta, consulta ni fragmento. `""` sale tal cual. Un valor que no es una cadena o no tiene esquema y dominio sale `****`, igual que una lista con una clave de URL no vacía a cualquier profundidad.

#### Scenario: [CA1] Una URL con token sale solo con esquema y dominio
- **WHEN** `config.toml` tiene `poliformat.ical_url = "https://poliformat.upv.es/access/calendar/opaq/tok-SECRETO-123/main.ics?k=v"` y `[otros]` con `feed_url = "HTTPS://Feeds.Ejemplo.es:8443/u/tok-OTRO-9"`, y se ejecuta `zex config`
- **THEN** stdout contiene las líneas completas `poliformat.ical_url = https://poliformat.upv.es/****` y `otros.feed_url = https://feeds.ejemplo.es/****`, ni stdout ni stderr contienen `tok-SECRETO-123`, `/access/calendar`, `opaq`, `main.ics`, `k=v`, `tok-OTRO-9` ni `8443`, stderr no tiene ninguna línea que empiece por `AVISO` y el código de salida es 0

#### Scenario: [CA2] Una URL vacía sale como cadena vacía
- **WHEN** `config.toml` tiene `[poliformat]` con `ical_url = ""` y se ejecuta `zex config`
- **THEN** stdout contiene la línea completa `poliformat.ical_url = ""`, stderr no tiene ninguna línea que empiece por `AVISO` y el código de salida es 0
