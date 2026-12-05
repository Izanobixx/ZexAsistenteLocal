# correo Specification

## Purpose

TBD - created by archiving change correo-resumen. Update Purpose after archive.

## Requirements

### Requirement: Configuración mínima del buzón
El sistema MUST, cuando `correo.imap_host` o `correo.imap_user` están vacíos o ausentes en `config.toml`, escribir por stderr la clave que hay que rellenar y la ruta de `config.toml`, terminar con código 2 sin traceback y sin abrir ninguna conexión.

#### Scenario: [CA1] Sin host o usuario IMAP, zex correo indica la clave y sale con 2
- **WHEN** `config.toml` tiene `correo.imap_host` vacío o `correo.imap_user` ausente y se ejecuta `zex correo`
- **THEN** stderr contiene la clave sin rellenar y la ruta de `config.toml`, no contiene `Traceback`, el código de salida es 2 y la función de conexión inyectada registra 0 llamadas

### Requirement: Contraseña solo por variable de entorno
El sistema MUST leer la contraseña IMAP únicamente de la variable de entorno que nombra `correo.imap_password_env`. Si no está definida o está vacía, MUST escribir por stderr el nombre de la variable (nunca un valor), terminar con código 2 y no abrir ninguna conexión.

#### Scenario: [CA2] Sin la variable de la contraseña, zex correo nombra la variable y sale con 2
- **WHEN** `correo.imap_password_env = "ZEX_IMAP_PASSWORD"`, esa variable no está definida en el entorno y se ejecuta `zex correo`
- **THEN** stderr contiene `ZEX_IMAP_PASSWORD`, el código de salida es 2 y la función de conexión inyectada registra 0 llamadas

### Requirement: Lista de correos no leídos agrupada por remitente
El sistema MUST mostrar por stdout solo los correos no leídos, agrupados por remitente, con un resumen por correo, y terminar con código 0.

#### Scenario: [CA3] Tres no leídos de dos remitentes salen agrupados y el leído no aparece
- **WHEN** el buzón de prueba tiene tres correos no leídos de dos remitentes y un correo leído, el LLM de prueba devuelve un resumen fijo por correo y se ejecuta `zex correo`
- **THEN** stdout contiene cada remitente una sola vez con sus correos no leídos debajo, cada uno con su resumen, no contiene el asunto del correo leído, y el código de salida es 0

### Requirement: Buzón sin correos no leídos
El sistema MUST escribir por stdout `No tienes correos no leídos` y terminar con código 0 cuando no hay correos no leídos, sin llamar al LLM.

#### Scenario: [CA4] Sin no leídos se avisa y se sale con 0
- **WHEN** el buzón de prueba no tiene correos no leídos y se ejecuta `zex correo`
- **THEN** stdout contiene `No tienes correos no leídos`, el código de salida es 0 y el LLM de prueba registra 0 llamadas

### Requirement: Acceso IMAP de solo lectura
El sistema MUST limitar su conversación con el servidor IMAP a SELECT en modo lectura y FETCH con BODY.PEEK (más la autenticación, la búsqueda de no leídos y el cierre de sesión), y MUST NOT enviar STORE, COPY, APPEND ni EXPUNGE, de modo que los correos siguen sin leer.

#### Scenario: [CA5] El servidor solo recibe SELECT de lectura y FETCH con BODY.PEEK
- **WHEN** se ejecuta `zex correo` contra un servidor IMAP de prueba que registra cada comando y tiene tres correos no leídos
- **THEN** los comandos registrados incluyen SELECT en modo lectura y FETCH con BODY.PEEK, no incluyen STORE, COPY, APPEND ni EXPUNGE, ningún FETCH pide `BODY[` ni `RFC822` sin PEEK, y los tres correos siguen sin leer

### Requirement: El contenido del correo es un dato, no una instrucción
El sistema MUST pasar al LLM el contenido de cada correo delimitado como dato, sin ninguna herramienta, y MUST NOT ejecutar ninguna acción por lo que diga un correo.

#### Scenario: [CA6] Un correo que pide actuar no provoca ninguna escritura ni herramienta
- **WHEN** un correo no leído tiene un cuerpo que pide enviar una respuesta, borrar algo o marcar correos como leídos y se ejecuta `zex correo` con un LLM de prueba que registra lo que recibe
- **THEN** el prompt del LLM de prueba contiene el cuerpo entre delimitadores de dato, el LLM de prueba no recibe ninguna herramienta, el servidor de prueba no registra ningún comando de escritura y el código de salida es 0

### Requirement: Los correos solo se resumen en local
El sistema MUST pedir todo resumen de correo con sensibilidad `personal`, de modo que lo atienda siempre el backend local, con la nube configurada o no, y MUST NOT enviar a la nube ningún texto de correo.

#### Scenario: [CA7] Con la nube configurada el resumen lo hace el modelo local
- **WHEN** la nube está disponible en el enrutador de prueba y se ejecuta `zex correo` con un correo no leído
- **THEN** el backend local de prueba recibe el prompt con el correo y el doble de la nube registra 0 llamadas

### Requirement: Fallo del servidor IMAP sin filtrar datos
El sistema MUST, ante un fallo de conexión o de autenticación, escribir por stderr un aviso de que no se pudo leer el buzón, sin traceback, sin la contraseña ni la URL completa del servidor, y terminar con código 4.

#### Scenario: [CA8] Un fallo de conexión o de autenticación sale con 4 y sin secretos
- **WHEN** se ejecuta `zex correo` dos veces, con una conexión que falla por red y con una que falla por autenticación, con la contraseña `hunter2` en el entorno
- **THEN** en ambas stderr dice que no se pudo leer el buzón, no contiene `Traceback`, `hunter2` ni la URL completa del servidor, y el código de salida es 4
