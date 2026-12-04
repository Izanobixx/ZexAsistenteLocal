# impl uni-entregas-ical
Tasks hechas: 1.1, 2.1, 2.2, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 4.1, 4.2, 4.3, 4.4, 4.5
Ficheros: pyproject.toml, uv.lock, src/zex/nucleo/almacen.py, src/zex/uni/__init__.py, src/zex/uni/descarga.py, src/zex/uni/ical.py, src/zex/uni/entregas.py, src/zex/cli.py
Decisiones aplicadas: D-001, D-004, D-005, D-006, D-008
Supuestos de arnés implementados: ninguno (no hay líneas SUPUESTO-ARNÉS)
Desviaciones: ninguna

Hallazgos MEDIA de la puerta spec tenidos en cuenta:
- 1: con `zona=None` no se congela la zona. Cada instante se convierte con `astimezone(None)`, y las horas flotantes y el día completo con `datetime.astimezone()` sobre la hora sin zona, que aplica el desfase de ese instante.
- 2: la fecha de la última descarga sale en la zona local, como las entregas.
- 3: `guardar` borra todas las entregas y escribe las nuevas en una sola transacción.
- 4: la URL no se guarda en zex.db (solo uid, inicio, dia_completo, asignatura, titulo y `uni.ultima_descarga`).
- 5: `abrir_almacen` solo migra si la versión actual es menor; `zex config` con `version=1` no baja la 2.
- 7: `descargar_https` convierte `http.client.HTTPException` y `ValueError` (InvalidURL) en un `OSError` sin texto de la URL. La validación de CA2 exige además que `dominio(url)` no esté vacío, así que `https://` sin dominio y los valores que no son cadena dan 2.
- 6 y 8: sin cambios de código. CA8 usa el mismo camino que CA7 para mostrar las guardadas; el 8 está fuera de alcance.

Migraciones: se abren con `BEGIN` explícito porque sqlite3 en modo legacy no abre transacción antes de un `CREATE TABLE`.
Sin probar a mano: la guardia bloqueó un smoke test con `zona=None` por el formato del comando (comillas dobles con barras). Los tests sellados siempre inyectan ZoneInfo.

tests (change): 9 passed in 0.13s
suite: 24 passed in 0.18s
ruff check src: All checks passed!
evals: no aplica
