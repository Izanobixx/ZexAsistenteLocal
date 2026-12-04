# nucleo-config-cli

Épica: E1 Núcleo.

## Qué
Existe un comando `zex` instalable con uv que lee una configuración local, prepara el almacén SQLite y lo muestra con `zex config`. Es el esqueleto sobre el que se montan todas las demás peticiones.

## Por qué
Todas las épicas del MVP necesitan configuración (URL del iCal, servidor IMAP, modelos), un sitio donde guardar datos y una CLI. Hacerlo primero y bien evita que cada change se invente lo suyo, y deja fijada la regla de secretos desde el día 1.

## Criterios de aceptación
- CA1: Dado Zex instalado, cuando ejecuto `zex --version`, entonces imprime `zex <versión>` y termina con código 0.
- CA2: Dado que no existe fichero de configuración, cuando ejecuto `zex config`, entonces crea `config.toml` con los valores por defecto en el directorio de configuración de la plataforma (CA8) e imprime la ruta creada. En Linux, con permisos 600.
- CA3: Dado un config.toml válido, cuando ejecuto `zex config`, entonces muestra cada clave con su valor y termina con código 0.
- CA4: Dado un config.toml con TOML mal formado, cuando ejecuto `zex config`, entonces imprime un error que indica el fichero y la línea, termina con código 2 y no modifica el fichero.
- CA5: Dado un config.toml en el que una clave cuyo nombre contiene `password`, `token`, `secret` o `api_key` tiene un valor literal, cuando ejecuto `zex config`, entonces muestra ese valor enmascarado (`****`) y avisa de que los secretos van en variables de entorno (clave `<nombre>_env`).
- CA6: Dado un config.toml con `imap_password_env = "ZEX_IMAP_PASSWORD"`, cuando ejecuto `zex config`, entonces muestra si la variable está definida (`definida` / `no definida`) sin mostrar nunca su valor.
- CA7: Dado que no existe el almacén, cuando ejecuto cualquier comando de Zex, entonces se crea `zex.db` en el directorio de datos de la plataforma (CA8) con una tabla de versión de esquema; en una segunda ejecución no se recrea ni se pierden datos.
- CA8: Los directorios dependen de la plataforma (D-006):
  - Linux: `$XDG_CONFIG_HOME/zex` y `$XDG_DATA_HOME/zex`; si no están definidas, `~/.config/zex` y `~/.local/share/zex`.
  - Windows: `%APPDATA%\zex` para la configuración y `%LOCALAPPDATA%\zex` para los datos.
- CA9: Dada una ruta con espacios o caracteres no ASCII en el directorio del usuario (por ejemplo `C:\Users\José Pérez`), cuando ejecuto `zex config`, entonces funciona igual que con una ruta normal.

## Comportamiento del LLM (si aplica)
No aplica. La interfaz de LLM híbrida es la petición siguiente (`nucleo-llm-hibrido`).

## Permisos y datos
- Conectores: ninguno.
- Escribe solo en el directorio de configuración y en el de datos de Zex. En Linux, config.toml con permisos 600; en Windows, los permisos por defecto del perfil del usuario.
- Ningún secreto en ficheros: el config guarda el nombre de la variable de entorno, no el valor.

## Notas para el arquitecto
- Paquete `zex` en src/zex/ con entry point `zex` en pyproject.toml (D-002, D-005).
- La CLI solo formatea: la lógica de configuración y almacén vive en el núcleo y es testeable sin subprocess (por ejemplo, `main(argv, entorno)` con directorios temporales).
- Biblioteca estándar siempre que se pueda (tomllib, sqlite3, argparse, pathlib). Para los directorios, platformdirs es aceptable si simplifica.
- Los tests no dependen del sistema en que se ejecutan: la plataforma y las variables de entorno se inyectan, así CA8 se prueba para Linux y para Windows desde cualquier máquina.
- Mensajes de la CLI según la skill sin-slop.

## Fuera de alcance
- `zex config` no edita valores: se edita el fichero a mano.
- LLM, conectores (iCal, IMAP) y `zex hoy`.
- Migraciones de esquema más allá de crear la versión 1.
- Llavero del sistema (keyring): de momento, solo variables de entorno.
