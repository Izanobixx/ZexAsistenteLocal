# impl correo-borradores
Tasks hechas: 1.1-1.5, 2.1-2.4, 3.1, 3.2
Ficheros: src/zex/correo/borrador.py, src/zex/correo/imap.py, src/zex/correo/resumen.py, src/zex/cli.py, src/zex/nucleo/config.py, src/zex/nucleo/llm.py, src/evals_runner/__main__.py
Decisiones aplicadas: D-001, D-003, D-005, D-006, D-009, D-010, D-011
Supuestos de arnés implementados: conectar inyectable; append(carpeta, flags, fecha, bytes); obtener_por_uid usa uid("FETCH").
Desviaciones: ninguna. Los commits wip previos se revisaron y se continuó desde ellos; no hizo falta más código.
tests (change): 10 passed in 0.24s
suite: 60 passed in 0.63s
evals: 10/12 (umbral 0.8). Fallan EV5 y EV12 (variación del modelo en la nube: marcador de confirmación sobre otro tema y una promesa de comunicación futura).
Lint: los avisos de ruff están solo en tests/aceptacion (sellados).
