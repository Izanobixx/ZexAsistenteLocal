## Why

Es el punto 4 del MVP: decidir con qué ponerse hoy. Ya existe `zex entregas`, pero no hay orden de prioridad. D-004 fija la urgencia por la fecha del iCal y D-012 que peso y progreso los pone Izan a mano.

## What Changes

- Nueva capacidad `planificador` con `zex hoy`: entregas pendientes ordenadas por peso, urgencia y progreso, con una línea de motivo hecha por plantilla.
- Nuevo `zex entrega <n> --peso --progreso` que guarda esos valores en el almacén local.
- Tabla propia `pesos_entrega` indexada por uid (migración 3). La tabla `entregas` y los requisitos de `uni` no cambian.
- Sin LLM ni red.

Criterios que cubre: CA1 a CA10 de docs/peticiones/plan-hoy.md.

Impacto: `briefing-inicio` reutilizará la función `ranking`. `zex entregas` no cambia de comportamiento; solo comparte el almacén.
