## Interfaz
- `zex hoy [--dias N]` (14 por defecto, mismo parseo que `zex entregas`). Línea: `<pos>. <fecha> | <asignatura> | <título> | faltan <d> días | peso <p> | progreso <x> % | <motivo>`.
- `zex entrega <n> [--peso 1-5] [--progreso 0-100] [--dias N]`: n es la posición de `zex hoy` con el mismo `--dias`. Con progreso 100 la entrega sale de la lista y los números se recalculan.
- Núcleo en `src/zex/planificador/hoy.py`: `ranking(entregas, valores, ahora, dias, zona)` devuelve la lista ordenada con puntuación, días y motivo; sin E/S, reutilizable por `briefing-inicio` y el overlay.
- Puntuación = peso * (1 - progreso/100) / (días + 1). Días = fecha local de entrega menos fecha local de hoy (0 si es hoy). Desempate: fecha de entrega, luego título.
- Pendiente = dentro del horizonte según `proximas` de `uni/entregas.py` y progreso < 100.

## Permisos y datos
- Sin conectores ni red. Lee `entregas` y `estado` con `leer_guardadas`.
- Escribe solo en `zex.db` local (permisos 600), tabla nueva `pesos_entrega (uid TEXT PRIMARY KEY, peso INTEGER, progreso INTEGER)`, migración a schema_version 3 en `nucleo/almacen.py`. No se toca la tabla `entregas` ni `guardar`. Las filas huérfanas se conservan y se ignoran.
- La escritura es local y pedida explícitamente por la persona al ejecutar la orden; no hay nada que confirmar (D-001 cubre sistemas externos).

## Orden de validación
- `zex entrega`: opciones dadas, peso, progreso, existencia de n (siempre código 2). Antes de nada se comprueba que haya descarga guardada (código 4, como `zex hoy`).
- `zex hoy`: descarga guardada (4), luego horizonte y lista.

## Uso de LLM
- No. Ranking y motivo son reglas en código. Sin evals.

## Arnés de test
- Los tests inyectan `ahora` y `zona` como en `zex entregas` y un descargador falso que registra llamadas. Siembran el almacén ejecutando `zex entregas` con un iCal en `tests/fixtures/` o escribiendo en `zex.db` con sqlite3.
- Nada de red real.

## Decisiones
- D-004: urgencia por la fecha del iCal. D-012: peso 1 y progreso 0 por defecto, a mano, solo en local. D-006: fecha y zona inyectadas.

## Fuera de alcance
- Explicación con LLM, briefing de inicio, correos en el ranking, marcar entregada, estimar peso o progreso con el LLM, overlay.
- Los requisitos de `uni` no cambian.
