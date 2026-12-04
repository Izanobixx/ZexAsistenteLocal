## Interfaz
- Nuevo src/zex/nucleo/privacidad.py, reutilizable por cualquier conector (D-005): `dominio(url) -> str` (`urlsplit(url).hostname` en minúsculas, `""` si no hay o no se puede analizar), `enmascarar_url(valor) -> str` (`""` da `""`; cadena con esquema y dominio da `<esquema en minúsculas>://<dominio>/****`; cualquier otra cosa, `****`) y `es_clave_url(clave) -> bool` (`url` o terminada en `_url`, sin distinguir mayúsculas).
- `zex.uni.descarga.dominio` pasa a delegar en la del núcleo; se mantiene el nombre.
- `formatear_config` (src/zex/nucleo/config.py): orden por clave, `_env`, secreto, clave de URL, tabla, lista. La clave de URL se pinta con `enmascarar_url`, sin comillas y sin `AVISO`. `_problemas` marca una lista con una clave de URL de valor distinto de `""` a cualquier profundidad; esa lista sale `****` sin aviso propio.
- src/zex/uni/descarga.py: `descargar_https` deja de seguir redirecciones (opener con un `HTTPRedirectHandler` cuyo `redirect_request` devuelve `None`), así que una 3xx sale como `urllib.error.HTTPError` con sus cabeceras. La firma `descargar(url, timeout) -> bytes` no cambia.
- Nueva `descargar_siguiendo(url, descargar, timeout=20) -> bytes` en el mismo módulo: llama a `descargar`; ante `HTTPError` 301, 302, 303, 307 o 308 con `Location`, resuelve con `urljoin` y, si pasa las comprobaciones, vuelve a llamar. Si no, lanza `RedireccionRechazada(OSError)` con su `motivo`. `obtener_entregas` la usa en lugar de llamar a `descargar` directamente.
- `motivo_fallo` devuelve `exc.motivo` para `RedireccionRechazada`. Motivos: `el servidor intentó redirigir a una conexión sin cifrar`; `el servidor intentó redirigir a otro dominio: <dominio>`; `más de 3 redirecciones`. Van dentro de los mensajes `AVISO`/`ERROR` de fallo de descarga que ya existen.
- Una 3xx sin `Location` o con un destino que no se puede analizar sigue siendo un error HTTP (`HTTP <código>`).

## Permisos y datos
- Conector uni en lectura, sin cambios (D-001, D-004). Cada salto es un GET con el mismo timeout de 20 s.
- La URL configurada y las de destino solo viven en memoria durante la descarga; no se guardan en `zex.db`. De ellas solo sale el dominio.
- "Mismo dominio" es el `hostname` igual al de `poliformat.ical_url`, no al del salto anterior; el puerto no se compara.

## Orden de validación
- `zex config`: sin cambios; el enmascarado es solo de presentación.
- `zex entregas`: igual que en uni-entregas-ical; el paso 5 (descarga) incluye las redirecciones. Por cada redirección recibida: 1. ya se siguieron 3 (`más de 3 redirecciones`); 2. el destino no es https (`conexión sin cifrar`); 3. otro dominio. Lo primero que falla da el motivo.

## Uso de LLM
No.

## Arnés de test
- Igual que uni-entregas-ical: `main` en proceso con `tmp_path`, inyectando `descargar`, `ahora` y `zona`. Las redirecciones se simulan con un doble que lanza `urllib.error.HTTPError(url, 30x, msg, cabeceras, None)` con `Location` en un `email.message.Message`. Sin red real.
- `zex config` con `main` y un `config.toml` escrito en `tmp_path`, como en nucleo-config-cli.

## Decisiones
- D-001, D-004, D-005, D-006, D-007 y D-008.
- En nucleo, requisito ADDED "Enmascarar URLs con token" junto a "Enmascarar secretos literales", que no cambia: el texto ampliado pasaba del límite de longitud de `openspec validate --strict`. Los secretos van antes que las URL, así que `test_ca5` de test_nucleo_config_cli.py y `test_ca1` de test_nucleo_robustez.py siguen pasando sin cambios.
- MODIFIED en uni, "Entregas guardadas cuando falla la descarga": [CA7] copiado tal cual; `test_ca7` y `test_ca9` de test_uni_entregas_ical.py no cambian (sus dobles no lanzan 3xx).
- Supuesto: se enmascaran por nombre de clave (`url`, `*_url`), no por el contenido del valor.

## Fuera de alcance
- Guardar la URL en el llavero, rotar o validar el token, el hallazgo BAJA sobre el orden de apertura del almacén, enmascarar URLs en claves con otro nombre.
