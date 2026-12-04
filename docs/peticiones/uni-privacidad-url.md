# uni-privacidad-url

Épica: E2 Universidad.

## Qué
La URL del feed iCal de PoliformaT, que lleva un token personal, no sale nunca entera por pantalla y no viaja nunca sin cifrar, aunque el servidor redirija.

## Por qué
La revisión de `uni-entregas-ical` dejó dos hallazgos MEDIA: `zex config` imprime la URL completa con el token, y la descarga sigue redirecciones automáticamente, incluidas las de https a http. Hay que cerrarlos antes de meter el correo, que manejará datos más sensibles con el mismo patrón.

## Criterios de aceptación
- CA1: Dado un config.toml con `ical_url = "https://poliformat.upv.es/<ruta con token>"`, cuando ejecuto `zex config`, entonces esa línea muestra solo el esquema y el dominio seguidos de `/****` (por ejemplo `https://poliformat.upv.es/****`), el resto de la URL no aparece en stdout ni en stderr y el código de salida es 0.
- CA2: Dado un `ical_url` vacío, cuando ejecuto `zex config`, entonces la línea sale como `""`, igual que hoy.
- CA3: Dado un feed que responde con una redirección a una URL `http://`, cuando ejecuto `zex entregas`, entonces no se hace la petición a la URL http, stderr dice que el servidor intentó redirigir a una conexión sin cifrar, no hay traceback y se aplica el mismo comportamiento que ante un fallo de descarga (entregas guardadas con aviso y código 0, o código 4 si no hay).
- CA4: Dado un feed que responde con una redirección a otra URL `https://` del mismo dominio, cuando ejecuto `zex entregas`, entonces la descarga sigue la redirección y funciona.
- CA5: Dado un feed que responde con una redirección a un dominio distinto, cuando ejecuto `zex entregas`, entonces no se sigue, stderr lo indica mostrando solo el dominio de destino y se aplica el comportamiento de fallo de descarga.
- CA6: Dado un feed que encadena más de 3 redirecciones, cuando ejecuto `zex entregas`, entonces se corta, stderr lo indica y se aplica el comportamiento de fallo de descarga.

## Comportamiento del LLM (si aplica)
No aplica.

## Permisos y datos
- Conectores: uni (PoliformaT) con nivel lectura, sin cambios.
- La URL del feed es un dato sensible: solo vive en config.toml y nunca aparece entera en ninguna salida.

## Notas para el arquitecto
- La regla de enmascarado de URLs con token debe ser reutilizable: el correo y otros conectores la necesitarán. Una función en el núcleo, no un caso especial de `ical_url` en la CLI.
- Las redirecciones se prueban con la descarga inyectable que ya existe: los tests nunca acceden a la red.

## Modifica (solo para /cambio)
- Capacidad `nucleo`: el requisito de enmascarar secretos se amplía a las claves cuyo valor es una URL de feed con token (al menos `ical_url`).
- Capacidad `uni`: el requisito de descarga del feed pasa a controlar las redirecciones (solo https, mismo dominio, como mucho 3).

## Fuera de alcance
- Guardar la URL en el llavero del sistema.
- Rotar o validar el token con PoliformaT.
- El hallazgo BAJA de `uni-entregas-ical` sobre el orden de apertura del almacén.
