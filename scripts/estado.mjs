#!/usr/bin/env node
// Estado de cada change: petición, spec, tests, evals, QA e intentos en rojo.
// Uso: node scripts/estado.mjs [change]
import { existsSync, readdirSync } from 'node:fs';
import { abs, estadoQA, estadoSello, leerJSON, pausados, ramaActual, rutaEvals, rutaSello, rutaTests } from './lib.mjs';
import { RUTAS, STACK, modoAutonomo } from './rutas.mjs';

const rama = ramaActual();
console.log(`rama: ${rama || '(sin rama)'}, stack: ${STACK}, modo: ${modoAutonomo() ? 'AUTÓNOMO (aprueba el agente aprobador)' : 'manual (aprueba Izan)'}`);

// Quién selló: Izan (humano), el aprobador (agente) o el hook (auto).
const quien = (ruta) => {
  const s = leerJSON(rutaSello(ruta), null);
  return s && s.tipo !== 'humano' ? ` por ${s.tipo}` : '';
};

const changes = new Set();
if (existsSync(abs(RUTAS.changes)))
  for (const e of readdirSync(abs(RUTAS.changes), { withFileTypes: true }))
    if (e.isDirectory() && e.name !== 'archive') changes.add(e.name);
if (existsSync(abs(RUTAS.peticiones)))
  for (const n of readdirSync(abs(RUTAS.peticiones)))
    if (n.endsWith('.md') && !n.startsWith('_')) changes.add(n.slice(0, -3));
if (rama && rama !== 'main') changes.add(rama);

const archivados = existsSync(abs(`${RUTAS.changes}/archive`))
  ? readdirSync(abs(`${RUTAS.changes}/archive`)).map((n) => n.replace(/^\d{4}-\d{2}-\d{2}-/, ''))
  : [];
const pausa = pausados();

const filtro = process.argv[2];
let n = 0;
for (const c of [...changes].sort()) {
  if (filtro && c !== filtro) continue;
  if (archivados.includes(c) && !existsSync(abs(`${RUTAS.changes}/${c}`))) continue;
  n++;
  const peticion = existsSync(abs(`${RUTAS.peticiones}/${c}.md`)) ? 'SÍ' : 'NO';
  const dir = `${RUTAS.changes}/${c}`;
  const spec = existsSync(abs(dir)) ? `${estadoSello(dir)}${quien(dir)}` : 'NO_EXISTE';
  const t = rutaTests(c);
  const tests = existsSync(abs(t)) ? estadoSello(t) : 'NO_EXISTE';
  const e = rutaEvals(c);
  const evals = existsSync(abs(e)) ? estadoSello(e) : 'NO_EXISTE';
  const q = estadoQA(c);
  const qa = typeof q === 'string' ? q : `${q.estado} (${q.vigente ? 'diff vigente' : 'DIFF CAMBIADO: revisar otra vez'})`;
  const intentos = Number(leerJSON(`${RUTAS.estado}/verde-${c}.json`, {}).intento) || 0;
  const p = pausa.includes(c) ? ', PAUSADO' : '';
  console.log(`change ${c}: petición ${peticion}, spec ${spec}, tests ${tests}, evals ${evals}, QA ${qa}, intentos en rojo ${intentos}/3${p}`);
}
if (!n) console.log(filtro ? `no hay nada de ${filtro}` : 'no hay changes abiertos');
