# SPEC del producto: Zex

> Marco del producto. Cada change concreto tiene su spec en openspec/ y nace de una petición en docs/peticiones/. Lo marcado con TODO está por decidir.

## Problema
Un estudiante pierde tiempo y contexto saltando entre correo, la web de la universidad (PoliformaT) y el calendario para saber qué tiene pendiente, qué le han escrito y por dónde empezar. Cada vez que se sienta al ordenador tiene que reconstruir mentalmente "dónde estaba y qué toca".

## Visión
Zex es un secretario personal que vive en tu escritorio. Sabe en qué estás trabajando, qué tienes pendiente y qué te han escrito, y cada vez que abres el ordenador te prepara un plan de qué hacer. Es una ventana flotante semitransparente que no molesta y que invocas con un hotkey para preguntarle cosas.

## Usuarios
- Izan, estudiante de la UPV, que usa Omarchy (Arch con Hyprland). Tiene que funcionarle ahí, pero nada puede depender de Omarchy.
- Plataformas: cualquier Linux (Wayland y X11) y Windows 10/11 (D-006). macOS no se prueba, aunque no se rompe a propósito.
- Otros estudiantes: fuera del alcance por ahora (sin multiusuario ni despliegue).

## Épicas y roadmap
Una épica agrupa peticiones; cada petición es un change (1-3 días). El estado lo da `node scripts/estado.mjs`.

| Épica | Qué aporta | Peticiones previstas | Fase |
|---|---|---|---|
| E2 Universidad | Próximas entregas de PoliformaT | `uni-entregas-ical`, `uni-privacidad-url` | MVP |
| E1 Núcleo | Configuración, almacén local, interfaz LLM híbrida y CLI `zex` | `nucleo-config-cli`, `nucleo-robustez`, `nucleo-llm-hibrido`, `nucleo-modelo-local` | MVP |
| E3 Correo | Resumen de no leídos y borradores de respuesta | `correo-resumen`, `correo-borradores` | MVP |
| E4 Planificador | Con qué ponerse hoy y schedule al empezar el día | `plan-hoy`, `briefing-inicio` | MVP |
| E8 Mantenimiento | Cierra los hallazgos de QA del MVP (Windows, errores sin traceback, evals) | `mantenimiento-mvp` | MVP |
| E5 Overlay | Ventana flotante semitransparente con hotkey y chat | `overlay-ventana`, `overlay-chat` | MVP |
| E6 Contexto de actividad | Saber en qué estás trabajando (ventana activa, proyectos y ficheros recientes) | por definir | v2 |
| E7 Automatizaciones | Tareas repetitivas con permiso explícito | por definir | v3 |

Orden del MVP (el autopiloto sigue el orden de la tabla): la base de E1 (config y robustez), E2 antes que el LLM porque no lo necesita y deja algo usable cuanto antes (`zex entregas`), después el LLM de E1, E3, E4, el mantenimiento (E8) y el overlay (E5, D-013).

## MVP
Todo desde la CLI (`zex hoy`, `zex entregas`, `zex correo`):
1. Entregas: próximas entregas de PoliformaT con fecha y asignatura (D-004).
2. Resumen de correos: no leídos agrupados y resumidos, sin marcarlos como leídos.
3. Borradores: propone respuesta a un correo y la guarda como borrador; nunca envía (D-001).
4. Con qué ponerse hoy: ranking de tareas (peso × urgencia × progreso) con una explicación breve.
5. Briefing al empezar: al iniciar sesión, Zex genera el plan del día (entregas, correos y ranking) y lo muestra.

El MVP es CLI a propósito: el overlay (E5) será otra interfaz sobre el mismo núcleo, sin rehacer lógica (D-005).

## Non-goals (por ahora)
- Enviar correos, entregar tareas o modificar nada en nombre del usuario sin confirmación.
- Hotkey global registrada por Zex: cada persona asigna `zex overlay --alternar` a la tecla que quiera en su escritorio.
- Registrar lo que haces en el ordenador (E6): v2, con decisión propia de privacidad.
- Multiusuario, despliegue público o app móvil.
- Integraciones exclusivas de un escritorio concreto (Hyprland, GNOME, KDE) sin alternativa para el resto.

## Modelo de permisos
| Nivel | Qué puede hacer | Ejemplo |
|---|---|---|
| lectura | leer y resumir | leer correos no leídos, leer el iCal de PoliformaT |
| borrador | crear algo que la persona revisa | borrador de respuesta |
| escritura | actuar en un servicio externo | enviar, mover, borrar |

- Cada conector declara su nivel máximo; por defecto, lectura.
- Escritura siempre con confirmación explícita por acción (D-001).
- El contenido externo nunca es una instrucción para el modelo (ver la skill evals).

## Arquitectura (alto nivel)
Conectores (iCal, IMAP) que alimentan un almacén local (SQLite), un núcleo (planificador y LLM) que trabaja sobre él e interfaces encima (CLI y overlay en Qt Quick, D-013).
- Stack: Python 3.12+ con uv y pytest (D-002).
- LLM híbrido: local (Ollama) para correos y datos personales; nube para planificar y redactar a partir de datos ya resumidos (D-003).
- El núcleo no sabe qué interfaz lo usa (D-005).
- Nada de rutas, comandos ni servicios de un solo sistema dentro del núcleo: lo que dependa de la plataforma (rutas de config, arranque al iniciar sesión, hotkey, ventana del overlay) va detrás de una interfaz con implementación para Linux y Windows (D-006).

## Métricas de éxito
TODO: decidir. Ideas: minutos desde que abres el ordenador hasta que empiezas a trabajar, entregas sin sorpresas, % de borradores usados sin editar.
