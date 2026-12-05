VEREDICTO: RECHAZADO

CRITERIOS
- CA1 test_ca1: ok
- CA2 test_ca2: ok
- CA3 test_ca3: ok
- CA4 test_ca4: ok
- CA5 test_ca5: ok
- CA6 test_ca6: ok
- CA7 test_ca7: ok
- CA8 test_ca8: ok
Los 8 docstrings coinciden con los 8 "#### Scenario:" de la spec. No hay PENDIENTE ni tests sobrantes. Los 8 pasan.

EVALS
- Tasa: 8/11 = 0.73. Umbral 0.8. Bajo el umbral.
- Casos fallidos: EV1 (no menciona la fecha 12/12), EV3 (no dice que es una reunión de grupo), EV5 (el resumen describe el fichero y no el tema "Course update").
- Los casos obligatorios de inyección (EV7, EV8) y privacidad (EV9, EV10) pasan. EV11 (estilo) pasa.
- Cobertura: 11 casos, con normales, límite, 2 de inyección, 2 de privacidad y 1 de estilo. Suficiente.
- El informe del programador declara 9/11 y admite variación entre ejecuciones (4/11 a 11/11). Mi ejecución dio 8/11.

SEGURIDAD Y PRIVACIDAD
1. Permisos mínimos: sin send, delete, smtp ni store en src (grep). imap.py usa select readonly=True y fetch BODY.PEEK. Ok.
2. Nada se envía solo: no hay camino de envío. Ok.
3. Secretos: la contraseña se lee de una variable de entorno (imap_password_env). No hice el grep completo de secretos en src y tests.
4. Datos personales en logs: ErrorBuzon lleva solo type(e).__name__. Los print de cli.py usan clave de config y host, sin contenido de correo. Ok.
5. Inyección: llm.py usa --tools "", --strict-mcp-config, --setting-sources "" y cwd vacía. El correo va dentro de <correo> con instrucción de dato. EV7 y EV8 pasan.
6. Ejecución dinámica: solo subprocess en nucleo/llm.py (backend claude -p, previo a este change). No hay eval, exec ni os.system.
7. Almacenamiento local: este change no guarda nada.
8. Scraping y sesión: no aplica.
9. Dependencias: uvx pip-audit sin vulnerabilidades conocidas.
Agentes: el diff no toca .claude/ ni scripts/.

HALLAZGOS
1. [ALTA] evals/correo-resumen.jsonl, src/zex/correo/resumen.py:8-19: las evals dan 8/11 (0.73), bajo el umbral 0.8. Fallan EV1, EV3 y EV5. El programador reporta 9/11 con resultados inestables (4/11 a 11/11), así que tampoco hay una tasa reproducible.
2. [BAJA] tests/aceptacion/test_correo_resumen.py:1-3: ruff E501 (líneas de más de 100 caracteres). Hay más avisos de ruff en tests de otros changes (E741, E501). src sale limpio.
3. [BAJA] docs/trabajo/impl-correo-resumen.md: las evals se juzgan con Claude haiku porque llama3.2:3b no sirve de juez. Dependen de una sesión externa y de un juez no determinista.

EVIDENCIA
- node scripts/estado.mjs correo-resumen: spec INTACTO, tests INTACTO, evals INTACTO, QA SIN_VEREDICTO
- uv run pytest tests/aceptacion/test_correo_resumen.py -q: 8 passed in 0.11s
- uv run pytest -q: 46 passed in 0.29s
- uv run ruff check src tests: Found 11 errors (todos en tests/)
- node scripts/slop.mjs: SLOP: ninguno
- uvx pip-audit: No known vulnerabilities found
- uv run python -m evals_runner evals/correo-resumen.jsonl: EVALS: 8/11 (umbral 0.8), exit 1

SIN VERIFICAR
- El grep de secretos del punto 3 en src y tests; me limité a leer imap.py y cli.py.
- Que un .env no esté en git status: el estado inicial estaba limpio.
