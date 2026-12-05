APROBACION: APROBADA

## COMPROBADO
1. estado.mjs: ok. Spec, tests y evals INTACTO, QA APROBADO con diff vigente, 0/3 intentos en rojo.
2. Informe QA leído entero: ok. Los MEDIA (EV5 falla siempre, evals en 10/12 sin margen) son de calidad del texto, no de seguridad ni de inyección (EV7, EV8, EV9 pasan). Aceptables para otro change; el umbral 0.8 se cumple.
3. Diff: ok con reservas. Solo código del change en src/. Sin secretos. slop.mjs: SLOP: ninguno. El diff contra main toca .claude/ y docs/memoria/decisiones.md (D-011 es la decisión que este change usa; los cambios de .claude son notas de proceso). Ver hallazgo 3.
4. Tests: ok. `uv run pytest -q`: 60 passed in 0.60s. El informe del QA indica 10 passed para test_correo_borradores.py.
5. Textos de la CLI: ok. Mensajes cortos con ERROR y qué hacer, sin interpolar contenido de correo (grep en cli.py, borrador.py, imap.py: sin send, smtp ni store).

## HALLAZGOS
1. [MEDIA] evals/correo-borradores.jsonl:5 (EV5), src/zex/correo/borrador.py: EV5 (catalán) falla en todas las ejecuciones. Revisar en el siguiente change.
2. [MEDIA] evals/correo-borradores.jsonl: la tasa oscila y queda siempre en 10/12, sin margen sobre 0.8. Estabilizar o ampliar casos.
3. [BAJA] .claude/agents/aprobador.md, .claude/skills/evals/SKILL.md, .claude/skills/tests-aceptacion/SKILL.md: ajustes al sistema de agentes en la rama, no del programador. No bloquean; conviene separarlos en su propio commit.
4. [BAJA] src/zex/correo/borrador.py:18-52: reglas del prompt muy ajustadas a casos de las evals (riesgo de sobreajuste).

## SIN VERIFICAR
- No relancé las evals (llaman a la nube); me baso en la ejecución del QA (10/12) y el impl.
- pip-audit y ruff no ejecutados.
- Plataformas (D-006) no revisadas línea a línea.
