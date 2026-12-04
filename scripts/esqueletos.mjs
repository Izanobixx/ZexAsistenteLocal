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
const escenarios = (carpeta) => {
  const t = [];
  for (const f of ficheros(carpeta).filter((f) => /(^|\/)spec\.md$/.test(f)))
    for (const l of leer(f).split(/\r?\n/)) {
      const m = /^####\s+Scenario:\s*(.+?)\s*$/.exec(l);
      if (m && RE_ETIQUETA.test(m[1])) t.push(m[1]);
    }
  return t;
};

// En modo cambio, OpenSpec obliga a copiar en un MODIFIED los escenarios antiguos con su título exacto.
// Esos ya tienen test en el change que los creó: solo se generan tests para los escenarios nuevos o
// modificados (los que no están tal cual en openspec/specs/). Ver D-007.
const archivados = new Set(escenarios(RUTAS.specs));
const titulos = [];
const copiados = [];
for (const t of escenarios(`${dir}/specs`)) {
  if (archivados.has(t)) copiados.push(t);
  else if (!titulos.includes(t)) titulos.push(t);
}
if (!titulos.length) {
  console.error(`no hay escenarios nuevos con etiqueta [CAn] en ${dir}/specs`);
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
    const usados = new Set();
    return [
      `"""Tests de aceptación de ${change}. Un test por escenario; el docstring es el título."""`,
      'import pytest',
      '',
      ...titulos.map((t) => {
        // Nombre único aunque dos escenarios compartan número: test_ca4, test_ca4_b...
        const base = `test_ca${/^\[CA(\d+)\]/.exec(t)[1]}`;
        let nombre = base;
        for (let k = 0; usados.has(nombre); k++) nombre = `${base}_${String.fromCharCode(98 + k)}`;
        usados.add(nombre);
        return `\ndef ${nombre}():\n    ${py(t)}\n    pytest.fail(${py(PENDIENTE)})\n`;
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
if (copiados.length) console.log(`${copiados.length} escenarios copiados sin cambios de openspec/specs/: sin test nuevo (ya lo tienen)`);
