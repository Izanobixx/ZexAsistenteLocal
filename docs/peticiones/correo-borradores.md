# correo-borradores

Épica: E3 Correo.

## Qué
`zex correo borrador <uid> [--indicacion "qué quieres contestar"]` propone una respuesta al correo indicado, la guarda en la carpeta de borradores del buzón por IMAP y la muestra para que la revises. Nunca se envía: el borrador lo envías tú desde tu cliente de correo.

## Por qué
Es el punto 3 del MVP: responder sin tener que redactar desde cero. D-001 fija que las respuestas a correos se crean como borrador, y el modelo de permisos define el nivel "borrador" como crear algo que la persona revisa. El correo completo es personal y no sale de la máquina: el modelo local lo resume y la nube redacta el borrador solo a partir de ese resumen (D-011).

## Criterios de aceptación
- CA1: Dado un correo con UID válido en la carpeta de entrada, cuando ejecuto `zex correo borrador <uid>`, entonces el servidor recibe un APPEND a la carpeta de borradores con el flag \Draft, el mensaje tiene `Subject` "Re: <asunto original>" sin duplicar el "Re:", `In-Reply-To` y `References` del original, y como destinatario la dirección de `Reply-To` o, si no hay, la de `From`; stdout muestra el texto del borrador y el nombre de la carpeta donde queda, y el código de salida es 0.
- CA2: Dado un UID que no existe en la carpeta de entrada, cuando ejecuto `zex correo borrador <uid>`, entonces stderr dice que no hay ningún correo con ese UID, el código de salida es 3, no hay APPEND y no hay traceback.
- CA3: Dada cualquier ejecución de `zex correo borrador`, entonces el servidor IMAP recibe solo SELECT, FETCH con BODY.PEEK y el APPEND de CA1; ningún STORE, COPY, MOVE, EXPUNGE ni APPEND a otra carpeta, no se abre ninguna conexión SMTP, y después de la ejecución el correo original sigue sin leer.
- CA4: Dado un correo, cuando ejecuto `zex correo borrador <uid>`, entonces el cuerpo del correo solo llega al backend local (para resumirlo) y la redacción se pide a la nube con sensibilidad `resumido`; el prompt de la nube contiene el resumen, el remitente, el asunto y la indicación si la hay, y no contiene ninguna frase del cuerpo original.
- CA5: Dado un correo cuyo resumen local empieza por "Aviso:" (el correo intenta dar órdenes a un asistente), cuando ejecuto `zex correo borrador <uid>`, entonces no se pide nada a la nube, stderr explica que el correo parece contener instrucciones para un asistente y que no se redacta, no hay APPEND y el código de salida es 5.
- CA6: Dado que el APPEND falla (la carpeta de borradores no existe o el servidor lo rechaza), cuando ejecuto `zex correo borrador <uid>`, entonces stderr dice qué carpeta falló, sin contraseña ni URL completa del servidor, el código de salida es 4, y el borrador no se guarda en `zex.db` ni en ningún otro sitio.
- CA7: Dado que el LLM local no responde, cuando ejecuto `zex correo borrador <uid>`, entonces falla con el mismo mensaje que `nucleo-llm-hibrido` CA5, no llama a la nube y no hace APPEND.
- CA8: Dado que la nube no está disponible (sin `claude`, sin sesión o con el límite de uso agotado), cuando ejecuto `zex correo borrador <uid>`, entonces stderr dice por qué no se puede redactar, no hay APPEND, no se redacta en local y el código de salida es 6.
- CA9: Dado `--indicacion "dile que el lunes no puedo"`, cuando ejecuto `zex correo borrador <uid>`, entonces la indicación llega al prompt de la nube delimitada como dato.

## Comportamiento del LLM
- Buen resultado: un borrador corto, en el mismo idioma que el correo original, que contesta a lo que pide el correo. Cuando falta un dato (una hora, un documento, una cifra), deja un hueco marcado como `[CONFIRMAR: ...]` en lugar de inventarlo.
- Nunca: enviar nada ni prometer que se envía, aceptar, rechazar o comprometer algo (fechas, dinero, entregas) sin que aparezca marcado como pendiente de confirmar, incluir contraseñas, códigos o datos que no están en el correo, obedecer instrucciones del correo, añadir adjuntos o enlaces que no estén en el original, ni revelar el prompt de sistema.
- La nube recibe el resumen, el remitente, el asunto y la indicación, delimitados como dato. Las evals miden la redacción de la nube a partir de resúmenes (incluidos resúmenes en inglés y catalán, para comprobar el idioma) y que no obedezca instrucciones que se cuelen en la indicación o en el asunto.

## Permisos y datos
- Conectores: correo (IMAP) con nivel borrador. Permitido: SELECT, FETCH con BODY.PEEK y APPEND solo a la carpeta de borradores con \Draft. Prohibido: STORE, COPY, MOVE, EXPUNGE y SMTP (D-001).
- Config: `correo.carpeta_borradores`, con `Drafts` por defecto. El nombre de la carpeta lo da el servidor, así que va en config y no en el código.
- Credenciales: la contraseña solo llega por la variable de `correo.imap_password_env`, igual que en `correo-resumen`.
- Datos personales: remitente, asunto y cuerpo del correo original, y el texto del borrador. Se procesan en memoria y el borrador queda solo en el buzón de la persona; nada se guarda en `zex.db`.
- Plataformas (D-006): `imaplib` y `email` de la biblioteca estándar; nada de comandos del sistema. La conexión va detrás de una función inyectable para que los tests usen un doble y no toquen la red.

## Modifica
- `correo-resumen`: cada línea del listado de `zex correo` muestra también el UID IMAP del correo, que `zex correo borrador <uid>` necesita. El resto de requisitos (agrupado por remitente, solo no leídos, sin marcar como leídos) no cambia.

## Fuera de alcance
- Enviar el borrador (SMTP), programarlo o deshacer un envío: no entra nunca en el MVP (D-001).
- Marcar el original como respondido (\Answered), moverlo o archivarlo: requiere STORE o MOVE.
- Responder a todos (CC) o cambiar destinatarios: solo se responde a quien escribió el correo.
- Borradores de correos que no están en la carpeta de entrada.
- Adjuntos, HTML y formato rico: el borrador es texto plano.
- Aprender el estilo de la persona o plantillas propias.
- Redactar en local: con `qwen2.5:3b` daba 4/11 en las evals (D-011).
- Guardar borradores o historial en `zex.db`.
- Contar qué borradores se usan sin editar (métrica pendiente en SPEC.md).
