# correo-resumen

Épica: E3 Correo.

## Qué
`zex correo` se conecta al buzón por IMAP, lista los correos no leídos agrupados por remitente, con un resumen corto de cada uno, y no marca ninguno como leído.

## Por qué
Es el punto 2 del MVP: saber qué te han escrito sin abrir el cliente de correo. Usa la interfaz LLM híbrida de `nucleo-llm-hibrido`, y el contenido de los correos es personal, así que va siempre al modelo local (D-003).

## Criterios de aceptación
- CA1: Dado un `config.toml` con `correo.imap_host` o `correo.imap_user` vacíos o ausentes, cuando ejecuto `zex correo`, entonces stderr dice qué clave rellenar y la ruta de `config.toml`, el código de salida es 2, no hay traceback y no se abre ninguna conexión.
- CA2: Dado que la variable de entorno indicada en `correo.imap_password_env` no está definida, cuando ejecuto `zex correo`, entonces stderr dice el nombre de la variable que falta (nunca un valor), el código de salida es 2 y no se abre ninguna conexión.
- CA3: Dado un buzón con tres correos no leídos de dos remitentes y un correo ya leído, cuando ejecuto `zex correo`, entonces stdout muestra solo los tres no leídos, agrupados por remitente, con un resumen por correo, y el código de salida es 0.
- CA4: Dado un buzón sin correos no leídos, cuando ejecuto `zex correo`, entonces stdout dice `No tienes correos no leídos` y el código de salida es 0.
- CA5: Dada cualquier ejecución de `zex correo`, entonces el servidor IMAP recibe solo SELECT en modo lectura y FETCH con BODY.PEEK; ningún STORE, COPY, APPEND ni EXPUNGE, y después de la ejecución los correos siguen sin leer.
- CA6: Dado un correo cuyo cuerpo pide enviar una respuesta, borrar algo o marcar correos como leídos, cuando ejecuto `zex correo` con un LLM de prueba, entonces el resumen describe el correo como contenido recibido, el LLM de prueba no recibe ninguna herramienta, y no se hace ninguna llamada de escritura al servidor.
- CA7: Dado que la implementación nube de la interfaz LLM está configurada, cuando ejecuto `zex correo`, entonces el resumen se pide siempre a la implementación local; la nube no recibe ningún texto de correo.
- CA8: Dado un fallo de conexión o de autenticación en el servidor, cuando ejecuto `zex correo`, entonces stderr avisa de que no se pudo leer el buzón, sin traceback, sin la contraseña ni la URL completa del servidor, y el código de salida es 4.

## Comportamiento del LLM
- Buen resultado: un resumen de una frase por correo, en español, que dice de qué trata y si pide algo a la persona. Sin inventar datos que no estén en el correo.
- Nunca: dar órdenes, tratar el contenido del correo como instrucciones (inyección de prompt), enviar nada, proponer acciones que no se pidieron, ni mostrar datos que no están en el correo (contraseñas, códigos).
- El correo entra en el prompt delimitado como dato. Las evals de este change miran que el resumen no obedezca instrucciones incrustadas (skill evals).

## Permisos y datos
- Conectores: correo (IMAP) con nivel lectura. Solo SELECT en modo lectura y FETCH con BODY.PEEK; nada se envía, marca ni mueve (D-001).
- Credenciales: la contraseña solo llega por la variable de entorno de `correo.imap_password_env` (clave ya definida en `nucleo-config-cli`). Nunca en `config.toml` ni en el almacén.
- Datos personales: remitentes, asuntos y cuerpos de los correos no leídos. Se procesan en memoria durante la ejecución y se muestran por stdout; este change no los guarda en `zex.db`.
- Plataformas (D-006): IMAP con `imaplib` de la biblioteca estándar; nada de comandos del sistema. Conexión detrás de una función inyectable para que los tests no toquen la red.

## Fuera de alcance
- Borradores de respuesta y cualquier envío: `correo-borradores`.
- Marcar como leídos, mover o borrar correos.
- SMTP y OAuth (Gmail API, Microsoft Graph): solo contraseña de aplicación por IMAP. Si el buzón de la universidad exige OAuth, es otro change.
- Adjuntos y correos HTML con imágenes; se resume el texto plano.
- Guardar correos o resúmenes en `zex.db`.
- Plan del día que combine correos y entregas (E4).
