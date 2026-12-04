# nucleo-robustez

Épica: E1 Núcleo.

## Qué
`zex config` no muestra nunca un secreto, sea del tipo que sea, y ante cualquier fallo de configuración o de entorno termina con un mensaje claro y un código de salida definido, nunca con un traceback.

## Por qué
La revisión de `nucleo-config-cli` dejó hallazgos pendientes (un MEDIA y varios BAJA). Antes de añadir el LLM y los conectores, que manejarán datos personales, el núcleo tiene que ser fiable con entradas raras y en Windows.

## Criterios de aceptación
- CA1: Dado un config.toml con una clave de secreto (`password`, `token`, `secret` o `api_key` en el nombre) cuyo valor no es una cadena (por ejemplo `api_key = 12345`, una lista o una tabla), cuando ejecuto `zex config`, entonces su valor sale como `****`, el valor original no aparece en ninguna salida y se avisa igual que con una cadena.
- CA2: Dado que la plataforma es Windows y falta `APPDATA` o `LOCALAPPDATA` en el entorno, cuando ejecuto `zex config`, entonces stderr dice qué variable falta, el código de salida es 3 y no hay traceback.
- CA3: Dado un config.toml que no se puede leer (no es UTF-8, o no hay permiso de lectura), cuando ejecuto `zex config`, entonces stderr indica la ruta y el motivo, el código de salida es 2, no hay traceback y el fichero no se modifica.
- CA4: Dado un config.toml con una clave `_env` cuyo valor no es una cadena, cuando ejecuto `zex config`, entonces esa línea indica `(valor no válido: debe ser el nombre de una variable)` y el código de salida es 0.
- CA5: Dada una plataforma inyectada distinta de la real, cuando se crean la configuración y el almacén, entonces los permisos (700 y 600) se aplican según la plataforma inyectada y no según la máquina en la que se ejecuta.
- CA6: Dado un TOML mal formado, cuando ejecuto `zex config`, entonces stderr contiene la ruta del fichero y el texto `línea 3` cuando el error está en la línea 3 (comprobación exacta, no solo el número).

## Comportamiento del LLM (si aplica)
No aplica.

## Permisos y datos
- Sin conectores. Mismos ficheros que `nucleo-config-cli`.
- Ningún valor de una clave de secreto aparece nunca en stdout ni en stderr.

## Notas para el arquitecto
- Códigos de salida: 0 correcto, 2 configuración inválida o ilegible, 3 entorno incompleto. Documentarlos en design.md.
- La plataforma se pasa a las funciones del núcleo que aplican permisos, igual que ya se pasa a `directorios`. Nada de `sys.platform` dentro del núcleo.
- Añadir ruff al grupo dev de pyproject.toml con una configuración mínima, para que el revisor pueda pasar el lint.

## Modifica (solo para /cambio)
Requisitos de la capacidad `nucleo` creados por `nucleo-config-cli`: enmascarar secretos literales (amplía a cualquier tipo), error ante TOML mal formado (amplía a ficheros ilegibles) y directorios según la plataforma (error si falta el entorno en Windows).

## Fuera de alcance
- Editar la configuración desde la CLI.
- Validar el contenido de las claves (URLs, puertos).
- Llavero del sistema.
