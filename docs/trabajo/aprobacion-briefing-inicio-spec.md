APROBACION: APROBADA

## COMPROBADO
- 0 Petición: ok. Cubre el punto 5 del MVP (E4), respeta los non-goals (sin overlay, sin macOS, sin nube) y no inventa decisiones. Los CA1-CA7 son comprobables.
- 1 Cobertura: ok. Siete Scenarios [CA1]-[CA7], uno por criterio y ninguno sobrante. No es modo cambio: todos los requisitos son ADDED.
- 2 Promesas en THEN: ok. Orden de bloques, hora de creación, modelo sin llamadas, código 0, permisos 600, anteriores conservados y aviso de plataforma sin soporte aparecen en algún THEN.
- 3 Coherencia: ok. "Solo se guarda si ningún bloque falla" no contradice a CA1, CA2 ni CA7, que parten de un briefing completo. CA3 y CA4 no guardan, y la petición no exige que guarden.
- 4 Orden del flujo: ok. Dobles e inyecciones están en design. El parámetro `arranque` de `main` está descrito como supuesto de arnés y tiene su task (3.1). Los fixtures no son tasks del programador.
- 5 Plataformas (D-006): ok. Linux y Windows tras la interfaz `Arranque`; otras plataformas dan aviso y código 0 (CA5).
- 6 Permisos y privacidad: ok. IMAP en lectura (BODY.PEEK), sin escritura, sin nube (CA6), permisos 600, sin secretos en la entrada de arranque, datos sin sincronizar.
- 7 Deterministas: ok. No hay THEN que dependa del LLM. Design indica que no añade evals y que las de `correo-resumen` fijan la calidad.
- 8 Alcance y tasks: ok. Siete tasks pequeñas y ordenadas, sin tareas de tests ni de validación.
- 8b Modo cambio: no aplica. No modifica requisitos existentes.
- 9 `openspec validate briefing-inicio --strict`: el change es válido. `node scripts/slop.mjs openspec/changes/briefing-inicio`: SLOP: ninguno.
- Decisiones citadas (D-001, D-003, D-004, D-005, D-006, D-010, D-012) existen en decisiones.md.

## HALLAZGOS
1. [MEDIA] specs/planificador/spec.md:22 y design.md:16. En CA3 el ranking "sale" sin descarga, pero design dice que lleva "el mismo aviso". Conviene que el test compruebe solo que el bloque de ranking está presente y no fije su texto.
2. [BAJA] design.md:6. El Windows `.lnk` solo se prueba con un doble. Un doble de sistema de ficheros no verifica el formato real del acceso directo, y queda como riesgo aceptado.
3. [BAJA] tasks.md:4. "Permisos 600 según plataforma": en Windows 600 no tiene sentido literal. La spec solo lo pide en Linux, y convendría decirlo en el siguiente change.
4. [BAJA] spec.md:35. Falta decir cómo se simula la "plataforma sin implementación". Lo cubre el parámetro `arranque` del design.

## SIN VERIFICAR
- Que `zex entregas`, `zex correo` y `zex hoy` exponen funciones reutilizables (task 3.2). Es trabajo de implementación.
