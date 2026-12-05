## ADDED Requirements

### Requirement: Briefing del día guardado con tres bloques
El sistema MUST generar con `zex briefing` el briefing del día y guardarlo en el directorio de datos local como un fichero con tres bloques en este orden: entregas próximas, correos no leídos resumidos y ranking de `zex hoy`.

#### Scenario: [CA1] El briefing guarda un fichero con los tres bloques en orden
- **WHEN** hay entregas guardadas, correos no leídos y el modelo local responde, y se ejecuta `zex briefing` como lo hace el arranque de la sesión
- **THEN** existe en el directorio de datos un fichero del día con los bloques de entregas, correos y ranking, en ese orden, y el código de salida es 0

### Requirement: Un briefing por día sin repetir el resumen
El sistema MUST mostrar el briefing guardado del día, con su hora de creación, cuando `zex briefing` se ejecuta de nuevo ese mismo día, y SHALL NOT llamar al modelo local ni al buzón.

#### Scenario: [CA2] La segunda ejecución del día muestra lo guardado sin llamar al modelo
- **WHEN** `zex briefing` ya guardó el briefing de hoy y se ejecuta otra vez ese día con un modelo que registra sus llamadas
- **THEN** stdout muestra el briefing guardado con su hora de creación y el modelo no recibe ninguna llamada

### Requirement: Bloque de entregas sin descarga previa
El sistema MUST indicar en el bloque de entregas que hay que ejecutar `zex entregas` primero cuando nunca se ha descargado el feed, mostrar igual los otros dos bloques y terminar con código 0.

#### Scenario: [CA3] Sin feed descargado el bloque de entregas pide zex entregas
- **WHEN** el almacén no tiene ninguna descarga del feed y se ejecuta `zex briefing`
- **THEN** el bloque de entregas dice que hay que ejecutar `zex entregas` primero, los bloques de correos y ranking salen y el código de salida es 0

### Requirement: Bloque de correos con el motivo del fallo
El sistema MUST mostrar en una línea el motivo en el bloque de correos cuando el correo no está configurado, el servidor IMAP no responde u Ollama no está activo, mostrar igual los otros dos bloques y terminar con código 0.

#### Scenario: [CA4] Un fallo del correo o de Ollama deja una línea de motivo y el resto sale
- **WHEN** se ejecuta `zex briefing` en tres casos: sin correo configurado, con un servidor IMAP que no responde y con Ollama sin responder
- **THEN** en cada caso el bloque de correos es una línea con el motivo, los bloques de entregas y ranking salen y el código de salida es 0

### Requirement: Activar y desactivar el arranque
El sistema MUST crear con `zex briefing --activar` la entrada de arranque de la plataforma (fichero XDG autostart en Linux, acceso directo en la carpeta de Inicio en Windows) y borrarla con `zex briefing --desactivar`. Donde la plataforma no tiene implementación, MUST avisar en stdout de que el arranque no está disponible y terminar con código 0 sin excepción.

#### Scenario: [CA5] Activar crea la entrada de arranque, desactivar la borra y una plataforma sin soporte avisa
- **WHEN** se ejecuta `zex briefing --activar` y luego `zex briefing --desactivar` con un sistema de ficheros de prueba en Linux y en Windows, y `zex briefing --activar` en una plataforma sin implementación
- **THEN** tras activar existe la entrada de la plataforma, tras desactivar ya no existe, y en la plataforma sin implementación stdout avisa de que el arranque no está disponible y el código de salida es 0

### Requirement: Briefing de solo lectura, local y con un único fichero
El sistema MUST ejecutar el briefing sin ninguna petición a la nube, sin escribir en el correo ni en PoliformaT, y el único fichero que crea MUST ser el briefing del día con permisos 600.

#### Scenario: [CA6] El briefing no usa la nube, no escribe fuera y crea solo su fichero con permisos 600
- **WHEN** se ejecuta `zex briefing` con una nube, un buzón y un descargador de prueba que registran sus llamadas
- **THEN** la nube no recibe llamadas, el buzón no recibe comandos de escritura, el descargador no se llama, el único fichero nuevo es el briefing del día y sus permisos son 600

### Requirement: Un briefing nuevo cada día conservando los anteriores
El sistema MUST generar un briefing nuevo cuando `zex briefing` se ejecuta en un día distinto al del último guardado, y MUST conservar los anteriores en el almacén.

#### Scenario: [CA7] En un día nuevo se genera otro briefing y el anterior se conserva
- **WHEN** el briefing de ayer está guardado y se ejecuta `zex briefing` hoy
- **THEN** existe un briefing de hoy generado de nuevo y el de ayer sigue en el directorio de datos sin cambios
