#!/usr/bin/env node
// Hook SubagentStop. Exit 2 = el agente no termina y stderr vuelve a él.
// Un error interno NO bloquea (exit 0).
import { spawnSync } from 'node:child_process';
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import {
  abs,
  entradaHook,
  escribirJSON,
  estadoQA,
  leerJSON,
  pruebas,
  ramaActual,
  rutaEvals,
  rutaQA,
  rutaTests,
  sellar,
} from '../../scripts/lib.mjs';
import { RUTAS } from '../../scripts/rutas.mjs';

const MAX_INTENTOS = 3;
const PENDIENTE = 'PENDIENTE: lo rellena autor-tests';

function registrar(entrada, agente, rama) {
  try {
    const f = abs(`${RUTAS.estado}/agentes.jsonl`);
    mkdirSync(dirname(f), { recursive: true });
    const linea = {
      t: new Date().toISOString(),
      rama,
      agent_id: entrada.agent_id ?? null,
      agente,
      transcript: entrada.agent_transcript_path ?? null,
    };
    appendFileSync(f, JSON.stringify(linea) + '\n');
  } catch {}
}

function programador(change) {
  const tests = rutaTests(change);
  if (!existsSync(abs(tests))) return null;
  const [cmd, ...args] = pruebas().cmd(tests);
  const r = spawnSync(cmd, args, {
    cwd: abs('.'),
    encoding: 'utf8',
    timeout: 270000,
    maxBuffer: 64 * 1024 * 1024,
  });
  const marca = `${RUTAS.estado}/verde-${change}.json`;
  if (r.status === 0) {
    escribirJSON(marca, { intento: 0 });
    return null;
  }
  const intento = (Number(leerJSON(marca, {}).intento) || 0) + 1;
  escribirJSON(marca, { intento });
  const salida = `${r.stdout ?? ''}${r.stderr ?? ''}${r.error ? `\n${r.error.message}` : ''}`
    .trimEnd()
    .split(/\r?\n/)
    .slice(-40)
    .join('\n');
  if (intento >= MAX_INTENTOS) {
    const f = abs(`${RUTAS.trabajo}/rojo-${change}.md`);
    mkdirSync(dirname(f), { recursive: true });
    writeFileSync(
      f,
      `# Change ${change} en rojo\n\nEl programador agotó ${MAX_INTENTOS} intentos y los tests siguen en rojo.\n` +
        `Decide una persona.\n\nÚltimas líneas de ${tests}:\n\n\`\`\`\n${salida}\n\`\`\`\n`,
    );
    return null;
  }
  return (
    `Los tests de aceptación siguen en rojo (intento ${intento} de ${MAX_INTENTOS}). ` +
    `Corrige el CÓDIGO, no los tests.\n\n${salida}\n`
  );
}

// El autor-tests sella sus tests y, si las escribió, sus evals.
function autorTests(change) {
  const tests = rutaTests(change);
  if (!existsSync(abs(tests))) return `No existe ${tests}. Escríbelo antes de terminar.\n`;
  if (readFileSync(abs(tests), 'utf8').includes(PENDIENTE))
    return `${tests} aún contiene "${PENDIENTE}". Rellénalo antes de terminar.\n`;
  const evals = rutaEvals(change);
  if (existsSync(abs(evals))) {
    const malas = readFileSync(abs(evals), 'utf8')
      .split(/\r?\n/)
      .map((l, i) => [l, i + 1])
      .filter(([l]) => l.trim())
      .filter(([l]) => {
        try {
          const o = JSON.parse(l);
          return !(o.id && o.entrada !== undefined && (o.debe || o.no_debe));
        } catch {
          return true;
        }
      })
      .map(([, n]) => n);
    if (malas.length)
      return `${evals}: las líneas ${malas.join(', ')} no son JSON válido con id, entrada y debe/no_debe. Corrígelas.\n`;
    sellar(evals, 'auto');
  }
  sellar(tests, 'auto');
  return null;
}

function revisor(change, entrada) {
  const q = estadoQA(change);
  if (typeof q === 'object' && q.vigente) return null;
  if (entrada.stop_hook_active === true) return null;
  const motivo = typeof q === 'string' ? q : 'el diff ha cambiado desde que escribiste el informe';
  return (
    `Escribe tu informe con Write en ${rutaQA(change)}. La primera línea debe ser ` +
    `"VEREDICTO: APROBADO" o "VEREDICTO: RECHAZADO" (estado actual: ${motivo}).\n`
  );
}

let entrada = {};
let agente = '';
let change = '';
let mensaje = null;
try {
  entrada = await entradaHook();
  agente = entrada.agent_type || process.argv[2] || '';
  change = ramaActual();
  if (agente === 'programador') mensaje = programador(change);
  else if (agente === 'autor-tests') mensaje = autorTests(change);
  else if (agente === 'revisor') mensaje = revisor(change, entrada);
} catch {
  mensaje = null;
}

if (mensaje) {
  process.stderr.write(mensaje);
  process.exit(2);
}
registrar(entrada, agente, change);
process.exit(0);
