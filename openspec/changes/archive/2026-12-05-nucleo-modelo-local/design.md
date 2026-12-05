## Interfaz
- Constante MODELO_LOCAL de src/zex/nucleo/llm.py pasa a "qwen2.5:3b".
- La plantilla de config por defecto (src/zex/nucleo/config.py) escribe `modelo_local = "qwen2.5:3b"` en `[llm]`.
- El backend local añade `"options": {"temperature": 0, "seed": 42}` al cuerpo de cada petición a Ollama.

## Permisos y datos
- Sin cambios: ningún conector nuevo, ningún dato personal nuevo. Los prompts personales siguen solo en local.

## Orden de validación
- No cambia. Un config.toml con modelo_local explícito manda sobre el valor por defecto.

## Uso de LLM
- No hay prompts nuevos ni evals nuevas. Las evals de correo-resumen se repiten con este modelo fuera de este change.
- Temperatura y semilla son fijas y no configurables.

## Arnés de test
- El doble de Ollama ya existente registra el cuerpo de la petición; los tests leen de él `model` y `options`.
- Sin red ni Ollama reales.

## Decisiones
- D-010 (el modelo local cabe en unos 2 GB de VRAM) se mantiene con qwen2.5:3b.
- D-007: el escenario antiguo [CA6] se copia sin cambios (OpenSpec exige conservarlo) y [CA4] es el nuevo, con qwen2.5:3b.

## Tests de changes anteriores afectados
- tests/aceptacion/test_nucleo_llm_hibrido.py, test de [CA6]: comprueba que la petición no contiene "llama3.2:3b" (línea 189). Sigue siendo cierto, pero deja de probar nada útil: conviene que compruebe "qwen2.5:3b".
- Cualquier test de ese fichero o de test_nucleo_config_cli.py que dé por bueno llama3.2:3b como valor por defecto.

## Fuera de alcance
- Cambiar el modelo de la nube.
- Elegir el modelo según la tarea.
