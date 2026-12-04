# nucleo-llm-hibrido

Épica: E1 Núcleo.

## Qué
El núcleo tiene una interfaz única para pedir texto a un modelo, con dos implementaciones: local (Ollama) y nube (Claude Code en modo headless). Quien llama indica si el contenido es personal o ya resumido, y la interfaz decide a qué backend va. Al terminar, `zex` puede pedir una respuesta a cualquiera de los dos, y nada personal sale del ordenador.

## Por qué
D-003 y D-009 fijan el LLM híbrido. Los changes de correo, plan y briefing necesitan esta interfaz antes de escribir ningún prompt. Si cada uno decide por su cuenta qué sale a la nube, la privacidad se rompe en el primero que se olvide.

## Criterios de aceptación
- CA1: Dada una llamada marcada como `personal` y la nube disponible, cuando el núcleo pide una respuesta, entonces la llamada va al backend local y el backend de nube no recibe nada.
- CA2: Dada una llamada marcada como `resumido` y `claude` instalado con sesión, cuando el núcleo pide una respuesta, entonces va al backend de nube con el modelo de la configuración (por defecto `haiku`).
- CA3: Dada una llamada marcada como `resumido` y `claude` que no existe o no tiene sesión, cuando el núcleo pide una respuesta, entonces responde el backend local y el aviso de fallback sale una sola vez por ejecución, no en cada llamada.
- CA4: Dada una llamada `resumido` en la que la nube devuelve un error de límite de uso, cuando el núcleo pide una respuesta, entonces se responde con el backend local y se avisa del motivo.
- CA5: Dada una llamada `personal` y Ollama sin responder, cuando el núcleo pide una respuesta, entonces falla con un error que dice cómo arrancar Ollama, no llama a la nube y no muestra un traceback.
- CA6: Dado un config.toml con `modelo_local = "otro-modelo"`, cuando el núcleo usa el backend local, entonces pide ese modelo y no el de por defecto (`llama3.2:3b`).
- CA7: Dada la suite de tests en una máquina sin Ollama ni `claude`, cuando ejecuto pytest, entonces todos los tests pasan, porque ningún test llama a un backend real.
- CA8: Dada la detección de `claude` en Windows (donde el ejecutable puede ser `claude.cmd`), cuando el núcleo comprueba si existe, entonces lo encuentra igual que en Linux.

## Comportamiento del LLM (si aplica)
No aplica al producto todavía: este change no escribe prompts de usuario ni de sistema. Lo que sí define es la regla de enrutado: un contenido `personal` (correos, datos de entregas con texto de alumnos, notas) nunca va a la nube, ni con la nube caída ni con un error. La comprobación con modelos reales es una prueba manual de humo, no una eval.

## Permisos y datos
- Conectores: ninguno. El nivel es lectura: el LLM no actúa sobre nada.
- Datos personales: los que la llamada marque como `personal` solo pasan por Ollama, en este equipo. A la nube solo llegan datos marcados como `resumido`, que ya salieron del almacén local.
- No se guardan prompts ni respuestas en disco en este change.
- Ningún secreto nuevo: la nube usa la sesión que ya tiene `claude`, y el backend local no pide claves.

## Fuera de alcance
- Prompts de producto (resumen de correos, borradores, plan del día): cada uno llega con su change.
- Streaming de respuestas y herramientas (tool use) del modelo.
- Instalar Ollama o `claude`, o descargar modelos (`ollama pull`) desde Zex.
- Comando de la CLI para cambiar de backend en caliente; se cambia en config.toml.
- Caché de respuestas y reintentos más allá del cambio a local.
- Cambiar la política de D-003 o D-009 (qué va a cada backend).
