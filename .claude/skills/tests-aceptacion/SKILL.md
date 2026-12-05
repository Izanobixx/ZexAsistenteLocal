---
name: tests-aceptacion
description: Cómo escribir y revisar los tests de aceptación de este proyecto (pytest por defecto, vitest si el stack es node), con dobles para conectores y LLM. Úsalo al rellenar o revisar tests/aceptacion/.
user-invocable: false
---

# Tests de aceptación

## Reglas que no se negocian
- Un test por escenario, con el título idéntico al "#### Scenario:" de la spec. En pytest, el título es la primera línea del docstring de test_caN (test_caN_b si dos escenarios comparten número); en vitest, el nombre del it. Nunca cambies, borres ni añadas tests.
- Oráculo independiente: valores literales de la spec. No importes constantes de configuración de src/.
- El programador solo ve la salida del test que falla: compara campos concretos (`assert r.entradas == 3`), nunca `assert r` sobre un objeto entero.
- Comprueba el THEN completo, incluidos los efectos que NO deben ocurrir (el correo sigue sin leer, no se envió nada).
- Rojo por la razón correcta: falta comportamiento (vale un ImportError de un módulo que el change crea), no un error del test.

## Sin red ni LLM reales
Los conectores y el LLM se sustituyen por dobles. Patrón (pytest):

    from asistente.conectores.falsos import CorreoFalso, LLMFalso

    def test_ca1():
        "[CA1] Tres correos no leídos dan un resumen con tres entradas"
        buzon = CorreoFalso(no_leidos=[correo("ana@upv.es", "Entrega P3"), ...])
        r = resumen_diario(buzon, LLMFalso(respuesta="..."), ahora=datetime(2026, 12, 4, 9, 0))
        assert len(r.entradas) == 3
        assert buzon.marcados_como_leidos == []

- La hora siempre inyectada (parámetro `ahora`), nunca datetime.now() en la lógica.
- Fixtures de datos en tests/fixtures/ (correos, HTML de PoliformaT, .ics), anonimizados. Las escribe el autor-tests: cualquier fixture que nombre un test o una eval tiene que existir antes de sellar.
- Para leer correos generados, `email.message_from_bytes(datos, policy=email.policy.default)`: con la política por defecto (compat32) las cabeceras con tildes no se pueden comparar con texto normal.
- Si el doble que necesitas no existe y design.md no lo describe: "# SUPUESTO-ARNÉS: <qué y con qué firma>" al principio del fichero y OK_CON_SUPUESTOS.

## Comandos
- python: `uv run pytest tests/aceptacion/test_<change_con_guiones_bajos>.py -q`
- node: `npx vitest run tests/aceptacion/<change>.test.ts --reporter=dot`

## Al revisar
Un test que no puede fallar (sin assert, o que comprueba lo que él mismo prepara) es ALTA. Uno que solo comprueba que algo existe, también.
