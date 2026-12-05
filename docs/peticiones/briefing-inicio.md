# briefing-inicio

Épica: E4 Planificador.

## Qué
Al iniciar sesión, Zex prepara el plan del día (próximas entregas, correos no leídos resumidos y el ranking de `zex hoy`) y lo deja guardado. Izan lo ve con `zex briefing`. El arranque automático se activa y desactiva con una orden de la CLI.

## Por qué
Es el punto 5 del MVP: "cada vez que abres el ordenador te prepara un plan". Sin él, Izan tiene que lanzar tres comandos para reconstruir dónde está. Reutiliza `zex entregas`, `zex correo` y `zex hoy`, así que no añade lógica de negocio nueva. El arranque depende del sistema, por eso va detrás de la interfaz de D-006.

## Criterios de aceptación
- CA1: Dado que el briefing está activado y arranca la sesión, cuando se ejecuta, entonces `zex briefing` guarda en el almacén de datos local un fichero con tres bloques en este orden: entregas próximas, correos no leídos y ranking de `zex hoy`.
- CA2: Dado que `zex briefing` ya guardó el briefing del día actual, cuando lo ejecuto otra vez ese mismo día, entonces no vuelve a resumir los correos (no llama al modelo local) y muestra el guardado con su hora de creación.
- CA3: Dado que nunca se ha descargado el feed de entregas, cuando ejecuto `zex briefing`, entonces el bloque de entregas dice que hay que ejecutar `zex entregas` primero, los otros dos bloques salen igual y el código de salida es 0.
- CA4: Dado que el correo no está configurado, el servidor IMAP no responde o Ollama no está activo, cuando ejecuto `zex briefing`, entonces el bloque de correos muestra el motivo en una línea, los otros dos bloques salen igual y el código de salida es 0.
- CA5: Dado que ejecuto `zex briefing --activar`, cuando termina, entonces existe la entrada de arranque de la plataforma (fichero XDG autostart en Linux, acceso directo en la carpeta de Inicio en Windows) y `zex briefing --desactivar` la borra. Si la plataforma no tiene implementación, stdout avisa de que el arranque no está disponible y el código de salida es 0, sin excepción.
- CA6: Dado que el briefing se ejecuta al arrancar, cuando se procesa, entonces no hace ninguna petición a la nube, no escribe en el correo ni en PoliformaT, y el único fichero que crea es el briefing del día con permisos 600.
- CA7: Dado que el briefing del día anterior está guardado, cuando `zex briefing` se ejecuta en un día nuevo, entonces genera uno nuevo y el anterior se conserva en el almacén.

## Comportamiento del LLM (si aplica)
Este change no añade ningún prompt. El bloque de correos reutiliza el resumen local de `correo-resumen` (D-003, D-010), que corre en Ollama. Ningún texto del briefing sale a la nube. Lo que el modelo local no pueda resumir se muestra como "sin resumen" y no se inventa. Qué es un buen resultado lo fijan las evals de `correo-resumen`, no este change.

## Permisos y datos
- Conectores: correo con nivel lectura (IMAP, lo que ya usa `zex correo`); uni con lectura del almacén local. Ninguno con escritura.
- Datos personales: resúmenes de correos y entregas. El briefing del día se guarda en el directorio de datos de la plataforma (D-006) con permisos 600, junto a `zex.db`. Se borran con el resto de datos locales, no se sincronizan.
- Plataformas (D-006): la ruta del briefing y la entrada de arranque se resuelven con platformdirs o equivalente. Linux: XDG autostart. Windows: carpeta de Inicio del usuario. Los tests de la lógica no dependen de la plataforma; la entrada de arranque se prueba con un doble del sistema de ficheros.

## Fuera de alcance
- Notificación de escritorio o ventana con el briefing: va en el overlay (E5, v2).
- Arranque en macOS: no se prueba (SPEC.md).
- Briefing con redacción de la nube: el texto del briefing es plantilla y resúmenes locales.
- Correos en el ranking o reordenar las entregas: lo ya decidido en `plan-hoy`.
- Briefing en varios momentos del día: solo al iniciar sesión y cuando se pide con `zex briefing`.
