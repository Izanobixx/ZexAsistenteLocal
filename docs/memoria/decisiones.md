# Decisiones

Formato: D-xxx, título, estado y motivo. Las (PROPUESTA) no son vinculantes hasta que las aceptáis los dos. Ningún subagente edita este fichero.

## D-001 Solo lectura por defecto y confirmación para escribir
Estado: (PROPUESTA)
Todo conector empieza en solo lectura. Cualquier acción que escriba fuera (enviar, borrar, mover, publicar, entregar) requiere confirmación explícita de la persona usuaria en cada acción. Las respuestas a correos se crean como borrador.
Motivo: confianza y seguridad; un asistente que actúa solo con acceso a tu correo es un riesgo enorme ante inyección de prompt.

## D-002 Stack del producto
Estado: (PROPUESTA)
Python 3.12+ con uv y pytest. El sistema de agentes ya está configurado para python (scripts/rutas.mjs: STACK); si elegís TypeScript, se cambia ahí a 'node'.
Motivo: ecosistema de LLM y scraping, y es lo que más usáis.

## D-003 LLM local o en la nube
Estado: (PROPUESTA)
Interfaz común de LLM con dos implementaciones: local (Ollama) para el contenido sensible y nube (API) para lo pesado. Qué va a cada una se decide por capacidad.
Motivo: privacidad sin renunciar a calidad.

## D-004 PoliformaT por iCal antes que scraping
Estado: (PROPUESTA)
Las entregas se leen del feed iCal de PoliformaT. Scraping (con sesión guardada, nunca la contraseña) solo para lo que el iCal no da (notas, estado de entrega).
Motivo: más estable, sin login y sin riesgo de bloqueo.
