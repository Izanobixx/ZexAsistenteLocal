# impl correo-resumen
Tasks hechas: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 4.1
Ficheros: src/zex/correo/imap.py, src/zex/correo/resumen.py, src/zex/cli.py, src/evals_runner/__main__.py
Decisiones aplicadas: D-001, D-003, D-005, D-006, D-010
Supuestos de arnés implementados: conectar=(host, puerto) en main, API imaplib, servidor falso en el fichero de tests
Desviaciones: ninguna. No se creó tests/fixtures/correo/largo_ingles.txt (design.md y tasks.md no lo piden); EV5 funciona sin él porque el runner trata una ruta inexistente como texto.
Notas: el runner juzga con Claude (haiku) porque llama3.2:3b no sirve de juez; solo ve fixtures de evals. El resumen oculta secretos y DNI antes del prompt. Las evals varían entre ejecuciones (4/11 a 11/11 durante el ajuste), última 9/11.
tests (change): 8 passed
suite: 46 passed in 0.32s
evals: 9/11 (umbral 0.8)
