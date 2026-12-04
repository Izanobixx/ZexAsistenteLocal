## ADDED Requirements

### Requirement: Contenido personal solo en el backend local
El sistema MUST enviar toda llamada marcada como personal al backend local (Ollama), con la nube disponible o no, y MUST NOT enviar nada de ella al backend de nube. Si Ollama no responde, MUST fallar con un error que explique cómo arrancarlo, sin llamar a la nube y sin traceback.

#### Scenario: [CA1] Una llamada personal va a local aunque la nube esté disponible
- **WHEN** se pide una respuesta marcada como personal con la nube disponible
- **THEN** responde el backend local con ese prompt y el doble de la nube registra 0 llamadas

#### Scenario: [CA5] Personal con Ollama caído falla con instrucciones
- **WHEN** se pide una respuesta marcada como personal y Ollama no responde
- **THEN** la CLI termina con código distinto de 0, stderr indica cómo arrancar Ollama (comando ollama serve), no contiene Traceback y el doble de la nube registra 0 llamadas

### Requirement: Contenido resumido en la nube con modelo configurable
El sistema SHALL enviar a la nube (claude en modo headless) las llamadas marcadas como resumido cuando claude existe y tiene sesión, usando el modelo de la configuración, haiku por defecto.

#### Scenario: [CA2] Una llamada resumida va a la nube con el modelo por defecto
- **WHEN** se pide una respuesta marcada como resumido, con claude instalado y con sesión, y sin modelo_nube en la configuración
- **THEN** responde el backend de nube con el modelo haiku y el backend local registra 0 llamadas

### Requirement: Fallback a local para contenido resumido
El sistema MUST responder con el backend local cuando una llamada resumida no puede ir a la nube porque claude no existe, no tiene sesión o devuelve un error de límite de uso. MUST avisar del motivo por stderr, y el aviso de no disponibilidad MUST salir una sola vez por ejecución.

#### Scenario: [CA3] Sin claude responde local y el aviso sale una vez
- **WHEN** se hacen dos llamadas resumidas en la misma ejecución y claude no existe o no tiene sesión
- **THEN** ambas las responde el backend local y stderr contiene el aviso de fallback exactamente una vez

#### Scenario: [CA4] Límite de uso de la nube cae a local con aviso
- **WHEN** se pide una respuesta marcada como resumido y la nube devuelve un error de límite de uso
- **THEN** responde el backend local y stderr indica que el motivo es el límite de uso

### Requirement: Modelo local configurable
El sistema SHALL leer el modelo local de la clave modelo_local de la sección llm de config.toml, con llama3.2:3b por defecto, y MUST pedir ese modelo a Ollama.

#### Scenario: [CA6] El modelo local sale de la configuración
- **WHEN** config.toml tiene modelo_local = "otro-modelo" en la sección llm y se usa el backend local
- **THEN** la petición a Ollama lleva el modelo otro-modelo y no llama3.2:3b

### Requirement: Detección de claude en Linux y Windows
El sistema MUST detectar el ejecutable de claude tanto como claude como claude.cmd.

#### Scenario: [CA8] claude.cmd se detecta como claude
- **WHEN** la búsqueda de ejecutables solo encuentra claude.cmd
- **THEN** la detección da por existente claude y devuelve la ruta de claude.cmd

### Requirement: Tests sin backends reales
La suite de tests MUST ejecutarse sin Ollama ni claude instalados, sin red y sin lanzar procesos de claude.

#### Scenario: [CA7] La suite no llama a ningún backend real
- **WHEN** se ejecuta pytest en una máquina sin Ollama ni claude, con el acceso a red y a subprocesos bloqueado por el arnés
- **THEN** todos los tests pasan y el bloqueo no registra ningún intento de conexión ni de lanzar claude u ollama
