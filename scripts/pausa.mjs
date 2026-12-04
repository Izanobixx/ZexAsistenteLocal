#!/usr/bin/env node
// Pausa de changes: mientras un change está pausado, el programador no puede escribir en apps/.
// Uso: pausa.mjs listar | poner <change> | quitar <change>
// Quitar una pausa solo lo decide una persona, en su terminal (con CLAUDECODE queda bloqueado).
import { appendFileSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { abs, escribirJSON, pausados } from './lib.mjs';
import { RUTAS } from './rutas.mjs';

const [accion, change] = process.argv.slice(2);
const fichero = `${RUTAS.estado}/pausados.json`;
const registro = `${RUTAS.estado}/pausas.jsonl`;

const uso = () => {
  console.error('uso: pausa.mjs listar | poner <change> | quitar <change>');
  process.exit(1);
};
const anotar = (a) => {
  mkdirSync(dirname(abs(registro)), { recursive: true });
  appendFileSync(abs(registro), JSON.stringify({ t: new Date().toISOString(), accion: a, change }) + '\n');
};

if (accion === 'listar') {
  const p = pausados();
  console.log(p.length ? p.join('\n') : 'ninguno');
  process.exit(0);
}
if (accion !== 'poner' && accion !== 'quitar') uso();
if (!change || !/^[a-z0-9][a-z0-9-]*$/i.test(change)) uso();

if (accion === 'quitar' && process.env.CLAUDECODE) {
  console.error('quitar una pausa lo decide una persona, en su terminal');
  process.exit(2);
}

const p = pausados();
if (accion === 'poner') {
  if (p.includes(change)) {
    console.log(`${change} ya estaba pausado`);
    process.exit(0);
  }
  escribirJSON(fichero, [...p, change].sort());
  anotar('poner');
  console.log(`PAUSADO ${change}`);
} else {
  if (!p.includes(change)) {
    console.error(`${change} no estaba pausado`);
    process.exit(1);
  }
  escribirJSON(fichero, p.filter((c) => c !== change));
  anotar('quitar');
  console.log(`REANUDADO ${change}`);
}
