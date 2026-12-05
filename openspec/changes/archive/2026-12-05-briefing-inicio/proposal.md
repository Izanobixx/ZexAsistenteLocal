## Why

Es el punto 5 del MVP: al abrir el ordenador, Zex prepara el plan del día. Hoy hay que lanzar `zex entregas`, `zex correo` y `zex hoy` para reconstruir dónde se está. Este change junta los tres en un briefing guardado que se ve con `zex briefing` y no añade lógica de negocio nueva.

## What Changes

- Nuevo comando `zex briefing`: entregas próximas, correos no leídos resumidos en local y ranking de `zex hoy`, guardado una vez al día en el directorio de datos con permisos 600.
- La segunda ejecución del día muestra lo guardado, con su hora, sin llamar al modelo.
- Si falta el feed, el correo o Ollama, el bloque afectado lo dice en una línea y el resto sale con código 0.
- `zex briefing --activar` y `--desactivar` gestionan el arranque de la sesión detrás de una interfaz por plataforma (D-006): XDG autostart en Linux, acceso directo en Inicio en Windows, aviso en el resto.
- Criterios cubiertos: CA1 a CA7 de `docs/peticiones/briefing-inicio.md`.
- Impacto: capacidad `planificador` (requisitos nuevos); reutiliza `uni` y `correo` sin cambiarlos; añade `src/zex/nucleo/arranque.py`. Sin nube ni escritura en sistemas externos (D-001, D-003).
