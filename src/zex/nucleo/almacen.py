import sqlite3
from pathlib import Path

from zex.nucleo.permisos import aplicar_permisos


def abrir_almacen(ruta_db, plataforma: str) -> sqlite3.Connection:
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
    return con
