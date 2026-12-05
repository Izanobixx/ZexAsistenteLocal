## MODIFIED Requirements

### Requirement: Modelo local configurable
El sistema SHALL leer el modelo local de la clave modelo_local de la sección llm de config.toml, con qwen2.5:3b por defecto (también en el config.toml que crea `zex config`), y MUST pedir ese modelo a Ollama. Toda petición al backend local MUST llevar en `options` temperature igual a 0 y seed igual a 42.

#### Scenario: [CA1] Sin modelo_local en la configuración se pide qwen2.5:3b
- **WHEN** config.toml no tiene la clave modelo_local en la sección llm y se usa el backend local
- **THEN** la petición a Ollama lleva el modelo qwen2.5:3b

#### Scenario: [CA2] zex config crea el fichero con qwen2.5:3b
- **WHEN** no existe config.toml y se ejecuta `zex config`
- **THEN** el config.toml creado tiene `modelo_local = "qwen2.5:3b"` en la sección `[llm]`

#### Scenario: [CA3] Toda llamada local lleva temperatura 0 y semilla 42
- **WHEN** se hace cualquier llamada al backend local
- **THEN** el cuerpo de la petición a Ollama lleva `options` con `temperature` igual a 0 y `seed` igual a 42

#### Scenario: [CA6] El modelo local sale de la configuración
- **WHEN** config.toml tiene modelo_local = "otro-modelo" en la sección llm y se usa el backend local
- **THEN** la petición a Ollama lleva el modelo otro-modelo y no llama3.2:3b

#### Scenario: [CA4] Un modelo_local explícito manda sobre el valor por defecto
- **WHEN** config.toml tiene modelo_local = "otro-modelo" en la sección llm y se usa el backend local
- **THEN** la petición a Ollama lleva el modelo otro-modelo y no qwen2.5:3b
