---
description: Construye UN change con la spec sellada (tests y evals, código y QA) con sus puertas (Izan o, en modo autónomo, el agente aprobador). Uso: /construir <change>
argument-hint: <change>
disable-model-invocation: true
allowed-tools: Bash(node scripts/estado.mjs:*), Bash(node scripts/esqueletos.mjs:*), Bash(git switch:*), Bash(git branch:*), Bash(git add:*), Bash(git commit:*), Bash(git push -u origin:*), Bash(gh pr create:*)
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
- Commit de tests/aceptacion/, evals/, tests/fixtures/ (si existen) y docs/aprobaciones/: "test(<capacidad>): tests de aceptación de $ARGUMENTS". El autor-tests no puede hacer commits: si no lo haces tú, la PR sale sin tests.
- OK_CON_SUPUESTOS o VERDES ANTES DE PROGRAMAR: díselo a la persona en una línea y sigue.
- BLOQUEADO: muestra el motivo y PARA.

### Paso 3: Código (tests INTACTO)
- Subagente programador con change=$ARGUMENTS (y qa=docs/trabajo/qa-$ARGUMENTS.md si vienes de un RECHAZADO).
- SPEC-DESVIADA porque fallan tests de changes anteriores que esperan justo el comportamiento que este change cambia a propósito (lo anuncia la sección "Modifica" de la petición): subagente autor-tests con change=$ARGUMENTS y ajustar=<lista de esos tests>; commit de los tests ajustados ("test(<capacidad>): ajusta tests anteriores a $ARGUMENTS") y vuelve a lanzar al programador. Solo una vez por change; si vuelve a pasar, PARA.
- ROJO, SPEC-DESVIADA (por otro motivo) o EVALS-BAJO: muestra el motivo y PARA. Decide una persona; si hay que corregir la spec, se vuelve al paso 1 (la spec se sella de nuevo).

### Paso 4: Tareas (programador en VERDE)
- Marca [x] en openspec/changes/$ARGUMENTS/tasks.md las tasks que docs/trabajo/impl-$ARGUMENTS.md da por hechas. Nada más.
- Commit de tasks.md y docs/trabajo/impl-$ARGUMENTS.md: "docs(trabajo): tasks e informe de implementación de $ARGUMENTS". Va antes del revisor para que el diff que revisa sea el definitivo.

### Paso 5: QA
- Subagente revisor con change=$ARGUMENTS.
- Lee solo la primera línea de docs/trabajo/qa-$ARGUMENTS.md o el VEREDICTO del mensaje final.
- RECHAZADO: vuelve al paso 3 con qa. Como máximo 2 rechazos; al tercero, PARA y pide ayuda.
- APROBADO (diff vigente): commit de docs/trabajo/ y docs/aprobaciones/ ("docs(trabajo): QA de $ARGUMENTS"; no cambia el diff revisado, esas carpetas están excluidas del hash) y sigue.

### Paso 6: PUERTA FINAL
Modo AUTÓNOMO (existe .claude/autonomo):
- Subagente aprobador con change=$ARGUMENTS y puerta=final. Lee solo su APROBACION y su RUTA.
- RECHAZADA: vuelve al paso 3 pasando al programador qa=docs/trabajo/aprobacion-$ARGUMENTS-final.md, y después repite los pasos 4, 5 y 6. Estos rechazos cuentan junto con los del revisor: como máximo 2 en total; al tercero, PARA y avisa a Izan.
- APROBADA:
  1. Commit del informe del aprobador (docs/trabajo/): "docs(trabajo): aprobación de $ARGUMENTS".
  2. `openspec archive $ARGUMENTS --yes` y commit de openspec/: "chore(spec): archiva $ARGUMENTS". Así la PR ya trae openspec/specs/ actualizado y nadie toca main después. `git status` tiene que quedar limpio.
  3. `git push -u origin $ARGUMENTS`.
  4. `gh pr create --base main --head $ARGUMENTS --title "<tipo>(<capacidad>): <qué hace el change>" --body-file docs/trabajo/aprobacion-$ARGUMENTS-final.md`.
  5. Resume en 5 líneas (escenarios, tests, evals, rechazos, hallazgos MEDIA/BAJA), da la URL de la PR y PARA: el merge lo hace Izan.

Modo manual:
- Resume en 5 líneas: escenarios, tests, evals, intentos en rojo, rechazos y hallazgos MEDIA/BAJA.
- `openspec archive $ARGUMENTS --yes` y commit de openspec/: "chore(spec): archiva $ARGUMENTS".
- Indica: "revisa el diff y el informe de QA; si te convence, abre el PR (git push -u origin $ARGUMENTS) y fusiónalo con el CI en verde". No hagas push ni abras el PR tú. PARA.

### Paso 7: Tras el merge
- `git switch main` y `git pull`. La spec ya llegó archivada en la PR.
- Recomienda /clear.

Al final de cada paso, una línea: qué se ha hecho y qué toca. Solo muestras contenido de ficheros en las puertas.
