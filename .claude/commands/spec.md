---
description: Escribe y deja lista para sellar la spec de UN change a partir de su petición. Uso: /spec <change> [cambio]
argument-hint: <change> [cambio]
disable-model-invocation: true
allowed-tools: Bash(node scripts/estado.mjs:*), Bash(git switch:*), Bash(git branch:*), Bash(git add:*), Bash(git commit:*)
---

## Estado (generado; no explores)
!`node scripts/estado.mjs`

Argumentos: $ARGUMENTS. El primero es el change (kebab-case). modo=cambio si aparece la palabra "cambio" o si la sección "Modifica" de la petición tiene contenido (requisitos de openspec/specs/ que cambian); si no, modo=normal.
Eres el orquestador: delegas y pasas RUTAS, nunca contenido de ficheros.

### Paso 0: Petición y rama
- Si no existe docs/peticiones/<change>.md: para y di a la persona que la escriba copiando docs/peticiones/_plantilla.md. No la escribas tú salvo que te lo pida, y en ese caso hazlo con ella, preguntando.
- Si la rama actual no es <change>: `git switch <change>`, o `git switch -c <change>` desde main si no existe.
- Si `node scripts/estado.mjs <change>` ya da la spec INTACTO, no relances al arquitecto (reescribiría una spec aprobada): sigue directamente con .claude/commands/construir.md.

### Paso 1: Arquitecto
- Subagente arquitecto en primer plano, con change=<change> y modo=<normal|cambio>.
- Lee solo su ESTADO y su RUTA.
- ESTADO: BLOQUEADO: muestra la pregunta a la persona y PARA. Cuando la persona responda, si la respuesta es una decisión de proyecto, propón añadirla a docs/memoria/decisiones.md (lo edita la persona o tú con su visto bueno), y vuelve a lanzar el arquitecto.

### Paso 2: PUERTA SPEC
El estado de arriba dice el modo.

Modo AUTÓNOMO (existe .claude/autonomo):
- Subagente aprobador con change=<change> y puerta=spec. Lee solo su APROBACION y su RUTA.
- APROBADA: comprueba con `node scripts/estado.mjs <change>` que la spec sale INTACTO por agente, haz commit de openspec/changes/<change>/ y docs/aprobaciones/ ("spec(<capacidad>): <change> sellada por el aprobador") y sigue con .claude/commands/construir.md (léelo con Read) sin parar.
- RECHAZADA: vuelve al paso 1 pasando al arquitecto aprobacion=docs/trabajo/aprobacion-<change>-spec.md. Como máximo 2 rechazos; al tercero, PARA y avisa a Izan con la RUTA del último informe.

Modo manual:
- Muestra la RUTA, REQUISITOS/ESCENARIOS/LLM y los puntos "PARA LA PERSONA".
- Indica: "revisa openspec/changes/<change>/ con calma (mejor tras un descanso, como si la hubiera escrito otro) y, si te convence, en tu terminal: `node scripts/aprobar.mjs openspec/changes/<change>`".
- PARA. Cuando la persona diga que está sellado, comprueba con `node scripts/estado.mjs <change>` que la spec sale INTACTO y sugiere `/construir <change>`.

Al final de cada paso, una línea: qué se ha hecho y qué toca.
