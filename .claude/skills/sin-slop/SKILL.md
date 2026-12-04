---
name: sin-slop
description: Reglas de estilo para que nada del proyecto suene ni parezca escrito por una IA (texto, docs, commits, PRs, mensajes de la CLI, prompts del producto y diseño de la interfaz). Úsalo siempre que escribas texto para personas o diseñes algo visible.
---

# Sin slop

Zex tiene que parecer hecho por personas con criterio. La guardia bloquea los caracteres de abajo al escribir ficheros, commits y PRs; el resto de reglas dependen de ti. Comprobación del repo entero: `node scripts/slop.mjs`.

## Caracteres prohibidos (los bloquea la guardia)
Aquí van por nombre y código para que este fichero no se bloquee a sí mismo.
- Punto medio U+00B7. Para separar, usa coma, dos puntos o una línea nueva.
- Raya larga U+2014 y raya media U+2013. Usa coma, punto, dos puntos o paréntesis. En rangos, un guion normal (1-3).
- Puntos suspensivos de un carácter U+2026. Si hacen falta, tres puntos, pero casi nunca hacen falta.
- Flechas U+2192, U+2190, U+21D2. Escribe la palabra: "luego", "da", "pasa a". En diagramas de texto, `->`.
- Comillas curvas U+201C, U+201D, U+2018, U+2019. Comillas rectas.
- Check U+2713, aspa U+2717, bloques U+2588 y U+2591, y cualquier emoji. En la CLI, texto: OK, FALLA, AVISO.

Exentos: tests/fixtures/ y evals/ (contienen texto real de correos y webs), y el formato que exige OpenSpec.

## Texto
- Nada de viñetas con un título en negrita seguido de dos puntos o punto. Si una lista necesita títulos, es una tabla o son secciones.
- Negrita solo para lo que alguien tiene que ver sí o sí (una advertencia). Como mucho una por sección.
- No enumeres de tres en tres por costumbre. Pon los elementos que haya.
- Sin frases de relleno ni muletillas: "es importante destacar", "cabe señalar", "en resumen", "no es solo X, es Y", "sin fisuras", "robusto", "potenciar", "crucial", "en el mundo actual", "vamos a sumergirnos".
- Sin cierres que repiten lo dicho ni preguntas retóricas al final.
- Frases cortas, directas, en el registro de quien lo firma. Si suena a folleto, reescríbelo.
- Encabezados solo cuando el documento es largo. Un README corto no necesita seis secciones.

## Commits y PRs
- Título en minúscula con el formato `tipo(ámbito): qué`. Cuerpo solo si explica un porqué.
- Sin listas de "mejoras" infladas ni adjetivos.

## Mensajes de la CLI y prompts del producto
- Mensajes cortos y concretos: qué pasó y qué hacer. Sin emojis, sin exclamaciones, sin "¡Genial!".
- Los prompts que Zex manda al LLM le piden el mismo estilo para lo que verá la persona usuaria (resúmenes, borradores): nada de muletillas ni de estos caracteres. Inclúyelo en las evals como `no_debe`.

## Diseño (overlay de v2 y cualquier interfaz)
- Nada de degradados violeta y azul, brillos ni iconos de chispas para "lo que hace la IA".
- Emojis nunca como iconos. Iconos de un set coherente o texto.
- La transparencia del overlay es funcional (no tapar lo que hay detrás), no decorativa: sin glassmorphism con blur exagerado, sombras enormes ni bordes redondeados en todo.
- Tipografía y colores del sistema o del tema del usuario antes que una paleta inventada.
- Densidad útil antes que tarjetas espaciosas con una línea dentro.
