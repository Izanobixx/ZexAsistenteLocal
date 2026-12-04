# ZexAsistenteLocal

**Zex** es un asistente de IA (local o nube) para la productividad de estudiantes: correo, entregas de la universidad, planificación y automatizaciones. Ver [SPEC.md](SPEC.md).

## Cómo se trabaja
Spec-driven development ligero con un sistema de agentes de Claude Code (ver [CLAUDE.md](CLAUDE.md)).

1. Escribe la petición: copia `docs/peticiones/_plantilla.md` a `docs/peticiones/<change>.md`.
2. `/spec <change>` → revisa la spec → la otra persona la sella:
   ```bash
   node scripts/aprobar.mjs openspec/changes/<change>
   ```
3. `/construir <change>` → tests y evals sellados, código, revisión independiente → PR.
4. Para modificar algo ya construido: `/cambio <change>`.

Estado: `node scripts/estado.mjs`. Coste (equivalente API): `node .claude/hooks/budget.js report`.

## Requisitos
- Node ≥ 20 (scripts del sistema, sin dependencias).
- [OpenSpec](https://github.com/Fission-AI/OpenSpec) CLI.
- uv (stack python por defecto, D-002).

## Origen
Sistema de agentes adaptado del que hicimos para el hackathon BiciCampus (UPV), reducido a 4 agentes y 3 comandos, y con evals para el comportamiento del LLM.
