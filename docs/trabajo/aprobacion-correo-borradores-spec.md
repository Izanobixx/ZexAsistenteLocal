APROBACION: APROBADA

## COMPROBADO
- 0 Petición: ok. Cubre E3 (punto 3 del MVP), respeta los non-goals, aplica D-001, D-003 y D-006, y sus CA son comprobables.
- 1 Cobertura: ok. CA1 a CA7 tienen su Scenario. El CA8 (UID en el listado) viene de "Modifica" y el proposal lo explica. Los CA3 y CA5 de correo-resumen se copian tal cual (D-007).
- 2 Promesas en THEN: ok. Subject sin Re: duplicado, In-Reply-To, References, Reply-To, \Draft, código de salida, sin traceback, sin secretos y sin guardar en zex.db aparecen en los THEN.
- 3 Coherencia: ok. El orden de validación (2, 4, 3, LLM, 4) cuadra con los códigos de CA2, CA6 y CA7. El requisito de solo lectura se acota al listado y el borrador tiene su propio requisito.
- 4 Orden del flujo: ok. Los dobles (IMAP, LLM, nube, SMTP) son una task de arnés (5.1) descrita en el design. Queda al final de tasks.md, pero es el doble de tests/ y el flujo lo trata como arnés.
- 5 Plataformas: ok. Solo imaplib y email.
- 6 Permisos y privacidad: ok. Nivel borrador, APPEND solo a Drafts, contraseña por entorno, nada en zex.db, local siempre (CA4, CA6, CA7).
- 7 THEN deterministas: ok. La calidad del texto va a evals (umbral 0.8, no_debe de sin-slop).
- 8 Alcance: ok. Tasks pequeñas y ordenadas.
- 8b Tests afectados: ok. El design lista correo-resumen CA3 y CA5. Grep en tests/aceptacion: test_correo_resumen.py es el afectado.
- 9 `openspec validate correo-borradores --strict`: válido. `node scripts/slop.mjs`: ninguno.

## HALLAZGOS
1. [MEDIA] design.md:10. La justificación de D-001 (el APPEND de un borrador no necesita confirmación extra) es una interpretación. Encaja con "las respuestas a correos se crean como borrador", pero conviene que Izan la vea. No bloquea.
2. [BAJA] tasks.md:19. La task 5.1 amplía el doble IMAP sin nombrar el fichero (por ejemplo tests/ o src/zex/conectores/falsos). Aclararlo en el siguiente change.
3. [BAJA] tasks.md. Falta una task explícita para las evals del borrador y para el fixture de inyección. Es trabajo del flujo de evals, no del programador.

## SIN VERIFICAR
- No ejecuté los tests de correo-resumen contra el listado con UID, porque aún no hay implementación.
