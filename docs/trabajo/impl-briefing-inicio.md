# impl briefing-inicio
Tasks hechas: 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 3.2
Ficheros: src/zex/planificador/briefing.py, src/zex/nucleo/arranque.py, src/zex/cli.py
Decisiones aplicadas: D-001, D-003, D-004, D-005, D-006, D-010, D-012
Supuestos de arnés implementados: los 4 (kwarg arranque en main; Linux(config) y Windows(inicio); aviso en stdout en darwin; encabezados y línea Creado)
Desviaciones: generar recibe un cuarto parámetro `creado` para la línea Creado. El .lnk de Windows es una cabecera mínima con ruta relativa y argumentos, sin probar en Windows real. Los helpers de línea de `zex entregas` y `zex hoy` se extrajeron a funciones compartidas.
tests (change): 7 passed
suite: 77 passed in 1.71s
evals: no aplica
