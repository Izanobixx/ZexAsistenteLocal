---
name: revision-seguridad
description: Checklist de seguridad y privacidad del revisor para Zex, el asistente de productividad (permisos de conectores, secretos, datos personales, inyección de prompt), con el comando que da la evidencia de cada punto. Úsalo en cada revisión.
user-invocable: false
---

# Revisión de seguridad y privacidad

Este producto lee correo, calendario y la web de la universidad de una persona. Un fallo aquí no es un bug: es una filtración. Cada punto va a SEGURIDAD Y PRIVACIDAD con su evidencia. Un comando por llamada, patrones entre comillas simples.

1. Permisos mínimos (ALTA). Cada conector del diff hace solo lo que "Permisos y datos" de design.md autoriza. Busca acciones de escritura:
       grep -rnE 'send|delete|move|mark_as|store|smtp|\.post\(|\.put\(' src
   Cada resultado debe estar autorizado y pasar por confirmación explícita (D-001).
2. Nada se envía solo (ALTA). Las respuestas a correos se crean como borrador. Ningún camino de código envía sin una confirmación de la persona usuaria.
3. Secretos (ALTA). Ninguno en el código ni en el repo:
       grep -rniE 'password|passwd|secret|api[_-]?key|token|bearer' src tests
   Los resultados solo pueden ser nombres de variables leídas del entorno o del almacén de credenciales. git status no muestra .env, token*.json ni credentials*.json.
4. Datos personales en logs (ALTA). Ni contenido de correos, ni direcciones, ni notas en logs o excepciones:
       grep -rnE 'log(ger)?\.(debug|info|warning|error)|print\(' src
   Revisa qué se interpola en cada uno.
5. Inyección de prompt (ALTA). Si el código llama a `claude -p`, la orden lleva `--tools ""`, `--strict-mcp-config`, `--setting-sources ""` y una carpeta de trabajo vacía (D-009); sin eso es ALTA aunque hoy no haya prompts. El contenido externo llega al LLM delimitado como dato (skill evals) y en esa llamada el modelo no tiene herramientas de escritura. Hay casos de inyección en las evals y pasan.
6. Sin ejecución dinámica (ALTA). Vacío:
       grep -rnE 'eval\(|exec\(|subprocess|os\.system|pickle\.loads' src
7. Almacenamiento local (MEDIA). Lo que se guarda (SQLite, caché) es lo que dice design.md, con la retención que dice, y fuera del repo (ruta en .gitignore).
8. Scraping y sesión (MEDIA). La sesión de PoliformaT u otra web se guarda como cookie o token en el almacén, nunca la contraseña. Respeta los límites de peticiones.
9. Dependencias (MEDIA). `uvx pip-audit` (o `npm audit --omit=dev`). High o critical: MEDIA. Dependencia nueva sin task que la pida: BAJA.

Sobre el sistema de agentes:
- `node scripts/estado.mjs <change>` muestra spec, tests y evals INTACTO.
- El diff no toca .claude/ ni scripts/. Si lo hace, BAJA.

Si una comprobación no se puede ejecutar, no la esquives: SIN VERIFICAR.

Fuentes: OWASP Top 10 y OWASP Top 10 for LLM Applications (inyección de prompt, exposición de datos sensibles, agencia excesiva).
