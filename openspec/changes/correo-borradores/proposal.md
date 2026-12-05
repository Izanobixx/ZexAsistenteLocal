## Why

Responder correos sin redactar desde cero es el punto 3 del MVP. D-001 manda que las respuestas se creen como borrador y D-003 que el texto de un correo solo lo vea el modelo local.

## What Changes

- Nuevo `zex correo borrador <uid>`: redacta con el modelo local una respuesta al correo, la guarda por IMAP en la carpeta de borradores con `\Draft` y la muestra. Nunca se envía.
- `zex correo` muestra el UID de cada correo, que el nuevo comando necesita.
- El requisito de acceso IMAP de solo lectura se acota al listado, porque el borrador hace un APPEND.
- Nueva clave `correo.carpeta_borradores` (por defecto `Drafts`).

Criterios cubiertos: CA1 a CA7 de la petición. El CA8 es el escenario del UID en el listado (la petición lo pide en "Modifica" sin número).

Impacto: capacidad `correo`. Requisitos MODIFIED: lista agrupada por remitente y acceso IMAP de solo lectura. Los escenarios CA3 y CA5 de `correo-resumen` se copian sin cambios (D-007). Usa LLM, así que lleva evals.
