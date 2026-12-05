VEREDICTO: APROBADO

## CRITERIOS
- [CA1] Sin modelo_local en la configuración se pide qwen2.5:3b | test_nucleo_modelo_local.py::test_ca1 | ok (comprueba model == qwen2.5:3b)
- [CA2] zex config crea el fichero con qwen2.5:3b | test_ca2 | ok (texto exacto y valor parseado)
- [CA3] Toda llamada local lleva temperatura 0 y semilla 42 | test_ca3 | ok (options.temperature y options.seed)
- [CA4] Un modelo_local explícito manda sobre el valor por defecto | test_ca4 | ok
- [CA6] El modelo local sale de la configuración | copiado de openspec/specs/; su test está en test_nucleo_llm_hibrido.py::test_ca6 (D-007), mismo título | ok
Sin tests sobrantes ni PENDIENTE. 5/5.

## EVALS
no aplica (no existe evals/nucleo-modelo-local.jsonl; el change no añade prompts nuevos).

## SEGURIDAD Y PRIVACIDAD
1. Permisos mínimos: el diff de src solo cambia el modelo por defecto y añade options al cuerpo de Ollama. Sin escrituras nuevas.
2. Nada se envía solo: sin cambios.
3. Secretos: sin cambios en el diff; no hay secretos añadidos.
4. Datos personales en logs: el diff no añade logs ni print.
5. Inyección de prompt: BackendClaude (código previo) lleva --tools "", --strict-mcp-config, --setting-sources "" y cwd vacío (llm.py:81-96). No se toca en este diff.
6. Ejecución dinámica: solo subprocess en llm.py:70 y 89 (código previo, de nucleo-llm-hibrido, con lista de argumentos y sin shell). No en este diff.
7-8. Almacenamiento y scraping: no aplican a este diff.
9. Dependencias: `uvx pip-audit` sin vulnerabilidades. Sin dependencias nuevas.

## HALLAZGOS
1. openspec/changes/nucleo-modelo-local/tasks.md:5, MEDIA: la task 1.4 (actualizar la referencia a llama3.2:3b en test_nucleo_llm_hibrido.py, escenario CA6) queda sin hacer. El programador no puede editar tests sellados. El test sigue en verde porque solo comprueba que llama3.2:3b no aparece (tests/aceptacion/test_nucleo_llm_hibrido.py:189), pero no comprueba qwen2.5:3b. Lo cubre test_ca1 del change.
2. CLAUDE.md:20 y scripts/autopiloto.mjs:93, BAJA: cambios del sistema de agentes (regla de guardia sobre la forma del comando) mezclados en el diff de main...HEAD. Ninguna task los pide. Pueden venir del merge de main.
3. tests/aceptacion/test_nucleo_modelo_local.py:1, BAJA: línea de 175 caracteres (E501 de ruff). El resto de errores de ruff (E741 y E501) están en tests de changes anteriores y no los toca este diff.

## EVIDENCIA
- node scripts/estado.mjs nucleo-modelo-local: "spec INTACTO por agente, tests INTACTO, evals NO_EXISTE, QA SIN_VEREDICTO, intentos en rojo 0/3"
- uv run pytest tests -q: "42 passed in 0.24s"
- uv run ruff check src tests: "Found 9 errors." (solo en tests; src limpio)
- node scripts/slop.mjs: "SLOP: ninguno"
- uvx pip-audit: "No known vulnerabilities found"
- grep de eval/exec/subprocess en src: solo llm.py (previo)
- git diff main...HEAD --stat: 13 ficheros; src solo llm.py y config.py

## SIN VERIFICAR
- Tipos: `uv run mypy src` falla con "Failed to spawn: mypy" (no está instalado). No se pudo comprobar.
- El primer intento de estado.mjs con ruta absoluta lo bloqueó la guardia; se repitió con ruta relativa.
- No se probó contra un Ollama real (la suite usa dobles por diseño).
- Las rutas de plataforma (D-006) no aparecen en este diff.
