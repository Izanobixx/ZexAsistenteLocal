---
description: Construye UN change con la spec sellada (tests y evals, código y QA) con sus puertas humanas. Uso: /construir <change>
argument-hint: <change>
disable-model-invocation: true
allowed-tools: Bash(node scripts/estado.mjs:*), Bash(node scripts/esqueletos.mjs:*), Bash(git switch:*), Bash(git branch:*)
---

## Estado (generado; no explores)
!`node scripts/estado.mjs $ARGUMENTS`

Change: $ARGUMENTS. Eres el orquestador: delegas y pasas RUTAS. No escribes código, specs, tests ni evals.
Lanza cada subagente en primer plano y espera su resultado. A cada uno, SOLO sus parámetros (change, qa) y rutas; nunca contenido de ficheros.
De cada subagente lees únicamente su línea ESTADO (o VEREDICTO) y su RUTA. No abras sus informes salvo en las puertas.
Retoma desde el primer paso que el estado no dé por hecho. Para comprobar en cualquier momento: `node scripts/estado.mjs $ARGUMENTS`.

### Paso 0: Rama
- Si la rama actual no es $ARGUMENTS: `git switch $ARGUMENTS`.

### Paso 1: Spec
- Si la spec no sale INTACTO (NO_EXISTE, SIN_SELLO o ROTO): sigue .claude/commands/spec.md (léelo con Read) y PARA en su puerta. No sigues sin spec sellada.

### Paso 2: Tests y evals (spec INTACTO y tests NO_EXISTE o SIN_SELLO)
- Si tests NO_EXISTE: `node scripts/esqueletos.mjs $ARGUMENTS`. Si salen SIN_SELLO (esqueleto de una ejecución anterior), no lo regeneres.
- Subagente autor-tests con change=$ARGUMENTS.
- Comprueba con el estado que los tests (y las evals, si el arquitecto dijo LLM: sí) salen INTACTO: los sella el hook.
- OK_CON_SUPUESTOS o VERDES ANTES DE PROGRAMAR: díselo a la persona en una línea y sigue.
- BLOQUEADO: muestra el motivo y PARA.

### Paso 3: Código (tests INTACTO)
- Subagente programador con change=$ARGUMENTS (y qa=docs/trabajo/qa-$ARGUMENTS.md si vienes de un RECHAZADO).
- ROJO, SPEC-DESVIADA o EVALS-BAJO: muestra el motivo y PARA. Decide una persona; si hay que corregir la spec, se vuelve al paso 1 (la spec se sella de nuevo).

### Paso 4: Tareas (programador en VERDE)
- Marca [x] en openspec/changes/$ARGUMENTS/tasks.md las tasks que docs/trabajo/impl-$ARGUMENTS.md da por hechas. Nada más.

### Paso 5: QA
- Subagente revisor con change=$ARGUMENTS.
- Lee solo la primera línea de docs/trabajo/qa-$ARGUMENTS.md o el VEREDICTO del mensaje final.
- RECHAZADO: vuelve al paso 3 con qa. Como máximo 2 rechazos; al tercero, PARA y pide ayuda.
- APROBADO (diff vigente): sigue.

### Paso 6: PUERTA FINAL
- Resume en 5 líneas: escenarios, tests, evals, intentos en rojo, rechazos y hallazgos MEDIA/BAJA.
- Indica: "revisa el diff y el informe de QA; si te convence, abre el PR (git push -u origin $ARGUMENTS) y fusiónalo con el CI en verde". No hagas push ni abras el PR tú. PARA.

### Paso 7: Tras el merge (cuando la persona lo confirme)
- `git switch main`; la persona hace `git pull`.
- `openspec archive $ARGUMENTS --yes` y commit "chore(spec): archiva $ARGUMENTS". Pide a la persona que haga el push.
- Recomienda /clear.

Al final de cada paso, una línea: qué se ha hecho y qué toca. Solo muestras contenido de ficheros en las puertas.
