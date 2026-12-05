## 1. Modelo local
- [ ] 1.1 Cambiar MODELO_LOCAL a "qwen2.5:3b" en src/zex/nucleo/llm.py
- [ ] 1.2 Cambiar modelo_local a "qwen2.5:3b" en la plantilla por defecto de src/zex/nucleo/config.py
- [ ] 1.3 Añadir options con temperature 0 y seed 42 al cuerpo de la petición a Ollama en src/zex/nucleo/llm.py
- [ ] 1.4 Actualizar la referencia a llama3.2:3b en tests/aceptacion/test_nucleo_llm_hibrido.py (escenario CA6) para que compruebe qwen2.5:3b
