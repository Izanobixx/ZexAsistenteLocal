"""Tests de aceptación de nucleo-config-cli. Un test por escenario; el docstring es el título."""
import io
import os
import re
import sqlite3
import stat
import tomllib
from pathlib import PurePosixPath, PureWindowsPath

from zex.cli import main
from zex.nucleo.rutas import directorios


def _ejecutar(argv, home, entorno=None):
    out, err = io.StringIO(), io.StringIO()
    codigo = main(argv, dict(entorno or {}), "linux", home, out, err)
    return codigo, out.getvalue(), err.getvalue()


def _escribir_config(home, texto):
    cfg = home / ".config" / "zex"
    cfg.mkdir(parents=True, exist_ok=True)
    fichero = cfg / "config.toml"
    fichero.write_bytes(texto.encode("utf-8"))
    return fichero


def _modo(ruta):
    return stat.S_IMODE(os.stat(ruta).st_mode)


def test_ca1(tmp_path):
    "[CA1] zex --version imprime la versión"
    home = tmp_path / "home"
    cfg = home / ".config" / "zex"
    datos = home / ".local" / "share" / "zex"
    cfg.mkdir(parents=True)
    datos.mkdir(parents=True)

    codigo, out, err = _ejecutar(["--version"], home)

    assert codigo == 0
    assert re.fullmatch(r"zex \d+\.\d+(\.\d+)?\S*\n?", out), out
    assert os.listdir(cfg) == []
    assert os.listdir(datos) == []


def test_ca2(tmp_path):
    "[CA2] Sin config.toml, zex config lo crea con los valores por defecto"
    home = tmp_path / "home"
    home.mkdir()
    cfg = home / ".config" / "zex"
    fichero = cfg / "config.toml"

    codigo, out, err = _ejecutar(["config"], home)

    assert codigo == 0
    assert fichero.exists()
    valores = tomllib.loads(fichero.read_text(encoding="utf-8"))
    assert valores["poliformat"]["ical_url"] == ""
    assert valores["correo"]["imap_host"] == ""
    assert valores["correo"]["imap_port"] == 993
    assert valores["correo"]["imap_user"] == ""
    assert valores["correo"]["imap_password_env"] == "ZEX_IMAP_PASSWORD"
    assert _modo(fichero) == 0o600
    assert _modo(cfg) == 0o700
    assert str(fichero) in out


def test_ca3(tmp_path):
    "[CA3] Un config.toml válido se muestra clave por clave"
    home = tmp_path / "home"
    _escribir_config(
        home,
        '[correo]\nimap_host = "imap.ejemplo.es"\nimap_port = 993\n'
        '[poliformat]\nical_url = "https://ejemplo.es/cal.ics"\n',
    )

    codigo, out, err = _ejecutar(["config"], home)

    assert codigo == 0
    lineas = [l for l in out.splitlines() if l.strip()]
    assert 'correo.imap_host = "imap.ejemplo.es"' in lineas
    assert "correo.imap_port = 993" in lineas
    # uni-privacidad-url: las URLs con token se enmascaran en zex config.
    assert 'poliformat.ical_url = "https://ejemplo.es/****"' in lineas
    assert len(lineas) == 3


def test_ca4(tmp_path):
    "[CA4] TOML mal formado da error con fichero y línea"
    home = tmp_path / "home"
    fichero = _escribir_config(home, '[correo]\nimap_host = "x"\nimap_port = = 993\n')
    original = fichero.read_bytes()

    codigo, out, err = _ejecutar(["config"], home)

    assert codigo == 2
    assert str(fichero) in err
    assert re.search(r"\b3\b", err.replace(str(fichero), "")), err
    assert fichero.read_bytes() == original
    assert not (home / ".local" / "share" / "zex" / "zex.db").exists()


def test_ca5(tmp_path):
    "[CA5] Un secreto literal sale enmascarado y se avisa"
    home = tmp_path / "home"
    _escribir_config(home, '[correo]\nimap_host = "h"\nimap_password = "hunter2"\n')

    codigo, out, err = _ejecutar(["config"], home)

    assert codigo == 0
    assert "correo.imap_password = ****" in out.splitlines()
    assert "hunter2" not in out
    assert "hunter2" not in err
    assert err.startswith("AVISO")
    assert "variables de entorno" in err
    assert "imap_password_env" in err


def test_ca6(tmp_path):
    "[CA6] Se indica si la variable de entorno está definida sin mostrar su valor"
    home = tmp_path / "home"
    _escribir_config(home, '[correo]\nimap_password_env = "ZEX_IMAP_PASSWORD"\n')

    c1, out1, err1 = _ejecutar(["config"], home, {"ZEX_IMAP_PASSWORD": "s3creto"})
    c2, out2, err2 = _ejecutar(["config"], home, {})

    assert c1 == 0
    assert c2 == 0
    assert 'correo.imap_password_env = "ZEX_IMAP_PASSWORD" (definida)' in out1
    assert 'correo.imap_password_env = "ZEX_IMAP_PASSWORD" (no definida)' in out2
    for salida in (out1, err1, out2, err2):
        assert "s3creto" not in salida


def test_ca7(tmp_path):
    "[CA7] El almacén se crea una vez y se conserva"
    home = tmp_path / "home"
    datos = home / ".local" / "share" / "zex"
    db = datos / "zex.db"
    assert not db.exists()

    assert _ejecutar(["config"], home)[0] == 0

    assert db.exists()
    con = sqlite3.connect(db)
    filas = con.execute("SELECT version FROM schema_version").fetchall()
    assert filas == [(1,)]
    con.execute("CREATE TABLE prueba (x INTEGER)")
    con.execute("INSERT INTO prueba VALUES (42)")
    con.commit()
    con.close()
    assert _modo(datos) == 0o700
    assert _modo(db) == 0o600

    assert _ejecutar(["config"], home)[0] == 0

    con = sqlite3.connect(db)
    assert con.execute("SELECT version FROM schema_version").fetchall() == [(1,)]
    assert con.execute("SELECT x FROM prueba").fetchall() == [(42,)]
    con.close()


def test_ca8():
    "[CA8] Los directorios salen según la plataforma"
    con_xdg = directorios(
        "linux",
        {"XDG_CONFIG_HOME": "/x/cfg", "XDG_DATA_HOME": "/x/data"},
        PurePosixPath("/home/ana"),
    )
    sin_xdg = directorios("linux", {}, PurePosixPath("/home/ana"))
    windows = directorios(
        "win32",
        {
            "APPDATA": "C:\\Users\\Ana\\AppData\\Roaming",
            "LOCALAPPDATA": "C:\\Users\\Ana\\AppData\\Local",
        },
        PureWindowsPath("C:\\Users\\Ana"),
    )

    assert str(con_xdg.config) == "/x/cfg/zex"
    assert str(con_xdg.datos) == "/x/data/zex"
    assert str(sin_xdg.config) == "/home/ana/.config/zex"
    assert str(sin_xdg.datos) == "/home/ana/.local/share/zex"
    assert str(windows.config) == "C:\\Users\\Ana\\AppData\\Roaming\\zex"
    assert str(windows.datos) == "C:\\Users\\Ana\\AppData\\Local\\zex"


def test_ca9(tmp_path):
    "[CA9] zex config funciona con una ruta con espacios y acentos"
    home = tmp_path / "José Pérez"
    home.mkdir()
    # uni-privacidad-url: el valor no ASCII va en una clave normal, porque las URLs se enmascaran.
    _escribir_config(home, '[correo]\nimap_user = "ñandú"\n')

    codigo, out, err = _ejecutar(["config"], home)

    assert codigo == 0
    assert 'correo.imap_user = "ñandú"' in out
    assert (home / ".local" / "share" / "zex" / "zex.db").exists()

    windows = directorios(
        "win32",
        {
            "APPDATA": "C:\\Users\\José Pérez\\AppData\\Roaming",
            "LOCALAPPDATA": "C:\\Users\\José Pérez\\AppData\\Local",
        },
        PureWindowsPath("C:\\Users\\José Pérez"),
    )
    assert str(windows.config) == "C:\\Users\\José Pérez\\AppData\\Roaming\\zex"
    assert str(windows.datos) == "C:\\Users\\José Pérez\\AppData\\Local\\zex"
