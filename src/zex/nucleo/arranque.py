import struct
from pathlib import Path

NOMBRE = "zex-briefing"


class Arranque:
    """Entrada que lanza una orden al iniciar sesión."""

    def activar(self, comando: str) -> None:
        raise NotImplementedError

    def desactivar(self) -> None:
        raise NotImplementedError


class Linux(Arranque):
    def __init__(self, config: Path):
        self.entrada = Path(config) / "autostart" / f"{NOMBRE}.desktop"

    def activar(self, comando: str) -> None:
        self.entrada.parent.mkdir(parents=True, exist_ok=True)
        self.entrada.write_text(
            f"[Desktop Entry]\nType=Application\nName=Zex briefing\nExec={comando}\n",
            encoding="utf-8",
        )

    def desactivar(self) -> None:
        self.entrada.unlink(missing_ok=True)


def _cadena(texto: str) -> bytes:
    return struct.pack("<H", len(texto)) + texto.encode("utf-16-le")


class Windows(Arranque):
    def __init__(self, inicio: Path):
        self.entrada = Path(inicio) / f"{NOMBRE}.lnk"

    def activar(self, comando: str) -> None:
        programa, _, argumentos = comando.partition(" ")
        # Cabecera de acceso directo (MS-SHLLINK): ruta relativa y argumentos, en Unicode.
        cabecera = struct.pack(
            "<I16sIIQQQIIIHHII",
            0x4C,
            bytes.fromhex("0114020000000000c000000000000046"),
            0x8 | 0x20 | 0x80,
            0,
            0, 0, 0,
            0,
            0,
            1,
            0,
            0,
            0,
            0,
        )
        self.entrada.parent.mkdir(parents=True, exist_ok=True)
        self.entrada.write_bytes(cabecera + _cadena(programa) + _cadena(argumentos))

    def desactivar(self) -> None:
        self.entrada.unlink(missing_ok=True)


def por_plataforma(plataforma: str, entorno: dict, home) -> Arranque | None:
    if plataforma == "win32":
        appdata = entorno.get("APPDATA")
        if not appdata:
            return None
        inicio = Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
        return Windows(inicio)
    if plataforma == "linux":
        return Linux(Path(entorno.get("XDG_CONFIG_HOME") or Path(str(home)) / ".config"))
    return None
