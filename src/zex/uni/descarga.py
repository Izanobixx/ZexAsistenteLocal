import http.client
import urllib.error
import urllib.request
from urllib.parse import urlsplit


def descargar_https(url: str, timeout: float = 20) -> bytes:
    """Un GET de solo lectura. Cualquier fallo sale como OSError sin la URL en el texto."""
    try:
        peticion = urllib.request.Request(url, headers={"User-Agent": "zex"}, method="GET")
        with urllib.request.urlopen(peticion, timeout=timeout) as respuesta:
            return respuesta.read()
    except OSError:
        raise
    except (http.client.HTTPException, ValueError):
        # IncompleteRead, BadStatusLine o InvalidURL: su texto puede llevar la URL.
        raise OSError("descarga fallida") from None


def motivo_fallo(exc: BaseException) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, TimeoutError) or (
        isinstance(exc, urllib.error.URLError) and isinstance(exc.reason, TimeoutError)
    ):
        return "tiempo de espera agotado"
    return "sin conexión"


def dominio(url: str) -> str:
    try:
        return urlsplit(url).hostname or ""
    except ValueError:
        return ""
