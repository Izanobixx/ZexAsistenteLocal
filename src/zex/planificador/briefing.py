import os
from dataclasses import dataclass
from pathlib import Path

from zex.nucleo.permisos import aplicar_permisos

ENCABEZADOS = ("Entregas próximas", "Correos no leídos", "Ranking")


@dataclass(frozen=True)
class Briefing:
    creado: str
    entregas: tuple[str, ...]
    correos: tuple[str, ...]
    ranking: tuple[str, ...]
    completo: bool


def _bloque(valor) -> tuple[tuple[str, ...], bool]:
    """Una lista de líneas es un bloque correcto; un texto es el motivo de un fallo."""
    if isinstance(valor, str):
        return (valor,), False
    return tuple(valor), True


def generar(entregas_o_motivo, correos_o_motivo, ranking_o_motivo, creado: str) -> Briefing:
    bloques = [_bloque(v) for v in (entregas_o_motivo, correos_o_motivo, ranking_o_motivo)]
    return Briefing(
        creado, bloques[0][0], bloques[1][0], bloques[2][0], all(ok for _, ok in bloques)
    )


def formatear(briefing: Briefing) -> str:
    partes = [f"Creado: {briefing.creado}"]
    for encabezado, lineas in zip(
        ENCABEZADOS, (briefing.entregas, briefing.correos, briefing.ranking), strict=True
    ):
        partes.append("\n".join((encabezado, *lineas)))
    return "\n\n".join(partes) + "\n"


def ruta_briefing(datos, dia: str) -> Path:
    return Path(str(datos)) / "briefings" / f"{dia}.txt"


def leer(datos, dia: str) -> str | None:
    ruta = ruta_briefing(datos, dia)
    return ruta.read_text(encoding="utf-8") if ruta.is_file() else None


def guardar(datos, dia: str, texto: str, plataforma: str) -> None:
    ruta = ruta_briefing(datos, dia)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    aplicar_permisos(ruta.parent, 0o700, plataforma)
    fd = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(texto)
    aplicar_permisos(ruta, 0o600, plataforma)
