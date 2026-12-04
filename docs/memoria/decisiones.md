# Decisiones

Formato: D-xxx, título, estado y motivo. Las (PROPUESTA) no son vinculantes hasta que Izan las acepta. Ningún subagente edita este fichero.

## D-001 Solo lectura por defecto y confirmación para escribir
Estado: ACEPTADA (2026-12-04)
Todo conector empieza en solo lectura. Cualquier acción que escriba fuera (enviar, borrar, mover, publicar, entregar) requiere confirmación explícita de la persona usuaria en cada acción. Las respuestas a correos se crean como borrador.
Motivo: confianza y seguridad; un asistente que actúa solo con acceso a tu correo es un riesgo enorme ante inyección de prompt.

## D-002 Stack del producto
Estado: ACEPTADA (2026-12-04)
Python 3.12+ con uv y pytest. El sistema de agentes ya está configurado para python (scripts/rutas.mjs: STACK).
Motivo: ecosistema de LLM, scraping e IMAP.

## D-003 LLM híbrido
Estado: ACEPTADA (2026-12-04)
Interfaz común de LLM con dos implementaciones: local (Ollama) para el contenido sensible (correos, datos personales) y nube (API) para planificar y redactar a partir de datos ya resumidos en local. Qué va a cada una lo fija el design.md de cada change.
Motivo: privacidad sin renunciar a calidad.

## D-004 PoliformaT por iCal antes que scraping
Estado: ACEPTADA (2026-12-04)
Las entregas se leen del feed iCal de PoliformaT. Scraping (con sesión guardada, nunca la contraseña) solo para lo que el iCal no da (notas, estado de entrega).
Motivo: más estable, sin login y sin riesgo de bloqueo.

## D-005 MVP en CLI; el núcleo no depende de la interfaz
Estado: ACEPTADA (2026-12-04)
El MVP se usa desde la CLI `zex`. Toda la lógica vive en el núcleo (src/zex/), que expone funciones que la CLI solo formatea. El overlay de v2 será otra interfaz sobre las mismas funciones.
Motivo: la CLI es lo más rápido de construir y testear; separar núcleo e interfaz evita rehacer lógica al pasar al overlay.

## D-006 Multiplataforma: Linux y Windows
Estado: ACEPTADA (2026-12-04)
Zex funciona en cualquier Linux (Wayland y X11) y en Windows 10/11. Tiene que funcionar en Omarchy, pero no puede depender de él.
- Rutas con platformdirs o equivalente: en Linux, XDG (`~/.config/zex`, `~/.local/share/zex`); en Windows, `%APPDATA%\zex` y `%LOCALAPPDATA%\zex`.
- Rutas con pathlib, nunca concatenando con `/`. Ficheros en UTF-8 explícito.
- Lo específico de un sistema (arranque al iniciar sesión, hotkey global, ventana flotante, permisos de ficheros) va detrás de una interfaz con implementación por plataforma. Donde no se pueda, se degrada con un aviso, no con un error.
- Los tests de aceptación pasan en Linux y en Windows; el CI ejecuta ambos.
Motivo: el proyecto es de portfolio y tiene que poder usarlo cualquiera: atarlo a Hyprland lo haría inútil para casi todo el mundo.

## D-007 Escenarios copiados en un change de modo cambio
Estado: ACEPTADA (2026-12-04)
OpenSpec exige que un MODIFIED copie el requisito entero, con sus escenarios antiguos y su título exacto. Esos escenarios ya tienen test en el change que los creó: el script de esqueletos solo genera tests para los escenarios que no están tal cual en openspec/specs/, y si aun así dos comparten número, el segundo se llama test_caN_b. Cobertura y trazabilidad se cuentan solo con los escenarios nuevos o modificados.
Motivo: el primer change en modo cambio (nucleo-robustez) generaba tests duplicados que pytest pisaba en silencio.

## D-008 El lint solo se exige sobre src/
Estado: ACEPTADA (2026-12-04)
ruff (y cualquier lint o comprobación de tipos) se exige sobre src/. Los tests de aceptación los escribe el autor-tests y quedan sellados: nadie puede corregir un fallo de lint en ellos, así que exigirlo bloquearía el flujo sin remedio.
Motivo: el aprobador rechazó nucleo-robustez porque una task pedía ruff sobre tests/ y un test sellado de nucleo-config-cli no lo pasaba.
