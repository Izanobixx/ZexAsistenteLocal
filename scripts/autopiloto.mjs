#!/usr/bin/env node
// Autopiloto: recorre el roadmap del MVP de SPEC.md y construye un change detrás de otro.
// Por cada change lanza una sesión nueva de Claude Code en modo headless (claude -p) que sigue
// /peticion (si falta la petición), /spec y /construir en modo autónomo hasta abrir la PR.
// Después espera a que Izan fusione la PR, actualiza main y pasa al siguiente.
//
// Lo ejecuta Izan en su terminal, nunca un agente. Requiere .claude/autonomo.
// Uso: node scripts/autopiloto.mjs [--uno] [--seco]
//   --uno   construye solo el siguiente change y termina
//   --seco  enseña qué haría, sin lanzar nada
import { spawnSync } from 'node:child_process';
import { appendFileSync, existsSync, mkdirSync, readFileSync, readdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { abs, ramaActual, sh } from './lib.mjs';
import { RUTAS, modoAutonomo } from './rutas.mjs';

const args = process.argv.slice(2);
const SECO = args.includes('--seco');
const UNO = args.includes('--uno');
const ESPERA_MERGE_MS = 3 * 60 * 1000;
const LOG = `${RUTAS.estado}/autopiloto.log`;
const WIN = process.platform === 'win32';

const ahora = () => new Date().toISOString().slice(0, 19).replace('T', ' ');
function log(m) {
  const linea = `[${ahora()}] ${m}`;
  console.log(linea);
  if (SECO) return;
  mkdirSync(dirname(abs(LOG)), { recursive: true });
  appendFileSync(abs(LOG), linea + '\n');
}
function avisar(titulo, texto) {
  log(`${titulo}: ${texto}`);
  if (SECO) return;
  if (process.platform === 'linux') spawnSync('notify-send', ['-a', 'Zex autopiloto', titulo, texto]);
}
function parar(titulo, texto) {
  avisar(titulo, texto);
  process.exit(1);
}
const correr = (cmd, a, opts = {}) => spawnSync(cmd, a, { cwd: abs('.'), encoding: 'utf8', shell: WIN, ...opts });
const git = (...a) => correr('git', a);
const dormir = (ms) => new Promise((r) => setTimeout(r, ms));

// Roadmap: filas de la tabla de épicas con fase MVP; los changes son los `nombres` de la columna de peticiones.
function roadmap() {
  const filas = readFileSync(abs('SPEC.md'), 'utf8').split(/\r?\n/).filter((l) => /^\|\s*E\d+/.test(l));
  const changes = [];
  for (const f of filas) {
    const celdas = f.split('|').map((c) => c.trim());
    if (celdas.at(-2) !== 'MVP') continue;
    for (const m of celdas[3].matchAll(/`([a-z0-9][a-z0-9-]*)`/g)) changes.push(m[1]);
  }
  return changes;
}
const archivados = () => {
  const d = abs(`${RUTAS.changes}/archive`);
  return existsSync(d) ? readdirSync(d).map((n) => n.replace(/^\d{4}-\d{2}-\d{2}-/, '')) : [];
};
function pr(change) {
  const r = correr('gh', ['pr', 'list', '--head', change, '--state', 'all', '--json', 'number,state,url', '--limit', '1']);
  try {
    return JSON.parse(r.stdout)[0] ?? null;
  } catch {
    return null;
  }
}

async function esperarMerge(change, p) {
  avisar('PR lista', `${change}: revisa y fusiona ${p.url}`);
  for (;;) {
    const ahoraPr = pr(change);
    if (ahoraPr?.state === 'MERGED') return;
    if (ahoraPr?.state === 'CLOSED') parar('PR cerrada sin fusionar', `${change}: el autopiloto se para (${p.url})`);
    await dormir(ESPERA_MERGE_MS);
  }
}

function volverAMain(change) {
  for (const a of [['switch', 'main'], ['pull', '--ff-only']]) {
    const r = git(...a);
    if (r.status !== 0) parar('git falló', `git ${a.join(' ')}: ${r.stderr.trim()}`);
  }
  git('branch', '-D', change);
}

const PROMPT = (change, conPeticion) =>
  [
    'Modo autónomo activo (existe .claude/autonomo). Trabaja sin preguntar: nadie va a responder.',
    conPeticion ? '' : `1. Sigue .claude/commands/peticion.md (léelo con Read) con el change ${change}.`,
    `${conPeticion ? '1' : '2'}. Sigue .claude/commands/spec.md (léelo con Read) con el change ${change}. En modo autónomo continúa con .claude/commands/construir.md hasta abrir la PR.`,
    'Los bloques !`...` de esos ficheros no se ejecutan solos: ejecuta tú node scripts/estado.mjs cuando lo pidan.',
    'Si la guardia rechaza un comando solo por su forma ($, ` o \\ dentro de comillas dobles, comandos encadenados), reescríbelo con comillas simples o divídelo y sigue. Si lo rechaza por permisos, para.',
    'Termina con una sola línea: "AUTOPILOTO: PR <url>" si abriste la PR, o "AUTOPILOTO: PARADO <motivo>" si no.',
  ]
    .filter(Boolean)
    .join('\n');

async function main() {
  if (!modoAutonomo()) parar('Modo manual', 'crea .claude/autonomo en tu terminal para usar el autopiloto');
  if (!SECO && sh('git status --porcelain').trim()) parar('Árbol sucio', 'haz commit o descarta los cambios antes de lanzar el autopiloto');

  for (;;) {
    const hechos = archivados();
    const pendientes = roadmap().filter((c) => !hechos.includes(c));
    if (!pendientes.length) {
      avisar('MVP terminado', 'no quedan changes del MVP en el roadmap de SPEC.md');
      return;
    }
    const change = pendientes[0];
    log(`siguiente: ${change} (quedan ${pendientes.length})`);

    const previa = pr(change);
    if (previa?.state === 'OPEN') {
      if (SECO) return log(`esperaría el merge de ${previa.url}`);
      await esperarMerge(change, previa);
      volverAMain(change);
      continue;
    }
    if (previa?.state === 'MERGED') {
      if (SECO) return log(`${change} ya está fusionado: actualizaría main`);
      volverAMain(change);
      if (!archivados().includes(change)) parar('Sin archivar', `${change} está fusionado pero su spec no está en archive: revísalo`);
      continue;
    }

    if (ramaActual() !== 'main' && ramaActual() !== change) parar('Rama inesperada', `estás en ${ramaActual()}; vuelve a main`);
    // Si el change ya tiene rama (se paró a medias), se retoma sobre lo último de main.
    if (git('rev-parse', '--verify', '--quiet', `refs/heads/${change}`).status === 0) {
      for (const a of [['fetch', '-q'], ['switch', change], ['merge', '--no-edit', 'origin/main']]) {
        const r = git(...a);
        if (r.status !== 0) parar('git falló', `git ${a.join(' ')} en ${change}: ${r.stderr.trim()}`);
      }
      log(`rama ${change} retomada con lo último de main`);
    }
    const conPeticion = existsSync(abs(`${RUTAS.peticiones}/${change}.md`));
    const a = ['-p', PROMPT(change, conPeticion), '--permission-mode', 'auto', '--model', 'haiku', '--output-format', 'text'];
    if (SECO) return log(`lanzaría: claude ${a.slice(2).join(' ')} con ${conPeticion ? 'petición existente' : 'petición nueva'}`);

    log(`lanzando Claude para ${change}`);
    const r = correr('claude', a, { maxBuffer: 64 * 1024 * 1024 });
    const salida = `${r.stdout ?? ''}${r.stderr ?? ''}`;
    appendFileSync(abs(LOG), `---- salida de ${change} ----\n${salida.trim()}\n---- fin ----\n`);
    if (/usage limit|rate limit|límite de uso/i.test(salida)) parar('Límite de uso', `${change}: espera a que se renueve y relanza`);
    const final = (salida.match(/AUTOPILOTO: .*/g) ?? []).pop() ?? 'sin línea final';

    const nueva = pr(change);
    if (!nueva || nueva.state !== 'OPEN') parar('Change parado', `${change}: ${final}. Detalle en ${LOG}`);
    if (UNO) return avisar('PR lista', `${change}: ${nueva.url} (modo --uno, termino aquí)`);
    await esperarMerge(change, nueva);
    volverAMain(change);
  }
}

main().catch((e) => parar('Error del autopiloto', e?.message ?? String(e)));
