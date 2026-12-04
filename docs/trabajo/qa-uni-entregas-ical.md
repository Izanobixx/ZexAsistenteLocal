VEREDICTO: APROBADO

## CRITERIOS
- [CA1] Sin ical_url se explica qué rellenar y no se descarga nada: test_ca1, ok
- [CA2] Una URL que no es https da error sin descargar: test_ca2, ok
- [CA3] Solo salen las entregas del horizonte, ordenadas por fecha: test_ca3, ok
- [CA4] Un evento con TZID se convierte a la zona local y uno de día completo sale sin hora: test_ca4, ok
- [CA5] Un evento sin asignatura sale con (sin asignatura): test_ca5, ok
- [CA6] Un feed sin entregas en el horizonte lo dice con el número de días: test_ca6, ok
- [CA7] Si falla la descarga se muestran las entregas guardadas: test_ca7, ok
- [CA8] Un feed no válido no toca las entregas guardadas: test_ca8, ok
- [CA9] Ningún mensaje de fallo contiene el token de la URL: test_ca9, ok
- nucleo [CA7] El almacén se crea una vez y se conserva: copiado tal cual de openspec/specs/nucleo/spec.md:70-72 (D-007); su test es test_ca7 de tests/aceptacion/test_nucleo_config_cli.py:137, ok

Títulos idénticos a los "#### Scenario:", sin PENDIENTE y sin tests de más. Cada test comprueba el THEN campo a campo: listas exactas de líneas (CA3, CA7), prefijos de línea y orden (CA4), texto exacto (CA6), códigos de salida, ausencia de Traceback, `descarga.llamadas == []` como efecto que no debe ocurrir (CA1, CA2), contenido de `entregas` y `estado` antes y después (CA8), `schema_version == [(2,)]` y fila de prueba intacta (CA3). Ninguno puede pasar sin el comportamiento: todos dependen de la salida de `main` con dobles inyectados.

## EVALS
No aplica: design.md, "Uso de LLM: No". No existe evals/uni-entregas-ical.jsonl.

## SEGURIDAD Y PRIVACIDAD
1. Permisos mínimos: el grep de escritura solo devuelve `action="store_true"` (src/zex/cli.py:117), que no es una acción. El conector uni hace un GET con urllib (src/zex/uni/descarga.py:10-12), como autoriza design.md. Las únicas escrituras son en zex.db local (entregas y estado), autorizadas en "Permisos y datos". Ver hallazgo 2 sobre redirecciones.
2. Nada se envía solo: el change no envía, borra ni publica nada fuera del almacén local.
3. Secretos: el grep solo da nombres de claves y la lista de palabras de enmascarado (src/zex/nucleo/config.py) y valores de prueba ficticios en tests. git status no muestra .env, token*.json ni credentials*.json. La URL con token no se guarda en zex.db (src/zex/uni/entregas.py:23-36 solo guarda uid, inicio, dia_completo, asignatura, titulo y uni.ultima_descarga). Los mensajes de fallo solo usan `dominio(url)` y `motivo_fallo`, nunca `str(exc)` (src/zex/cli.py:81-99, src/zex/uni/descarga.py:20-27); `descargar_https` convierte HTTPException y ValueError en un OSError sin texto de URL. Ver hallazgo 1 sobre `zex config`.
4. Datos personales en logs: no hay logger. Los print de src/zex/cli.py interpolan ruta de config, dominio, motivo fijo, fecha de la última descarga y los campos de las entregas en stdout (lo pedido). Ninguno interpola la URL ni excepciones.
5. Inyección de prompt: no aplica, el change no usa LLM. El contenido del feed solo se muestra como texto.
6. Ejecución dinámica: grep vacío.
7. Almacenamiento local: zex.db en el directorio de datos de la plataforma, 600 al crearse (src/zex/nucleo/almacen.py), tablas `entregas` y `estado` como dice design.md, sustitución completa en una transacción (src/zex/uni/entregas.py:23-36) y retención hasta la siguiente descarga válida. `*.db` está en .gitignore:15.
8. Scraping y sesión: no hay scraping ni sesión; el token va en la URL de config.toml, que se crea con 600. Una sola petición por ejecución, timeout 20 s.
9. Dependencias: pip-audit sin vulnerabilidades conocidas sobre el venv del proyecto. `icalendar` y `tzdata` los pide la task 1.1.

Sistema de agentes: estado.mjs da spec INTACTO y tests INTACTO; evals NO_EXISTE (no aplica). El diff no toca .claude/ ni scripts/.

## HALLAZGOS
1. src/zex/cli.py:163 (con src/zex/nucleo/config.py:74-75 y 125-126) [MEDIA] El requisito "La URL del feed no sale en los mensajes" de specs/uni/spec.md:59-60 dice que el sistema MUST NOT escribir por stdout ni stderr la URL del feed. `zex config` sigue imprimiendo `poliformat.ical_url = "<URL completa con token>"`, porque `ical_url` no contiene ninguna palabra de PALABRAS_SECRETO. design.md lo deja fuera de alcance ("Enmascarar ical_url en zex config") y CA9 solo prueba `zex entregas`, así que no rompe ningún test, pero el requisito tal como está escrito no se cumple y el token queda a la vista en pantalla y en el historial de la terminal.
2. src/zex/uni/descarga.py:11 [MEDIA] `urllib.request.urlopen` sigue redirecciones automáticamente, incluidas las de https a http. La validación de CA2 exige https en la URL configurada, pero un 30x del servidor (o de un intermediario en una red cautiva) lleva la petición a http sin aviso, y si el destino repite la ruta, el token viaja en claro. design.md habla de "un GET al feed y nada más"; con redirecciones pueden ser varios GET a otros destinos. Ningún test lo cubre.
3. src/zex/cli.py:77 [BAJA] El almacén se abre (y se crea y migra a 2 si no existía) antes de la descarga, mientras que el "Orden de validación" de design.md pone el almacén en el paso 7, después de descarga (5) y lectura (6). Efecto visible: en CA7 y CA8, en el directorio sin almacén, se crea un zex.db vacío de versión 2 aunque la ejecución termina con 4. La spec de nucleo no lo prohíbe y los tests pasan.

## EVIDENCIA
- `uv run pytest tests/aceptacion/test_uni_entregas_ical.py -q`: 9 passed in 0.13s
- `uv run pytest -q`: 24 passed in 0.19s
- `uv run pytest tests/aceptacion/test_nucleo_config_cli.py -q -k ca7`: 1 passed, 8 deselected in 0.08s
- `uv run ruff check src`: All checks passed!
- `node scripts/estado.mjs uni-entregas-ical`: change uni-entregas-ical: petición SÍ, spec INTACTO por agente, tests INTACTO, evals NO_EXISTE, QA SIN_VEREDICTO, intentos en rojo 0/3
- `uvx pip-audit`: No known vulnerabilities found
- `uvx pip-audit --path .venv/lib/python3.12/site-packages`: No known vulnerabilities found (zex se salta por no estar en PyPI)
- `node scripts/slop.mjs`: SLOP: ninguno
- `grep -rnE 'send|delete|move|mark_as|store|smtp|\.post\(|\.put\(' src`: src/zex/cli.py:117 (store_true de argparse)
- `grep -rniE 'password|passwd|secret|api[_-]?key|token|bearer' src tests`: solo src/zex/nucleo/config.py (nombres y enmascarado) y valores ficticios de tests
- `grep -rnE 'log(ger)?\.(debug|info|warning|error)|print\(' src`: 13 print en src/zex/cli.py, revisados uno a uno
- `grep -rnE 'eval\(|exec\(|subprocess|os\.system|pickle\.loads' src`: sin resultados
- `grep -rnE '"/|/"|os\.path|\.local|\.config|/home|/tmp' src/zex/uni src/zex/cli.py src/zex/nucleo/almacen.py`: solo `"https://"` y `Path(...) / "config.toml"`; rutas con pathlib (D-006)
- `git status --short`: ?? docs/trabajo/aprobacion-uni-entregas-ical-spec.md
- `git diff main...HEAD --name-only`: openspec del change, docs/aprobaciones, docs/peticiones, docs/trabajo/impl, pyproject.toml, uv.lock, src/zex/cli.py, src/zex/nucleo/almacen.py, src/zex/uni/*, tests/aceptacion/test_uni_entregas_ical.py

## SIN VERIFICAR
- `git -C <ruta> diff main...HEAD --stat` y `uv run --with pip-audit pip-audit`: bloqueados por la guardia. Se repitieron con `git diff` sin -C y con `uvx pip-audit --path` sobre el venv.
- Comportamiento con `zona=None` (zona del sistema) y en Windows: los tests siempre inyectan ZoneInfo y solo se ejecutan en Linux. En Windows, `datetime.astimezone()` sobre una hora sin zona anterior a 1970 lanza OSError; en `leer_feed` (src/zex/uni/ical.py:37-38 vía `_inicio`) ese OSError no se captura como fecha no válida y llegaría a `obtener_entregas` como "sin conexión". No se ha podido probar.
- `descargar_https` contra una red real: sin red en la revisión, y el diseño prohíbe red en tests.
