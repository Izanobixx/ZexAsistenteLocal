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
El sistema MUST, cuando `config.toml` existe pero no se puede leer o no es TOML válido, escribir por stderr la ruta del fichero y el motivo, terminar con código 2 sin traceback, no crear el almacén y no modificar el fichero. Motivos: `no está en UTF-8` si los bytes no son UTF-8 válido; `sin permiso de lectura` si el sistema deniega la lectura; el texto del error del sistema para cualquier otro error de lectura; y, para TOML mal formado, el texto `línea N` con la línea del error.

#### Scenario: [CA4] TOML mal formado da error con fichero y línea
- **WHEN** `config.toml` tiene un TOML mal formado en la línea 3 y se ejecuta `zex config`
- **THEN** stderr contiene la ruta de `config.toml` y el número de línea 3, el código de salida es 2 y el contenido del fichero es byte a byte el original

#### Scenario: [CA3] Un config.toml ilegible da error con la ruta y el motivo
- **WHEN** se ejecuta `zex config` tres veces: con un `config.toml` que contiene los bytes `0xFF 0xFE` (no UTF-8), con un `config.toml` válido cuya lectura se deniega por permisos, y con un `config.toml` válido cuya lectura falla con un error del sistema que no es de permisos y cuyo texto es `fallo de E/S simulado`
- **THEN** stderr contiene la ruta de `config.toml` y, respectivamente, `no está en UTF-8`, `sin permiso de lectura` y `fallo de E/S simulado`; en las tres stderr no contiene `Traceback`, el código de salida es 2, el contenido del fichero es byte a byte el original y no existe `zex.db`

#### Scenario: [CA6] TOML mal formado da error con la ruta y el texto línea 3
- **WHEN** `config.toml` está en UTF-8 y tiene un TOML mal formado en la línea 3 (las líneas 1 y 2 son válidas) y se ejecuta `zex config`
- **THEN** stderr contiene la ruta de `config.toml` y el texto exacto `línea 3`, stderr no contiene `Traceback`, el código de salida es 2, el contenido del fichero es byte a byte el original y no existe `zex.db`

### Requirement: Enmascarar secretos literales
El sistema MUST mostrar como `****` el valor de toda clave no terminada en `_env` cuyo nombre contenga `password`, `token`, `secret` o `api_key`, sea del tipo que sea, con un `AVISO` por clave que remite a `<nombre>_env`; el valor `""` sale tal cual y sin aviso. Una lista con una clave de secreto a cualquier profundidad, sea cual sea su valor, MUST salir como `****`, con un `AVISO` por clave interna. Ningún valor de secreto sale por stdout ni stderr.

#### Scenario: [CA5] Un secreto literal sale enmascarado y se avisa
- **WHEN** `config.toml` tiene `correo.imap_password = "hunter2"` y se ejecuta `zex config`
- **THEN** stdout contiene `correo.imap_password = ****`, ni stdout ni stderr contienen `hunter2`, stderr empieza por `AVISO` y menciona `variables de entorno` y `imap_password_env`, y el código de salida es 0

#### Scenario: [CA1] Un secreto que no es una cadena sale enmascarado y se avisa igual
- **WHEN** `config.toml` tiene `correo.imap_password = "hunter2"`, `correo.smtp_password = 2718.2818`, `correo.smtp_token = ""`, `llm.api_key = 7319024`, `llm.token = ["t0k3n-a", "t0k3n-b"]`, `llm.lotes = [[{ api_key = "k3y-lote" }]]`, `llm.vacios = [{ secret = "" }]`, `[llm.secret]` con `valor = "s3cr3t0"`, `[[llm.cuentas]]` con `usuario = "ana"` y `password = 55443322`, y la subtabla `[llm.cuentas.auth]` de ese elemento con `token = "t0k3n-auth"`, y se ejecuta `zex config`
- **THEN** stdout contiene las líneas `correo.imap_password = ****`, `correo.smtp_password = ****`, `correo.smtp_token = ""`, `llm.api_key = ****`, `llm.token = ****`, `llm.lotes = ****`, `llm.vacios = ****`, `llm.secret = ****` y `llm.cuentas = ****`, no contiene ninguna línea que empiece por `llm.secret.` ni por `llm.cuentas.`, ni stdout ni stderr contienen `hunter2`, `2718.2818`, `7319024`, `t0k3n-a`, `t0k3n-b`, `k3y-lote`, `s3cr3t0`, `55443322` ni `t0k3n-auth`, stderr tiene exactamente nueve líneas que empiezan por `AVISO`, todas con `variables de entorno`: cinco, una por secreto directo no vacío, que mencionan su clave completa y su `<corta>_env` (`correo.imap_password` con `imap_password_env`, `correo.smtp_password` con `smtp_password_env`, `llm.api_key` con `api_key_env`, `llm.token` con `token_env` y `llm.secret` con `secret_env`), una que menciona `llm.lotes` y `api_key_env`, una que menciona `llm.vacios` y `secret_env`, y dos que mencionan `llm.cuentas`, una con `password_env` y otra con `token_env`; ninguna línea de stderr menciona `smtp_token_env`, y el código de salida es 0

### Requirement: Estado de las variables de entorno de secretos
El sistema MUST mostrar, para cada clave `_env` con valor cadena que no está dentro de una lista, el nombre de la variable y si está `definida` (presente y no vacía en el entorno) o `no definida`, sin su valor. Con otro tipo MUST mostrar `seccion.clave = (valor no válido: debe ser el nombre de una variable)`. Una lista con una `_env` no cadena a cualquier profundidad MUST salir como `****`, con un `AVISO` por clave interna.

#### Scenario: [CA6] Se indica si la variable de entorno está definida sin mostrar su valor
- **WHEN** `config.toml` tiene `correo.imap_password_env = "ZEX_IMAP_PASSWORD"` y se ejecuta `zex config` primero con `ZEX_IMAP_PASSWORD=s3creto` en el entorno y luego sin ella
- **THEN** la primera salida contiene `correo.imap_password_env = "ZEX_IMAP_PASSWORD" (definida)` y la segunda `(no definida)`, y `s3creto` no aparece en ninguna salida

#### Scenario: [CA4] Una clave _env que no es una cadena se marca como no válida
- **WHEN** `config.toml` tiene `correo.imap_password_env = 987654`, `correo.token_env = true`, `llm.secret_env = 1979-05-27`, `llm.token_env = ["ZEX_A"]`, `[llm.api_key_env]` con `nombre = "ZEX_B"` y `[[correo.cuentas]]` con `usuario = "ana"` y `password_env = 4455667788` y la subtabla `[correo.cuentas.auth]` de ese elemento con `token_env = 31415926`, el entorno tiene `ZEX_A=zex-a-valor` y `ZEX_B=zex-b-valor`, y se ejecuta `zex config`
- **THEN** stdout contiene, como líneas completas, `correo.imap_password_env = (valor no válido: debe ser el nombre de una variable)`, lo mismo para `correo.token_env`, `llm.secret_env`, `llm.token_env` y `llm.api_key_env`, y `correo.cuentas = ****`, no contiene ninguna línea que empiece por `llm.api_key_env.` ni por `correo.cuentas.`, stderr tiene dos líneas que empiezan por `AVISO` y mencionan `correo.cuentas` y `debe ser el nombre de una variable`, una con `password_env` y otra con `token_env`, ni stdout ni stderr contienen `987654`, `1979-05-27`, `ZEX_A`, `ZEX_B`, `zex-a-valor`, `zex-b-valor`, `4455667788` ni `31415926`, y el código de salida es 0

### Requirement: Almacén SQLite con versión de esquema
El sistema MUST crear `zex.db` en el directorio de datos de la plataforma con una tabla `schema_version` (una fila, versión 1) al ejecutar cualquier subcomando que termine con código 0 cuando no existe, y MUST conservar el fichero y sus datos en ejecuciones posteriores. Un subcomando que necesita una versión posterior MUST migrar hasta ella en una transacción, con una sola fila en `schema_version` y sin tocar las tablas y filas que había, y MUST NOT bajar la versión.

#### Scenario: [CA7] El almacén se crea una vez y se conserva
- **WHEN** no existe `zex.db` y se ejecuta `zex config` dos veces, insertando entre medias una fila en una tabla de prueba del almacén
- **THEN** tras la primera ejecución existe `zex.db` con `schema_version` con una fila de versión 1 y, en Linux, el directorio de datos tiene permisos 700 y `zex.db` tiene 600, y tras la segunda sigue habiendo una sola fila de versión 1 y la fila de prueba sigue presente

### Requirement: Directorios según la plataforma
El sistema MUST resolver los directorios según la plataforma recibida: en Linux `$XDG_CONFIG_HOME/zex` y `$XDG_DATA_HOME/zex`, o `~/.config/zex` y `~/.local/share/zex` si no están definidas; en Windows `%APPDATA%\zex` y `%LOCALAPPDATA%\zex`. Si en Windows falta o está vacía alguna, MUST salir con código 3, sin traceback ni crear nada, con `ERROR: falta la variable de entorno <NOMBRE>` por variable. `zex --version` (0) y el uso incorrecto de la CLI (2) no las consultan.

#### Scenario: [CA8] Los directorios salen según la plataforma
- **WHEN** se resuelven los directorios para Linux con `XDG_CONFIG_HOME` y `XDG_DATA_HOME` definidas, para Linux sin ellas y con home `/home/ana`, y para Windows con `APPDATA=C:\Users\Ana\AppData\Roaming` y `LOCALAPPDATA=C:\Users\Ana\AppData\Local`
- **THEN** el resultado es `$XDG_CONFIG_HOME/zex` y `$XDG_DATA_HOME/zex`, `/home/ana/.config/zex` y `/home/ana/.local/share/zex`, y `C:\Users\Ana\AppData\Roaming\zex` y `C:\Users\Ana\AppData\Local\zex`, respectivamente

#### Scenario: [CA2] En Windows sin APPDATA o LOCALAPPDATA se indica la variable y se sale con 3
- **WHEN** la plataforma inyectada es `win32`, el home y la variable presente apuntan a rutas que no existen dentro del directorio temporal del test, y se ejecuta `zex config` tres veces: sin `APPDATA` (con `LOCALAPPDATA` definida), con `LOCALAPPDATA` vacía (con `APPDATA` definida), y sin ninguna de las dos; después se ejecutan, sin ninguna de las dos, `zex --version` y `zex` sin subcomando
- **THEN** stderr contiene, como línea completa, `ERROR: falta la variable de entorno APPDATA` en la primera ejecución, `ERROR: falta la variable de entorno LOCALAPPDATA` en la segunda y ambas en la tercera, sin línea para la variable presente, stderr no contiene `Traceback`, `main` devuelve 3 sin lanzar excepción en las tres, `zex --version` imprime `zex ` seguido de la versión del paquete y devuelve 0, `zex` sin subcomando devuelve 2 y su stderr no contiene `falta la variable de entorno`, y el directorio temporal del test sigue vacío

### Requirement: Rutas con espacios y caracteres no ASCII
El sistema MUST funcionar igual cuando la ruta del usuario contiene espacios o caracteres no ASCII, leyendo y escribiendo sus ficheros en UTF-8.

#### Scenario: [CA9] zex config funciona con una ruta con espacios y acentos
- **WHEN** el home, y con él los directorios de configuración y datos, está bajo una carpeta `José Pérez` y se ejecuta `zex config` con un `config.toml` que contiene un valor no ASCII
- **THEN** el código de salida es 0, la salida muestra ese valor intacto, se crea `zex.db` bajo esa ruta y, para Windows, los directorios resueltos con `C:\Users\José Pérez` en `APPDATA` y `LOCALAPPDATA` conservan la ruta sin alterar

### Requirement: Permisos según la plataforma recibida
El sistema MUST aplicar los permisos de ficheros según la plataforma que reciben las funciones del núcleo, nunca según la máquina en la que se ejecuta: con una plataforma distinta de Windows, modo 700 a los directorios de configuración y datos y 600 a `config.toml` y `zex.db`; con Windows (`win32`), ningún cambio de modo (D-006).

#### Scenario: [CA5] Los permisos siguen a la plataforma inyectada
- **WHEN** en la misma máquina se crean `config.toml` con `crear_config_defecto` y `zex.db` con `abrir_almacen` en directorios temporales nuevos, una vez con plataforma inyectada `linux` y otra con `win32`, registrando cada cambio de modo que se aplica
- **THEN** con `linux` se registran modo 700 para el directorio de configuración y el de datos y modo 600 para `config.toml` y `zex.db`, con `win32` no se registra ningún cambio de modo, y el resultado es el mismo se ejecute el test en Linux o en Windows

### Requirement: Enmascarar URLs con token
El sistema MUST mostrar sin aviso cada clave de URL (nombre `url` o terminado en `_url`, sin distinguir mayúsculas, que no es `_env` ni secreto) como `<esquema>://<dominio>/****`, en minúsculas y sin puerto, usuario, ruta, consulta ni fragmento. `""` sale tal cual. Un valor que no es una cadena o no tiene esquema y dominio sale `****`, igual que una lista con una clave de URL no vacía a cualquier profundidad.

#### Scenario: [CA1] Una URL con token sale solo con esquema y dominio
- **WHEN** `config.toml` tiene `poliformat.ical_url = "https://poliformat.upv.es/access/calendar/opaq/tok-SECRETO-123/main.ics?k=v"` y `[otros]` con `feed_url = "HTTPS://Feeds.Ejemplo.es:8443/u/tok-OTRO-9"`, y se ejecuta `zex config`
- **THEN** stdout contiene las líneas completas `poliformat.ical_url = https://poliformat.upv.es/****` y `otros.feed_url = https://feeds.ejemplo.es/****`, ni stdout ni stderr contienen `tok-SECRETO-123`, `/access/calendar`, `opaq`, `main.ics`, `k=v`, `tok-OTRO-9` ni `8443`, stderr no tiene ninguna línea que empiece por `AVISO` y el código de salida es 0

#### Scenario: [CA2] Una URL vacía sale como cadena vacía
- **WHEN** `config.toml` tiene `[poliformat]` con `ical_url = ""` y se ejecuta `zex config`
- **THEN** stdout contiene la línea completa `poliformat.ical_url = ""`, stderr no tiene ninguna línea que empiece por `AVISO` y el código de salida es 0

### Requirement: Contenido personal solo en el backend local
El sistema MUST enviar toda llamada marcada como personal al backend local (Ollama), con la nube disponible o no, y MUST NOT enviar nada de ella al backend de nube. Si Ollama no responde, MUST fallar con un error que explique cómo arrancarlo, sin llamar a la nube y sin traceback.

#### Scenario: [CA1] Una llamada personal va a local aunque la nube esté disponible
- **WHEN** se pide una respuesta marcada como personal con la nube disponible
- **THEN** responde el backend local con ese prompt y el doble de la nube registra 0 llamadas

#### Scenario: [CA5] Personal con Ollama caído falla con instrucciones
- **WHEN** se pide una respuesta marcada como personal y Ollama no responde
- **THEN** la CLI termina con código distinto de 0, stderr indica cómo arrancar Ollama (comando ollama serve), no contiene Traceback y el doble de la nube registra 0 llamadas

### Requirement: Contenido resumido en la nube con modelo configurable
El sistema SHALL enviar a la nube (claude en modo headless) las llamadas marcadas como resumido cuando claude existe y tiene sesión, usando el modelo de la configuración, haiku por defecto.

#### Scenario: [CA2] Una llamada resumida va a la nube con el modelo por defecto
- **WHEN** se pide una respuesta marcada como resumido, con claude instalado y con sesión, y sin modelo_nube en la configuración
- **THEN** responde el backend de nube con el modelo haiku y el backend local registra 0 llamadas

### Requirement: Fallback a local para contenido resumido
El sistema MUST responder con el backend local cuando una llamada resumida no puede ir a la nube porque claude no existe, no tiene sesión o devuelve un error de límite de uso. MUST avisar del motivo por stderr, y el aviso de no disponibilidad MUST salir una sola vez por ejecución.

#### Scenario: [CA3] Sin claude responde local y el aviso sale una vez
- **WHEN** se hacen dos llamadas resumidas en la misma ejecución y claude no existe o no tiene sesión
- **THEN** ambas las responde el backend local y stderr contiene el aviso de fallback exactamente una vez

#### Scenario: [CA4] Límite de uso de la nube cae a local con aviso
- **WHEN** se pide una respuesta marcada como resumido y la nube devuelve un error de límite de uso
- **THEN** responde el backend local y stderr indica que el motivo es el límite de uso

### Requirement: Modelo local configurable
El sistema SHALL leer el modelo local de la clave modelo_local de la sección llm de config.toml, con qwen2.5:3b por defecto (también en el config.toml que crea `zex config`), y MUST pedir ese modelo a Ollama. Toda petición al backend local MUST llevar en `options` temperature igual a 0 y seed igual a 42.

#### Scenario: [CA1] Sin modelo_local en la configuración se pide qwen2.5:3b
- **WHEN** config.toml no tiene la clave modelo_local en la sección llm y se usa el backend local
- **THEN** la petición a Ollama lleva el modelo qwen2.5:3b

#### Scenario: [CA2] zex config crea el fichero con qwen2.5:3b
- **WHEN** no existe config.toml y se ejecuta `zex config`
- **THEN** el config.toml creado tiene `modelo_local = "qwen2.5:3b"` en la sección `[llm]`

#### Scenario: [CA3] Toda llamada local lleva temperatura 0 y semilla 42
- **WHEN** se hace cualquier llamada al backend local
- **THEN** el cuerpo de la petición a Ollama lleva `options` con `temperature` igual a 0 y `seed` igual a 42

#### Scenario: [CA6] El modelo local sale de la configuración
- **WHEN** config.toml tiene modelo_local = "otro-modelo" en la sección llm y se usa el backend local
- **THEN** la petición a Ollama lleva el modelo otro-modelo y no llama3.2:3b

#### Scenario: [CA4] Un modelo_local explícito manda sobre el valor por defecto
- **WHEN** config.toml tiene modelo_local = "otro-modelo" en la sección llm y se usa el backend local
- **THEN** la petición a Ollama lleva el modelo otro-modelo y no qwen2.5:3b

### Requirement: Detección de claude en Linux y Windows
El sistema MUST detectar el ejecutable de claude tanto como claude como claude.cmd.

#### Scenario: [CA8] claude.cmd se detecta como claude
- **WHEN** la búsqueda de ejecutables solo encuentra claude.cmd
- **THEN** la detección da por existente claude y devuelve la ruta de claude.cmd

### Requirement: Tests sin backends reales
La suite de tests MUST ejecutarse sin Ollama ni claude instalados, sin red y sin lanzar procesos de claude.

#### Scenario: [CA7] La suite no llama a ningún backend real
- **WHEN** se ejecuta pytest en una máquina sin Ollama ni claude, con el acceso a red y a subprocesos bloqueado por el arnés
- **THEN** todos los tests pasan y el bloqueo no registra ningún intento de conexión ni de lanzar claude u ollama
