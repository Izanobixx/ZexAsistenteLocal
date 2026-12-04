import http.client
import urllib.error
import urllib.request
from urllib.parse import urljoin, urlsplit

from zex.nucleo.privacidad import dominio as _dominio_nucleo

MAX_SALTOS = 3
REDIRECCIONES = (301, 302, 303, 307, 308)


class RedireccionRechazada(OSError):
    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


class _SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def descargar_https(url: str, timeout: float = 20) -> bytes:
    """Un GET de solo lectura. Cualquier fallo sale como OSError sin la URL en el texto."""
    try:
        peticion = urllib.request.Request(url, headers={"User-Agent": "zex"}, method="GET")
        opener = urllib.request.build_opener(_SinRedireccion)
        with opener.open(peticion, timeout=timeout) as respuesta:
            return respuesta.read()
    except OSError:
        raise
    except (http.client.HTTPException, ValueError):
        # IncompleteRead, BadStatusLine o InvalidURL: su texto puede llevar la URL.
        raise OSError("descarga fallida") from None


def descargar_siguiendo(url: str, descargar, timeout: float = 20) -> bytes:
    origen = dominio(url)
    actual = url
    saltos = 0
    while True:
        try:
            return descargar(actual, timeout)
        except urllib.error.HTTPError as e:
            location = e.headers.get("Location") if e.headers else None
            if e.code not in REDIRECCIONES or not location:
                raise
            try:
                destino = urljoin(actual, location)
                partes = urlsplit(destino)
                host = (partes.hostname or "").lower()
            except ValueError:
                raise e from None
            if not host:
                raise e from None
            if saltos >= MAX_SALTOS:
                raise RedireccionRechazada("más de 3 redirecciones") from None
            if partes.scheme.lower() != "https":
                raise RedireccionRechazada(
                    "el servidor intentó redirigir a una conexión sin cifrar"
                ) from None
            if host != origen:
                raise RedireccionRechazada(
                    f"el servidor intentó redirigir a otro dominio: {host}"
                ) from None
            actual = destino
            saltos += 1


def motivo_fallo(exc: BaseException) -> str:
    if isinstance(exc, RedireccionRechazada):
        return exc.motivo
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, TimeoutError) or (
        isinstance(exc, urllib.error.URLError) and isinstance(exc.reason, TimeoutError)
    ):
        return "tiempo de espera agotado"
    return "sin conexión"


def dominio(url: str) -> str:
    return _dominio_nucleo(url)
