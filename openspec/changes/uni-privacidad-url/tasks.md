## 1. Núcleo
- [x] 1.1 src/zex/nucleo/privacidad.py con `dominio(url)`, `enmascarar_url(valor)` y `es_clave_url(clave)` según el design
- [x] 1.2 `formatear_config` en src/zex/nucleo/config.py: claves de URL enmascaradas con `enmascarar_url` y sin aviso, después de `_env` y de secretos
- [x] 1.3 `_problemas` en src/zex/nucleo/config.py: una lista con una clave de URL de valor distinto de `""` a cualquier profundidad sale `****` sin aviso propio

## 2. Universidad
- [x] 2.1 `dominio` de src/zex/uni/descarga.py delega en la del núcleo
- [x] 2.2 `descargar_https` no sigue redirecciones: una 3xx sale como `urllib.error.HTTPError` con sus cabeceras
- [x] 2.3 `RedireccionRechazada(OSError)` con `motivo` y `descargar_siguiendo(url, descargar, timeout)` en src/zex/uni/descarga.py: como mucho 3 saltos, solo https y mismo dominio que la URL configurada, en el orden de comprobación del design
- [x] 2.4 `motivo_fallo` devuelve el motivo de `RedireccionRechazada`
- [x] 2.5 `obtener_entregas` en src/zex/uni/entregas.py descarga con `descargar_siguiendo`; una redirección rechazada sigue el camino de fallo de descarga sin tocar el almacén

## 3. Cierre
- [x] 3.1 `uv run ruff check src` pasa (D-008)
