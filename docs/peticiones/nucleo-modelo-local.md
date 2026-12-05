# nucleo-modelo-local

Épica: E1 Núcleo.

## Qué
El modelo local por defecto pasa a ser `qwen2.5:3b` y todas las llamadas a Ollama van con temperatura 0 y semilla fija, para que la misma entrada dé siempre la misma salida.

## Por qué
Las evals de `correo-resumen` con `llama3.2:3b` salían inestables (entre 4/11 y 11/11 según la ejecución) porque Ollama usaba su temperatura por defecto. Con temperatura 0 se estabilizaron en 6/11: el modelo se inventaba peticiones al resumir correos en español. `qwen2.5:3b` pesa lo mismo (unos 2 GB de VRAM, D-010) y es mejor en español.

## Criterios de aceptación
- CA1: Dado un config.toml sin la clave `llm.modelo_local`, cuando el núcleo usa el backend local, entonces la petición a Ollama lleva el modelo `qwen2.5:3b`.
- CA2: Dado que no existe config.toml, cuando ejecuto `zex config`, entonces el fichero creado tiene `modelo_local = "qwen2.5:3b"` en la sección `[llm]`.
- CA3: Dada cualquier llamada al backend local, entonces el cuerpo de la petición a Ollama lleva `options` con `temperature` igual a 0 y `seed` igual a 42.
- CA4: Dado un config.toml con `modelo_local = "otro-modelo"`, cuando el núcleo usa el backend local, entonces pide `otro-modelo` (sin cambios respecto a hoy).

## Comportamiento del LLM (si aplica)
No aplica: no hay prompts nuevos. Las evals de `correo-resumen` se repetirán con este modelo.

## Permisos y datos
Sin cambios.

## Notas para el arquitecto
- Modo cambio: modifica el requisito de `nucleo` que fija `llama3.2:3b` como modelo local por defecto.
- En `tests/aceptacion/` hay un test de `nucleo-llm-hibrido` que menciona `llama3.2:3b` como valor por defecto: el design tiene que listarlo como afectado.

## Modifica (solo para /cambio)
- Capacidad `nucleo`: el requisito del modelo local por defecto cambia de `llama3.2:3b` a `qwen2.5:3b` y añade temperatura 0 y semilla fija en las llamadas a Ollama.

## Fuera de alcance
- Cambiar el modelo de la nube.
- Elegir el modelo según la tarea.
