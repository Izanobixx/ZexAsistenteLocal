import sqlite3
from pathlib import Path

from zex.nucleo.permisos import aplicar_permisos

MIGRACIONES = {
    2: (
        "CREATE TABLE entregas "
        "(uid TEXT, inicio TEXT, dia_completo INTEGER, asignatura TEXT, titulo TEXT)",
        "CREATE TABLE estado (clave TEXT PRIMARY KEY, valor TEXT)",
    ),
    3: (
        "CREATE TABLE pesos_entrega "
        "(uid TEXT PRIMARY KEY, peso INTEGER, progreso INTEGER)",
    ),
}


def abrir_almacen(ruta_db, plataforma: str, version: int = 1) -> sqlite3.Connection:
    ruta = Path(ruta_db)
    nuevo = not ruta.exists()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    aplicar_permisos(ruta.parent, 0o700, plataforma)
    con = sqlite3.connect(ruta)
    con.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER)")
    if con.execute("SELECT COUNT(*) FROM schema_version").fetchone()[0] == 0:
        con.execute("INSERT INTO schema_version (version) VALUES (1)")
    con.commit()
    if nuevo:
        aplicar_permisos(ruta, 0o600, plataforma)
    actual = con.execute("SELECT MAX(version) FROM schema_version").fetchone()[0]
    if actual < version:
        con.execute("BEGIN")
        with con:
            for v in range(actual + 1, version + 1):
                for sql in MIGRACIONES[v]:
                    con.execute(sql)
            con.execute("DELETE FROM schema_version")
            con.execute("INSERT INTO schema_version (version) VALUES (?)", (version,))
    return con
