# Zex: asistente de productividad

Asistente de IA (local o nube) que ayuda con la productividad: resume correos y propone respuestas, conoce las entregas de la universidad y propone con qué ponerse, y automatiza tareas según los permisos que le des. El producto está definido en SPEC.md.

## Sistema de agentes (SDD ligero)
Comandos (los lanza una persona, con /clear entre un change y el siguiente):
1. `/spec <change> [cambio]`: el arquitecto escribe la spec a partir de docs/peticiones/<change>.md. PUERTA SPEC.
2. `/construir <change>`: esqueletos, autor-tests (tests + evals si hay LLM), programador, revisor. PUERTA FINAL.
3. `/cambio <change>`: modifica algo que ya existe; pausa lo afectado y sigue el flujo normal en modo cambio.

Agentes: arquitecto, autor-tests, programador y revisor (.claude/agents/). Skills en .claude/skills/.

Dónde vive todo: peticiones en docs/peticiones/, specs en openspec/, código en src/, tests en tests/aceptacion/, evals en evals/, informes de agentes en docs/trabajo/, sellos en docs/aprobaciones/, decisiones en docs/memoria/decisiones.md.
Estado en cualquier momento: `node scripts/estado.mjs`. Rutas y stack: scripts/rutas.mjs.

## Reglas duras
- La spec manda: primero spec sellada, después pruebas selladas y después código. El código no cambia ni pruebas ni spec.
- Solo Izan aprueba, en su terminal: `node scripts/aprobar.mjs <ruta>`. Ningún agente sella ni se salta una puerta. Antes de sellar, revisar en frío lo que se sella: el revisor independiente es el agente revisor, no una segunda persona.
- Una rama por change, con el nombre del change. Nadie hace push a main.
- Los agentes se pasan rutas, nunca contenido. Si una guardia bloquea por permisos (escribir donde no toca, sellar, push a main, merge), no se busca otro camino. Si bloquea solo por la forma del comando ($, ` o \ dentro de comillas dobles, comandos encadenados), se reescribe con comillas simples o en varios comandos: eso no es saltársela.
- Las decisiones con (PROPUESTA) no están decididas.
- Por defecto, solo lectura: el asistente nunca envía, borra ni publica sin confirmación (D-001).
- Linux y Windows (D-006): nada en el núcleo depende de un sistema o escritorio concreto.
- Sin AI slop en nada de lo que se escribe o diseña: skill sin-slop. Comprobación: `node scripts/slop.mjs`.

## Modo autónomo
Con el fichero `.claude/autonomo` presente, el agente aprobador (Sonnet, esfuerzo medio) ocupa las puertas de Izan: revisa y sella la spec, revisa el change terminado y, si lo aprueba, sube la rama y abre la PR. El merge sigue siendo de Izan. Se enciende con `touch .claude/autonomo` y se apaga borrándolo, siempre desde la terminal de Izan: ningún agente puede crearlo. `node scripts/estado.mjs` dice el modo y qué sellos puso un agente.

## Fuera del flujo
La sesión principal puede prototipar a mano (la guardia solo restringe a los subagentes y lo que nadie debe tocar). Regla práctica: lo caro de revertir (permisos, credenciales, almacenamiento, local vs nube) pasa por spec; lo barato (prompts, UI) se prototipa y se documenta después.
