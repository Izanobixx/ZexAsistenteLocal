#!/usr/bin/env node
// Sello de una spec por el agente aprobador. Solo funciona en modo autónomo (existe .claude/autonomo)
// y solo si el informe del aprobador empieza por "APROBACION: APROBADA".
// Uso: node scripts/aprobar-agente.mjs openspec/changes/<change> docs/trabajo/aprobacion-<change>-spec.md
import { existsSync, readFileSync } from 'node:fs';
import { abs, rel, sellar, sha256 } from './lib.mjs';
import { RUTAS, modoAutonomo } from './rutas.mjs';

const [ruta, informe] = process.argv.slice(2);
const fallo = (m) => {
  console.error(m);
  process.exit(2);
};

if (!modoAutonomo()) fallo('el modo autónomo está apagado: la spec la sella Izan con scripts/aprobar.mjs');
if (!ruta || !informe) fallo('uso: aprobar-agente.mjs openspec/changes/<change> docs/trabajo/aprobacion-<change>-spec.md');

const m = /^openspec\/changes\/([a-z0-9][a-z0-9-]*)\/?$/.exec(rel(ruta));
if (!m) fallo('el agente solo sella carpetas de openspec/changes/<change>');
const change = m[1];
const esperado = `${RUTAS.trabajo}/aprobacion-${change}-spec.md`;
if (rel(informe) !== esperado) fallo(`el informe tiene que ser ${esperado}`);
if (!existsSync(abs(informe))) fallo(`no existe ${esperado}`);

const txt = readFileSync(abs(informe), 'utf8');
const primera = txt.split(/\r?\n/).find((l) => l.trim() !== '');
if (primera !== 'APROBACION: APROBADA') fallo('el informe no empieza por "APROBACION: APROBADA": no se sella');

try {
  const s = sellar(ruta, 'agente', `aprobador; informe ${esperado} ${sha256(txt).slice(0, 12)}`);
  console.log(`SELLADO POR AGENTE ${s.ruta}, ${s.sha256.slice(0, 12)}`);
} catch (e) {
  fallo(e.message);
}
