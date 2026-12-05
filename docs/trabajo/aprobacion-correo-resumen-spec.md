APROBACION: APROBADA

## COMPROBADO
0. Petición: ok. Cubre E3 (punto 2 del MVP), non-goals respetados, solo usa decisiones existentes (D-001, D-003, D-006, D-010), CA1-CA8 comprobables.
1. Cobertura: ok. Ocho Scenarios [CA1]-[CA8], uno por criterio, sin sobrantes. Es capacidad nueva (correo), sin copiados.
2. Promesas en THEN: ok. Los 7 requisitos aparecen en los THEN (no obedecer, sin herramientas, solo SELECT readonly, sin PEEK ausente, 0 llamadas a la nube, sin contraseña ni URL).
3. Coherencia: ok. Orden de validación 2, 2, 4 coherente con requisitos y con los códigos de salida.
4. Orden del flujo: ok. Servidor IMAP falso y dobles de Enrutador son supuestos de arnés descritos en design; task 3.1 (main inyectable) es código de producto, no dato de test.
5. Plataformas: ok. Solo imaplib, sin comandos del sistema.
6. Permisos y privacidad: ok. Lectura, contraseña solo por entorno, nada a zex.db, CA2/CA5/CA6/CA7/CA8 prueban cada promesa.
7. THEN deterministas: ok. La calidad del resumen va a evals (design, task 4.1).
8. Alcance: ok con MEDIA 1. Tasks pequeñas y ordenadas.
8b. Tests afectados: MEDIA 2.
9. `openspec validate correo-resumen --strict`: valid. `node scripts/slop.mjs`: ninguno.

## HALLAZGOS
1. [MEDIA] design.md:12 y proposal.md:7 añaden "últimas 24 h" (SINCE de ayer, filtro por fecha). La petición y CA3 no lo piden y ningún THEN lo comprueba. Riesgo: un no leído antiguo no aparece y los fixtures de CA3 deben tener fecha reciente. Conviene quitarlo o fijarlo en la petición en el siguiente change.
2. [MEDIA] design.md no lista tests de changes anteriores afectados por el cambio de firma de `main` en `src/zex/cli.py` (task 3.1). Los tests de aceptación de nucleo que llaman a `main` deben seguir pasando con parámetros opcionales; el flujo los ajusta después.
3. [BAJA] design.md:33 y nucleo: `zex correo` con código 0 crearía un `zex.db` vacío por el requisito de almacén de nucleo, mientras design dice "nada va a zex.db". Aclarar que se refiere a datos de correo.

## SIN VERIFICAR
- No pude ejecutar el grep de tests/aceptacion por main (bloqueado por la guardia), por eso el hallazgo 2 se deja como posible.
