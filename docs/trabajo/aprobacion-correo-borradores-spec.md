APROBACION: APROBADA

## COMPROBADO
- 0 Petición: ok. Cubre E3 (punto 3 del MVP), respeta D-001 y D-011, criterios CA1-CA9 comprobables, fuera de alcance explícito.
- 1 Cobertura: ok. CA1-CA9 tienen cada uno su Scenario en specs/correo/spec.md. CA10 es nuevo y cubre la sección "Modifica" de la petición (UID en el listado), justificado en proposal.md. En el MODIFIED, los escenarios [CA3] y [CA5] se copian con título y texto idénticos a openspec/specs/correo/spec.md (D-007).
- 2 Promesas en THEN: ok. Subject sin "Re:" doble, In-Reply-To, References, To, flag, stdout y código 0 (CA1); sin traceback y código 3 (CA2); comandos IMAP y SMTP (CA3); sensibilidad y ausencia del cuerpo (CA4); 5 (CA5); sin contraseña ni URL ni copia (CA6); 6 y sin redactar en local (CA8); UID (CA10).
- 3 Coherencia: ok. El orden de validación del design (config, variable, conexión, UID, resumen, Aviso, nube, APPEND) concuerda con los requisitos y con las salidas 2-6.
- 4 Flujo de tests: ok. Las fixtures y dobles (IMAP falso con APPEND, SMTP, enrutador falso) se describen como arnés en design.md; las tasks no incluyen datos de test.
- 5 Plataformas: ok. Solo imaplib y email (D-006).
- 6 Permisos y privacidad: ok. Nivel borrador, APPEND solo a Drafts con \Draft, sin SMTP (CA3), sin datos en zex.db (CA6), cuerpo solo en local (CA4), contraseña por variable de entorno.
- 7 THEN deterministas: ok. La calidad de la redacción va a evals (umbral 0.8).
- 8 Alcance y tasks: ok. Tasks pequeñas y ordenadas; la 3.2 amplía el runner de evals.
- 8b Tests afectados: ok. design.md lista los de correo-resumen [CA3] y [CA5].
- 9 `openspec validate correo-borradores --strict`: ok ("Change 'correo-borradores' is valid").

## HALLAZGOS
1. [MEDIA] specs/correo/spec.md, CA1: no hay escenario para el destinatario por `From` cuando no hay `Reply-To`, aunque el requisito lo promete. Convendría un test adicional en un change posterior.
2. [BAJA] proposal.md: la numeración CA10 no existe en la petición; ya está explicado en la propia proposal.
3. [BAJA] design.md Interfaz: el código 4 mezcla conexión, autenticación y APPEND. Es coherente con la petición.

## SIN VERIFICAR
- `node scripts/slop.mjs` sobre la carpeta del change: la guardia lo bloqueó para el aprobador. Lectura manual: no vi caracteres prohibidos ni muletillas.
