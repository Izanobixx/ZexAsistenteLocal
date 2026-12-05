## 1. Núcleo del briefing
- [x] 1.1 Dataclass `Briefing` y función `formatear` en src/zex/planificador/briefing.py (tres bloques en orden, línea `Creado:`)
- [x] 1.2 Función `generar` que combina entregas, correos y ranking, con el motivo en línea cuando un bloque falla
- [x] 1.3 Guardar y leer el briefing del día en `<datos>/briefings/AAAA-MM-DD.txt` con permisos 600 según plataforma

## 2. Arranque
- [x] 2.1 Interfaz `Arranque` y `ArranqueLinux` (XDG autostart) en src/zex/nucleo/arranque.py
- [x] 2.2 `ArranqueWindows` (acceso directo en la carpeta Inicio) y selección por plataforma con aviso si no hay implementación

## 3. CLI
- [x] 3.1 Subcomando `zex briefing` con `--activar` y `--desactivar`, y parámetro `arranque` en `main`
- [x] 3.2 Reutilizar en `briefing` el cálculo de entregas, correos y ranking de `zex entregas`, `zex correo` y `zex hoy` sin duplicar lógica
