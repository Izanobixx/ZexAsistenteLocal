## Why
La revisión de `nucleo-config-cli` dejó hallazgos pendientes: un secreto que no es una cadena se imprime tal cual, la falta de `APPDATA` en Windows acaba en traceback, un `config.toml` ilegible también, y los permisos dependen de la máquina y no de la plataforma inyectada. Antes de que lleguen el LLM y los conectores, que manejan datos personales, el núcleo tiene que fallar con mensajes claros y no filtrar secretos.

## What Changes
- `zex config` enmascara como `****` el valor de cualquier clave de secreto, sea del tipo que sea, y avisa igual que con una cadena. Una lista que contiene un secreto o una `_env` no válida a cualquier profundidad sale entera como `****`.
- `config.toml` ilegible (no UTF-8 o sin permiso) da código 2 con ruta y motivo, sin tocar el fichero. El TOML mal formado da la ruta y el texto `línea N` exacto.
- En Windows, si falta `APPDATA` o `LOCALAPPDATA`, código 3 con la variable que falta. `--version` y el uso incorrecto de la CLI se resuelven antes y no cambian.
- Las claves `_env` con un valor que no es una cadena se marcan como no válidas sin mostrar el valor.
- Los permisos 700 y 600 siguen a la plataforma que reciben las funciones del núcleo.
- ruff en las dependencias de desarrollo, exigido solo sobre src/ (D-008).

Se modifican (MODIFIED) "Enmascarar secretos literales", "Error ante TOML mal formado" y "Directorios según la plataforma", como pide la petición, y "Estado de las variables de entorno de secretos", que pasa a aplicarse solo a valores cadena fuera de listas. "Permisos según la plataforma recibida" es nuevo (ADDED). Los escenarios antiguos de esos requisitos se copian con su título exacto, como exige OpenSpec, y no generan tests nuevos (D-007).

Criterios que cubre: CA1 a CA6 de docs/peticiones/nucleo-robustez.md, un Scenario por criterio, en la capacidad `nucleo`.

Impacto: solo `nucleo`. Cambian las firmas de `crear_config_defecto` y `abrir_almacen` (reciben la plataforma). Ningún test de `nucleo-config-cli` deja de valer. Sin conectores ni LLM.
