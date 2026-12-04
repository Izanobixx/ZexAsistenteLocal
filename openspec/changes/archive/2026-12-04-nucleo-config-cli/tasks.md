## 1. Proyecto
- [x] 1.1 pyproject.toml con paquete `zex` en src/zex/, Python 3.12+, entry point `zex = zex.cli:principal` y pytest como dependencia de desarrollo
- [x] 1.2 `src/zex/__init__.py` con la versión leída de los metadatos del paquete

## 2. Núcleo
- [x] 2.1 `directorios(plataforma, entorno, home)` en src/zex/nucleo/rutas.py, con rutas puras para Linux y Windows
- [x] 2.2 Valores por defecto y `crear_config_defecto(ruta)` en src/zex/nucleo/config.py: crea el directorio de config (700 en Linux), escribe en UTF-8 y aplica 600 al fichero solo en Linux
- [x] 2.3 `cargar_config(ruta)` con `ConfigInvalida(ruta, linea, mensaje)` sin modificar el fichero
- [x] 2.4 Formateo de la config en src/zex/nucleo/config.py: líneas `seccion.clave = valor`, máscara de secretos literales, estado `definida`/`no definida` y lista de avisos
- [x] 2.5 `abrir_almacen(ruta_db)` en src/zex/nucleo/almacen.py con `schema_version`, idempotente; en Linux crea el directorio de datos con permisos 700 y `zex.db` con 600

## 3. CLI
- [x] 3.1 `main(argv, entorno, plataforma, home, stdout, stderr)` en src/zex/cli.py con `--version`, subcomando `config` y códigos de salida 0 y 2
- [x] 3.2 `principal()` que inyecta `os.environ`, `sys.platform`, `Path.home()` y los flujos reales, y llama a `main`