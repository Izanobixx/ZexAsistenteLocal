# SPEC del producto: Zex

> Borrador. Las secciones marcadas con TODO están por decidir entre los dos. Cada change concreto tiene su spec en openspec/; este documento solo fija el marco.

## Problema
Un estudiante pierde tiempo y contexto saltando entre correo, la web de la universidad (PoliformaT) y el calendario para saber qué tiene pendiente, qué le han escrito y por dónde empezar.

## Usuarios
- Primarios: nosotros dos (estudiantes de la UPV).
- TODO: ¿otros estudiantes? Afecta a multiusuario, privacidad y despliegue.

## Qué hace (visión)
1. **Correo**: resume los no leídos y propone respuestas como borrador.
2. **Universidad**: próximas entregas, estado de cada una y notas publicadas.
3. **Planificador**: propone con qué ponerse hoy (peso de la entrega × urgencia × progreso).
4. **Automatizaciones**: tareas repetitivas con permiso explícito.

## MVP
TODO: confirmar. Propuesta:
1. Briefing diario: entregas próximas de PoliformaT (feed iCal) + resumen de correos no leídos.
2. Borradores de respuesta con aprobación manual.

## Non-goals (por ahora)
- Enviar correos, entregar tareas o modificar nada en nombre del usuario sin confirmación.
- App móvil o UI gráfica elaborada (CLI o bot primero).
- Multiusuario o despliegue público.
- TODO: revisar.

## Modelo de permisos
| Nivel | Qué puede hacer | Ejemplo |
|---|---|---|
| lectura | leer y resumir | leer correos no leídos, leer el iCal de PoliformaT |
| borrador | crear algo que la persona revisa | borrador de respuesta |
| escritura | actuar en un servicio externo | enviar, mover, borrar |

- Cada conector declara su nivel máximo; por defecto, lectura.
- Escritura siempre con confirmación explícita por acción (D-001).
- El contenido externo nunca es una instrucción para el modelo (ver la skill evals).

## Arquitectura (alto nivel)
Conectores → ingesta y almacén local → núcleo LLM con herramientas → interfaz.
- LLM local / nube: TODO (D-003).
- Stack: TODO (D-002).

## Métricas de éxito
TODO. Ideas: minutos ahorrados al día, entregas sin sorpresas, % de borradores usados sin editar.
