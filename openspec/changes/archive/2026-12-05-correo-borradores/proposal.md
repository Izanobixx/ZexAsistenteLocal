## Why
Es el punto 3 del MVP: responder a un correo sin redactar desde cero. D-001 manda que las respuestas sean borradores que la persona revisa y envía ella. D-011 fija que el correo completo no sale de la máquina: el modelo local lo resume y la nube redacta solo desde ese resumen.

## What Changes
- Nuevo comando `zex correo borrador <uid> [--indicacion "..."]`: redacta una respuesta, la guarda por IMAP APPEND con \Draft en la carpeta de borradores y la muestra. Nunca envía.
- `zex correo` muestra el UID IMAP de cada correo, para poder usarlo en el comando nuevo.
- Nueva clave `correo.carpeta_borradores` (por defecto `Drafts`).
- El requisito de solo lectura de `zex correo` se acota a ese comando: el APPEND del borrador es la única escritura del producto en el buzón.

## Criterios que cubre
CA1 a CA9 de la petición. CA10 cubre el UID en el listado (la sección "Modifica" de la petición no le asigna número).

## Impacto
- `correo`: se modifican "Lista de correos no leídos agrupada por remitente" y "Acceso IMAP de solo lectura". Los tests de `correo-resumen` sobre la salida de la lista deben admitir el UID.
- `nucleo`: una clave de configuración nueva y el uso de la nube con sensibilidad `resumido` ya existente.
- Evals: el runner pasa a cubrir la redacción en la nube.
