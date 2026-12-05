## Interfaz
- `zex briefing`, `zex briefing --activar`, `zex briefing --desactivar` (excluyentes entre sí). Salida por stdout; avisos por stderr.
- Núcleo en `src/zex/planificador/briefing.py`: `generar(entregas_o_motivo, correos_o_motivo, filas) -> Briefing` y `formatear(briefing) -> str`; sin E/S de red. La CLI solo orquesta y formatea (D-005).
- Bloques: `Entregas próximas` (formato de `zex entregas`, horizonte 14 días), `Correos no leídos` (`resumir` + `formatear` de `correo-resumen`), `Ranking` (líneas de `zex hoy`). Lo que no se pueda resumir sale como "sin resumen".
- Fichero: `<datos>/briefings/AAAA-MM-DD.txt` (fecha local con `zona` inyectada). Primera línea `Creado: AAAA-MM-DD HH:MM`, que se muestra al repetir.
- `src/zex/nucleo/arranque.py`: interfaz `Arranque` con `activar(comando)`, `desactivar()` y `Linux` (`<config>/autostart/zex-briefing.desktop`, XDG_CONFIG_HOME) y `Windows` (`.lnk` en la carpeta Inicio del usuario). Otra plataforma: aviso y código 0.

## Permisos y datos
- Correo: lectura IMAP (SEARCH UNSEEN, BODY.PEEK), como `zex correo`. Uni: lectura de `zex.db`. Sin escritura en sistemas externos (D-001) y sin nube.
- Datos personales: resúmenes y entregas. Se guardan en el directorio de datos (D-006), permisos 600 (como `zex.db`), sin sincronizar, sin caducidad automática. Los briefings antiguos se conservan.
- La entrada de arranque solo contiene la orden `zex briefing`, sin secretos.

## Orden de validación
- Opciones: `--activar` y `--desactivar` juntas dan código 2.
- Briefing de hoy ya guardado: se muestra y se termina, sin tocar buzón ni modelo.
- Si no, se calculan los bloques por separado: entregas (sin descarga: aviso en el bloque), correos (configuración, IMAP, Ollama: una línea de motivo), ranking (sin descarga: mismo aviso). Un fallo nunca tumba otro bloque; el código es 0.
- Solo se guarda el briefing si ningún bloque ha fallado, para que un nuevo intento del día lo complete.

## Uso de LLM
- Sí, sin prompt nuevo: el bloque de correos reutiliza `resumir` (local, `personal`, D-003, D-010). Nada del briefing va a la nube.
- Éxito y umbral los fijan las evals de `correo-resumen`; este change no añade evals.

## Arnés de test
- Se inyectan `ahora`, `zona`, `conectar` (IMAP falso de `tests/fixtures/correo/`), `enrutador` (doble que registra llamadas, con nube que falla si se toca) y `descargar`. La siembra de entregas usa `zex entregas` con un iCal de `tests/fixtures/`.
- `main` recibe un parámetro `arranque` con un doble sobre un sistema de ficheros temporal (task 3.1). Nada de red real.

## Decisiones
- D-001, D-003, D-004, D-005, D-006 (arranque detrás de interfaz, degrada con aviso), D-010, D-012 (peso y progreso del ranking).

## Fuera de alcance
- Notificación o ventana (overlay, E5), macOS, redacción con la nube, correos en el ranking, briefing en varios momentos del día.
- No cambian los requisitos de `uni`, `correo` ni los de `zex hoy`.
