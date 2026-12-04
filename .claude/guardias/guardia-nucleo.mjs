// Núcleo de la guardia (lo carga guardia.mjs).
// Exit 2 = bloquear; lo que se escribe en stderr vuelve al agente.
import { existsSync } from 'node:fs';
import {
  RE_VEREDICTO,
  abs,
  entradaHook,
  escribirJSON,
  estadoSello,
  hashDiff,
  pausados,
  ramaActual,
  rel,
  rutaQA,
  rutaSelloQA,
  rutaEvals,
  rutaTests,
  sha256,
} from '../../scripts/lib.mjs';
import { FICHERO_AUTONOMO, RUTAS } from '../../scripts/rutas.mjs';
import { buscarSlop, exenta } from '../../scripts/slop.mjs';

class Bloqueo extends Error {}
const bloquear = (motivo) => {
  throw new Bloqueo(motivo);
};

// ---- Rutas prohibidas ------------------------------------------------------
// Prefijos: sin barra final se comparan como texto (qa-, settings); con barra, como carpeta.
const NADIE = [
  `${RUTAS.aprobaciones}/`,
  '.claude/guardias/',
  '.claude/hooks/',
  '.claude/settings',
  `${RUTAS.specs}/`,
  `${RUTAS.trabajo}/qa-`,
  `${RUTAS.trabajo}/aprobacion-`,
  FICHERO_AUTONOMO,
];
const SUBAGENTES = ['.claude/', 'docs/memoria/', `${RUTAS.peticiones}/`];
const CODIGO = [`${RUTAS.codigo}/`];
const TESTS = [`${RUTAS.testsAceptacion}/`, `${RUTAS.evals}/`];
const OPENSPEC = ['openspec/'];

// La sesión principal (sin agent_type) solo tiene las prohibiciones de NADIE y las globales:
// así podéis prototipar a mano. Las restricciones fuertes son para los subagentes.
const POR_ROL = {
  principal: [],
  arquitecto: [...CODIGO, ...TESTS],
  'autor-tests': [...CODIGO, ...OPENSPEC],
  programador: [...TESTS, ...OPENSPEC],
  aprobador: [...CODIGO, ...TESTS, ...OPENSPEC],
};

// El aprobador (modo autónomo) solo puede sellar specs con este comando exacto; el script comprueba el resto.
const RE_APROBAR_AGENTE = /^node\s+scripts\/aprobar-agente\.mjs\s+openspec\/changes\/[a-z0-9][a-z0-9-]*\/?\s+docs\/trabajo\/aprobacion-[a-z0-9][a-z0-9-]*-spec\.md$/;
const rutaAprobacion = (rama, puerta) => `${RUTAS.trabajo}/aprobacion-${rama}-${puerta}.md`;

// Con `padres` (Bash) también cuenta una ruta que contiene a la prohibida (rm -rf apps).
function coincide(p, pref, padres) {
  if ((p + '/').startsWith(pref)) return true;
  if (!padres) return false;
  if (p === '' || p === '.') return true;
  return pref.startsWith(p.replace(/\/+$/, '') + '/');
}

function evaluarRuta(rol, p, padres = false) {
  const en = (lista) => lista.find((x) => coincide(p, x, padres));
  let x = en(NADIE);
  if (x) bloquear(`nadie escribe con herramientas en ${x.replace(/\/$/, '')} (${p})`);
  if (rol !== 'principal') {
    x = en(SUBAGENTES);
    if (x) bloquear(`ningún subagente escribe en ${x.replace(/\/$/, '')} (${p})`);
  }
  x = en(POR_ROL[rol] ?? [...CODIGO, ...TESTS, ...OPENSPEC]);
  if (x) {
    const r = x.replace(/\/$/, '');
    if (!(rol in POR_ROL)) bloquear(`rol desconocido: no puede escribir en ${r} (${p})`);
    bloquear(`el rol ${rol} no puede escribir en ${r} (${p})`);
  }
  if (rol === 'programador' && coincide(p, `${RUTAS.codigo}/`, padres)) puertaProgramador();
}

function puertaProgramador() {
  const rama = ramaActual();
  if (!rama) bloquear('no se detecta la rama del change');
  if (estadoSello(`${RUTAS.changes}/${rama}`) !== 'INTACTO')
    bloquear(`el spec del change (${RUTAS.changes}/${rama}) no está sellado e intacto: pide a una persona que lo apruebe`);
  const t = rutaTests(rama);
  if (!existsSync(abs(t)))
    bloquear(`faltan los tests de aceptación (${t})`);
  if (estadoSello(t) !== 'INTACTO') bloquear(`los tests de aceptación (${t}) no están sellados e intactos`);
  const e = rutaEvals(rama);
  if (existsSync(abs(e)) && estadoSello(e) !== 'INTACTO') bloquear(`las evals (${e}) no están selladas e intactas`);
  if (pausados().includes(rama)) bloquear(`el change ${rama} está pausado: decide una persona`);
}

// ---- Notaría del QA --------------------------------------------------------
function notariaQA(entrada, rama) {
  const contenido = entrada.tool_input?.content;
  if (typeof contenido !== 'string') bloquear('Write sin contenido');
  const primera = contenido.split(/\r?\n/).find((l) => l.trim() !== '');
  const m = primera === undefined ? null : RE_VEREDICTO.exec(primera);
  if (!m)
    bloquear(
      'la primera línea no vacía del informe debe ser exactamente "VEREDICTO: APROBADO" o "VEREDICTO: RECHAZADO" ' +
        `(sin nada más en esa línea). Después, el detalle. Vuelve a escribir ${rutaQA(rama)} con Write.`,
    );
  escribirJSON(rutaSelloQA(rama), {
    change: rama,
    veredicto: m[1],
    diff: hashDiff(),
    contenido: sha256(contenido),
    revisor: entrada.agent_id ?? null,
    fecha: new Date().toISOString(),
  });
}

// ---- Análisis de Bash ------------------------------------------------------
// Recorre el comando respetando comillas. Devuelve {fuera, ...} con lo de fuera de comillas.
function analizar(cmd) {
  let q = null;
  let fuera = '';
  let plano = '';
  for (let i = 0; i < cmd.length; i++) {
    const c = cmd[i];
    if (q) {
      if (c === q) {
        q = null;
        fuera += c;
      } else {
        plano += c;
      }
      if (q === '"' && (c === '$' || c === '`' || c === '\\')) bloquear('no se permiten $, ` ni \\ dentro de comillas dobles');
      continue;
    }
    if (c === '"' || c === "'") {
      q = c;
      fuera += c;
      continue;
    }
    fuera += c;
    plano += c;
  }
  if (q) bloquear('comillas sin cerrar');
  return { fuera, plano };
}

const RE_FIND_PELIGRO = /(^|\s)-(exec|execdir|ok|okdir|delete|fprint0?|fls|fprintf)(\s|$)/;

const PERMITIDOS_REVISOR = [
  /^(cat|head|tail|grep|rg|ls|wc|find)(\s|$)/,
  // python
  /^uv\s+run\s+(pytest|ruff\s+check|mypy|pyright)(\s|$)/,
  /^uv\s+run\s+python\s+-m\s+evals_runner(\s|$)/,
  /^uvx\s+pip-audit(\s|$)/,
  // node
  /^npx\s+vitest(\s|$)/,
  /^npx\s+tsc\s+--noEmit(\s|$)/,
  /^npm\s+test(\s|$)/,
  /^npm\s+audit(\s|$)/,
  /^npm\s+run\s+(build|lint|evals|test(:[\w:-]+)?)(\s|$)/,
  // sistema
  /^node\s+scripts\/estado\.mjs(\s|$)/,
  /^node\s+scripts\/slop\.mjs(\s|$)/,
  /^openspec\s+(show|list|validate)(\s|$)/,
  /^git\s+(diff|log|show|status)(\s|$)/,
];

// Divide por | fuera de comillas quitando 2>&1. Bloquea ; & > < ` $ \ y saltos de línea fuera de comillas.
function trocearRevisor(cmd) {
  const segs = [''];
  let q = null;
  for (let i = 0; i < cmd.length; i++) {
    const c = cmd[i];
    if (q) {
      if (c === q) q = null;
      segs[segs.length - 1] += c;
      continue;
    }
    if (c === '"' || c === "'") {
      q = c;
      segs[segs.length - 1] += c;
      continue;
    }
    if (cmd.startsWith('2>&1', i)) {
      i += 3;
      segs[segs.length - 1] += ' ';
      continue;
    }
    if (c === '|') {
      segs.push('');
      continue;
    }
    if (/[;&><`$\\\n\r]/.test(c)) bloquear(`el revisor solo ejecuta comandos de lectura simples (carácter no permitido: ${JSON.stringify(c)})`);
    segs[segs.length - 1] += c;
  }
  return segs.map((s) => s.trim());
}

function bashRevisor(cmd) {
  const segs = trocearRevisor(cmd);
  const [principal, ...resto] = segs;
  if (!PERMITIDOS_REVISOR.some((re) => re.test(principal)))
    bloquear('el revisor solo puede ejecutar comandos de lectura (cat, head, tail, grep, rg, ls, wc, find, uv run pytest|ruff check|mypy, evals_runner, pip-audit, vitest, tsc --noEmit, npm test/audit/build, estado.mjs, openspec show|list|validate, git diff|log|show|status)');
  if (/^find\s/.test(principal) && RE_FIND_PELIGRO.test(principal)) bloquear('find con acciones (-exec, -delete...) no está permitido');
  if (/^rg\s/.test(principal) && /(^|\s)--pre(=|\s|$)/.test(principal)) bloquear('rg --pre ejecuta comandos');
  if (/^git\s/.test(principal) && /(^|\s)--output(=|\s|$)/.test(principal)) bloquear('git --output escribe ficheros');
  for (const s of resto)
    if (!/^(tail|head|grep)(\s|$)/.test(s)) bloquear('solo se permite terminar en | tail, | head o | grep');
}

function prohibidosGlobales(cmd) {
  const { fuera, plano } = analizar(cmd);
  const motivos = [
    [/\baprobar\.mjs\b|(?:^|[;&|(`]\s*|\b(?:node|npm run|npx)\s+(?:\S*\/)?)aprobar\b/, 'aprobar lo hace una persona'],
    [/\bpausa(?:\.mjs)?\s+quitar\b/, 'quitar una pausa lo decide una persona'],
    [/\bgh\s+pr\s+merge\b/, 'el merge lo hace una persona'],
    [/\bgh\s+(?:issue|repo)\s+(?:close|delete)\b/, 'cerrar o borrar issues y repos lo hace una persona'],
    [/--no-verify\b/, '--no-verify no está permitido'],
  ];
  for (const [re, m] of motivos) if (re.test(plano)) bloquear(m);
  if (/\bgit\s+(?:\S+\s+)*?push\b[^;&|]*?(?:^|[\s:\/])(main|master)\b/.test(plano))
    bloquear('no se hace push a main/master');
  const m = /\bgit\s+(?:(?:-[cC]\s+\S+|--\S+)\s+)*push\b([^;&|]*)/.exec(plano);
  if (m) {
    const args = m[1].split(/\s+/).filter((a) => a && !a.startsWith('-'));
    if (args.length <= 1 && ['main', 'master'].includes(ramaActual())) bloquear('no se hace push a main/master');
  }
  if (/\bgit\b(?:\s+(?:-[cC]\s+\S+|--\S+))*\s+(?:stash|reset|restore|clean)\b/.test(fuera))
    bloquear('git stash, reset, restore y clean pueden perder trabajo');
  if (/\bgit\b(?:\s+(?:-[cC]\s+\S+|--\S+))*\s+checkout\s+(?:--(?:\s|$)|\.(?:\s|$|[;&|]))/.test(fuera))
    bloquear('git checkout -- y git checkout . pueden perder trabajo');
}

// Trocea en comandos simples y tokens (sin comillas). Devuelve [{palabras, redirs}].
function simples(cmd) {
  const res = [];
  let pal = [];
  let redirs = [];
  let tok = '';
  let hayTok = false;
  let q = null;
  const finTok = () => {
    if (hayTok) pal.push(tok);
    tok = '';
    hayTok = false;
  };
  const finCmd = () => {
    finTok();
    if (pal.length || redirs.length) res.push({ palabras: pal, redirs });
    pal = [];
    redirs = [];
  };
  for (let i = 0; i < cmd.length; i++) {
    const c = cmd[i];
    if (q) {
      if (c === q) q = null;
      else tok += c;
      continue;
    }
    if (c === '"' || c === "'") {
      q = c;
      hayTok = true;
      continue;
    }
    if (c === '\\' && i + 1 < cmd.length) {
      tok += cmd[++i];
      hayTok = true;
      continue;
    }
    if (/\s/.test(c) && c !== '\n') {
      finTok();
      continue;
    }
    if (c === ';' || c === '|' || c === '\n' || c === '(' || c === ')' || c === '`') {
      finCmd();
      continue;
    }
    if (c === '&') {
      if (cmd[i - 1] === '>' || cmd[i - 1] === '<') {
        tok += c;
        hayTok = true;
      } else finCmd();
      continue;
    }
    if (c === '>') {
      // redirección: [n]>[>] destino
      if (/^\d+$/.test(tok)) {
        tok = '';
        hayTok = false;
      } else finTok();
      let j = i + 1;
      if (cmd[j] === '>') j++;
      if (cmd[j] === '&') {
        // duplicación de descriptor (2>&1): no es escritura a fichero
        j++;
        while (/[\d-]/.test(cmd[j] ?? '')) j++;
        i = j - 1;
        continue;
      }
      while (cmd[j] === ' ') j++;
      let d = '';
      let qq = null;
      for (; j < cmd.length; j++) {
        const e = cmd[j];
        if (qq) {
          if (e === qq) qq = null;
          else d += e;
        } else if (e === '"' || e === "'") qq = e;
        else if (/[\s;&|()<>]/.test(e)) break;
        else d += e;
      }
      redirs.push(d);
      i = j - 1;
      continue;
    }
    tok += c;
    hayTok = true;
  }
  finCmd();
  return res;
}

const noFlags = (a) => a.filter((x) => !x.startsWith('-'));

function destinosMutacion({ palabras, redirs }, nivel = 0) {
  const out = [...redirs];
  let p = [...palabras];
  while (p.length && (/^\w+=/.test(p[0]) || ['sudo', 'env', 'nohup', 'time', 'command'].includes(p[0]))) p.shift();
  if (!p.length) return out;
  const nombre = p[0].split('/').pop();
  const args = p.slice(1);
  if (['bash', 'sh', 'zsh'].includes(nombre) && nivel < 3) {
    const i = args.indexOf('-c');
    if (i >= 0 && args[i + 1]) for (const s of simples(args[i + 1])) out.push(...destinosMutacion(s, nivel + 1));
    return out;
  }
  switch (nombre) {
    case 'tee':
    case 'mv':
    case 'rm':
    case 'touch':
    case 'chmod':
    case 'chown':
    case 'truncate':
    case 'rmdir':
    case 'shred':
      out.push(...noFlags(args));
      break;
    case 'sed':
      if (args.some((a) => /^-[a-zA-Z]*i|^--in-place/.test(a))) out.push(...noFlags(args));
      break;
    case 'cp':
    case 'install':
    case 'ln': {
      const l = noFlags(args);
      const t = args.find((a) => a.startsWith('--target-directory='));
      const i = args.indexOf('-t');
      if (t) out.push(t.split('=')[1]);
      else if (i >= 0 && args[i + 1]) out.push(args[i + 1]);
      else if (l.length) out.push(l[l.length - 1]);
      break;
    }
    case 'dd':
      for (const a of args) if (a.startsWith('of=')) out.push(a.slice(3));
      break;
  }
  return out;
}

function bashMuta(rol, cmd) {
  for (const s of simples(cmd))
    for (const d of destinosMutacion(s)) {
      if (!d || d === '/dev/null' || d.startsWith('/dev/')) continue;
      evaluarRuta(rol, rel(d), true);
    }
}

// ---- Sin slop (skill sin-slop) ---------------------------------------------
function sinSlop(texto, donde) {
  const h = buscarSlop(texto);
  if (!h.length) return;
  const lista = h.slice(0, 5).map((x) => `línea ${x.linea}: ${x.que}`).join('; ');
  bloquear(`${donde} tiene caracteres de AI slop (${lista}). Reescríbelo sin ellos; ver .claude/skills/sin-slop/SKILL.md`);
}

// Commits, PRs e issues: el mensaje también cuenta.
const RE_MENSAJE = /\b(git\s+commit|gh\s+(pr|issue)\s+(create|edit|comment))\b/;

function textoEscrito(tool, ti) {
  if (tool === 'Write') return ti.content;
  if (tool === 'Edit') return ti.new_string;
  if (tool === 'MultiEdit') return (ti.edits ?? []).map((e) => e.new_string ?? '').join('\n');
  if (tool === 'NotebookEdit') return ti.new_source;
  return '';
}

// ---- Principal -------------------------------------------------------------
function decidir(entrada, rol) {
  const tool = entrada.tool_name;
  if (typeof tool !== 'string' || !tool) bloquear('entrada del hook ilegible (sin tool_name)');
  const ti = entrada.tool_input;
  if (ti === null || typeof ti !== 'object') bloquear('entrada del hook sin tool_input');

  if (tool === 'Bash') {
    const cmd = ti.command;
    if (typeof cmd !== 'string' || !cmd.trim()) bloquear('Bash sin comando');
    if (rol === 'aprobador' && RE_APROBAR_AGENTE.test(cmd.trim())) return;
    prohibidosGlobales(cmd);
    if (RE_MENSAJE.test(cmd)) sinSlop(cmd, 'el mensaje del commit o de la PR');
    if (rol === 'revisor' || rol === 'aprobador') bashRevisor(cmd.trim());
    bashMuta(rol, cmd);
    return;
  }

  if (!['Write', 'Edit', 'MultiEdit', 'NotebookEdit'].includes(tool)) return;
  const f = tool === 'NotebookEdit' ? (ti.notebook_path ?? ti.file_path) : ti.file_path;
  if (typeof f !== 'string' || !f) bloquear(`${tool} sin ruta de fichero`);
  const p = rel(f);
  if (!p.startsWith('..') && !exenta(p)) sinSlop(textoEscrito(tool, ti) ?? '', p);

  if (rol === 'revisor') {
    const rama = ramaActual();
    if (tool !== 'Write' || !rama || p !== rutaQA(rama))
      bloquear(`el revisor solo puede usar Write sobre ${rama ? rutaQA(rama) : 'su informe de QA'}`);
    notariaQA(entrada, rama);
    return;
  }
  if (rol === 'aprobador') {
    const rama = ramaActual();
    const validas = rama ? [rutaAprobacion(rama, 'spec'), rutaAprobacion(rama, 'final')] : [];
    if (tool !== 'Write' || !validas.includes(p))
      bloquear(`el aprobador solo puede usar Write sobre ${validas.join(' o ') || 'su informe de aprobación'}`);
    return;
  }
  evaluarRuta(rol, p);
}

try {
  const entrada = await entradaHook();
  const rol = process.argv[2] || entrada.agent_type || 'principal';
  try {
    decidir(entrada, rol);
  } catch (e) {
    const motivo = e instanceof Bloqueo ? e.message : `error interno de la guardia: ${e?.message ?? e}`;
    process.stderr.write(`BLOQUEADO (${rol}): ${motivo}\n`);
    process.exit(2);
  }
  process.exit(0);
} catch (e) {
  process.stderr.write(`BLOQUEADO (desconocido): error interno de la guardia: ${e?.message ?? e}\n`);
  process.exit(2);
}
