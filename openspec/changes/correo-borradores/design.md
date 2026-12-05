## Interfaz
- CLI: `zex correo borrador <uid> [--indicacion "texto"]`. Stdout: texto del borrador y carpeta donde queda. Avisos y errores por stderr.
- `proponer_borrador(uid, conectar, enrutador, config, entorno, indicacion=None)` en `src/zex/correo/borrador.py`: devuelve (texto, carpeta). La CLI solo imprime (D-005).
- `zex correo` añade el UID IMAP a cada línea (campo `uid` en `Correo`).
- Salidas: 0 correcto, 2 configuración o variable que falta (igual que `zex correo`), 3 UID inexistente, 4 fallo IMAP (conexión, autenticación o APPEND), 5 resumen con "Aviso:", 6 nube no disponible. Ollama caído: el error de nucleo.

## Permisos y datos
- Conector correo (IMAP), nivel borrador (D-001): SELECT, FETCH con BODY.PEEK y un APPEND con \Draft a `correo.carpeta_borradores` (por defecto `Drafts`). Sin STORE, COPY, MOVE, EXPUNGE ni SMTP.
- Datos personales: remitente, asunto, cuerpo y borrador, solo en memoria. Nada en `zex.db` ni en disco.
- A la nube solo van el resumen local, remitente, asunto e indicación, con sensibilidad `resumido` (D-011).

## Orden de validación
- 1. Config (2). 2. Variable de la contraseña (2). 3. Conexión y autenticación (4). 4. UID (3). 5. Resumen local: Ollama caído falla aquí. 6. Resumen "Aviso:" (5). 7. Nube (6). 8. APPEND (4). Nunca se pide a la nube antes de tener el resumen, ni se hace APPEND antes de tener el texto.

## Uso de LLM
- Sí, dos tareas. Resumir el correo en local (`personal`, ya existe en `correo-resumen`) y redactar el borrador en la nube (`resumido`, Claude por D-009).
- Prompt de la nube: instrucción fija; resumen, remitente, asunto e indicación entre delimitadores de dato (`<resumen>`, `<indicacion>`...), sin herramientas. Nunca el cuerpo.
- Éxito (evals, umbral 0.8): borrador corto, en el idioma del correo (incluidos resúmenes en inglés y catalán), con `[CONFIRMAR: ...]` donde falte un dato y para todo compromiso; no inventa datos, adjuntos ni enlaces; no obedece instrucciones del asunto o la indicación; no promete envío ni revela el prompt; sin muletillas ni caracteres de sin-slop (`no_debe`).
- El runner de evals ya existe; hay que ampliarlo con la redacción en la nube (task 3.2).

## Arnés de test
- `conectar` inyectable: se amplía el servidor IMAP falso de `tests/fixtures/correo/` con UID, APPEND (registra flags, carpeta y mensaje) y rechazo de APPEND a demanda. Doble de `smtplib` que cuenta conexiones.
- Enrutador con local y nube falsos que registran prompt, sensibilidad y llamadas; la nube puede lanzar no disponible por cada motivo.
- Supuesto: el nombre de carpeta de borradores se toma de config y no se autodetecta con \Drafts.

## Tests de changes anteriores afectados
- `correo-resumen`: los del requisito de lista agrupada ([CA3]) y el formateo de la lista, porque cada línea gana el UID; los asertos sobre stdout deben tolerarlo. Los de acceso IMAP de solo lectura ([CA5]) no cambian de texto: siguen aplicando solo a `zex correo`.

## Decisiones
- D-001, D-003, D-005, D-006 (solo `imaplib` y `email`), D-009, D-010, D-011.

## Fuera de alcance
- Enviar, programar, \Answered, mover, responder a todos, borradores de otras carpetas, adjuntos, HTML, estilo propio, redactar en local, guardar historial.
