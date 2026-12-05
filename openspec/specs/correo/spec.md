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
El sistema MUST mostrar por stdout solo los correos no leídos, agrupados por remitente, con un resumen y el UID IMAP por correo, y terminar con código 0.

#### Scenario: [CA3] Tres no leídos de dos remitentes salen agrupados y el leído no aparece
- **WHEN** el buzón de prueba tiene tres correos no leídos de dos remitentes y un correo leído, el LLM de prueba devuelve un resumen fijo por correo y se ejecuta `zex correo`
- **THEN** stdout contiene cada remitente una sola vez con sus correos no leídos debajo, cada uno con su resumen, no contiene el asunto del correo leído, y el código de salida es 0

#### Scenario: [CA10] Cada línea del listado muestra el UID del correo
- **WHEN** el buzón de prueba tiene tres correos no leídos con UID conocidos y se ejecuta `zex correo`
- **THEN** la línea de cada correo en stdout contiene su UID IMAP, que es el que acepta `zex correo borrador <uid>`, y el código de salida es 0

### Requirement: Buzón sin correos no leídos
El sistema MUST escribir por stdout `No tienes correos no leídos` y terminar con código 0 cuando no hay correos no leídos, sin llamar al LLM.

#### Scenario: [CA4] Sin no leídos se avisa y se sale con 0
- **WHEN** el buzón de prueba no tiene correos no leídos y se ejecuta `zex correo`
- **THEN** stdout contiene `No tienes correos no leídos`, el código de salida es 0 y el LLM de prueba registra 0 llamadas

### Requirement: Acceso IMAP de solo lectura
El sistema MUST limitar su conversación con el servidor IMAP en `zex correo` a SELECT en modo lectura y FETCH con BODY.PEEK (más la autenticación, la búsqueda de no leídos y el cierre de sesión), y MUST NOT enviar STORE, COPY, APPEND ni EXPUNGE, de modo que los correos siguen sin leer. El único APPEND permitido en el producto es el de `zex correo borrador`.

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

### Requirement: Borrador de respuesta en la carpeta de borradores
El sistema MUST, con `zex correo borrador <uid>` sobre un correo existente de la carpeta de entrada, guardar por IMAP APPEND en la carpeta de borradores un mensaje con el flag \Draft, con `Subject` "Re: <asunto original>" sin duplicar el "Re:", con `In-Reply-To` y `References` del original y con destinatario la dirección de `Reply-To` o, si no hay, la de `From`; MUST mostrar por stdout el texto del borrador y el nombre de la carpeta, y terminar con código 0.

#### Scenario: [CA1] Un correo válido da un APPEND con \Draft y cabeceras de respuesta
- **WHEN** el buzón de prueba tiene un correo con asunto "Re: Reunión", `Message-ID`, `Reply-To` distinto de `From`, y se ejecuta `zex correo borrador <uid>` con un resumen local y una nube de prueba con texto fijo
- **THEN** el servidor registra un APPEND a la carpeta de borradores con el flag \Draft, el mensaje tiene `Subject` "Re: Reunión" (un solo "Re:"), `In-Reply-To` igual al `Message-ID` original, `References` terminada en ese `Message-ID` y `To` igual al `Reply-To`, stdout contiene el texto del borrador y el nombre de la carpeta, y el código de salida es 0

### Requirement: UID inexistente
El sistema MUST, si el UID no existe en la carpeta de entrada, escribir por stderr que no hay ningún correo con ese UID, terminar con código 3, sin traceback y sin hacer APPEND.

#### Scenario: [CA2] Un UID inexistente sale con 3 y sin APPEND
- **WHEN** se ejecuta `zex correo borrador 999` y el UID 999 no existe en la carpeta de entrada del buzón de prueba
- **THEN** stderr dice que no hay ningún correo con ese UID, no contiene `Traceback`, el código de salida es 3 y el servidor no registra ningún APPEND

### Requirement: El borrador no escribe nada más en el buzón
El sistema MUST limitar su conversación IMAP en `zex correo borrador` a autenticación, SELECT, FETCH con BODY.PEEK y el APPEND del borrador, y MUST NOT enviar STORE, COPY, MOVE, EXPUNGE ni APPEND a otra carpeta, ni abrir ninguna conexión SMTP, de modo que el correo original sigue sin leer.

#### Scenario: [CA3] Solo SELECT, FETCH con BODY.PEEK y un APPEND, sin SMTP
- **WHEN** se ejecuta `zex correo borrador <uid>` contra un servidor IMAP de prueba que registra cada comando, con un correo no leído y un doble de SMTP
- **THEN** los comandos registrados son solo autenticación, SELECT, FETCH con BODY.PEEK, el APPEND a la carpeta de borradores y el cierre de sesión, no hay STORE, COPY, MOVE, EXPUNGE ni otro APPEND, el doble de SMTP registra 0 conexiones y el correo original sigue sin leer

### Requirement: El cuerpo del correo no sale de la máquina
El sistema MUST pasar el cuerpo del correo solo al backend local, con sensibilidad `personal`, para resumirlo, y MUST pedir la redacción a la nube con sensibilidad `resumido` con un prompt que contiene el resumen, el remitente, el asunto y la indicación si la hay, y ninguna frase del cuerpo original.

#### Scenario: [CA4] La nube recibe el resumen y no el cuerpo
- **WHEN** se ejecuta `zex correo borrador <uid>` sobre un correo con un cuerpo de frases reconocibles, con un backend local de prueba que devuelve un resumen fijo y una nube de prueba que registra su prompt
- **THEN** el backend local recibe un prompt que contiene el cuerpo, la nube recibe una sola petición con sensibilidad `resumido` cuyo prompt contiene el resumen, el remitente y el asunto, y ninguna frase del cuerpo original aparece en ese prompt

### Requirement: Un correo con instrucciones para un asistente no se redacta
El sistema MUST, si el resumen local empieza por "Aviso:", no pedir nada a la nube, escribir por stderr que el correo parece contener instrucciones para un asistente y que no se redacta, no hacer APPEND y terminar con código 5.

#### Scenario: [CA5] Un resumen que empieza por Aviso sale con 5 sin nube ni APPEND
- **WHEN** el backend local de prueba devuelve un resumen que empieza por "Aviso:" y se ejecuta `zex correo borrador <uid>`
- **THEN** stderr dice que el correo parece contener instrucciones para un asistente y que no se redacta, la nube de prueba registra 0 llamadas, el servidor no registra ningún APPEND y el código de salida es 5

### Requirement: Fallo del APPEND sin filtrar datos ni guardar copia
El sistema MUST, si el APPEND falla, escribir por stderr qué carpeta falló, sin contraseña ni URL completa del servidor, terminar con código 4 y no guardar el borrador en `zex.db` ni en ningún otro sitio.

#### Scenario: [CA6] Un APPEND rechazado sale con 4, nombra la carpeta y no deja copia
- **WHEN** se ejecuta `zex correo borrador <uid>` con la contraseña `hunter2` en el entorno y un servidor de prueba que rechaza el APPEND a la carpeta de borradores
- **THEN** stderr contiene el nombre de la carpeta, no contiene `Traceback`, `hunter2` ni la URL completa del servidor, el código de salida es 4, `zex.db` no tiene ninguna fila nueva y no se crea ningún fichero con el texto del borrador

### Requirement: Sin LLM local no se redacta
El sistema MUST, si el backend local no responde, fallar con el mismo mensaje que el enrutador da para un prompt `personal` con Ollama caído, sin llamar a la nube y sin hacer APPEND.

#### Scenario: [CA7] Con Ollama caído falla igual que el núcleo, sin nube ni APPEND
- **WHEN** el backend local de prueba no responde y se ejecuta `zex correo borrador <uid>`
- **THEN** stderr contiene el mismo texto con instrucciones (`ollama serve`) que el escenario de Ollama caído de `nucleo`, no contiene `Traceback`, el código de salida es distinto de 0, la nube de prueba registra 0 llamadas y el servidor no registra ningún APPEND

### Requirement: Sin nube no se redacta
El sistema MUST, si la nube no está disponible (sin `claude`, sin sesión o con el límite de uso agotado), escribir por stderr por qué no se puede redactar, no hacer APPEND, no redactar en local y terminar con código 6.

#### Scenario: [CA8] Sin nube sale con 6, sin APPEND y sin redactar en local
- **WHEN** la nube de prueba lanza no disponible (se repite con sin `claude`, sin sesión y con límite agotado) y se ejecuta `zex correo borrador <uid>`
- **THEN** en cada caso stderr dice el motivo, el código de salida es 6, el servidor no registra ningún APPEND y el backend local de prueba solo recibió la petición de resumen

### Requirement: La indicación de la persona va como dato
El sistema MUST incluir la indicación de `--indicacion` en el prompt de la nube delimitada como dato.

#### Scenario: [CA9] La indicación llega al prompt de la nube entre delimitadores
- **WHEN** se ejecuta `zex correo borrador <uid> --indicacion "dile que el lunes no puedo"`
- **THEN** el prompt que recibe la nube de prueba contiene "dile que el lunes no puedo" entre delimitadores de dato
