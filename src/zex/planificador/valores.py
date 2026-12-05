import sqlite3


def leer_valores(con: sqlite3.Connection) -> dict[str, tuple[int, int]]:
    """uid a (peso, progreso)."""
    return {
        uid: (peso, progreso)
        for uid, peso, progreso in con.execute("SELECT uid, peso, progreso FROM pesos_entrega")
    }


def guardar_valores(con: sqlite3.Connection, uid: str, peso: int, progreso: int) -> None:
    with con:
        con.execute(
            "INSERT OR REPLACE INTO pesos_entrega (uid, peso, progreso) VALUES (?, ?, ?)",
            (uid, peso, progreso),
        )
