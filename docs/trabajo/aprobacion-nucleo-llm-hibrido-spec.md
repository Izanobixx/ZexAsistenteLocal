APROBACION: APROBADA

COMPROBADO
- 0 Petición: ok. Cubre E1, respeta los non-goals, sin decisiones nuevas (D-003, D-009, D-010), criterios comprobables.
- 1 Cobertura: ok. CA1 a CA8 tienen un Scenario cada uno, sin sobrantes.
- 2 Promesas en THEN: ok salvo lo anotado en MEDIA 1 y 2.
- 3 Coherencia: ok. El orden de validación del design concuerda con los requisitos.
- 4 Orden del flujo: ok con reservas. Los dobles y el fixture de bloqueo van como tasks 5.1 y 5.2, pero el design los describe en "Arnés de test" (MEDIA 3).
- 5 Plataformas: ok. CA8 cubre claude.cmd; no hay nada exclusivo de un sistema.
- 6 Permisos y privacidad: ok. Sin conectores, sin secretos, no se guardan prompts. La regla "personal nunca a la nube" tiene THEN en CA1 y CA5.
- 7 THEN deterministas: ok. No hay LLM real y el design dice "no" a evals.
- 8 Alcance: ok. Tasks pequeñas y ordenadas.
- 8b Tests afectados: falla en el design, MEDIA 4.
- 9 `openspec validate --strict`: válido. `node scripts/slop.mjs`: ninguno.

HALLAZGOS
1. [MEDIA] spec.md:4. "Con la nube disponible o no" solo se prueba con la nube disponible (CA1). Un test con la nube caída reforzaría la regla.
2. [MEDIA] spec.md:51. El THEN de CA7 es casi circular: el bloqueo se comprueba a sí mismo. Es aceptable para un criterio meta. Tampoco hay escenario para el punto 4 del orden (el fallback a local también falla y da OllamaNoResponde).
3. [MEDIA] tasks.md:18-19. El conftest y los dobles son tasks del programador, pero los tests los necesitan antes. El design los trata como arnés, así que se acepta. El autor-tests debe marcarlos como SUPUESTO-ARNÉS si le faltan.
4. [MEDIA] design.md:30. Falta listar como afectados los tests de aceptación que comprueban config o DEFECTO. Añadir la sección [llm] puede romper comparaciones exactas de DEFECTO. Candidatos: tests/aceptacion/test_nucleo_config_cli.py y test_nucleo_robustez.py.
5. [BAJA] El aviso del límite de uso no tiene regla de "una vez" (la petición tampoco la pide).

SIN VERIFICAR
- No ejecuté tests, porque en la puerta spec no existen todavía.
