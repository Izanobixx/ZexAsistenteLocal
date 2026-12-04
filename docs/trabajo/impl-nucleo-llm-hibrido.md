# impl nucleo-llm-hibrido
Tasks hechas: 1.1, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 4.1, 5.1 (5.2: los dobles ya están en el fichero de tests sellado, no se duplican)
Ficheros: src/zex/nucleo/llm.py, src/zex/nucleo/config.py, src/zex/cli.py, tests/conftest.py
Decisiones aplicadas: D-003, D-005, D-006, D-009, D-010
Supuestos de arnés implementados: tiene_sesion(), main(enrutador=), detectar_claude(buscar), BackendOllama(url) con urlopen, OllamaNoResponde() sin argumentos
Desviaciones: ninguna
tests (change): 8 passed
suite: 38 passed in 0.72s
evals: no aplica
