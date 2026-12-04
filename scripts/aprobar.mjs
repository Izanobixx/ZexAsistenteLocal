#!/usr/bin/env node
// Sella rutas como aprobadas. Solo lo ejecuta una persona.
import { sellar } from './lib.mjs';

if (process.env.CLAUDECODE) {
  console.error('lo aprueba una persona en su terminal');
  process.exit(2);
}
const rutas = process.argv.slice(2);
if (!rutas.length) {
  console.error('uso: aprobar.mjs <ruta>...');
  process.exit(1);
}
for (const r of rutas) {
  try {
    const s = sellar(r, 'humano');
    console.log(`SELLADO ${s.ruta}, ${s.sha256.slice(0, 12)}, ${s.por}`);
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
