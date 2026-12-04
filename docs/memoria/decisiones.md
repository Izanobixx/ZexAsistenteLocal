# Decisiones

Formato: D-xxx, título, estado y motivo. Las (PROPUESTA) no son vinculantes hasta que las aceptáis los dos. Ningún subagente edita este fichero.

## D-001 Solo lectura por defecto y confirmación para escribir
Estado: (PROPUESTA)
Todo conector empieza en solo lectura. Cualquier acción que escriba fuera (enviar, borrar, mover, publicar, entregar) requiere confirmación explícita de la persona usuaria en cada acción. Las respuestas a correos se crean como borrador.
Motivo: confianza y seguridad; un asistente que actúa solo con acceso a tu correo es un riesgo enorme ante inyección de prompt.

## D-002 Stack del producto
Estado: ACEPTADA (Izan, 2026-12-04)
Python 3.12+ con uv y pytest. El sistema de agentes ya está configurado para python (scripts/rutas.mjs: STACK).
Motivo: ecosistema de LLM, scraping e IMAP.

## D-003 LLM híbrido
Estado: ACEPTADA (Izan, 2026-12-04)
Interfaz común de LLM con dos implementaciones: local (Ollama) para el contenido sensible (correos, datos personales) y nube (API) para planificar y redactar a partir de datos ya resumidos en local. Qué va a cada una lo fija el design.md de cada change.
Motivo: privacidad sin renunciar a calidad.

## D-004 PoliformaT por iCal antes que scraping
Estado: (PROPUESTA)
Las entregas se leen del feed iCal de PoliformaT. Scraping (con sesión guardada, nunca la contraseña) solo para lo que el iCal no da (notas, estado de entrega).
Motivo: más estable, sin login y sin riesgo de bloqueo.

## D-005 MVP en CLI; el núcleo no depende de la interfaz
Estado: ACEPTADA (Izan, 2026-12-04)
El MVP se usa desde la CLI `zex`. Toda la lógica vive en el núcleo (src/zex/), que expone funciones que la CLI solo formatea. El overlay de v2 será otra interfaz sobre las mismas funciones.
Motivo: la CLI es lo más rápido de construir y testear; separar núcleo e interfaz evita rehacer lógica al pasar al overlay.

## D-006 Multiplataforma: Linux y Windows
Estado: ACEPTADA (Izan, 2026-12-04)
Zex funciona en cualquier Linux (Wayland y X11) y en Windows 10/11. Tiene que funcionar en Omarchy, pero no puede depender de él.
- Rutas con platformdirs o equivalente: en Linux, XDG (`~/.config/zex`, `~/.local/share/zex`); en Windows, `%APPDATA%\zex` y `%LOCALAPPDATA%\zex`.
- Rutas con pathlib, nunca concatenando con `/`. Ficheros en UTF-8 explícito.
- Lo específico de un sistema (arranque al iniciar sesión, hotkey global, ventana flotante, permisos de ficheros) va detrás de una interfaz con implementación por plataforma. Donde no se pueda, se degrada con un aviso, no con un error.
- Los tests de aceptación pasan en Linux y en Windows; el CI ejecuta ambos.
Motivo: el equipo usa sistemas distintos y el proyecto es de portfolio: atarlo a Hyprland lo haría inútil para casi todo el mundo.
