APROBACION: APROBADA

Change: nucleo-robustez. Puerta: final. Primera revisión de esta puerta (no hay informe final anterior).

## COMPROBADO

1. Estado: ok. `node scripts/estado.mjs nucleo-robustez` da "petición SÍ, spec INTACTO por agente, tests INTACTO, evals NO_EXISTE, QA APROBADO (diff vigente), intentos en rojo 0/3". Sin LLM, así que no hay evals que exigir.
2. Informe del revisor: ok. docs/trabajo/qa-nucleo-robustez.md da APROBADO con 6/6 escenarios nuevos y sin hallazgos MEDIA. Los tres BAJA se pueden dejar para otro change: el diff contra el `main` local desactualizado (ver punto 3), el valor de una `_env` cadena que se imprime tal cual (riesgo que aceptan la spec y el design) y el fichero sin commit, que ya está commiteado (`git status --short` vacío). Los dos MEDIA de mi aprobación de la spec (booleano y fecha como secreto, `os.stat` en tests heredados en Windows) siguen abiertos para otro change.
3. Diff: ok. `git diff origin/main...HEAD --stat` da 18 ficheros: src/zex/cli.py, src/zex/nucleo/{almacen,config,permisos,rutas}.py, pyproject.toml, uv.lock, el test de aceptación, la carpeta del change, los informes de docs/trabajo/ y los sellos de docs/aprobaciones/. Ninguno en .claude/ ni scripts/. Contra el `main` local salen además .claude/, CLAUDE.md, docs/memoria/decisiones.md y scripts/esqueletos.mjs, pero vienen de los merges 49bf013 y 58e100f de los PR #6 y #7, que ya están en origin/main. El código sigue las tasks 1.1 a 3.2 y la interfaz de design.md. `aplicar_permisos` es el único sitio que llama a `os.chmod`. `sys.platform` solo aparece en src/zex/cli.py:65 (`principal`). `cargar_config` lee bytes y distingue permiso, E/S, UTF-8 y TOML en ese orden. `formatear_config` sigue el orden del design (`_env`, secreto, lista con problemas, literal). El grep de secretos en src solo da nombres de claves y textos de aviso. `node scripts/slop.mjs`: "SLOP: ninguno".
4. Tests: ok.
   - `uv run pytest tests/aceptacion/test_nucleo_robustez.py -q`: 6 passed in 0.04s
   - `uv run pytest -q`: 15 passed in 0.07s
   - `uv run ruff check src`: All checks passed!
5. Textos para la persona usuaria: ok. `ERROR: falta la variable de entorno <NOMBRE>`, `ERROR: <ruta>: no se puede leer: <motivo>` y los AVISO son cortos, dicen qué pasó y qué hacer, y no llevan emojis, exclamaciones ni caracteres prohibidos.

## HALLAZGOS

1. [BAJA] src/zex/cli.py:46. `ERROR: <ruta>: línea N: <mensaje>` reenvía el mensaje de `tomllib` en inglés en una CLI en español. Ya anotado en la puerta spec.
2. [BAJA] src/zex/nucleo/config.py:97-99. Una `_env` con valor cadena se imprime tal cual. Si alguien pega ahí el secreto en vez del nombre de la variable, sale por stdout. Lo permiten la spec y el design. Para un change futuro: validar que el valor parece un nombre de variable.
3. [BAJA] El `main` local va por detrás de origin/main. Quien fusione debe comparar contra origin/main.
4. [MEDIA, heredado de la puerta spec] tests/aceptacion/test_nucleo_config_cli.py:65-66 y :153-154 comprueban modos con `os.stat` y fallarán en una CI de Windows (D-006). Va en un change aparte porque esos tests están sellados.

## SIN VERIFICAR

- Solo se ejecutó en Linux. No hay CI de Windows, así que no se probó la rama de CA3 con monkeypatch de `PermissionError` ni CA5 en Windows real.
- La guardia bloqueó `node` con ruta absoluta en estado.mjs. Con ruta relativa funcionó.
