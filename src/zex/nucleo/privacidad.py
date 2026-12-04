from urllib.parse import urlsplit


def dominio(url: str) -> str:
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def enmascarar_url(valor) -> str:
    if valor == "":
        return ""
    if isinstance(valor, str):
        try:
            esquema = urlsplit(valor).scheme.lower()
        except ValueError:
            return "****"
        host = dominio(valor)
        if esquema and host:
            return f"{esquema}://{host}/****"
    return "****"


def es_clave_url(clave: str) -> bool:
    c = clave.lower()
    return c == "url" or c.endswith("_url")
