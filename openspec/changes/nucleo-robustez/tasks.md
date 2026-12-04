## 1. Proyecto
- [x] 1.1 ruff en el grupo dev de pyproject.toml y `[tool.ruff]` con `target-version = "py312"`, `line-length = 100` y reglas `E`, `F`, `I`; `uv run ruff check src` pasa (D-008: tests/ no se revisa)

## 2. Núcleo
- [x] 2.1 `aplicar_permisos(ruta, modo, plataforma)` en src/zex/nucleo/permisos.py, sin cambio de modo con `win32`
- [x] 2.2 `crear_config_defecto(ruta, plataforma)` y `abrir_almacen(ruta_db, plataforma)` usan `aplicar_permisos`; quitar `sys.platform` de src/zex/nucleo/
- [x] 2.3 `EntornoIncompleto(variables)` en src/zex/nucleo/rutas.py, lanzada por `directorios` con `win32` si falta o está vacía `APPDATA` o `LOCALAPPDATA`
- [x] 2.4 `ConfigIlegible(ruta, motivo)` en src/zex/nucleo/config.py; `cargar_config` lee bytes, distingue permiso denegado, otro error de E/S y UTF-8 no válido, sin modificar el fichero
- [x] 2.5 `formatear_config`: claves `_env` con valor no cadena muestran `(valor no válido: debe ser el nombre de una variable)` sin consultar el entorno ni recorrer tablas
- [x] 2.6 `formatear_config`: secretos directos de cualquier tipo salen como `****` con aviso, salvo `""`, que sale literal y sin aviso; tablas bajo clave de secreto en una línea
- [x] 2.7 `formatear_config`: listas que contienen una clave de secreto (con cualquier valor) o una `_env` no cadena, recorriendo tablas, subtablas y listas anidadas hasta el fondo, salen como `****`, con un AVISO por clave interna con los textos del design

## 3. CLI
- [x] 3.1 `main` resuelve `--version` y el uso incorrecto (código 2) antes de llamar a `directorios`, pasa la plataforma a config y almacén y traduce `EntornoIncompleto` a código 3 y `ConfigIlegible` a código 2 con los mensajes del design
- [x] 3.2 El error de TOML mal formado escribe `línea N` con el número extraído del parser, sin traceback
