from pathlib import PurePath, PurePosixPath, PureWindowsPath
from typing import NamedTuple


class Directorios(NamedTuple):
    config: PurePath
    datos: PurePath


class EntornoIncompleto(Exception):
    def __init__(self, variables):
        super().__init__(", ".join(variables))
        self.variables = variables


def directorios(plataforma: str, entorno: dict, home) -> Directorios:
    if plataforma == "win32":
        faltan = [v for v in ("APPDATA", "LOCALAPPDATA") if not entorno.get(v)]
        if faltan:
            raise EntornoIncompleto(faltan)
        return Directorios(
            PureWindowsPath(entorno["APPDATA"]) / "zex",
            PureWindowsPath(entorno["LOCALAPPDATA"]) / "zex",
        )
    base = PurePosixPath(str(home))
    config = PurePosixPath(entorno.get("XDG_CONFIG_HOME") or base / ".config")
    datos = PurePosixPath(entorno.get("XDG_DATA_HOME") or base / ".local" / "share")
    return Directorios(config / "zex", datos / "zex")
