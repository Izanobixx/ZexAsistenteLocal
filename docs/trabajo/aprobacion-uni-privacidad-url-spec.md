APROBACION: APROBADA

## COMPROBADO
0. Petición: ok. Cubre el hallazgo de uni-entregas-ical dentro de E2, sin salirse de los non-goals ni tomar decisiones nuevas. Criterios comprobables.
1. Cobertura: ok. CA1 y CA2 en nucleo, CA3 a CA6 en uni, uno por criterio y sin sobrantes. CA7 copiado tal cual en el MODIFIED (D-007), idéntico al de openspec/specs/uni/spec.md.
2. Promesas en THEN: ok con matices (hallazgos 1 y 2).
3. Coherencia: ok. El orden de validación (3 saltos, https, dominio) casa con los requisitos y con CA3, CA5 y CA6. El MODIFIED copia el requisito entero y añade la redirección rechazada.
4. Orden del flujo: ok. Los dobles son inyectables y ya existen; no hay fixtures a cargo del programador.
5. Plataformas: ok. Nada exclusivo de un sistema.
6. Permisos y privacidad: ok. Conector uni en solo lectura, la URL solo vive en memoria y config.toml, y CA1, CA3 y CA5 comprueban que el token no sale por stdout ni stderr.
7. THEN deterministas: ok. No hay LLM.
8. Alcance: ok. Las tasks son pequeñas y ordenadas, sin tareas de tests ni de validar la spec.
9. `openspec validate uni-privacidad-url --strict`: válido. `node scripts/slop.mjs openspec/changes/uni-privacidad-url`: ninguno.

## HALLAZGOS
1. [MEDIA] specs/nucleo/spec.md:4. El requisito promete `****` para un valor que no es cadena o no tiene esquema y dominio, y para una lista con clave de URL no vacía. Ningún THEN lo comprueba. Conviene añadir un escenario en un change posterior.
2. [MEDIA] specs/uni/spec.md:4. El requisito cubre 301, 302, 303, 307 y 308 y resolver `Location` relativa. Los escenarios solo usan 301 y 302 con `Location` absoluta.
3. [BAJA] design.md:28. Es una nota larga sobre por qué el requisito va como ADDED. Se puede acortar.

## SIN VERIFICAR
Nada.
