## Interfaz
- `directorios(plataforma, entorno, home)` en `src/zex/nucleo/rutas.py` lanza `EntornoIncompleto(variables)` con `win32` si falta o está vacía `APPDATA` o `LOCALAPPDATA`. `variables` lista las que faltan, en ese orden.
- `aplicar_permisos(ruta, modo, plataforma)` en `src/zex/nucleo/permisos.py`: llama a `os.chmod` salvo con `win32`. Es el único sitio del núcleo que cambia modos.
- `crear_config_defecto(ruta, plataforma)` y `abrir_almacen(ruta_db, plataforma)` reciben la plataforma y usan `aplicar_permisos`. Nada de `sys.platform` en `src/zex/nucleo/`; solo `principal()` lo lee.
- `cargar_config(ruta)` lee con `Path.read_bytes`, decodifica UTF-8 y lanza `ConfigIlegible(ruta, motivo)` o `ConfigInvalida(ruta, linea, mensaje)`. Con un `OSError` que no es `PermissionError`, el motivo es su `strerror` (o `str(e)` si no lo tiene).
- `formatear_config` decide por este orden: clave `_env` (cadena: estado; otro tipo: no válido, sin recorrerla), clave de secreto (`""`: literal y sin aviso; otro valor: `****`, sin recorrerla), lista que contiene, recorriendo tablas, subtablas y listas anidadas hasta el fondo, una clave de secreto (con cualquier valor, también `""`) o una `_env` no cadena (`****`), resto literal. Una lista sin nada de eso sale en literal, con sus `_env` cadena sin estado: el estado solo se calcula fuera de listas.
- Avisos: secreto directo `AVISO: <clave> es un secreto literal. Los secretos van en variables de entorno: usa <corta>_env con el nombre de la variable.` (como ahora). Dentro de una lista, una línea por clave interna: `AVISO: <lista> contiene el secreto literal <corta>. Los secretos van en variables de entorno: usa <corta>_env con el nombre de la variable.` o `AVISO: <lista> contiene <corta> con un valor no válido: debe ser el nombre de una variable.`
- Errores por stderr: `ERROR: <ruta>: línea N: <mensaje>`, `ERROR: <ruta>: no se puede leer: <motivo>`, `ERROR: falta la variable de entorno <NOMBRE>`. Códigos de salida de `main`: 0 correcto, 2 configuración inválida o ilegible y uso incorrecto de la CLI (como hasta ahora, antes de mirar el entorno), 3 entorno incompleto.
- ruff en el grupo dev de pyproject.toml, con `[tool.ruff]` mínimo: `target-version = "py312"`, `line-length = 100`, reglas `E`, `F` e `I`. Se exige solo sobre src/ (D-008); tests/ no se revisa.

## Permisos y datos
- Sin conectores. Mismos ficheros que `nucleo-config-cli`: `config.toml` y `zex.db`, permisos 700 y 600 fuera de Windows.
- Ningún valor de una clave de secreto ni de una clave `_env` no válida sale por stdout ni stderr, tampoco dentro de listas, a cualquier profundidad. La única excepción es un secreto directo con valor `""`, que no contiene nada. Un fichero ilegible no se toca ni se reescribe con los valores por defecto.

## Orden de validación
1. Argumentos, sin tocar disco ni entorno: `--version` sale con 0; sin subcomando o con argumentos no válidos, código 2.
2. Directorios: si falta entorno en Windows, código 3 y nada creado.
3. Si falta `config.toml`, se crea con permisos según la plataforma y se salta al paso 5.
4. Lectura: permiso, luego otro error de E/S, luego UTF-8, luego TOML. Cualquiera da código 2, sin crear el almacén.
5. Almacén. 6. Salida con avisos.

## Uso de LLM
No.

## Arnés de test
- Todo en proceso con `main` y `tmp_path`, sin subprocess ni red. CA2 se prueba desde cualquier máquina inyectando `win32`, con home y variable presente dentro de `tmp_path`.
- CA3: sin permiso, `chmod 000` real en POSIX sin root; en Windows o como root, monkeypatch de `pathlib.Path.read_bytes` que lanza `PermissionError`. Otro error, monkeypatch que lanza `OSError(errno.EIO, "fallo de E/S simulado")`.
- CA5 llama a `crear_config_defecto` y `abrir_almacen` y registra los cambios de modo con monkeypatch de `os.chmod`.

## Requisitos modificados y tests anteriores
- MODIFIED, como pide la petición: "Enmascarar secretos literales" (CA1), "Error ante TOML mal formado" (CA3, CA6), "Directorios según la plataforma" (CA2) y "Estado de las variables de entorno de secretos" (CA4), que se acota a valores cadena para no chocar con CA4. ADDED: "Permisos según la plataforma recibida" (CA5).
- Escenarios copiados (D-007): "[CA4] TOML mal formado da error con fichero y línea", "[CA5] Un secreto literal sale enmascarado y se avisa", "[CA6] Se indica si la variable de entorno está definida sin mostrar su valor" y "[CA8] Los directorios salen según la plataforma" van con su título exacto y no generan test nuevo. Los escenarios nuevos son CA1 a CA6 de la petición; cobertura y trazabilidad se cuentan solo con ellos.
- Tests afectados en tests/aceptacion/test_nucleo_config_cli.py: `test_ca4`, `test_ca5`, `test_ca6` y `test_ca8`. No cambian y siguen pasando. `test_ca2` y `test_ca7` pasan por `main`, que ya reenvía la plataforma.

## Decisiones
- D-005 núcleo sin interfaz; D-006 multiplataforma, permisos detrás de una interfaz por plataforma. La falta de `APPDATA` es un error y no una degradación: sin directorio no hay dónde guardar nada. D-007 para los escenarios copiados en los MODIFIED. D-008 lint solo sobre src/.
- Sin respuesta en modo autónomo, se elige lo conservador: dentro de una lista se enmascara cualquier clave de secreto, también con `""`, para no añadir una excepción sin test; el uso incorrecto mantiene el 2 y va antes que el entorno, como en el código actual.

## Fuera de alcance
- Editar la config desde la CLI, validar el contenido de las claves, llavero del sistema y fallos al escribir `config.toml` o `zex.db` (disco lleno, directorio sin permiso de escritura).
