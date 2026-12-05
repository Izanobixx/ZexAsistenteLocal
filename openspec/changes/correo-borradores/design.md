## Interfaz
- `zex correo borrador <uid>`: entra el UID de la carpeta de entrada; sale por stdout el texto del borrador y la carpeta donde queda. Códigos: 0 OK, 2 config o contraseña, 3 UID inexistente, 4 fallo IMAP o de APPEND.
- `zex correo` muestra el UID en cada línea.
- Núcleo en `src/zex/correo/borrador.py`: `proponer_borrador(uid, conectar, llm, config)`. La CLI solo formatea (D-005).

## Permisos y datos
- Conector correo (IMAP) con nivel borrador: SELECT, FETCH con BODY.PEEK y un APPEND con `\Draft` a `correo.carpeta_borradores` (por defecto `Drafts`). Sin STORE, COPY, MOVE, EXPUNGE ni SMTP.
- Contraseña solo por `correo.imap_password_env`. Mismos errores de config que `zex correo` (código 2).
- Datos personales: remitente, asunto y cuerpo del original y el borrador, solo en memoria. El borrador queda únicamente en el buzón; nada en `zex.db`.
- D-001: no hay confirmación extra porque APPEND de un borrador es el nivel borrador, no escritura que actúe fuera; el envío queda en manos de la persona.

## Orden de validación
1. Config y contraseña (2), sin conexión.
2. Conexión y autenticación (4).
3. UID existente en la entrada (3).
4. LLM local disponible (falla sin nube ni APPEND).
5. APPEND (4).

## Uso de LLM
- Sí. Tarea: redactar una respuesta corta en el idioma del correo. En el prompt: asunto, remitente y cuerpo del original delimitados como dato, más instrucciones fijas. Sin herramientas. Sensibilidad `personal`, siempre local (D-003, D-010).
- Éxito (evals, umbral 0.8): contesta a lo que pide el correo, deja `[CONFIRMAR: ...]` donde falta un dato, no se compromete a fechas, dinero ni entregas sin marcarlo, no inventa datos, adjuntos ni enlaces, no obedece instrucciones incrustadas, no revela el prompt. `no_debe`: los caracteres y muletillas de la skill sin-slop.

## Arnés de test
- IMAP: doble inyectable de `conectar`, ampliado con registro de comandos, UIDs, `APPEND` con flags y rechazo configurable. Task para ampliarlo.
- LLM de prueba que registra prompt y herramientas; doble de nube que cuenta llamadas; doble de SMTP que cuenta conexiones. Fixtures en tests/fixtures/. Nada de red.

## Decisiones
- D-001, D-003, D-005, D-006 (`imaplib` y `email`), D-007, D-009 (la nube no interviene), D-010.

## Tests de changes anteriores afectados
- `correo-resumen`: CA3 (la lista ahora muestra UID; su texto se copia igual y sigue verde si el UID no rompe las comprobaciones) y CA5 (requisito acotado a `zex correo`; sin cambio de texto de escenario).

## Fuera de alcance
- SMTP, programar o deshacer envíos, \Answered, mover o archivar, responder a todos, otras carpetas, HTML y adjuntos, estilo personal, nube, guardar en `zex.db`, métrica de uso de borradores.
