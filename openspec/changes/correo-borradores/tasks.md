## 1. Buzón
- [ ] 1.1 Añadir el UID IMAP a `Correo` y a `obtener_no_leidos` en `src/zex/correo/imap.py`
- [ ] 1.2 Mostrar el UID en cada línea de `formatear` en `src/zex/correo/resumen.py`
- [ ] 1.3 `obtener_por_uid(sesion, uid)` con FETCH BODY.PEEK por UID, que devuelve None si no existe
- [ ] 1.4 `guardar_borrador(sesion, carpeta, mensaje)` con APPEND y flag \Draft, que convierte el fallo en `ErrorBuzon` con el nombre de la carpeta
- [ ] 1.5 Clave `correo.carpeta_borradores` (por defecto `Drafts`) en `src/zex/nucleo/config.py`

## 2. Borrador
- [ ] 2.1 `construir_respuesta` con `Subject` sin "Re:" duplicado, `In-Reply-To`, `References` y destinatario `Reply-To` o `From`
- [ ] 2.2 Resumen local del cuerpo (`personal`) y detección del prefijo "Aviso:"
- [ ] 2.3 Prompt de la nube con resumen, remitente, asunto e indicación delimitados como dato, y petición con sensibilidad `resumido`
- [ ] 2.4 `proponer_borrador` con el orden de validación del design y las excepciones de UID inexistente, aviso y nube no disponible

## 3. CLI y evals
- [ ] 3.1 Subcomando `zex correo borrador <uid> [--indicacion]` en `src/zex/cli.py` con salidas 0, 2, 3, 4, 5 y 6
- [ ] 3.2 Ampliar el runner de evals para redactar con la nube a partir de resúmenes
