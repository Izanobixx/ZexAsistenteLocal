#!/usr/bin/env node
// Detector de AI slop tipográfico. Lo usan la guardia (al escribir) y las personas o el revisor (sobre el repo).
// Uso: node scripts/slop.mjs [rutas...]   sin rutas revisa todos los ficheros versionados.
// Exit 1 si encuentra algo.
import { existsSync, readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

// Escritos como escapes para que este fichero no se detecte a sí mismo.
export const PROHIBIDOS = [
  ['\u00B7', 'punto medio (U+00B7)'],
  ['\u2014', 'raya larga (U+2014)'],
  ['\u2013', 'raya media (U+2013)'],
  ['\u2026', 'puntos suspensivos de un carácter (U+2026)'],
  ['\u2192', 'flecha (U+2192)'],
  ['\u2190', 'flecha (U+2190)'],
  ['\u21D2', 'flecha doble (U+21D2)'],
  ['\u201C', 'comilla curva (U+201C)'],
  ['\u201D', 'comilla curva (U+201D)'],
  ['\u2018', 'comilla curva simple (U+2018)'],
  ['\u2019', 'comilla curva simple (U+2019)'],
  ['\u2713', 'check (U+2713)'],
  ['\u2717', 'aspa (U+2717)'],
  ['\u2588', 'bloque (U+2588)'],
  ['\u2591', 'bloque claro (U+2591)'],
];
const RE_EMOJI = /\p{Extended_Pictographic}/u;
const PERMITIDOS_EMOJI = new Set(['\u00A9', '\u00AE', '\u2122']); // copyright, registrado, marca

// Rutas donde el contenido es dato real y no lo escribimos nosotros (correos de prueba, casos de evals).
export const EXENTAS = [/^tests\/fixtures\//, /^evals\//, /^docs\/aprobaciones\//, /^openspec\/changes\/archive\//];

export function buscarSlop(texto) {
  const hallazgos = [];
  const lineas = String(texto).split(/\r?\n/);
  lineas.forEach((l, i) => {
    for (const [c, nombre] of PROHIBIDOS) if (l.includes(c)) hallazgos.push({ linea: i + 1, que: nombre });
    for (const ch of l) {
      if (RE_EMOJI.test(ch) && !PERMITIDOS_EMOJI.has(ch)) {
        hallazgos.push({ linea: i + 1, que: `emoji (U+${ch.codePointAt(0).toString(16).toUpperCase()})` });
        break;
      }
    }
  });
  return hallazgos;
}

export const exenta = (ruta) => EXENTAS.some((re) => re.test(ruta));

async function principal() {
  const { execSync } = await import('node:child_process');
  let rutas = process.argv.slice(2);
  if (!rutas.length) rutas = execSync('git ls-files', { encoding: 'utf8' }).split('\n').filter(Boolean);
  let total = 0;
  for (const r of rutas) {
    if (exenta(r) || !existsSync(r)) continue;
    let txt;
    try {
      txt = readFileSync(r, 'utf8');
    } catch {
      continue;
    }
    for (const h of buscarSlop(txt)) {
      console.log(`${r}:${h.linea}: ${h.que}`);
      total++;
    }
  }
  console.log(total ? `SLOP: ${total} hallazgos` : 'SLOP: ninguno');
  process.exit(total ? 1 : 0);
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) await principal();
