## 1. Listado con UID
- [ ] 1.1 Añadir el UID IMAP a `Correo` y leerlo en `src/zex/correo/imap.py`
- [ ] 1.2 Mostrar el UID en cada línea del listado de `zex correo`

## 2. Conector
- [ ] 2.1 Función `obtener_por_uid(conexion, uid)` con SELECT y FETCH BODY.PEEK en `src/zex/correo/imap.py`; devuelve el mensaje con sus cabeceras o `None`
- [ ] 2.2 Función `guardar_borrador(conexion, carpeta, mensaje)` con un único APPEND y flag `\Draft`; convierte el rechazo en `ErrorBuzon` con el nombre de la carpeta
- [ ] 2.3 Clave `correo.carpeta_borradores` con `Drafts` por defecto en `src/zex/nucleo/config.py`

## 3. Borrador
- [ ] 3.1 Construir el mensaje de respuesta (`Subject` sin `Re:` duplicado, `In-Reply-To`, `References`, destinatario de `Reply-To` o `From`) en `src/zex/correo/borrador.py`
- [ ] 3.2 Prompt de redacción con el cuerpo delimitado como dato, sin herramientas, sensibilidad `personal`, con las reglas de `[CONFIRMAR: ...]` y de estilo
- [ ] 3.3 Función `proponer_borrador(uid, conectar, llm, config)` con el orden de validación del design

## 4. CLI
- [ ] 4.1 Subcomando `zex correo borrador <uid>` con stdout, stderr y códigos 0, 2, 3 y 4

## 5. Arnés
- [ ] 5.1 Ampliar el doble IMAP de `tests/` con registro de comandos, UIDs, APPEND con flags y rechazo configurable
