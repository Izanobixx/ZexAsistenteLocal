APROBACION: APROBADA

## COMPROBADO
- 0 Petición: ok. Cubre E4 (punto 4 del MVP), respeta los non-goals, aplica D-004 y D-012, criterios comprobables, sin LLM.
- 1 Cobertura: ok. Hay un Scenario [CA1] a [CA10] por criterio, sin sobrantes.
- 2 Promesas en THEN: ok salvo lo anotado en los hallazgos 2 y 3 (MEDIA).
- 3 Coherencia: ok. La fórmula cumple CA2 y CA3 (a igual peso y progreso manda la fecha; a igual fecha y progreso manda el peso; a igual peso, menos progreso da más puntuación). El orden de validación (4 antes que 2 en `zex entrega`) no contradice a CA8 ni a CA10.
- 4 Orden del flujo: falla en lo menor, ver hallazgo 1 (MEDIA). El design ofrece sembrar con sqlite3, así que los tests no quedan bloqueados.
- 5 Plataformas: ok. `ahora` y zona inyectados (D-006).
- 6 Permisos y privacidad: ok. Sin red, escritura solo en zex.db local con permisos 600, tabla propia, retención explícita (huérfanas se conservan e ignoran). La confirmación de D-001 no aplica a una escritura local pedida por la orden (D-012 lo dice así).
- 7 THEN deterministas: ok. El motivo es plantilla en código.
- 8 Alcance: ok. Tasks pequeñas y ordenadas.
- 8b Tests afectados: ver hallazgo 4 (MEDIA).
- 9 `openspec validate plan-hoy --strict`: "Change 'plan-hoy' is valid". `node scripts/slop.mjs openspec/changes/plan-hoy`: "SLOP: ninguno".

Los dos añadidos del arquitecto:
- Fórmula exacta del ranking: aceptable. La petición pide ordenar por "peso, urgencia y progreso" y D-012 lo fija sin dar la combinación. Alguna regla de combinación hace falta para que CA2 y CA3 sean comprobables, está en un solo sitio (spec y design coinciden), es determinista y no contradice ningún CA ni decisión. Los casos mixtos (peso alto y lejano contra peso bajo y cercano) no los fija la petición, así que no hay nada que violar. Queda anotada como decisión nueva: conviene pasarla a decisiones.md si Izan la hace suya.
- Flag `--dias` en `zex entrega`: aceptable y necesario. CA8 define `<n>` como el número que muestra `zex hoy`, y ese número depende de `--dias`. Sin el flag, `n` sería ambiguo con un horizonte distinto del de 14. Es opcional, con el mismo valor por defecto, y no añade comportamiento nuevo.

## HALLAZGOS
1. [MEDIA] tasks.md:12. La task 3.3 (fixture iCal) es del programador, pero los tests la necesitan antes del código. Debe escribirla el autor-tests (o los tests siembran con sqlite3, como permite design.md:21). Quitar la task o asumir que el autor-tests la crea.
2. [MEDIA] spec.md:55-57 (CA8). La promesa "al menos una opción, la que no se da conserva su valor" y el código 2 sin ninguna opción no aparecen en el THEN. Añadirlo al escenario o al test.
3. [MEDIA] spec.md:46-50 (CA7). Solo se prueba el motivo `vence en N días, peso alto, sin empezar`. `vence hoy`, `vence mañana` y el caso sin sufijos no tienen THEN. El flujo puede cubrirlos como casos extra dentro del test.
4. [MEDIA] design.md. Falta listar los tests de changes anteriores afectados. tests/aceptacion/test_uni_entregas_ical.py:184 comprueba `schema_version == [(2,)]`; la migración 3 lo rompe, y hay que ajustarlo. Revisar también test_uni_entregas_ical.py:95-189 (listado de tablas) y tests/aceptacion/test_nucleo_config_cli.py:148 y 160.
5. [BAJA] design.md:14. "Antes de nada se comprueba que haya descarga guardada (código 4)" contradice en el orden de la frase a la lista que empieza por "opciones dadas". Redactar el orden en una sola línea.

## SIN VERIFICAR
- No ejecuté la suite de tests (puerta spec). No comprobé si el código 4 ya existe en la CLI de `zex entregas`.
