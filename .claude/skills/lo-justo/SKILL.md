---
name: lo-justo
description: Criterio de alcance del programador (YAGNI) y comandos para ejecutar pruebas en este proyecto. Úsalo antes de escribir cualquier fichero, función, clase o dependencia nueva.
user-invocable: false
---

# Lo justo

Escribe la menor cantidad de código que cumple la spec y pone en verde las pruebas del change. Menos código es menos que revisar, menos que romper en un cambio y menos tokens.

## La escalera (en este orden, antes de escribir algo nuevo)
1. ¿Lo pide una task de tasks.md o un escenario de la spec? Si no, no lo escribas.
2. ¿Ya existe en el repo? Búscalo con Grep antes de crearlo: interfaces de conectores, dobles de test, cliente del LLM, almacén.
3. ¿Lo resuelve la biblioteca estándar? datetime/zoneinfo, email, imaplib, sqlite3, json, pathlib.
4. ¿Lo resuelve una dependencia ya instalada? Usa la que hay.
5. Solo entonces escribe lo mínimo, en el sitio que indica design.md.

## No añadas
- Opciones o configurabilidad que ninguna task pida.
- Capas de más: fábricas, registros de plugins, inyección de dependencias con framework, clases donde basta una función.
- Un framework de agentes nuevo para algo que resuelve una llamada al LLM con un prompt.
- Código "por si acaso" para casos que ningún escenario contempla.

## Nunca recortes
- La comprobación de permisos y la confirmación antes de cualquier escritura (D-001).
- La separación de datos externos e instrucciones en los prompts.
- Que los secretos vengan del entorno o del almacén.
- La hora inyectada en la lógica (parámetro `ahora`).

## Comandos
- Tests del change (python): `uv run pytest tests/aceptacion/test_<change_con_guiones_bajos>.py -q`
- Suite completa (python): `uv run pytest -q`
- Lint (si existe config): `uv run ruff check`
- Evals: `uv run python -m evals_runner evals/<change>.jsonl`
- Stack node: `npx vitest run tests/aceptacion/<change>.test.ts --reporter=dot` y `npm test`.

## Cómo lo comprueba el sistema
El revisor marca como BAJA el código que ninguna task pide (sobreconstrucción).
