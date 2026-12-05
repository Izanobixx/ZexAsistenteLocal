## Why

Es el punto 2 del MVP: saber qué te han escrito sin abrir el cliente de correo. El contenido de los correos es personal, así que el resumen se hace siempre con el modelo local (D-003) y el acceso al buzón es de solo lectura (D-001).

## What Changes

- Nuevo subcomando `zex correo`: se conecta por IMAP, lista los correos no leídos de las últimas 24 h agrupados por remitente, con un resumen de una frase por correo, y no marca ninguno como leído.
- Nueva capacidad `correo` con requisitos de configuración, contraseña por variable de entorno, lectura sin efectos, aislamiento del contenido del correo, resumen solo en local y errores del servidor.
- Códigos de salida: 0 correcto, 2 configuración o variable que falta, 4 fallo del servidor.

Criterios que cubre: CA1 a CA8 de la petición.

Impacto: usa las claves `correo.*` y la interfaz LLM de `nucleo` sin modificarlas. Primer change con LLM: añade el runner de evals. `main` de la CLI gana parámetros inyectables para los tests.
