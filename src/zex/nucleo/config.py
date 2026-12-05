import json
import re
import tomllib
from pathlib import Path

from zex.nucleo.permisos import aplicar_permisos
from zex.nucleo.privacidad import enmascarar_url, es_clave_url

DEFECTO = """[poliformat]
ical_url = ""

[correo]
imap_host = ""
imap_port = 993
imap_user = ""
imap_password_env = "ZEX_IMAP_PASSWORD"
carpeta_borradores = "Drafts"

[llm]
modelo_local = "qwen2.5:3b"
modelo_nube = "haiku"
ollama_url = "http://localhost:11434"
"""

PALABRAS_SECRETO = ("password", "token", "secret", "api_key")


class ConfigInvalida(Exception):
    def __init__(self, ruta, linea, mensaje):
        super().__init__(f"{ruta}: línea {linea}: {mensaje}")
        self.ruta = ruta
        self.linea = linea
        self.mensaje = mensaje


class ConfigIlegible(Exception):
    def __init__(self, ruta, motivo):
        super().__init__(f"{ruta}: no se puede leer: {motivo}")
        self.ruta = ruta
        self.motivo = motivo


def crear_config_defecto(ruta, plataforma: str) -> None:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(DEFECTO, encoding="utf-8")
    aplicar_permisos(ruta.parent, 0o700, plataforma)
    aplicar_permisos(ruta, 0o600, plataforma)


def cargar_config(ruta) -> dict:
    try:
        datos = Path(ruta).read_bytes()
    except PermissionError as e:
        raise ConfigIlegible(ruta, "sin permiso de lectura") from e
    except OSError as e:
        raise ConfigIlegible(ruta, e.strerror or str(e)) from e
    try:
        texto = datos.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ConfigIlegible(ruta, "no está en UTF-8") from e
    try:
        return tomllib.loads(texto)
    except tomllib.TOMLDecodeError as e:
        m = re.search(r"line (\d+)", str(e))
        raise ConfigInvalida(ruta, int(m.group(1)) if m else 0, str(e)) from e


def _literal(valor) -> str:
    if isinstance(valor, bool):
        return "true" if valor else "false"
    if isinstance(valor, str):
        return json.dumps(valor, ensure_ascii=False)
    return str(valor)


NO_VALIDO = "(valor no válido: debe ser el nombre de una variable)"
USA_ENV = "Los secretos van en variables de entorno: usa {0}_env con el nombre de la variable."


def _es_secreto(clave: str) -> bool:
    return any(p in clave.lower() for p in PALABRAS_SECRETO)


def _problemas(valor):
    """Claves internas de una lista que impiden mostrarla: secretos y _env no cadena."""
    if isinstance(valor, list):
        for elemento in valor:
            yield from _problemas(elemento)
    elif isinstance(valor, dict):
        for clave, interno in valor.items():
            if clave.endswith("_env"):
                if not isinstance(interno, str):
                    yield clave, False
            elif _es_secreto(clave):
                yield clave, True
            elif es_clave_url(clave) and interno != "":
                yield clave, None
            else:
                yield from _problemas(interno)


def _recorrer(datos: dict, prefijo: str, entorno: dict, lineas: list, avisos: list) -> None:
    for clave, valor in datos.items():
        nombre = f"{prefijo}{clave}"
        if clave.endswith("_env"):
            if isinstance(valor, str):
                estado = "definida" if entorno.get(valor) else "no definida"
                texto = f"{_literal(valor)} ({estado})"
            else:
                texto = NO_VALIDO
        elif _es_secreto(clave):
            if valor == "":
                texto = _literal(valor)
            else:
                texto = "****"
                avisos.append(f"AVISO: {nombre} es un secreto literal. {USA_ENV.format(clave)}")
        elif es_clave_url(clave):
            texto = _literal(valor) if valor == "" else enmascarar_url(valor)
        elif isinstance(valor, dict):
            _recorrer(valor, nombre + ".", entorno, lineas, avisos)
            continue
        elif isinstance(valor, list) and (problemas := list(_problemas(valor))):
            texto = "****"
            for corta, secreto in problemas:
                if secreto is None:
                    continue
                if secreto:
                    avisos.append(
                        f"AVISO: {nombre} contiene el secreto literal {corta}. "
                        + USA_ENV.format(corta)
                    )
                else:
                    avisos.append(
                        f"AVISO: {nombre} contiene {corta} con un valor no válido: "
                        "debe ser el nombre de una variable."
                    )
        else:
            texto = _literal(valor)
        lineas.append(f"{nombre} = {texto}")


def formatear_config(config: dict, entorno: dict) -> tuple[list[str], list[str]]:
    lineas, avisos = [], []
    _recorrer(config, "", entorno, lineas, avisos)
    return lineas, avisos
