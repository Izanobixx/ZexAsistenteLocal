#!/usr/bin/env node
// Guardia PreToolUse. FAIL-CLOSED: si el núcleo no carga o falla, exit 2 (bloquear).
// El import va dinámico porque un fallo de carga estático saldría con exit 1 (no bloquea).
try {
  await import('./guardia-nucleo.mjs');
} catch (e) {
  process.stderr.write(`BLOQUEADO (desconocido): la guardia no se pudo cargar: ${e?.message ?? e}\n`);
  process.exit(2);
}
