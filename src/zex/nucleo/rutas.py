from pathlib import PurePath, PurePosixPath, PureWindowsPath
from typing import NamedTuple


class Directorios(NamedTuple):
    config: PurePath
    datos: PurePath


def directorios(plataforma: str, entorno: dict, home) -> Directorios:
    if plataforma == "win32":
        return Directorios(
            PureWindowsPath(entorno["APPDATA"]) / "zex",
            PureWindowsPath(entorno["LOCALAPPDATA"]) / "zex",
        )
    base = PurePosixPath(str(home))
    config = PurePosixPath(entorno.get("XDG_CONFIG_HOME") or base / ".config")
    datos = PurePosixPath(entorno.get("XDG_DATA_HOME") or base / ".local" / "share")
    return Directorios(config / "zex", datos / "zex")
