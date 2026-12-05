## Why
Las evals de correo-resumen con llama3.2:3b salían inestables (entre 4/11 y 11/11) porque Ollama usaba su temperatura por defecto. Con temperatura 0 se estabilizaron en 6/11: el modelo se inventaba peticiones al resumir correos en español. qwen2.5:3b ocupa lo mismo (D-010) y va mejor en español.

## What Changes
- El modelo local por defecto pasa de llama3.2:3b a qwen2.5:3b, tanto al leer la configuración como en el config.toml que crea `zex config`.
- Toda llamada al backend local lleva temperature 0 y seed 42.
- Un modelo_local explícito en config.toml sigue mandando.

Criterios que cubre: CA1, CA2, CA3 y CA4 de la petición, en el requisito modificado "Modelo local configurable" de nucleo.

Impacto: el test de nucleo-llm-hibrido que cita llama3.2:3b debe actualizarse. Las evals de correo-resumen cambian de resultado y se repiten fuera de este change.
