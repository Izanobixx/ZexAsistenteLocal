## 1. Almacén
- [x] 1.1 Migración 3 en src/zex/nucleo/almacen.py: tabla pesos_entrega (uid PRIMARY KEY, peso, progreso), sin tocar entregas
- [x] 1.2 Funciones leer_valores(con) y guardar_valores(con, uid, peso, progreso) en src/zex/planificador/valores.py

## 2. Ranking
- [x] 2.1 Función ranking(entregas, valores, ahora, dias, zona) en src/zex/planificador/hoy.py: horizonte con proximas, excluye progreso 100, puntuación y desempates
- [x] 2.2 Función motivo(dias, peso, progreso) con la plantilla de texto

## 3. CLI
- [x] 3.1 Subcomando `zex hoy [--dias]` en src/zex/cli.py: código 4 sin descarga, mensaje de lista vacía, formato de línea
- [x] 3.2 Subcomando `zex entrega <n> [--peso] [--progreso] [--dias]` con validación y código 2
- [ ] 3.3 Fixture iCal con entregas de varias fechas en tests/fixtures/
