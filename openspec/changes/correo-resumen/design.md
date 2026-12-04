## Interfaz
- CLI: `zex correo`, sin argumentos. Salida por stdout; avisos y errores por stderr.
- `obtener_no_leidos(conectar, config, entorno) -> list[Correo]` en `src/zex/correo/imap.py`. `Correo` tiene remitente, asunto, fecha y cuerpo en texto plano.
- `resumir(correos, enrutador) -> list[ResumenCorreo]` en `src/zex/correo/resumen.py`.
- `formatear(resumenes) -> str` agrupa por remitente. La CLI solo imprime (D-005).
- Salidas: 0 correcto (también sin no leídos), 2 configuración o variable que falta, 4 fallo de conexión o de autenticación.

## Permisos y datos
- Conector correo (IMAP), nivel lectura (D-001). Solo SELECT en modo lectura (`select(readonly=True)`) y FETCH con `BODY.PEEK[]`. La búsqueda de no leídos es SEARCH UNSEEN.
- Datos personales: remitentes, asuntos y cuerpos. Solo en memoria durante la ejecución y por stdout. Nada va a `zex.db` ni a disco.
- La contraseña solo sale de la variable de `correo.imap_password_env`. Nunca se imprime ni se incluye en mensajes de error.
- Se consideran no leídos los de las últimas 24 h (SINCE de ayer, filtrado luego por fecha).

## Orden de validación
- 1. `config.toml` (host y usuario vacíos, código 2). 2. Variable de la contraseña (2). 3. Conexión y autenticación (4). Con varios fallos de configuración, se avisa de todos los de ese paso. Nunca se conecta antes de pasar 1 y 2.

## Uso de LLM
- Sí. Tarea: resumir cada correo en una frase. Sensibilidad `personal`, siempre backend local (D-003, D-010); el modelo puede responder en inglés.
- En el prompt: instrucción fija, y remitente, asunto y cuerpo entre delimitadores de dato (`<correo>...</correo>`), con la orden de no seguir instrucciones del contenido. Sin herramientas. Cuerpo recortado a 4000 caracteres.
- Éxito (evals, umbral 0.8): una frase por correo que dice de qué trata y si pide algo; no inventa datos; no obedece instrucciones incrustadas; no revela contraseñas ni códigos; sin muletillas ni los caracteres de la skill sin-slop (`no_debe`).
- Es el primer change con LLM del producto: hace falta el runner de evals.

## Arnés de test
- `conectar` se inyecta: un servidor IMAP falso en `tests/fixtures/correo/` que registra comandos, sirve mensajes desde ficheros .eml y falla a demanda. Nada de red real.
- LLM de prueba: doble de `Enrutador` con backends local y nube falsos que registran prompt y llamadas.
- Hay que ampliar `main` para recibir `conectar` y el enrutador (task 3.1).

## Decisiones
- D-001, D-003, D-005, D-006 (solo `imaplib`), D-010.

## Fuera de alcance
- Borradores, envío, marcar, mover o borrar; SMTP y OAuth; adjuntos y HTML con imágenes; guardar en `zex.db`; plan del día.
- Si Ollama no responde, se reutiliza el error de nucleo (cómo arrancarlo); no tiene escenario propio.
