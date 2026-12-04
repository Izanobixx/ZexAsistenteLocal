#!/usr/bin/env node
// Genera el esqueleto de tests de aceptación a partir de la spec sellada:
// un test por "#### Scenario: [CAn] ..." con el título idéntico.
// Uso: node scripts/esqueletos.mjs <change> [--forzar]
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { abs, estadoSello, ficheros, leer, rutaTests } from './lib.mjs';
import { RUTAS, STACK } from './rutas.mjs';

const args = process.argv.slice(2);
const change = args.find((a) => !a.startsWith('--'));
const forzar = args.includes('--forzar');
if (!change) {
  console.error('uso: esqueletos.mjs <change> [--forzar]');
  process.exit(1);
}
const dir = `${RUTAS.changes}/${change}`;
const sello = estadoSello(dir);
if (sello !== 'INTACTO') {
  console.error(`la spec no está sellada (${sello}): ${dir}`);
  process.exit(1);
}

const RE_ETIQUETA = /^\[CA\d+\]/;
const titulos = [];
for (const f of ficheros(`${dir}/specs`).filter((f) => /(^|\/)spec\.md$/.test(f)))
  for (const l of leer(f).split(/\r?\n/)) {
    const m = /^####\s+Scenario:\s*(.+?)\s*$/.exec(l);
    if (m && RE_ETIQUETA.test(m[1]) && !titulos.includes(m[1])) titulos.push(m[1]);
  }
if (!titulos.length) {
  console.error(`no hay escenarios con etiqueta [CAn] en ${dir}/specs`);
  process.exit(1);
}

const destino = rutaTests(change);
if (existsSync(abs(destino)) && !forzar) {
  console.error(`ya existe ${destino}: usa --forzar para sobrescribir`);
  process.exit(1);
}

const PENDIENTE = 'PENDIENTE: lo rellena autor-tests';
const plantillas = {
  python: () => {
    const py = (t) => JSON.stringify(t); // literal válido en Python para texto normal
    return [
      `"""Tests de aceptación de ${change}. Un test por escenario; el docstring es el título."""`,
      'import pytest',
      '',
      ...titulos.map((t) => {
        const n = /^\[CA(\d+)\]/.exec(t)[1];
        return `\ndef test_ca${n}():\n    ${py(t)}\n    pytest.fail(${py(PENDIENTE)})\n`;
      }),
    ].join('\n');
  },
  node: () => {
    const lit = (t) => `'${t.replace(/\\/g, '\\\\').replace(/'/g, "\\'")}'`;
    return [
      "import { describe, it } from 'vitest';",
      '',
      `describe(${lit(change)}, () => {`,
      ...titulos.map((t) => `  it(${lit(t)}, () => {\n    throw new Error(${lit(PENDIENTE)});\n  });`),
      '});',
      '',
    ].join('\n');
  },
};

mkdirSync(dirname(abs(destino)), { recursive: true });
writeFileSync(abs(destino), plantillas[STACK]());
console.log(`${titulos.length} esqueletos en ${destino}`);
