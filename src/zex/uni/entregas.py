import sqlite3
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta, tzinfo

from zex.uni.descarga import descargar_siguiendo, motivo_fallo
from zex.uni.ical import Entrega, FeedInvalido, hora_local, leer_feed

CLAVE_ULTIMA = "uni.ultima_descarga"


@dataclass
class Resultado:
    entregas: list[Entrega]
    ultima_descarga: datetime | None
    # None si la descarga fue correcta; si no, el motivo del fallo de descarga
    # o FEED_INVALIDO.
    fallo: str | None = None


FEED_INVALIDO = "feed no válido"


def guardar(con: sqlite3.Connection, entregas: list[Entrega], ahora: datetime) -> None:
    con.execute("BEGIN")
    with con:
        con.execute("DELETE FROM entregas")
        con.executemany(
            "INSERT INTO entregas (uid, inicio, dia_completo, asignatura, titulo) "
            "VALUES (?, ?, ?, ?, ?)",
            [(e.uid, e.inicio.isoformat(), int(e.dia_completo), e.asignatura, e.titulo)
             for e in entregas],
        )
        con.execute(
            "INSERT OR REPLACE INTO estado (clave, valor) VALUES (?, ?)",
            (CLAVE_ULTIMA, ahora.astimezone(UTC).isoformat()),
        )


def leer_guardadas(con: sqlite3.Connection) -> tuple[list[Entrega], datetime | None]:
    fila = con.execute("SELECT valor FROM estado WHERE clave = ?", (CLAVE_ULTIMA,)).fetchone()
    if fila is None:
        return [], None
    entregas = [
        Entrega(
            uid=uid,
            inicio=date.fromisoformat(inicio) if dia else datetime.fromisoformat(inicio),
            asignatura=asignatura,
            titulo=titulo,
        )
        for uid, inicio, dia, asignatura, titulo in con.execute(
            "SELECT uid, inicio, dia_completo, asignatura, titulo FROM entregas"
        )
    ]
    return entregas, datetime.fromisoformat(fila[0])


def _instante(entrega: Entrega, zona: tzinfo | None) -> datetime:
    if entrega.dia_completo:
        return hora_local(datetime.combine(entrega.inicio, time()), zona)
    return entrega.inicio


def proximas(
    entregas: list[Entrega], ahora: datetime, dias: int, zona: tzinfo | None
) -> list[Entrega]:
    hoy = ahora.astimezone(zona).date()
    fin = ahora + timedelta(days=dias)
    dentro = [
        e for e in entregas
        if (hoy <= e.inicio < hoy + timedelta(days=dias) if e.dia_completo
            else ahora <= e.inicio <= fin)
    ]
    return sorted(dentro, key=lambda e: (_instante(e, zona), e.titulo))


def obtener_entregas(url, descargar, con, ahora: datetime, zona: tzinfo | None) -> Resultado:
    try:
        entregas = leer_feed(descargar_siguiendo(url, descargar, 20), zona)
    except OSError as e:
        fallo = motivo_fallo(e)
    except FeedInvalido:
        fallo = FEED_INVALIDO
    else:
        guardar(con, entregas, ahora)
        return Resultado(entregas, ahora)
    guardadas, ultima = leer_guardadas(con)
    return Resultado(guardadas, ultima, fallo)
