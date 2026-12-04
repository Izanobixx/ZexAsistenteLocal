import os
import sqlite3
import sys
from pathlib import Path


def abrir_almacen(ruta_db) -> sqlite3.Connection:
    ruta = Path(ruta_db)
    nuevo = not ruta.exists()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform != "win32":
        os.chmod(ruta.parent, 0o700)
    con = sqlite3.connect(ruta)
    con.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER)")
    if con.execute("SELECT COUNT(*) FROM schema_version").fetchone()[0] == 0:
        con.execute("INSERT INTO schema_version (version) VALUES (1)")
    con.commit()
    if nuevo and sys.platform != "win32":
        os.chmod(ruta, 0o600)
    return con
