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

## D-009 LLM en la nube a través de la suscripción de Claude
Estado: ACEPTADA (2026-12-04)
La implementación "nube" de la interfaz de LLM (D-003) llama a Claude Code en modo headless (`claude -p --model <modelo>`), con la sesión de la suscripción del usuario. Sin API ni claves.
- Modelo por defecto: haiku, configurable.
- Comprueba al arrancar que `claude` existe y tiene sesión; si no está, si falla o si devuelve un error de límite de uso, Zex usa el modelo local y avisa una vez.
- Consume del mismo límite del plan que el desarrollo: las llamadas a la nube son pocas y cortas (planificar y redactar a partir de datos ya resumidos en local).
- Uso personal: si Zex tiene algún día más usuarios, cada uno usa su propia cuenta o se pasa a la API.
- Los tests nunca llaman a `claude`: usan un doble. Solo las evals llaman a los modelos reales.
- La llamada va aislada: `--tools ""`, `--strict-mcp-config`, `--disable-slash-commands`, `--setting-sources ""`, `--no-session-persistence`, un `--system-prompt` propio y una carpeta de trabajo vacía. Sin eso, Claude Code arranca con herramientas, MCP y los settings y CLAUDE.md del usuario, y un correo malicioso podría usarlos.
Motivo: Izan ya paga la suscripción y no quiere pagar la API aparte.

## D-010 Modelo local ligero, en inglés
Estado: ACEPTADA (2026-12-04)
La implementación local de la interfaz de LLM usa Ollama con `qwen2.5:3b` por defecto (unos 2 GB de VRAM), configurable, con temperatura 0 y semilla fija (`nucleo-modelo-local`). Tiene que poder quedarse en segundo plano sin estorbar al resto del ordenador. Se acepta que trabaje y responda en inglés.
Motivo: el equipo de Izan tiene una RTX 2060 de 6 GB y Zex corre mientras él hace otras cosas; la calidad en español no compensa el consumo de un modelo mayor.
Revisado el 2026-12-05: `llama3.2:3b` se inventaba peticiones al resumir correos en español; `qwen2.5:3b` pesa lo mismo y rinde mejor.

## D-011 Los borradores de respuesta los redacta la nube a partir del resumen local
Estado: ACEPTADA (2026-12-05)
El texto de un borrador de respuesta lo redacta la nube (Claude, D-009) con sensibilidad `resumido`. Lo que recibe es la frase de resumen que produce el modelo local (`correo-resumen`), el remitente, el asunto y, si Izan la da, una indicación suya de qué contestar. El cuerpo completo del correo no sale nunca de la máquina. Si el resumen empieza por "Aviso:" (el correo intenta dar órdenes a un asistente), no se redacta: se avisa y no se guarda nada. Si la nube no está disponible, el borrador no se redacta y se dice por qué.
Motivo: con `qwen2.5:3b` las evals de redacción daban 4/11: respondía en el idioma equivocado y obedecía instrucciones incrustadas. Redactar desde el resumen mantiene el correo en local (D-003) y corta la inyección de prompt en el paso del resumidor.

## D-012 Peso y progreso de las entregas los pone Izan a mano
Estado: ACEPTADA (2026-12-05)
El ranking de `plan-hoy` ordena por urgencia, peso y progreso. La urgencia sale de la fecha de entrega del iCal (D-004). El peso vale 1 por defecto y el progreso 0; Izan los cambia con una orden de la CLI que solo escribe en el almacén local, sin tocar PoliformaT (D-001).
Motivo: el iCal de PoliformaT no trae ni peso ni estado de entrega, y el scraping queda fuera del MVP. Estimarlo con el LLM sería caro y poco predecible.

## D-013 El overlay se hace con PySide6 y Qt Quick
Estado: ACEPTADA (2026-12-06)
El overlay (E5) se escribe con PySide6 y una interfaz en Qt Quick (QML), dentro del mismo paquete Python que el núcleo. Qt Quick da ventanas sin bordes, transparentes y siempre encima, clics que atraviesan la ventana, animaciones con muelles y shaders a 60 fps, en Wayland, X11 y Windows. El desenfoque real del fondo lo pone el sistema: en Windows, Acrylic o Mica a través de DWM; en Hyprland, una regla del compositor que Zex imprime pero no escribe (D-001). Donde no hay desenfoque se simula con un tinte translúcido.
Alternativas descartadas: Tauri o Electron (otro lenguaje y otro runtime junto al núcleo Python, y Electron pesa mucho para algo que vive en segundo plano), GTK4 (en Windows va peor y no tiene clics que atraviesen de forma portable) y Tkinter (sin transparencia por píxel ni animaciones fluidas).
Motivo: mantener un solo lenguaje y llamar al núcleo directamente (D-005), funcionar en Linux y en Windows (D-006), y llegar al nivel de animación y de cristal que pide el diseño.
