## MODIFIED Requirements

### Requirement: Almacén SQLite con versión de esquema
El sistema MUST crear `zex.db` en el directorio de datos de la plataforma con una tabla `schema_version` (una fila, versión 1) al ejecutar cualquier subcomando que termine con código 0 cuando no existe, y MUST conservar el fichero y sus datos en ejecuciones posteriores. Un subcomando que necesita una versión posterior MUST migrar hasta ella en una transacción, con una sola fila en `schema_version` y sin tocar las tablas y filas que había, y MUST NOT bajar la versión.

#### Scenario: [CA7] El almacén se crea una vez y se conserva
- **WHEN** no existe `zex.db` y se ejecuta `zex config` dos veces, insertando entre medias una fila en una tabla de prueba del almacén
- **THEN** tras la primera ejecución existe `zex.db` con `schema_version` con una fila de versión 1 y, en Linux, el directorio de datos tiene permisos 700 y `zex.db` tiene 600, y tras la segunda sigue habiendo una sola fila de versión 1 y la fila de prueba sigue presente
