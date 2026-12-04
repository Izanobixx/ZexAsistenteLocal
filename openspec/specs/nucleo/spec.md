# nucleo Specification

## Purpose

TBD - created by archiving change nucleo-config-cli. Update Purpose after archive.

## Requirements

### Requirement: Versión de la CLI
El sistema MUST imprimir `zex <versión>` y terminar con código 0 al ejecutar `zex --version`, sin leer ni crear configuración ni almacén.

#### Scenario: [CA1] zex --version imprime la versión
- **WHEN** se ejecuta `zex --version` con directorios de configuración y datos vacíos
- **THEN** la salida es `zex ` seguida de la versión del paquete, el código de salida es 0 y los directorios siguen vacíos

### Requirement: Creación de la configuración por defecto
El sistema MUST crear `config.toml` con los valores por defecto en el directorio de configuración de la plataforma cuando no existe, imprimir la ruta creada y terminar con código 0. En Linux los directorios de configuración y datos MUST tener permisos 700, y `config.toml` y `zex.db` MUST tener permisos 600.

#### Scenario: [CA2] Sin config.toml, zex config lo crea con los valores por defecto
- **WHEN** la plataforma es Linux, no existe `config.toml` y se ejecuta `zex config`
- **THEN** existe `config.toml` en el directorio de configuración con las claves por defecto del design, sus permisos son 600, el directorio de configuración tiene permisos 700, la salida contiene su ruta y el código de salida es 0

### Requirement: Mostrar la configuración
El sistema MUST mostrar, con `zex config` sobre un `config.toml` válido, cada clave con su valor en una línea `seccion.clave = valor` y terminar con código 0.

#### Scenario: [CA3] Un config.toml válido se muestra clave por clave
- **WHEN** existe un `config.toml` válido con `correo.imap_host = "imap.ejemplo.es"` y `correo.imap_port = 993` y se ejecuta `zex config`
- **THEN** la salida contiene las líneas `correo.imap_host = "imap.ejemplo.es"` y `correo.imap_port = 993`, una línea por cada clave del fichero, y el código de salida es 0

### Requirement: Error ante TOML mal formado
El sistema MUST indicar por stderr el fichero y la línea del error cuando `config.toml` no es TOML válido, terminar con código 2 y no modificar el fichero.

#### Scenario: [CA4] TOML mal formado da error con fichero y línea
- **WHEN** `config.toml` tiene un TOML mal formado en la línea 3 y se ejecuta `zex config`
- **THEN** stderr contiene la ruta de `config.toml` y el número de línea 3, el código de salida es 2 y el contenido del fichero es byte a byte el original

### Requirement: Enmascarar secretos literales
El sistema MUST mostrar como `****` el valor de toda clave no terminada en `_env`, con valor literal no vacío y cuyo nombre contenga `password`, `token`, `secret` o `api_key`, y MUST avisar por stderr de que los secretos van en variables de entorno mediante la clave `<nombre>_env`. El valor literal nunca aparece en la salida.

#### Scenario: [CA5] Un secreto literal sale enmascarado y se avisa
- **WHEN** `config.toml` tiene `correo.imap_password = "hunter2"` y se ejecuta `zex config`
- **THEN** stdout contiene `correo.imap_password = ****`, ni stdout ni stderr contienen `hunter2`, stderr empieza por `AVISO` y menciona `variables de entorno` y `imap_password_env`, y el código de salida es 0

### Requirement: Estado de las variables de entorno de secretos
El sistema MUST mostrar, para cada clave terminada en `_env`, el nombre de la variable y si está `definida` (presente y no vacía en el entorno) o `no definida`, sin mostrar nunca su valor.

#### Scenario: [CA6] Se indica si la variable de entorno está definida sin mostrar su valor
- **WHEN** `config.toml` tiene `correo.imap_password_env = "ZEX_IMAP_PASSWORD"` y se ejecuta `zex config` primero con `ZEX_IMAP_PASSWORD=s3creto` en el entorno y luego sin ella
- **THEN** la primera salida contiene `correo.imap_password_env = "ZEX_IMAP_PASSWORD" (definida)` y la segunda `(no definida)`, y `s3creto` no aparece en ninguna salida

### Requirement: Almacén SQLite con versión de esquema
El sistema MUST crear `zex.db` en el directorio de datos de la plataforma con una tabla `schema_version` (una fila, versión 1) al ejecutar cualquier subcomando que termine con código 0 cuando no existe, y MUST conservar el fichero y sus datos en ejecuciones posteriores.

#### Scenario: [CA7] El almacén se crea una vez y se conserva
- **WHEN** no existe `zex.db` y se ejecuta `zex config` dos veces, insertando entre medias una fila en una tabla de prueba del almacén
- **THEN** tras la primera ejecución existe `zex.db` con `schema_version` con una fila de versión 1 y, en Linux, el directorio de datos tiene permisos 700 y `zex.db` tiene 600, y tras la segunda sigue habiendo una sola fila de versión 1 y la fila de prueba sigue presente

### Requirement: Directorios según la plataforma
El sistema MUST resolver el directorio de configuración y el de datos según la plataforma recibida y su entorno: en Linux `$XDG_CONFIG_HOME/zex` y `$XDG_DATA_HOME/zex`, o `~/.config/zex` y `~/.local/share/zex` si no están definidas; en Windows `%APPDATA%\zex` para configuración y `%LOCALAPPDATA%\zex` para datos.

#### Scenario: [CA8] Los directorios salen según la plataforma
- **WHEN** se resuelven los directorios para Linux con `XDG_CONFIG_HOME` y `XDG_DATA_HOME` definidas, para Linux sin ellas y con home `/home/ana`, y para Windows con `APPDATA=C:\Users\Ana\AppData\Roaming` y `LOCALAPPDATA=C:\Users\Ana\AppData\Local`
- **THEN** el resultado es `$XDG_CONFIG_HOME/zex` y `$XDG_DATA_HOME/zex`, `/home/ana/.config/zex` y `/home/ana/.local/share/zex`, y `C:\Users\Ana\AppData\Roaming\zex` y `C:\Users\Ana\AppData\Local\zex`, respectivamente

### Requirement: Rutas con espacios y caracteres no ASCII
El sistema MUST funcionar igual cuando la ruta del usuario contiene espacios o caracteres no ASCII, leyendo y escribiendo sus ficheros en UTF-8.

#### Scenario: [CA9] zex config funciona con una ruta con espacios y acentos
- **WHEN** el home, y con él los directorios de configuración y datos, está bajo una carpeta `José Pérez` y se ejecuta `zex config` con un `config.toml` que contiene un valor no ASCII
- **THEN** el código de salida es 0, la salida muestra ese valor intacto, se crea `zex.db` bajo esa ruta y, para Windows, los directorios resueltos con `C:\Users\José Pérez` en `APPDATA` y `LOCALAPPDATA` conservan la ruta sin alterar
