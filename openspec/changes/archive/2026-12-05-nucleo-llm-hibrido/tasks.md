## 1. Configuración
- [x] 1.1 Añadir la sección [llm] (modelo_local, modelo_nube, ollama_url) a DEFECTO en src/zex/nucleo/config.py

## 2. Interfaz y backends
- [x] 2.1 Tipos y excepciones (Sensibilidad, OllamaNoResponde, NubeNoDisponible, LimiteUso) en src/zex/nucleo/llm.py
- [x] 2.2 BackendOllama.generar contra ollama_url, con OllamaNoResponde y mensaje "ollama serve"
- [x] 2.3 encontrar_claude(buscar) que prueba claude y claude.cmd
- [x] 2.4 BackendClaude: disponible() con claude auth status y generar() con claude -p --model, con detección de límite de uso

## 3. Enrutado
- [x] 3.1 Enrutador.responder con las reglas de personal, resumido y fallback
- [x] 3.2 Aviso de fallback una sola vez por instancia

## 4. CLI
- [x] 4.1 Comando zex llm con --contenido, que formatea la respuesta y captura los errores sin traceback

## 5. Arnés
- [x] 5.1 Fixture autouse en tests/conftest.py que bloquea socket y subprocess
- [ ] 5.2 Dobles de backends en tests/ que registran llamadas
