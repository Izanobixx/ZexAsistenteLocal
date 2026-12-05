APROBACION: APROBADA

COMPROBADO
1. estado.mjs: ok. Spec INTACTO, tests INTACTO, evals NO_EXISTE (no aplica, sin prompt nuevo), QA APROBADO con diff vigente.
2. Informe del revisor: ok. Sin hallazgos MEDIA; los tres BAJA son aceptables para otro change.
3. Diff: ok. Solo toca cli.py, nucleo/arranque.py, planificador/briefing.py, tests, docs y openspec del change. Sin .claude/ ni scripts/, sin secretos. slop.mjs: SLOP: ninguno.
4. Tests: ok. Suite completa: 77 passed in 1.98s (el informe de QA da 7 passed para el change).
5. Textos de la CLI: ok. Mensajes cortos, sin caracteres prohibidos.

HALLAZGOS
1. [BAJA] src/zex/cli.py (_bloque_correos): el motivo del fallo de Ollama interpola str(e) en el briefing guardado. Conviene un texto fijo.
2. [BAJA] src/zex/nucleo/arranque.py (Windows.activar): el .lnk es una cabecera mínima sin probar en Windows real.
3. [BAJA] src/zex/nucleo/arranque.py (por_plataforma): espera "win32" y el test CA5 inyecta el arranque, así que la selección real en Windows no tiene test.

SIN VERIFICAR
- Auditoría de dependencias (necesita red; no hay dependencias nuevas).
- Funcionamiento del .lnk en Windows real.
- Sello: en la puerta final no ejecuto aprobar-agente.mjs (solo se usa en la puerta spec).
