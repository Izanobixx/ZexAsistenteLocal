from dataclasses import dataclass
from datetime import datetime, tzinfo
from fractions import Fraction

from zex.uni.entregas import proximas
from zex.uni.ical import Entrega

PESO_DEFECTO = 1
PROGRESO_DEFECTO = 0


@dataclass
class Fila:
    entrega: Entrega
    peso: int
    progreso: int
    dias: int
    puntuacion: Fraction
    motivo: str


def motivo(dias: int, peso: int, progreso: int) -> str:
    if dias == 0:
        texto = "vence hoy"
    elif dias == 1:
        texto = "vence mañana"
    else:
        texto = f"vence en {dias} días"
    if peso >= 4:
        texto += ", peso alto"
    if progreso == 0:
        texto += ", sin empezar"
    return texto


def _fecha(entrega: Entrega, zona: tzinfo | None):
    if entrega.dia_completo:
        return entrega.inicio
    return entrega.inicio.astimezone(zona).date()


def ranking(
    entregas: list[Entrega],
    valores: dict[str, tuple[int, int]],
    ahora: datetime,
    dias: int,
    zona: tzinfo | None,
) -> list[Fila]:
    hoy = ahora.astimezone(zona).date()
    filas = []
    for e in proximas(entregas, ahora, dias, zona):
        peso, progreso = valores.get(e.uid, (PESO_DEFECTO, PROGRESO_DEFECTO))
        if progreso >= 100:
            continue
        d = (_fecha(e, zona) - hoy).days
        puntuacion = Fraction(peso * (100 - progreso), 100 * (d + 1))
        filas.append(Fila(e, peso, progreso, d, puntuacion, motivo(d, peso, progreso)))
    filas.sort(key=lambda f: (-f.puntuacion, f.dias, f.entrega.titulo))
    return filas
