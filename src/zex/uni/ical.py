from dataclasses import dataclass
from datetime import UTC, date, datetime, tzinfo

from icalendar import Calendar


class FeedInvalido(Exception):
    pass


@dataclass(frozen=True)
class Entrega:
    uid: str
    inicio: datetime | date  # datetime en UTC, o date si es de día completo
    asignatura: str | None
    titulo: str

    @property
    def dia_completo(self) -> bool:
        return not isinstance(self.inicio, datetime)


def asignatura_de(evento) -> str | None:
    """Regla supuesta para PoliformaT: primer valor no vacío de CATEGORIES."""
    valor = evento.get("CATEGORIES")
    if valor is None:
        return None
    for cat in valor if isinstance(valor, list) else [valor]:
        for texto in getattr(cat, "cats", [cat]):
            if str(texto).strip():
                return str(texto).strip()
    return None


def hora_local(sin_zona: datetime, zona: tzinfo | None) -> datetime:
    """Interpreta una hora sin zona como local. Con zona None, la del sistema en ese instante."""
    return sin_zona.replace(tzinfo=zona) if zona is not None else sin_zona.astimezone()


def _inicio(evento, zona: tzinfo | None) -> datetime | date | None:
    prop = evento.get("DTSTART")
    valor = getattr(prop, "dt", None)
    if isinstance(valor, datetime):
        if valor.tzinfo is None:
            valor = hora_local(valor, zona)
        return valor.astimezone(UTC)
    if isinstance(valor, date):
        return valor
    return None


def leer_feed(datos: bytes, zona: tzinfo | None) -> list[Entrega]:
    try:
        texto = datos.decode("utf-8")
    except UnicodeDecodeError as e:
        raise FeedInvalido("no es UTF-8") from e
    limpio = texto.strip().upper()
    if not (limpio.startswith("BEGIN:VCALENDAR") and limpio.endswith("END:VCALENDAR")):
        raise FeedInvalido("no es un VCALENDAR")
    try:
        calendario = Calendar.from_ical(texto)
    except Exception as e:  # noqa: BLE001 - cualquier fallo del parser es un feed no válido
        raise FeedInvalido("el parser falla") from e

    entregas = []
    for evento in calendario.walk("VEVENT"):
        try:
            inicio = _inicio(evento, zona)
        except (ValueError, TypeError, OverflowError):
            inicio = None
        if inicio is None:
            continue
        entregas.append(
            Entrega(
                uid=str(evento.get("UID", "")),
                inicio=inicio,
                asignatura=asignatura_de(evento),
                titulo=str(evento.get("SUMMARY", "")).strip() or "(sin título)",
            )
        )
    return entregas
