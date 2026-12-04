VEREDICTO: APROBADO

## CRITERIOS
Escenarios nuevos del change (D-007: los copiados "[CA4] TOML mal formado da error con fichero y línea", "[CA5] Un secreto literal sale enmascarado y se avisa", "[CA6] Se indica si la variable de entorno está definida sin mostrar su valor" y "[CA8] Los directorios salen según la plataforma" son idénticos, título y texto, a openspec/specs/nucleo/spec.md y su test está en tests/aceptacion/test_nucleo_config_cli.py, que pasa).

- [CA1] Un secreto que no es una cadena sale enmascarado y se avisa igual | test_nucleo_robustez.py::test_ca1 | ok
- [CA4] Una clave _env que no es una cadena se marca como no válida | test_nucleo_robustez.py::test_ca4 | ok
- [CA3] Un config.toml ilegible da error con la ruta y el motivo | test_nucleo_robustez.py::test_ca3 | ok
- [CA6] TOML mal formado da error con la ruta y el texto línea 3 | test_nucleo_robustez.py::test_ca6 | ok
- [CA2] En Windows sin APPDATA o LOCALAPPDATA se indica la variable y se sale con 3 | test_nucleo_robustez.py::test_ca2 | ok
- [CA5] Los permisos siguen a la plataforma inyectada | test_nucleo_robustez.py::test_ca5 | ok

6/6. Títulos idénticos al "#### Scenario:", sin PENDIENTE en tests/, sin tests sobrantes.

Calidad de los tests: cada test comprueba el THEN campo a campo con literales de la spec (no importa constantes de src/). CA1 comprueba las nueve líneas de stdout, la ausencia de líneas `llm.secret.` y `llm.cuentas.`, los nueve valores ausentes en stdout y stderr, exactamente nueve AVISO con `variables de entorno` y un aviso por par clave/`_env` (las subcadenas no se solapan entre pares, así que `== 1` es exacto), y la ausencia de `smtp_token_env`. CA4 cubre las cinco líneas no válidas, `correo.cuentas = ****`, los dos avisos y los ocho valores ausentes. CA3 cubre los tres motivos, la ruta, el código 2, los bytes originales y la ausencia de `zex.db`; el caso de permiso usa chmod 000 real (aquí sin root). CA6 y CA2 cubren todos los campos del THEN, incluido que tmp_path sigue vacío y que `main` no lanza (el arnés convierte cualquier excepción en fallo). CA5 registra los chmod con monkeypatch y compara el conjunto exacto con linux y la lista vacía con win32. Ninguno puede pasar sin el comportamiento.

## EVALS
No aplica: el change no usa LLM (design.md, "Uso de LLM: No") y no existe evals/nucleo-robustez.jsonl (estado.mjs: evals NO_EXISTE).

## SEGURIDAD Y PRIVACIDAD
1. Permisos mínimos: sin conectores. El grep de escritura solo da `src/zex/cli.py:20` (`action="store_true"` de argparse). Lo único que se escribe es `config.toml` y `zex.db`, como autoriza "Permisos y datos". ok
2. Nada se envía solo: no hay código de envío, red ni correo. ok
3. Secretos: el grep en src solo da nombres de claves (`imap_password_env = "ZEX_IMAP_PASSWORD"` en DEFECTO, PALABRAS_SECRETO, textos de aviso). En tests, valores de prueba inventados (`hunter2`, `t0k3n-a`). git status no muestra .env, token*.json ni credentials*.json; .gitignore los cubre (líneas 13, 14, 18, 19). ok
4. Datos personales en logs: sin logging. Los print de cli.py:25, 35, 41, 46, 49, 57 y 59 interpolan versión, nombre de variable, ruta, línea y mensaje de tomllib (no incluye valores), motivo de lectura y avisos/líneas de formatear_config, que enmascaran secretos y `_env` no válidas a cualquier profundidad (config.py:79-125). El valor de una `_env` cadena se imprime porque es un nombre de variable (design lo autoriza; ver hallazgo 2). ok
5. Inyección de prompt: no aplica, sin LLM ni contenido externo.
6. Ejecución dinámica: grep vacío. ok
7. Almacenamiento local: mismos ficheros que nucleo-config-cli, en los directorios XDG/APPDATA del usuario, fuera del repo; permisos 700/600 vía aplicar_permisos (permisos.py:4-6), sin cambio con win32. Un config ilegible no se reescribe (cli.py:38-50 solo crea si no existe). ok
8. Scraping y sesión: no aplica.
9. Dependencias: pip-audit sobre el site-packages del proyecto sin vulnerabilidades. Dependencia nueva ruff (dev), pedida por la task 1.1. ok

Plataformas (D-006): sin `sys.platform` en src/zex/nucleo/ (solo cli.py:65, en `principal`, como pide el design). Rutas con PurePosixPath/PureWindowsPath/Path, sin "/" concatenado en cadenas, sin os.system. ok

Sin slop: `node scripts/slop.mjs` limpio. Los textos nuevos de la CLI (`ERROR: falta la variable de entorno ...`, `ERROR: <ruta>: no se puede leer: <motivo>`, avisos) son cortos y dicen qué pasó y qué hacer. ok

## HALLAZGOS
1. git diff main...HEAD: [BAJA] el diff contra la rama main local incluye .claude/agents/aprobador.md, .claude/agents/revisor.md, .claude/skills/spec-asistente/SKILL.md, .claude/skills/tests-aceptacion/SKILL.md, CLAUDE.md, docs/memoria/decisiones.md y scripts/esqueletos.mjs. Vienen de los merges de main ya fusionados en origin (PR #6 y #7, commits 49bf013 y 58e100f); `git diff origin/main...HEAD` no los muestra. El `main` local está desactualizado: quien fusione debe comparar contra origin/main.
2. src/zex/nucleo/config.py:97-99: [BAJA] una clave `_env` con valor cadena se imprime tal cual con su estado. Si alguien pega el secreto en `imap_password_env` en lugar del nombre de la variable, sale por stdout. Es lo que fijan la spec y el design (riesgo aceptado); se anota para un change futuro (por ejemplo, validar que el valor parece un nombre de variable).
3. docs/trabajo/aprobacion-nucleo-robustez-spec.md: [BAJA] modificado en el árbol de trabajo sin commit (git status). No es código del change, pero queda fuera del hash del diff.

## EVIDENCIA
- `uv run pytest tests/aceptacion/test_nucleo_robustez.py -q`: 6 passed in 0.06s
- `uv run pytest -q`: 15 passed in 0.07s
- `uv run ruff check src`: All checks passed!
- `node scripts/estado.mjs nucleo-robustez`: change nucleo-robustez: petición SÍ, spec INTACTO por agente, tests INTACTO, evals NO_EXISTE, QA SIN_VEREDICTO, intentos en rojo 0/3
- `uvx pip-audit`: No known vulnerabilities found
- `uvx pip-audit --path .venv/lib/python3.12/site-packages`: No known vulnerabilities found (zex 0.1.0 omitido: no está en PyPI)
- `node scripts/slop.mjs`: SLOP: ninguno
- `grep -rnE 'send|delete|move|mark_as|store|smtp|\.post\(|\.put\(' src`: src/zex/cli.py:20: parser.add_argument("--version", action="store_true")
- `grep -rnE 'eval\(|exec\(|subprocess|os\.system|pickle\.loads' src`: sin resultados
- `grep -rnE 'sys\.platform|"/"|/home|~/' src`: src/zex/cli.py:65 (solo en principal)
- `git status`: modified: docs/trabajo/aprobacion-nucleo-robustez-spec.md (sin otros cambios)
- `git diff origin/main...HEAD --stat`: 16 ficheros, ninguno en .claude/ ni scripts/

## SIN VERIFICAR
- `git -C <ruta> diff` y `git -C <ruta> status` los bloqueó la guardia; se ejecutaron sin -C desde el directorio del proyecto.
- CA5 dice que el resultado es el mismo en Linux y en Windows; solo se ejecutó en Linux. Tampoco se pudo probar la rama de CA3 que usa monkeypatch de PermissionError (solo se usa en Windows o como root).
- Sin mypy ni otro comprobador de tipos configurado.
