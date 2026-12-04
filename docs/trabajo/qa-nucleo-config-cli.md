VEREDICTO: APROBADO

## CRITERIOS
- [CA1] zex --version imprime la versión: test_ca1, ok
- [CA2] Sin config.toml, zex config lo crea con los valores por defecto: test_ca2, ok
- [CA3] Un config.toml válido se muestra clave por clave: test_ca3, ok
- [CA4] TOML mal formado da error con fichero y línea: test_ca4, ok
- [CA5] Un secreto literal sale enmascarado y se avisa: test_ca5, ok
- [CA6] Se indica si la variable de entorno está definida sin mostrar su valor: test_ca6, ok
- [CA7] El almacén se crea una vez y se conserva: test_ca7, ok
- [CA8] Los directorios salen según la plataforma: test_ca8, ok
- [CA9] zex config funciona con una ruta con espacios y acentos: test_ca9, ok

9 escenarios, 9 tests con título idéntico, ninguno PENDIENTE, ninguno sobrante. Los asserts comprueban campo a campo (códigos, líneas exactas, permisos, filas de SQLite, bytes del fichero, ausencia de secretos).

## EVALS
no aplica (design.md: "Uso de LLM: No"; no existe evals/nucleo-config-cli.jsonl).

## SEGURIDAD Y PRIVACIDAD
1. Permisos mínimos: sin conectores. El grep de escritura (send, delete, move, store, smtp, post, put) solo da `store_true` de argparse en src/zex/cli.py:19. Solo se escriben config.toml y zex.db, como autoriza design.md.
2. Nada se envía solo: no hay envío ni correo en el código.
3. Secretos: el grep solo da nombres de clave y la lista PALABRAS_SECRETO (src/zex/nucleo/config.py:15,18,73,77). No hay valores. git status no muestra .env ni token*.json.
4. Datos personales en logs: no hay logging. Los print de src/zex/cli.py (24,35,40,48,50) interpolan versión, ruta, línea y mensaje de TOMLDecodeError (sin contenido del fichero) y la config con secretos enmascarados. Con la salvedad del hallazgo 1.
5. Inyección de prompt: no aplica, sin LLM.
6. Ejecución dinámica: el grep de eval/exec/subprocess/os.system/pickle.loads está vacío.
7. Almacenamiento local: zex.db y config.toml en el directorio de datos y de configuración del usuario, fuera del repo, con 700/600 en Linux y comprobado en CA2 y CA7. Coincide con design.md.
8. Scraping y sesión: no aplica.
9. Dependencias: `uvx pip-audit` sin vulnerabilidades. Sin dependencias de runtime; pytest solo en dev (lo pide la task 1.1). El diff no toca .claude/ ni scripts/.

## HALLAZGOS
1. src/zex/nucleo/config.py:70-75 [MEDIA]: el enmascarado exige `isinstance(valor, str)`. Una clave con nombre de secreto y valor no cadena (por ejemplo `api_key = 12345` o una lista) se imprime en claro. La spec dice "valor literal no vacío", sin limitar a cadenas, y design.md promete que el valor del secreto no se muestra. Sin test que lo cubra.
2. src/zex/nucleo/rutas.py:13-14 [BAJA]: en Windows, `entorno["APPDATA"]` y `entorno["LOCALAPPDATA"]` lanzan KeyError si faltan. Un fallo con traceback en vez de un mensaje.
3. src/zex/cli.py:37-41 y src/zex/nucleo/config.py:40 [BAJA]: solo se capturan TOMLDecodeError. Un config.toml ilegible o no UTF-8 (OSError, UnicodeDecodeError) acaba en traceback con la ruta, sin código de salida definido por design.md.
4. src/zex/nucleo/config.py:33 y src/zex/nucleo/almacen.py:11,18 [BAJA]: usan `sys.platform` real, no la plataforma inyectada en `main`. Con plataforma inyectada distinta de la real el comportamiento de permisos divergiría. Hoy no afecta a ningún test.
5. src/zex/nucleo/config.py:63-68 [BAJA]: `entorno.get(valor)` con un valor `_env` no hashable (lista o tabla) lanza TypeError.
6. Alcance [BAJA]: tests/aceptacion/test_nucleo_config_cli.py, docs/aprobaciones/...json y el cambio de tasks.md siguen sin commit (git status). El hash de `git diff main...HEAD` no los cubre hasta que se confirmen.
7. tests/aceptacion/test_nucleo_config_cli.py:99 [BAJA]: CA4 busca `\b3\b` en stderr sin la ruta; es una comprobación laxa del número de línea (acertaría con cualquier 3 en el mensaje, como una columna 3).

## EVIDENCIA
- `uv run pytest tests/aceptacion/test_nucleo_config_cli.py -q`: 9 passed in 0.11s
- `uv run pytest -q`: 9 passed in 0.09s
- `uv run ruff check`: error: Failed to spawn: ruff (no instalado ni configurado en pyproject.toml)
- `uvx pip-audit`: No known vulnerabilities found
- `node scripts/estado.mjs nucleo-config-cli`: petición SÍ, spec INTACTO, tests INTACTO, evals NO_EXISTE, QA SIN_VEREDICTO, intentos en rojo 0/3
- `node scripts/slop.mjs`: SLOP: ninguno
- greps de seguridad: resultados como en la sección anterior

## SIN VERIFICAR
- Lint y tipos: ruff no está disponible y no hay configuración de lint ni mypy en pyproject.toml.
- Comportamiento real en Windows: solo se probó la resolución de rutas puras (CA8, CA9); la creación de ficheros y los permisos en Windows no se ejecutaron.
- Salida con caracteres no ASCII en una consola Windows real (codificación de stdout): no comprobable aquí.
