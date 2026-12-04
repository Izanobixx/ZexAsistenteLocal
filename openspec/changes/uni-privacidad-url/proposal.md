## Why
La revisión de uni-entregas-ical dejó dos hallazgos MEDIA: `zex config` imprime entera la URL del feed iCal, que lleva un token personal, y la descarga sigue cualquier redirección, también de https a http o a otro dominio. Se cierran antes del correo, que repetirá el patrón con datos más sensibles.

## What Changes
- `zex config` muestra las claves de URL (`url` o `*_url`, al menos `poliformat.ical_url`) como `<esquema>://<dominio>/****`. Un valor vacío sale `""`, como hoy. La regla vive en el núcleo (src/zex/nucleo/privacidad.py) para que la usen otros conectores.
- `zex entregas` sigue como mucho 3 redirecciones, solo a https y al mismo dominio. Lo demás no se pide y cuenta como fallo de descarga: entregas guardadas con aviso y código 0, o código 4 si no hay. Del destino solo se muestra el dominio.
- Criterios cubiertos: CA1 y CA2 en `nucleo`; CA3, CA4, CA5 y CA6 en `uni`. Un escenario por criterio.
- Impacto en `nucleo`: requisito nuevo "Enmascarar URLs con token", al lado de "Enmascarar secretos literales", que no cambia.
- Impacto en `uni`: requisito nuevo "Redirecciones del feed" y se modifica "Entregas guardadas cuando falla la descarga" para incluir la redirección rechazada; su escenario anterior se copia sin cambios. La firma de `descargar` inyectable no cambia.
