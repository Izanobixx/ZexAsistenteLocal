## 1. Conector IMAP
- [x] 1.1 Tipo `Correo` y función `obtener_no_leidos(conectar, config, entorno)` en `src/zex/correo/imap.py`, con SELECT readonly, SEARCH UNSEEN y FETCH BODY.PEEK[]
- [x] 1.2 Conexión real con `imaplib.IMAP4_SSL` como valor por defecto de `conectar`, y errores propios para fallo de conexión y de autenticación sin datos del servidor
- [x] 1.3 Extracción de remitente, asunto, fecha y texto plano (primera parte text/plain) de un mensaje

## 2. Resumen
- [x] 2.1 Prompt con instrucción fija y correo delimitado como dato en `src/zex/correo/resumen.py`
- [x] 2.2 Función `resumir(correos, enrutador)` con sensibilidad `personal`
- [x] 2.3 Función `formatear(resumenes)` que agrupa por remitente y devuelve `No tienes correos no leídos` si está vacío

## 3. CLI
- [x] 3.1 Subcomando `zex correo` en `src/zex/cli.py`; `main` recibe `conectar` y el enrutador
- [x] 3.2 Validación en orden: host y usuario (2), variable de la contraseña (2), conexión (4)
- [x] 3.3 Mensajes de error sin contraseña, sin URL completa y sin traceback

## 4. Evals
- [x] 4.1 Runner de evals (skill evals) para la tarea de resumir correos
