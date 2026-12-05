# plan-hoy

Épica: E4 Planificador.

## Qué
`zex hoy` muestra las entregas pendientes ordenadas por prioridad (peso, urgencia y progreso), con una línea de motivo por entrega. Izan puede cambiar el peso y el progreso de una entrega con una orden de la CLI, sin tocar PoliformaT.

## Por qué
Es el punto 4 del MVP: "con qué ponerse hoy". Cierra el hueco entre tener las entregas (`zex entregas`) y decidir por dónde empezar. Las decisiones D-004 (urgencia por la fecha del iCal) y D-012 (peso y progreso a mano) ya lo fijan; el briefing de inicio (`briefing-inicio`) reutilizará este ranking.

## Criterios de aceptación
- CA1: Dado un almacén con entregas de una descarga y ningún peso ni progreso guardado, cuando ejecuto `zex hoy`, entonces stdout lista las entregas pendientes con peso 1 y progreso 0 por defecto, y el código de salida es 0.
- CA2: Dado que dos entregas tienen el mismo peso y progreso y vencen en días distintos, cuando ejecuto `zex hoy`, entonces sale antes la que vence antes.
- CA3: Dado que dos entregas vencen el mismo día y tienen el mismo progreso, cuando una tiene peso 3 y la otra peso 1, entonces sale antes la de peso 3. Con el mismo peso, sale antes la de menor progreso.
- CA4: Dado que una entrega tiene progreso 100 %, cuando ejecuto `zex hoy`, entonces no sale en la lista.
- CA5: Dado que una entrega ya pasó, o vence fuera del horizonte de `--dias` (14 por defecto, como en `zex entregas`), cuando ejecuto `zex hoy`, entonces no sale.
- CA6: Dado que la lista no tiene nada que mostrar, cuando ejecuto `zex hoy`, entonces stdout dice `No hay entregas pendientes en los próximos 14 días` (con el número de días usado) y el código de salida es 0.
- CA7: Dado cualquier resultado con entregas, cuando ejecuto `zex hoy`, entonces cada línea incluye los días que faltan, el peso y el progreso, y una frase corta con el motivo de su posición, generada por código y sin LLM.
- CA8: Dado que ejecuto `zex entrega <n> --peso 3 --progreso 40`, donde `<n>` es el número que muestra `zex hoy`, cuando termina, entonces el peso y el progreso quedan guardados en el almacén local y el código de salida es 0. Si `<n>` no existe, el peso no está entre 1 y 5 o el progreso no está entre 0 y 100, el código de salida es 2, stderr lo explica y no se cambia nada.
- CA9: Dado que Izan ha puesto peso y progreso a una entrega, cuando `zex entregas` descarga de nuevo el feed y la entrega sigue (mismo uid), entonces `zex hoy` conserva su peso y progreso. Si la entrega desaparece del feed, sus valores no se usan y no molestan.
- CA10: Dado que no hay entregas guardadas en el almacén (nunca se ha descargado el feed), cuando ejecuto `zex hoy`, entonces stderr indica que hay que ejecutar `zex entregas` primero, y el código de salida es 4. `zex hoy` no descarga nada por sí mismo.

## Comportamiento del LLM (si aplica)
No aplica. El ranking, el motivo de cada línea y el reparto de pesos son reglas en código y no pasan por ningún modelo. Esto se decide aquí: el MVP pide "una explicación breve", y una plantilla basta. Si más adelante hace falta un texto libre, va en `briefing-inicio`.

## Permisos y datos
- Conectores: ninguno nuevo. `zex hoy` lee el almacén local; no hace ninguna petición de red.
- Escritura: solo `zex entrega` escribe, y solo en el almacén local (D-012). Nada se envía ni se modifica en PoliformaT (D-001).
- Datos personales: entregas (asignatura, título y fecha, ya guardadas por `uni-entregas-ical`), más el peso y el progreso que pone Izan. Se guardan en el mismo `zex.db` local con permisos 600. Los pesos y progresos van en su propia tabla, indexada por uid, para que una descarga que reemplaza las entregas no los borre.
- Plataformas (D-006): la fecha de hoy y la zona horaria se inyectan, como en `zex entregas`, para poder probar en Linux y Windows.

## Fuera de alcance
- Explicación redactada por el LLM en la nube: la explicación es una plantilla (CA7).
- Briefing al empezar sesión y arranque automático: es `briefing-inicio`.
- Correos o no leídos en el ranking: el MVP solo ordena entregas.
- Marcar una entrega como entregada o sincronizar el progreso con PoliformaT (D-004 y D-001).
- Estimar el peso o el progreso con el LLM (D-012).
- Mostrar el ranking en el overlay (E5, v2): el núcleo deja la función lista, pero la interfaz no es de este change.
