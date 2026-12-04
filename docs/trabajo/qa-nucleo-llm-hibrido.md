VEREDICTO: APROBADO

## CRITERIOS
- [CA1] Una llamada personal va a local aunque la nube esté disponible: test_ca1, ok
- [CA5] Personal con Ollama caído falla con instrucciones: test_ca5, ok
- [CA2] Una llamada resumida va a la nube con el modelo por defecto: test_ca2, ok
- [CA3] Sin claude responde local y el aviso sale una vez: test_ca3, ok
- [CA4] Límite de uso de la nube cae a local con aviso: test_ca4, ok
- [CA6] El modelo local sale de la configuración: test_ca6, ok
- [CA8] claude.cmd se detecta como claude: test_ca8, ok
- [CA7] La suite no llama a ningún backend real: test_ca7, ok

8/8 escenarios con título idéntico, ninguno pendiente, ningún test sobrante.

## EVALS
No aplica. design.md:21 dice que el change no escribe prompts de producto.

## SEGURIDAD Y PRIVACIDAD
- Permisos mínimos: solo hay un POST a Ollama local (llm.py:35) y la llamada a claude -p. Sin escritura sobre correo ni calendario.
- Nada se envía solo: no hay envío de correo en el change.
- Secretos: no se revisó con grep en este informe; llm.py no contiene ninguno. Ver SIN VERIFICAR.
- Logs: el único print de llm.py (línea 103) interpola motivos fijos. cli.py:138 imprime el mensaje de la excepción, que puede incluir stderr de claude (llm.py:84-85), pero no el prompt.
- Inyección de prompt: no aplica, no hay contenido externo ni prompts de producto en este change.
- Ejecución dinámica: subprocess en llm.py:63 y :72 con lista de argumentos, sin shell. Es lo que el change pide (invocar claude).
- Prompts personales: van solo a local (llm.py:108-109).

## HALLAZGOS
1. src/zex/nucleo/llm.py:84-85, BAJA: el stderr de claude va al mensaje de la excepción y puede llegar a la CLI. Poco riesgo, pero es texto externo sin filtrar.

## EVIDENCIA
- node scripts/estado.mjs nucleo-llm-hibrido: spec INTACTO por agente, tests INTACTO, evals NO_EXISTE
- uv run pytest tests/aceptacion/test_nucleo_llm_hibrido.py -q: 8 passed
- uv run pytest -q: 38 passed
- node scripts/slop.mjs: SLOP: ninguno
- grep de ejecución dinámica y logs sobre src: solo subprocess y print descritos arriba
- git diff main...HEAD --stat: 14 ficheros; no toca .claude/ ni scripts/

## SIN VERIFICAR
- grep de secretos, lint/tipos y auditoría de dependencias (pip-audit) no ejecutados.
- Revisión de plataformas (D-006) y alcance contra tasks.md solo parcial: llm.py no usa rutas de un solo sistema, y detecta claude.cmd.
