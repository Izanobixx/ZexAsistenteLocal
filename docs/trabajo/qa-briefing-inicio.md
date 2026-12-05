VEREDICTO: APROBADO

CRITERIOS
- [CA1] El briefing guarda un fichero con los tres bloques en orden: test_ca1, ok
- [CA2] La segunda ejecución del día muestra lo guardado sin llamar al modelo: test_ca2, ok
- [CA3] Sin feed descargado el bloque de entregas pide zex entregas: test_ca3, ok
- [CA4] Un fallo del correo o de Ollama deja una línea de motivo y el resto sale: test_ca4, ok
- [CA5] Activar crea la entrada de arranque, desactivar la borra y una plataforma sin soporte avisa: test_ca5, ok
- [CA6] El briefing no usa la nube, no escribe fuera y crea solo su fichero con permisos 600: test_ca6, ok
- [CA7] En un día nuevo se genera otro briefing y el anterior se conserva: test_ca7, ok
7/7 escenarios con test de título idéntico, sin PENDIENTE ni tests sobrantes.

EVALS: no aplica (design.md: sin prompt nuevo, reutiliza resumir de correo-resumen).

SEGURIDAD Y PRIVACIDAD
1. Permisos mínimos: el diff no añade escritura en sistemas externos. El correo se lee con obtener_no_leidos (como zex correo). CA6 verifica que no hay STORE/COPY/APPEND/EXPUNGE.
2. Nada se envía solo: sin envío en el diff.
3. Secretos: la entrada de arranque solo contiene "zex briefing". La contraseña se lee del entorno (ZEX_IMAP_PASSWORD).
4. Datos personales en logs: sin print/log en briefing.py ni arranque.py. El fichero del briefing tiene permisos 600 y su carpeta 700.
5. Inyección de prompt: el diff no añade llamadas a claude -p ni prompts nuevos. Se reutiliza resumir, con modelo local.
6. Ejecución dinámica: el diff no añade ninguna. El subprocess de src/zex/nucleo/llm.py es anterior al change.
7. Almacenamiento: <datos>/briefings/AAAA-MM-DD.txt, como dice design.md, sin caducidad.
8. Scraping: no aplica, solo se lee zex.db.
9. Dependencias: no se ejecutó la auditoría (ver SIN VERIFICAR). No hay dependencias nuevas en el diff.
Sistema de agentes: el diff no toca .claude/ ni scripts/ (solo registros de guardia en docs). estado.mjs: spec INTACTO, tests INTACTO.

HALLAZGOS
1. src/zex/cli.py (_bloque_correos), BAJA: el motivo del fallo de Ollama interpola str(e) tal cual en el briefing. Podría arrastrar texto de la excepción al fichero guardado y a stdout.
2. src/zex/nucleo/arranque.py (Windows.activar), BAJA: el .lnk es una cabecera mínima, sin probar en Windows real. El propio informe de implementación lo admite.
3. src/zex/nucleo/arranque.py (por_plataforma), BAJA: espera "win32", mientras que el test CA5 pasa "windows" con un arranque inyectado. La selección real de Windows no está cubierta por tests.

EVIDENCIA
- uv run pytest tests/aceptacion/test_briefing_inicio.py -q: 7 passed in 0.55s
- uv run pytest -q: 77 passed in 1.66s
- node scripts/estado.mjs briefing-inicio: spec INTACTO por agente, tests INTACTO, evals NO_EXISTE
- node scripts/slop.mjs: SLOP: ninguno
- grep de ejecución dinámica en src: solo src/zex/nucleo/llm.py (anterior al change)

SIN VERIFICAR
- Auditoría de dependencias (pip-audit): no ejecutada. Necesita red y no hay dependencias nuevas en el diff.
- Lint y tipos: no ejecutados, no hay comando configurado que haya comprobado.
- Funcionamiento del .lnk en Windows real.
