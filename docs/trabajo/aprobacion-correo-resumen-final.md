APROBACION: APROBADA

COMPROBADO
1. estado.mjs: spec INTACTO, tests INTACTO, evals INTACTO, QA APROBADO con diff vigente, intentos en rojo 0/3. ok
2. Informe del QA leído entero. Hallazgos MEDIA: oscilación de evals (8-10 de 11 con umbral 0.8, EV1 falla siempre) y EV5 con fixture inexistente. Ambos aceptables para otro change: los casos de inyección, privacidad y estilo pasan. ok
3. Diff: solo toca el change (spec, evals, src/zex/correo, cli, runner de evals, tests, docs). Sin .claude/ ni scripts/, sin secretos (la contraseña se lee del entorno). `node scripts/slop.mjs`: SLOP: ninguno. ok
4. Tests del change: 8 passed in 0.11s. Suite completa: 50 passed in 0.28s. ok
5. Textos de CLI y prompts: sin slop según el script y el QA. ok

HALLAZGOS
1. [MEDIA] evals/correo-resumen.jsonl EV1: falla siempre y el margen sobre el umbral es de un caso. Revisar el caso o el juez en el siguiente change.
2. [MEDIA] evals/correo-resumen.jsonl EV5: apunta a un fixture inexistente (tests/fixtures/correo/largo_ingles.txt), así que no prueba un correo largo en inglés.
3. [BAJA] ruff E501 en tests selladas.

SIN VERIFICAR
- No repetí las evals ni la auditoría de dependencias: me apoyo en el QA.
- No audité el cuerpo de cada aserción de los tests.
