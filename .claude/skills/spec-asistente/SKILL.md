---
name: spec-asistente
description: Cómo escribir un change de OpenSpec en este proyecto (delta de spec, design.md, tasks.md y proposal.md), también en modo cambio. Úsalo al crear o corregir openspec/changes/<change>/.
---

# Change de OpenSpec

## specs/<capacidad>/spec.md (delta)
    ## ADDED Requirements
    ### Requirement: Resumen diario de correos no leídos
    El sistema MUST generar un resumen de los correos no leídos de las últimas 24 h, agrupado por remitente, sin marcar ningún correo como leído.

    #### Scenario: [CA1] Tres correos no leídos dan un resumen con tres entradas
    - **WHEN** el buzón tiene 3 correos no leídos de las últimas 24 h y se pide el resumen
    - **THEN** el resumen tiene 3 entradas con remitente y asunto, y los 3 correos siguen sin leer

- Un Requirement por comportamiento, siempre con SHALL o MUST.
- Un Scenario por criterio de aceptación de la petición, con título "[CAn] <descripción>". Exactamente cuatro #. El script de esqueletos lee estas líneas y los tests llevan el título idéntico.
- WHEN y THEN concretos y comprobables de forma determinista. Lo que dependa del LLM ("el resumen es fiel", "el tono es adecuado") no va en un THEN: va a "Uso de LLM" del design y se mide con evals.
- Capacidades orientativas: correo, uni (PoliformaT), calendario, planificador, automatizaciones, nucleo (configuración, permisos, almacén, LLM).

## design.md (40 líneas como máximo, en viñetas)
- Interfaz: funciones, comandos de CLI o endpoints que se crean, con entradas y salidas.
- Permisos y datos: qué conectores usa, con qué permiso (lectura / borrador / escritura), qué datos personales toca, dónde se guardan y cuánto tiempo. Escritura solo si la petición lo pide y siempre con confirmación (D-001).
- Orden de validación: qué se comprueba primero cuando fallan varias cosas.
- Uso de LLM: "no", o "sí" con qué tarea hace el modelo, qué entra en el prompt, qué se considera éxito y el umbral de evals (por defecto 0.8).
- Arnés de test: cómo sustituyen los tests los conectores y el LLM (dobles, fixtures en tests/fixtures/). Nada de red real. Si hace falta ampliar el arnés, va como task.
- Decisiones: D-xxx aplicadas.
- Fuera de alcance.

## tasks.md
    ## 1. Núcleo
    - [ ] 1.1 Interfaz ConectorCorreo con método no_leidos(desde) en src/asistente/conectores/base.py
    ## 2. Resumen
    - [ ] 2.1 Función resumir(correos, llm) en src/asistente/correo/resumen.py
- Pequeñas, ordenadas y comprobables. Sin tareas de tests de aceptación, evals ni de validar la spec.
- Si el change es el primero con LLM, incluye una task para el runner de evals (skill evals).

## proposal.md
Encabezados en inglés, como exige OpenSpec: `## Why` y `## What Changes`. Debajo, en español: por qué, qué cambia, criterios que cubre e impacto en otras capacidades. Media página como máximo.

## Modo cambio
Cuando la petición modifica algo que ya existe en openspec/specs/:
- ## MODIFIED Requirements: copia el requisito ENTERO y edítalo. Un MODIFIED parcial pierde texto al archivar.
- Escenarios en un MODIFIED (D-007): los que no cambian se copian con su título exacto, aunque su [CAn] coincida con un CA de la petición nueva: ya tienen test en su change y el script de esqueletos los salta. Los nuevos llevan los CA de la petición nueva. Un escenario antiguo que cambia de texto cuenta como nuevo: cámbiale también el título a un CA de la petición nueva.
- ## REMOVED Requirements con el nombre exacto y una línea **Reason:**.
- En design.md, qué tests de changes anteriores quedan afectados (los del mismo requisito).
- La spec cambia antes que el código. Nunca se parchea por fuera.

## Antes de terminar
`openspec validate <change> --strict`, hasta que pase (3 intentos como máximo).
