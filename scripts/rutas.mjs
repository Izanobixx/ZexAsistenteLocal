// Rutas y stack del sistema de agentes. Es el único sitio donde se cambian.
export const RUTAS = {
  peticiones: 'docs/peticiones',
  trabajo: 'docs/trabajo',
  memoria: 'docs/memoria/decisiones.md',
  aprobaciones: 'docs/aprobaciones',
  changes: 'openspec/changes',
  specs: 'openspec/specs',
  codigo: 'src',
  testsAceptacion: 'tests/aceptacion',
  evals: 'evals',
  estado: '.claude/.estado',
};

// Stack de los tests de aceptación. Ver D-002 en docs/memoria/decisiones.md.
// Cambia STACK a 'node' si al final vais con TypeScript.
export const STACK = process.env.ASISTENTE_STACK || 'python';

export const PRUEBAS = {
  python: {
    fichero: (change) => `${RUTAS.testsAceptacion}/test_${change.replace(/-/g, '_')}.py`,
    cmd: (f) => ['uv', 'run', 'pytest', f, '-q', '--no-header', '-rN'],
  },
  node: {
    fichero: (change) => `${RUTAS.testsAceptacion}/${change}.test.ts`,
    cmd: (f) => ['npx', 'vitest', 'run', f, '--reporter=dot'],
  },
};

// Runner de evals: lo construye el programador en el primer change que use un LLM
// (ver la skill evals). Recibe la ruta del .jsonl y devuelve exit 0 si se cumple el umbral.
export const EVALS_CMD = (f) => ['uv', 'run', 'python', '-m', 'evals_runner', f];
