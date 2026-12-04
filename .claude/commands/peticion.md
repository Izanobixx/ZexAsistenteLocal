---
description: Escribe la petición de UN change del roadmap de SPEC.md a partir de su épica. Uso: /peticion <change>
argument-hint: <change>
disable-model-invocation: true
allowed-tools: Bash(node scripts/estado.mjs:*), Bash(git switch:*), Bash(git branch:*), Bash(git add:*), Bash(git commit:*)
---

Change: $ARGUMENTS. La petición la escribe esta sesión (no un subagente): solo la sesión principal puede escribir en docs/peticiones/.

### Paso 0: Rama
- Si la rama actual no es $ARGUMENTS: `git switch $ARGUMENTS`, o `git switch -c $ARGUMENTS` desde main si no existe.
- Si ya existe docs/peticiones/$ARGUMENTS.md, no la toques: termina.

### Paso 1: Contexto (lee solo lo necesario)
1. SPEC.md: la fila de la épica que nombra $ARGUMENTS en la tabla de épicas, el MVP, los non-goals y el modelo de permisos.
2. docs/memoria/decisiones.md.
3. openspec/specs/: qué capacidades existen ya (lista con Glob; lee solo las que este change usa).
4. docs/peticiones/_plantilla.md y, como ejemplo de nivel de detalle, una petición anterior.

### Paso 2: Escribir docs/peticiones/$ARGUMENTS.md
- Sigue la plantilla y la skill sin-slop.
- Solo lo que la épica pide para este change. Si la épica tiene varios changes, este cubre únicamente su parte; el resto queda en "Fuera de alcance".
- Criterios de aceptación concretos y comprobables, entre 4 y 9. Cada uno será un test.
- Si el change usa un LLM, rellena "Comportamiento del LLM" con lo que es un buen resultado y lo que nunca debe hacer (incluida la inyección de prompt).
- Permisos y datos: el nivel mínimo que hace falta (D-001) y qué datos personales toca.
- Plataformas (D-006): nada exclusivo de un sistema.
- Quita la sección "Modifica" salvo que el change cambie requisitos que ya están en openspec/specs/: si la dejas, /spec trabaja en modo cambio.
- Si para escribirla hace falta una decisión que no está en decisiones.md ni en SPEC.md, no la tomes: termina con "AUTOPILOTO: PARADO falta decidir <qué>".

### Paso 3: Commit
- `node scripts/slop.mjs docs/peticiones/$ARGUMENTS.md` debe salir limpio.
- Commit: "docs(peticion): $ARGUMENTS".

El aprobador revisa la petición junto con la spec en la puerta spec.
