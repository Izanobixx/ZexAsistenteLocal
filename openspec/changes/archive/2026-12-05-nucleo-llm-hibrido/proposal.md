## Why
D-003 y D-009 fijan un LLM híbrido. Los changes de correo, plan y briefing necesitan una interfaz única antes de escribir prompts, para que la regla de privacidad (lo personal no sale del equipo) viva en un solo sitio.

## What Changes
- Interfaz de LLM en el núcleo con backend local (Ollama) y de nube (claude headless).
- Enrutado por sensibilidad: personal solo a local; resumido a la nube con fallback a local y aviso único.
- Sección [llm] en config.toml (modelo_local, modelo_nube, ollama_url).
- Comando zex llm para pedir una respuesta a cualquiera de los dos.
- Arnés de test que bloquea red y subprocesos.

Criterios cubiertos: CA1 a CA8.

Impacto: capacidad nucleo (requisitos nuevos, ninguno modificado). Los changes futuros de correo, plan y briefing dependen de esta interfaz.
