APROBACION: APROBADA

Change: uni-entregas-ical. Puerta: final. Primera revisión de esta puerta (no hay aprobacion-uni-entregas-ical-final.md anterior). Sin hallazgos ALTA.

## COMPROBADO

1. Estado: ok. `node scripts/estado.mjs uni-entregas-ical` da "petición SÍ, spec INTACTO por agente, tests INTACTO, evals NO_EXISTE, QA APROBADO (diff vigente), intentos en rojo 0/3". Evals no aplican: design.md, "Uso de LLM: No".
2. Informe del revisor: ok. Leído entero (docs/trabajo/qa-uni-entregas-ical.md). Tiene dos MEDIA y un BAJA, y los tres se pueden dejar para otro change:
   - MEDIA 1 (`zex config` muestra `ical_url` entera): la petición:38 y design.md:34 lo sacan de alcance a propósito, y ya lo acepté en la puerta spec (hallazgo 8 de aprobacion-uni-entregas-ical-spec.md). No lo reabro. `zex entregas`, que es lo que toca este change, no la muestra nunca (CA9).
   - MEDIA 2 (urllib sigue redirecciones de https a http): solo el servidor legítimo puede mandar esa redirección dentro de TLS. Un intermediario no puede inyectarla sin romper el certificado. Es un endurecimiento, no una filtración demostrable.
   - BAJA 3 (el almacén se abre antes de la descarga): crea un zex.db vacío de versión 2 cuando la ejecución termina con 4. No pierde datos ni contradice la spec de nucleo.
   Los MEDIA de la puerta spec quedaron resueltos en el código: zona sin congelar (src/zex/uni/ical.py:36-38 y src/zex/cli.py:47-49), fecha de la última descarga en la zona local (cli.py:91), sustitución en una transacción (src/zex/uni/entregas.py:23-36), URL fuera de zex.db (entregas.py:23-36), sin bajar la versión (src/zex/nucleo/almacen.py:27-28) y HTTPException o InvalidURL pasados a un OSError sin la URL (src/zex/uni/descarga.py:13-17).
3. Diff: ok. `git diff main...HEAD --name-status` solo toca pyproject.toml, uv.lock, src/zex/cli.py, src/zex/nucleo/almacen.py, src/zex/uni/* (lo que piden las tasks 1.1 a 4.5), el test sellado, los documentos del change y los sellos de docs/aprobaciones/. No toca .claude/ ni scripts/. `git status --short` sale vacío, sin .env ni credenciales. El grep de secretos sobre src solo da nombres de claves y la lista de enmascarado de src/zex/nucleo/config.py. src/zex/uni no tiene print, eval, exec ni subprocess. `node scripts/slop.mjs` da "SLOP: ninguno". `uv run ruff check src` da "All checks passed!".
4. Tests:
   - `uv run pytest tests/aceptacion/test_uni_entregas_ical.py -q`: 9 passed in 0.19s
   - `uv run pytest -q`: 24 passed in 0.25s
   Los tests comparan campos concretos (listas exactas de líneas, códigos, `descarga.llamadas == []`, tablas antes y después) y todos pasan por `main` con dobles.
5. Textos para la persona usuaria: ok. Los mensajes de src/zex/cli.py:63-114 y el error de `--dias` (cli.py:27) son cortos, dicen qué pasó y qué hacer, empiezan por ERROR o AVISO y no llevan emojis, exclamaciones, muletillas ni caracteres prohibidos.

## HALLAZGOS

1. [MEDIA] src/zex/cli.py:163 y src/zex/nucleo/config.py:74-75. Es el hallazgo 1 de QA. El requisito "La URL del feed no sale en los mensajes" (specs/uni/spec.md:59-60) está escrito en general, pero `zex config` sigue imprimiendo el token. Hay que priorizar el change que enmascara `ical_url` (o lo pasa a `ical_url_env`). Al archivar, la spec de uni prometerá algo que `zex config` incumple.
2. [MEDIA] src/zex/uni/descarga.py:11. Es el hallazgo 2 de QA. Conviene un `HTTPRedirectHandler` que rechace redirecciones a otro esquema que no sea https (o a otro dominio), con un test que lo cubra, en el siguiente change de uni.
3. [BAJA] src/zex/cli.py:77. Es el hallazgo 3 de QA. El almacén se abre antes de descargar, en contra del orden de design.md:21. Basta con abrirlo solo para guardar o para leer lo guardado.
4. [BAJA] tests/aceptacion/test_uni_entregas_ical.py:73-88 frente a design.md:27. Los feeds de prueba se generan en el propio test y no están en tests/fixtures/uni/*.ics, como dice el arnés. Funciona y no usa red. Cuando llegue un feed real anonimizado de PoliformaT, conviene guardarlo como fixture para comprobar la regla de `asignatura_de`.
5. [BAJA] src/zex/uni/entregas.py:76-77 con src/zex/uni/ical.py:37-38. En Windows, con `zona=None` y una hora flotante anterior a 1970, `astimezone()` lanza OSError. obtener_entregas lo trata como fallo de descarga y el aviso dice "sin conexión", que es engañoso. No da traceback.

## SIN VERIFICAR

- Comportamiento con un feed real de PoliformaT: si sale de `CATEGORIES` la asignatura, y si un `TZID` sin VTIMEZONE hace que el parser invalide el feed entero. La guardia solo permite pytest, no `python -c`.
- Windows y macOS: los tests solo corren en Linux y siempre inyectan ZoneInfo.
- `descargar_https` contra la red: los tests no usan red y en la revisión tampoco hay.
- La guardia bloqueó `node` con la ruta absoluta del script. Con la ruta relativa, estado.mjs y slop.mjs funcionaron.
