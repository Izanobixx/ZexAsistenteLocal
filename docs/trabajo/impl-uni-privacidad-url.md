# impl uni-privacidad-url
Tasks hechas: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5, 3.1
Ficheros: src/zex/nucleo/privacidad.py, src/zex/nucleo/config.py, src/zex/uni/descarga.py, src/zex/uni/entregas.py
Decisiones aplicadas: D-001, D-004, D-005, D-008
Supuestos de arnés implementados: ninguno
Desviaciones: SPEC-DESVIADA. La spec enmascara toda clave de URL en `zex config`, pero test_ca3 y test_ca9 de tests/aceptacion/test_nucleo_config_cli.py esperan `poliformat.ical_url = "https://ejemplo.es/cal.ics"` (y la variante con ñandú) sin enmascarar. El design afirma que los tests de nucleo no cambian, pero esos dos contradicen el enmascarado. Hay que corregir uno de los dos (spec de nucleo-config-cli o esos tests) antes de fusionar.
tests (change): 6 passed
suite: 2 failed, 28 passed (test_ca3 y test_ca9 de test_nucleo_config_cli.py)
evals: no aplica
