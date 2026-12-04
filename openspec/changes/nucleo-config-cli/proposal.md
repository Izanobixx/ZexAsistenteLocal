## Por qué
Todas las épicas del MVP necesitan configuración, un almacén local y una CLI. Fijarlos primero evita que cada change invente lo suyo y deja la regla de secretos (solo variables de entorno) desde el día 1.

## Qué cambia
- Comando `zex` instalable con uv: `zex --version` y `zex config`.
- Configuración en `config.toml`, creada con valores por defecto si falta, con error claro (fichero y línea) si está mal formada.
- Los secretos literales se enmascaran y se avisa; las claves `<nombre>_env` muestran si la variable está definida, nunca su valor.
- Almacén SQLite `zex.db` con tabla `schema_version`, creado una sola vez.
- Directorios por plataforma (Linux XDG, Windows APPDATA y LOCALAPPDATA) con soporte de rutas con espacios y no ASCII (D-006).

## Criterios que cubre
CA1 a CA9 de docs/peticiones/nucleo-config-cli.md, un Scenario por criterio, todos en la capacidad `nucleo`.

## Impacto
- Primera capacidad: crea `openspec/specs/nucleo/`. No modifica ninguna otra.
- Los changes siguientes (conectores, LLM) añaden claves a la config y tablas al almacén. Las claves de modelos se definen en `nucleo-llm-hibrido`.
- Sin conectores ni LLM: no hay permisos de lectura, borrador ni escritura implicados.
