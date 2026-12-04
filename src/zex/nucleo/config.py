import json
import os
import re
import sys
import tomllib
from pathlib import Path

DEFECTO = """[poliformat]
ical_url = ""

[correo]
imap_host = ""
imap_port = 993
imap_user = ""
imap_password_env = "ZEX_IMAP_PASSWORD"
"""

PALABRAS_SECRETO = ("password", "token", "secret", "api_key")


class ConfigInvalida(Exception):
    def __init__(self, ruta, linea, mensaje):
        super().__init__(f"{ruta}: línea {linea}: {mensaje}")
        self.ruta = ruta
        self.linea = linea
        self.mensaje = mensaje


def crear_config_defecto(ruta) -> None:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(DEFECTO, encoding="utf-8")
    if sys.platform != "win32":
        os.chmod(ruta.parent, 0o700)
        os.chmod(ruta, 0o600)


def cargar_config(ruta) -> dict:
    try:
        return tomllib.loads(Path(ruta).read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        m = re.search(r"line (\d+)", str(e))
        raise ConfigInvalida(ruta, int(m.group(1)) if m else 0, str(e)) from e


def _literal(valor) -> str:
    if isinstance(valor, bool):
        return "true" if valor else "false"
    if isinstance(valor, str):
        return json.dumps(valor, ensure_ascii=False)
    return str(valor)


def _aplanar(datos: dict, prefijo=""):
    for clave, valor in datos.items():
        nombre = f"{prefijo}{clave}"
        if isinstance(valor, dict):
            yield from _aplanar(valor, nombre + ".")
        else:
            yield nombre, valor


def formatear_config(config: dict, entorno: dict) -> tuple[list[str], list[str]]:
    lineas, avisos = [], []
    for nombre, valor in _aplanar(config):
        corta = nombre.rsplit(".", 1)[-1]
        if corta.endswith("_env"):
            estado = "definida" if entorno.get(valor) else "no definida"
            texto = f"{_literal(valor)} ({estado})"
        elif (
            isinstance(valor, str)
            and valor
            and any(p in corta.lower() for p in PALABRAS_SECRETO)
        ):
            texto = "****"
            avisos.append(
                f"AVISO: {nombre} es un secreto literal. Los secretos van en "
                f"variables de entorno: usa {corta}_env con el nombre de la variable."
            )
        else:
            texto = _literal(valor)
        lineas.append(f"{nombre} = {texto}")
    return lineas, avisos
