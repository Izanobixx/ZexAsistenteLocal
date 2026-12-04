## Interfaz
- Módulo src/zex/nucleo/llm.py. Sensibilidad: "personal" | "resumido"; cualquier otro valor lanza ValueError.
- Backend (protocolo): generar(prompt: str, modelo: str) -> str. Implementaciones BackendOllama y BackendClaude.
- Enrutador(config, local, nube, aviso=stderr, buscar=shutil.which) con responder(prompt, sensibilidad) -> str.
- Excepciones: OllamaNoResponde (mensaje con "ollama serve"), NubeNoDisponible, LimiteUso.
- CLI: zex llm "<prompt>" --contenido personal|resumido. Imprime la respuesta; errores a stderr con código 1.
- Config, sección [llm]: modelo_local (llama3.2:3b), modelo_nube (haiku), ollama_url (http://localhost:11434).

## Permisos y datos
- Sin conectores. Nivel lectura: el LLM no actúa sobre nada.
- Personal solo pasa por Ollama local. A la nube solo llega lo marcado resumido.
- No se guardan prompts ni respuestas. Sin secretos nuevos.

## Orden de validación
1. Sensibilidad inválida (ValueError).
2. Personal: solo local. Si Ollama falla, OllamaNoResponde; nunca se toca la nube.
3. Resumido: claude existe, luego sesión, luego llamada. Cualquier fallo cae a local con aviso.
4. Si el fallback a local también falla, OllamaNoResponde.

## Uso de LLM
- No. Este change no escribe prompts de producto, así que no hay evals. La prueba con modelos reales es un humo manual.

## Arnés de test
- Dobles de BackendOllama y BackendClaude en tests/ que registran llamadas. Las pruebas de CLI inyectan el Enrutador.
- Detección: buscar es un doble de shutil.which. El código prueba "claude" y luego "claude.cmd".
- CA7: fixture autouse que bloquea socket.socket.connect y subprocess.Popen y falla si se llama. Va como task.

## Decisiones
- D-003, D-009, D-010 aplicadas; D-005 (lógica en el núcleo, CLI solo formatea); D-006 (rutas y detección en Windows); D-008 (lint solo en src/).
- Tomada: la sesión de claude se comprueba con "claude auth status" (código 0 es sesión), con timeout de 10 s.
- Tomada: el límite de uso se reconoce porque BackendClaude lanza LimiteUso al ver "usage limit" o "rate limit" en la salida de error.
- Tomada: "una vez por ejecución" es una vez por instancia de Enrutador; la CLI crea una por ejecución.
- Tomada: BackendOllama usa HTTP a ollama_url (urllib, sin dependencias nuevas), timeout 120 s.
- Tomada: las claves van en la sección [llm], que se añade a DEFECTO de config.py.

## Fuera de alcance
- Prompts de producto, streaming, tool use, instalar Ollama o claude, ollama pull, cambio de backend en caliente, caché y reintentos.
