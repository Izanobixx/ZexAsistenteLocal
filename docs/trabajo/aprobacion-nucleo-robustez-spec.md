APROBACION: APROBADA

Change: nucleo-robustez. Puerta: spec. Cuarta revisión. Los cuatro ALTA de la tercera están resueltos (detalle abajo). No hay hallazgos ALTA nuevos.

## Convergencia con la revisión anterior

1. Ruff sobre tests/: resuelto. tasks.md:2 pide `uv run ruff check src` y design.md:9 dice "Se exige solo sobre src/ (D-008); tests/ no se revisa". D-008 está ACEPTADA en decisiones.md:44.
2. Secreto no cadena y `""` dentro de listas: resuelto. El WHEN de [CA1] (spec.md:11) tiene `[[llm.cuentas]]` con `password = 55443322` y `llm.vacios = [{ secret = "" }]`. El THEN (spec.md:12) pide `llm.cuentas = ****` y `llm.vacios = ****`, que no aparezca `55443322` y un AVISO para `llm.vacios` con `secret_env`.
3. AVISO de los secretos directos: resuelto. El THEN de [CA1] fija exactamente nueve líneas AVISO y pide la clave completa en cada una de las cinco directas (`correo.imap_password`, `correo.smtp_password`, `llm.api_key`, `llm.token`, `llm.secret`). Recuento comprobado: 5 directas no vacías, 1 de `llm.lotes`, 1 de `llm.vacios` y 2 de `llm.cuentas`. Son 9.
4. `_env` dentro de listas: resuelto. spec.md:15 acota el estado a "cada clave `_env` con valor cadena que no está dentro de una lista", igual que design.md:6 ("el estado solo se calcula fuera de listas") y proposal.md:12.

## COMPROBADO

0. Petición: ok. Ya aceptada en revisiones anteriores y sin cambios. `nucleo-robustez` está en E1 (SPEC.md:21). No toca non-goals ni decide fuera de decisiones.md.
1. Cobertura: ok. Escenarios nuevos: [CA1] spec.md:10, [CA4] spec.md:21, [CA3] spec.md:32, [CA6] spec.md:36, [CA2] spec.md:47 y [CA5] spec.md:56. Uno por criterio y no sobra ninguno. Los copiados ([CA5] :6, [CA6] :17, [CA4] :28, [CA8] :43) coinciden línea a línea con openspec/specs/nucleo/spec.md (`grep -x -F -f` da sus títulos, WHEN y THEN exactos), así que no cuentan (D-007).
2. Promesas en THEN: ok. Enmascarar de cualquier tipo (cadena, float, entero, lista, tabla), `""` directo literal y sin aviso, listas a cualquier profundidad con cualquier valor: [CA1]. `_env` no cadena, tablas bajo `_env` sin recorrer y listas con `_env` no cadena: [CA4]. Motivos de lectura, ruta, código 2, fichero intacto y sin almacén: [CA3] y [CA6]. Código 3, una línea por variable, `--version` y uso incorrecto sin consultar el entorno y nada creado: [CA2]. Permisos según la plataforma: [CA5].
3. Coherencia interna: ok. El orden de `formatear_config` (design.md:6) sigue los requisitos: `_env` antes que secreto, así que `llm.token_env = ["ZEX_A"]` de [CA4] es "no válido" y no "lista". El orden de validación (design.md:16-20) coincide con spec.md:26, spec.md:41 y el THEN de [CA2]. Los textos de AVISO (design.md:7) cumplen "todas con `variables de entorno`" para los secretos y "debe ser el nombre de una variable" para las `_env`.
4. Orden del flujo: ok. Los tests solo necesitan `main`, `tmp_path`, monkeypatch de `os.chmod` y `pathlib.Path.read_bytes`, `chmod 000` y `OSError(errno.EIO, ...)`. Todo está en design.md:25-28 y las firmas nuevas en design.md:2-5.
5. Plataformas: ok. Nada de `sys.platform` en src/zex/nucleo/ (design.md:4, task 2.2). macOS queda en "plataforma distinta de Windows" para permisos (spec.md:54) y en la rama XDG de `directorios`.
6. Permisos y privacidad: ok. Sin conectores ni datos personales nuevos. Ningún valor de secreto ni de `_env` no válida sale por stdout ni stderr (design.md:13) y [CA1] y [CA4] lo comprueban con valores concretos.
7. THEN deterministas: ok. Sin LLM.
8. Alcance: ok. Tasks pequeñas y en orden (proyecto, núcleo, CLI). Ruff lo pide la petición.
9. Validación: `openspec validate nucleo-robustez --strict` da "Change 'nucleo-robustez' is valid". `node scripts/slop.mjs openspec/changes/nucleo-robustez` da "SLOP: ninguno". design.md tiene 40 líneas y proposal.md 16.

## HALLAZGOS

1. [MEDIA] spec.md:4 y spec.md:11. "Sea del tipo que sea" no tiene caso con booleano ni con fecha como valor de un secreto directo. Una implementación que trate tipos uno a uno podría dejarlos pasar. Con entero, float, lista y tabla probados, lo normal es una rama sin mirar el tipo. Se puede añadir en otro change.
2. [MEDIA] tests/aceptacion/test_nucleo_config_cli.py:65-66 y :153-154 (heredado, no de este change). `test_ca2` y `test_ca7` comprueban modos con `os.stat` inyectando `linux`. En Windows `os.stat` no devuelve 700 ni 600, así que fallarán cuando haya CI de Windows (D-006). design.md:33 dice que siguen pasando, y eso solo vale en POSIX. Hay que resolverlo en un change aparte, porque esos tests están sellados.
3. [BAJA] design.md:8. `ERROR: <ruta>: línea N: <mensaje>` incluye el mensaje de `tomllib` en inglés en una CLI en español. No cambia el comportamiento que piden los criterios.

## SIN VERIFICAR

- No ejecuté ruff (en la revisión anterior no estaba instalado). La task ya solo lo pide sobre src/.
- No hay CI de Windows en esta puerta. El arnés de [CA3] para Windows (monkeypatch de `Path.read_bytes`) lo doy por bueno a partir del design.
- La guardia bloqueó `node` con ruta absoluta en slop.mjs y `sed -n`. Con ruta relativa slop.mjs funcionó y el test lo leí con Read.
