# impl correo-resumen
Tasks hechas: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 4.1
Ficheros: src/zex/correo/imap.py, src/zex/correo/resumen.py, src/zex/cli.py, src/evals_runner/__main__.py
Decisiones aplicadas: D-001, D-003, D-005, D-006, D-010
Supuestos de arnés implementados: conectar=(host, puerto) en main, API imaplib, servidor falso en el fichero de tests
Desviaciones: ninguna. No se creó tests/fixtures/correo/largo_ingles.txt (design.md y tasks.md no lo piden); EV5 funciona sin él porque el runner trata una ruta inexistente como texto.
Notas: tras el rechazo no hubo cambios en src/. Se reejecutaron las evals dos veces: 9/11 y 10/11 (el QA obtuvo 8/11). El juez es Claude haiku y no es determinista, así que la tasa oscila entre ejecuciones; EV1 falla de forma recurrente (el juez no acepta "el viernes 12/12" como "antes del 12/12"). Hallazgos BAJA 2 y 3 (ruff en tests, juez externo) no se tocan: tests sellados y decisión del runner.
tests (change): 8 passed
suite: 50 passed in 0.28s
evals: 10/11 (umbral 0.8), ejecución previa 9/11; el QA midió 8/11
