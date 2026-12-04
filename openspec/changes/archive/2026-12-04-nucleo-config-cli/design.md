## Interfaz
- Entry point `zex` en pyproject.toml, paquete `src/zex/` (D-002, D-005). La CLI (argparse) solo formatea.
- `main(argv, entorno, plataforma, home, stdout, stderr) -> int` en `src/zex/cli.py`. Devuelve el código de salida; el entry point lo pasa a `sys.exit`.
- `directorios(plataforma, entorno, home) -> Directorios(config, datos)` en `src/zex/nucleo/rutas.py`. Con plataforma `"win32"` aplica las reglas de Windows y devuelve PureWindowsPath; cualquier otra plataforma usa las reglas de Linux (XDG) y devuelve PurePosixPath.
- `cargar_config(ruta) -> dict` y `crear_config_defecto(ruta)` en `src/zex/nucleo/config.py`. `ConfigInvalida(ruta, linea, mensaje)` para TOML mal formado.
- `abrir_almacen(ruta_db)` en `src/zex/nucleo/almacen.py`: crea `zex.db` con `schema_version(version INTEGER)` y una fila con 1 si no existe.
- Formato de `zex config`: una línea `seccion.clave = valor`, cadenas entre comillas dobles, enteros sin comillas. Secreto literal: `****`. Clave `_env`: `"NOMBRE" (definida)` o `(no definida)`.
- Valores por defecto: `poliformat.ical_url = ""`, `correo.imap_host = ""`, `correo.imap_port = 993`, `correo.imap_user = ""`, `correo.imap_password_env = "ZEX_IMAP_PASSWORD"`. Las claves de modelos llegan con `nucleo-llm-hibrido`.
- Errores y avisos por stderr, resultado por stdout. Códigos: 0 correcto, 2 config inválida.

## Permisos y datos
- Sin conectores. Escribe solo `config.toml` en el directorio de configuración y `zex.db` en el de datos.
- Linux: directorios de configuración y datos con permisos 700, `config.toml` y `zex.db` con 600. Windows: permisos por defecto del perfil, sin comprobación (D-006).
- Ningún secreto en ficheros: se guarda el nombre de la variable (`<nombre>_env`). El valor de la variable nunca se imprime ni se guarda. Un secreto literal en el fichero solo se enmascara, no se borra.
- `config.toml` y `zex.db` se conservan hasta que la persona los borre. Ficheros en UTF-8 explícito.

## Orden de validación
1. `--version` se resuelve antes que nada, sin tocar disco.
2. Directorios de la plataforma. Si falta `config.toml`, se crea, se imprime la ruta y se salta al paso 4.
3. Lectura del TOML: si falla, código 2 y no se crea el almacén ni se toca el fichero.
4. Apertura o creación del almacén.
5. Salida de la config con avisos de secretos literales (no en la primera ejecución).

## Uso de LLM
No.

## Arnés de test
- `main` recibe entorno, plataforma y home inyectados: los tests usan `tmp_path` y dicts, sin leer el sistema ni usar subprocess. CA8 se prueba para Linux y Windows desde cualquier máquina.
- Windows se prueba solo con `directorios` (rutas puras). La creación real de ficheros usa rutas de `tmp_path`.
- Python 3.12 no expone `lineno` en `TOMLDecodeError`: la línea se extrae del mensaje.

## Decisiones
- D-002 Python con uv y pytest. D-005 lógica en el núcleo, CLI solo formatea. D-006 rutas por plataforma con pathlib y UTF-8.
- Se usa biblioteca estándar y no platformdirs: las reglas de CA8 son dos y así la plataforma se inyecta sin parches.

## Fuera de alcance
- Editar valores desde la CLI, LLM, conectores (iCal, IMAP) y `zex hoy`.
- Migraciones de esquema más allá de la versión 1.
- Llavero del sistema: solo variables de entorno.
