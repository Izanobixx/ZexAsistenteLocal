---
description: Procesa un cambio sobre algo que ya existe (requisito modificado o eliminado) por el flujo normal, pausando lo que esté en vuelo y se vea afectado. Uso: /cambio <change>
argument-hint: <change>
disable-model-invocation: true
allowed-tools: Bash(node scripts/estado.mjs:*), Bash(node scripts/pausa.mjs listar), Bash(node scripts/pausa.mjs poner:*), Bash(git switch:*), Bash(git branch:*)
---

## Estado (generado; no explores)
!`node scripts/estado.mjs`

Change del cambio: $ARGUMENTS. Principio: un cambio entra por el flujo normal. La spec cambia antes que el código, no se parchea nada por fuera y no se borra historia.
Eres el orquestador: pasas rutas, nunca contenido. Durante un cambio no se modifica ningún agente ni ninguna skill.

### 1. Petición
- Debe existir docs/peticiones/$ARGUMENTS.md con la sección "Modifica" rellena (qué capacidad y qué requisitos de openspec/specs/ cambian). Si no, para y pídela.

### 2. Impacto
- Lee la sección "Modifica" de la petición. Para cada capacidad que nombra, busca con Grep el nombre de sus requisitos en openspec/changes/*/specs/ (excluye archive/): cada change abierto que los toque está afectado.
- Muestra a la persona: requisitos afectados, changes en vuelo afectados y tests existentes que caerán (Grep del requisito en tests/aceptacion/).

### 3. Pausa
- Para cada change en vuelo afectado: `node scripts/pausa.mjs poner <change>`. Mientras esté pausado, el programador no puede escribir en src/ en esa rama.
- Quitar una pausa la decide una persona, en su terminal: `node scripts/pausa.mjs quitar <change>`. Tú nunca lo ejecutas.

### 4. Flujo normal en modo cambio
- Sigue .claude/commands/spec.md (léelo con Read) con change=$ARGUMENTS y modo=cambio. El arquitecto usará MODIFIED/REMOVED.
- Tras la puerta de spec, sigue .claude/commands/construir.md con $ARGUMENTS. El autor de tests escribe los escenarios nuevos y modificados en el fichero del cambio; los tests antiguos del requisito modificado los marca como afectados en su mensaje y la persona decide si se borran en este mismo change.

### 5. Cierre
Para cada change pausado, di a la persona qué hacer, en este orden:
1. Traer main a su rama tras fusionar este cambio.
2. Comprobar si el cambio afecta a su spec: si sí, `/spec <change> cambio` para reescribirla y volver a sellarla.
3. Quitar la pausa en su terminal y lanzar `/construir <change>`.
