// Utilidades compartidas del sistema. Sin dependencias.
import { execSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, relative, resolve } from 'node:path';
import { PRUEBAS, RUTAS, STACK } from './rutas.mjs';

export const raiz = () => process.env.CLAUDE_PROJECT_DIR || process.cwd();
export const abs = (p) => (isAbsolute(p) ? p : resolve(raiz(), p));
export const rel = (p) => relative(raiz(), abs(p)).split('\\').join('/');

export function sh(cmd) {
  try {
    return execSync(cmd, {
      cwd: raiz(),
      stdio: ['ignore', 'pipe', 'ignore'],
      maxBuffer: 256 * 1024 * 1024,
      encoding: 'utf8',
    });
  } catch {
    return '';
  }
}

export const ramaActual = () => sh('git branch --show-current').trim();

export const sha256 = (txt) => createHash('sha256').update(txt).digest('hex');

const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

export function ficheros(ruta) {
  const a = abs(ruta);
  if (!existsSync(a)) return [];
  if (statSync(a).isFile()) return [rel(a)];
  const salida = [];
  const rec = (d) => {
    for (const e of readdirSync(d, { withFileTypes: true })) {
      const p = join(d, e.name);
      if (e.isDirectory()) rec(p);
      else if (e.isFile()) salida.push(rel(p));
    }
  };
  rec(a);
  return salida.sort(cmp);
}

export const leer = (ruta) => readFileSync(abs(ruta), 'utf8');

// tasks.md de un change lo marca el orquestador tras la revisión: no es parte de lo aprobado.
const RE_TASKS = new RegExp(`^${RUTAS.changes}/[^/]+/tasks\\.md$`);

export function hashRuta(ruta) {
  const esCarpeta = existsSync(abs(ruta)) && statSync(abs(ruta)).isDirectory();
  const fs = ficheros(ruta).filter((f) => !(esCarpeta && RE_TASKS.test(f)));
  if (!fs.length) return null;
  const h = createHash('sha256');
  for (const f of fs) {
    h.update(f);
    h.update('\0');
    h.update(readFileSync(abs(f)));
    h.update('\0');
  }
  return h.digest('hex');
}

// ---- Sellos de aprobación -------------------------------------------------
export const rutaSello = (ruta) =>
  `${RUTAS.aprobaciones}/${rel(ruta).split('/').join('__')}.json`;

export function leerJSON(ruta, defecto) {
  try {
    return JSON.parse(readFileSync(abs(ruta), 'utf8'));
  } catch {
    return defecto;
  }
}

export function escribirJSON(ruta, datos) {
  mkdirSync(dirname(abs(ruta)), { recursive: true });
  writeFileSync(abs(ruta), JSON.stringify(datos, null, 2) + '\n');
}

export function sellar(ruta, tipo, nota = '') {
  const r = rel(ruta);
  const h = hashRuta(r);
  if (!h) throw new Error(`no existe o está vacío: ${r}`);
  const por = sh('git config user.name').trim() || process.env.USER || 'desconocido';
  const sello = { ruta: r, sha256: h, tipo, por, fecha: new Date().toISOString(), nota };
  escribirJSON(rutaSello(r), sello);
  return sello;
}

export function estadoSello(ruta) {
  const s = leerJSON(rutaSello(ruta), null);
  if (!s) return 'SIN_SELLO';
  return hashRuta(ruta) === s.sha256 ? 'INTACTO' : 'ROTO';
}

// ---- Tests de aceptación y evals -------------------------------------------
export const pruebas = () => {
  const p = PRUEBAS[STACK];
  if (!p) throw new Error(`STACK desconocido: ${STACK}`);
  return p;
};
export const rutaTests = (change) => pruebas().fichero(change);
export const rutaEvals = (change) => `${RUTAS.evals}/${change}.jsonl`;

// ---- Hash del diff respecto a main ----------------------------------------
const EXCLUIDOS = [RUTAS.trabajo, RUTAS.aprobaciones, RUTAS.estado];
const excluido = (p) => EXCLUIDOS.some((x) => p === x || p.startsWith(x + '/'));
const lista = (cmd) => sh(cmd).split('\0').filter(Boolean);

export function hashDiff() {
  const base = sh('git merge-base main HEAD').trim() || 'HEAD';
  const rutas = new Set([
    ...lista(`git diff -z --name-only --no-renames ${base}`),
    ...lista('git ls-files -z --others --exclude-standard'),
  ]);
  const h = createHash('sha256');
  for (const p of [...rutas].filter((p) => !excluido(p)).sort(cmp)) {
    h.update(`\0${p}\0`);
    const a = abs(p);
    h.update(existsSync(a) && statSync(a).isFile() ? readFileSync(a) : '\0BORRADO\0');
  }
  return h.digest('hex');
}

// ---- QA --------------------------------------------------------------------
export const rutaQA = (change) => `${RUTAS.trabajo}/qa-${change}.md`;
export const rutaSelloQA = (change) => `${RUTAS.aprobaciones}/qa-${change}.json`;
export const RE_VEREDICTO = /^VEREDICTO: (APROBADO|RECHAZADO)\s*$/;

export function estadoQA(change) {
  const f = abs(rutaQA(change));
  const sello = leerJSON(rutaSelloQA(change), null);
  if (!existsSync(f) || !sello) return 'SIN_VEREDICTO';
  const txt = readFileSync(f, 'utf8');
  if (sha256(txt) !== sello.contenido) return 'ALTERADO';
  const m = txt.split(/\r?\n/).map((l) => RE_VEREDICTO.exec(l)).filter(Boolean).pop();
  if (!m) return 'SIN_VEREDICTO';
  return { estado: m[1], vigente: sello.diff === hashDiff() };
}

export async function entradaHook() {
  let txt = '';
  try {
    for await (const c of process.stdin) txt += c;
  } catch {}
  try {
    return txt.trim() ? JSON.parse(txt) : {};
  } catch {
    return {};
  }
}

export function pausados() {
  const d = leerJSON(`${RUTAS.estado}/pausados.json`, []);
  return Array.isArray(d) ? d : Object.keys(d || {}).filter((k) => d[k]);
}
