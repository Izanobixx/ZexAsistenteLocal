"""Tests de aceptación de nucleo-robustez. Un test por escenario; el docstring es el título."""
import errno
import io
import os
import pathlib
from importlib.metadata import version

import pytest

from zex.cli import main

NO_VALIDO = "(valor no válido: debe ser el nombre de una variable)"


def _ejecutar(argv, home, entorno=None, plataforma="linux"):
    out, err = io.StringIO(), io.StringIO()
    try:
        codigo = main(argv, dict(entorno or {}), plataforma, home, out, err)
    except Exception as e:  # noqa: BLE001
        pytest.fail(f"main lanzó {type(e).__name__}: {e}\nstderr: {err.getvalue()}")
    return codigo, out.getvalue(), err.getvalue()


def _escribir_config(home, datos):
    cfg = home / ".config" / "zex"
    cfg.mkdir(parents=True, exist_ok=True)
    fichero = cfg / "config.toml"
    fichero.write_bytes(datos if isinstance(datos, bytes) else datos.encode("utf-8"))
    return fichero


def _db(home):
    return home / ".local" / "share" / "zex" / "zex.db"


def _avisos(err):
    return [linea for linea in err.splitlines() if linea.startswith("AVISO")]


def test_ca1(tmp_path):
    "[CA1] Un secreto que no es una cadena sale enmascarado y se avisa igual"
    home = tmp_path / "home"
    _escribir_config(
        home,
        "[correo]\n"
        'imap_password = "hunter2"\n'
        "smtp_password = 2718.2818\n"
        'smtp_token = ""\n'
        "\n"
        "[llm]\n"
        "api_key = 7319024\n"
        'token = ["t0k3n-a", "t0k3n-b"]\n'
        'lotes = [[{ api_key = "k3y-lote" }]]\n'
        'vacios = [{ secret = "" }]\n'
        "\n"
        "[llm.secret]\n"
        'valor = "s3cr3t0"\n'
        "\n"
        "[[llm.cuentas]]\n"
        'usuario = "ana"\n'
        "password = 55443322\n"
        "\n"
        "[llm.cuentas.auth]\n"
        'token = "t0k3n-auth"\n',
    )

    codigo, out, err = _ejecutar(["config"], home)

    assert codigo == 0, err
    lineas = out.splitlines()
    for esperada in (
        "correo.imap_password = ****",
        "correo.smtp_password = ****",
        'correo.smtp_token = ""',
        "llm.api_key = ****",
        "llm.token = ****",
        "llm.lotes = ****",
        "llm.vacios = ****",
        "llm.secret = ****",
        "llm.cuentas = ****",
    ):
        assert esperada in lineas, f"falta la línea {esperada!r} en stdout:\n{out}"
    for linea in lineas:
        assert not linea.startswith("llm.secret."), linea
        assert not linea.startswith("llm.cuentas."), linea
    for secreto in (
        "hunter2",
        "2718.2818",
        "7319024",
        "t0k3n-a",
        "t0k3n-b",
        "k3y-lote",
        "s3cr3t0",
        "55443322",
        "t0k3n-auth",
    ):
        assert secreto not in out, f"{secreto} aparece en stdout"
        assert secreto not in err, f"{secreto} aparece en stderr"

    avisos = _avisos(err)
    assert len(avisos) == 9, f"se esperaban 9 avisos y hay {len(avisos)}:\n{err}"
    for aviso in avisos:
        assert "variables de entorno" in aviso, aviso
    for clave, corta_env in (
        ("correo.imap_password", "imap_password_env"),
        ("correo.smtp_password", "smtp_password_env"),
        ("llm.api_key", "api_key_env"),
        ("llm.token", "token_env"),
        ("llm.secret", "secret_env"),
        ("llm.lotes", "api_key_env"),
        ("llm.vacios", "secret_env"),
        ("llm.cuentas", "password_env"),
        ("llm.cuentas", "token_env"),
    ):
        coinciden = [a for a in avisos if clave in a and corta_env in a]
        assert len(coinciden) == 1, (
            f"se esperaba un aviso con {clave} y {corta_env}, hay {len(coinciden)}:\n{err}"
        )
    for linea in err.splitlines():
        assert "smtp_token_env" not in linea, linea


def test_ca4(tmp_path):
    "[CA4] Una clave _env que no es una cadena se marca como no válida"
    home = tmp_path / "home"
    _escribir_config(
        home,
        "[correo]\n"
        "imap_password_env = 987654\n"
        "token_env = true\n"
        "\n"
        "[[correo.cuentas]]\n"
        'usuario = "ana"\n'
        "password_env = 4455667788\n"
        "\n"
        "[correo.cuentas.auth]\n"
        "token_env = 31415926\n"
        "\n"
        "[llm]\n"
        "secret_env = 1979-05-27\n"
        'token_env = ["ZEX_A"]\n'
        "\n"
        "[llm.api_key_env]\n"
        'nombre = "ZEX_B"\n',
    )
    entorno = {"ZEX_A": "zex-a-valor", "ZEX_B": "zex-b-valor"}

    codigo, out, err = _ejecutar(["config"], home, entorno)

    assert codigo == 0, err
    lineas = out.splitlines()
    for clave in (
        "correo.imap_password_env",
        "correo.token_env",
        "llm.secret_env",
        "llm.token_env",
        "llm.api_key_env",
    ):
        esperada = f"{clave} = {NO_VALIDO}"
        assert esperada in lineas, f"falta la línea {esperada!r} en stdout:\n{out}"
    assert "correo.cuentas = ****" in lineas, out
    for linea in lineas:
        assert not linea.startswith("llm.api_key_env."), linea
        assert not linea.startswith("correo.cuentas."), linea

    de_cuentas = [
        a
        for a in _avisos(err)
        if "correo.cuentas" in a and "debe ser el nombre de una variable" in a
    ]
    assert len(de_cuentas) == 2, f"se esperaban 2 avisos de correo.cuentas:\n{err}"
    assert len([a for a in de_cuentas if "password_env" in a]) == 1, err
    assert len([a for a in de_cuentas if "token_env" in a]) == 1, err

    for valor in (
        "987654",
        "1979-05-27",
        "ZEX_A",
        "ZEX_B",
        "zex-a-valor",
        "zex-b-valor",
        "4455667788",
        "31415926",
    ):
        assert valor not in out, f"{valor} aparece en stdout"
        assert valor not in err, f"{valor} aparece en stderr"


def test_ca3(tmp_path, monkeypatch):
    "[CA3] Un config.toml ilegible da error con la ruta y el motivo"
    valido = '[correo]\nimap_host = "h"\n'

    # 1. Bytes que no son UTF-8.
    home1 = tmp_path / "h1"
    f1 = _escribir_config(home1, b"\xff\xfe")
    c1, out1, err1 = _ejecutar(["config"], home1)
    assert c1 == 2, err1
    assert str(f1) in err1, err1
    assert "no está en UTF-8" in err1, err1
    assert "Traceback" not in err1
    assert f1.read_bytes() == b"\xff\xfe"
    assert not _db(home1).exists()

    # 2. Lectura denegada por permisos.
    home2 = tmp_path / "h2"
    f2 = _escribir_config(home2, valido)
    original2 = f2.read_bytes()
    chmod_real = os.name == "posix" and os.geteuid() != 0
    if chmod_real:
        os.chmod(f2, 0o000)
        try:
            c2, out2, err2 = _ejecutar(["config"], home2)
        finally:
            os.chmod(f2, 0o600)
    else:
        leer = pathlib.Path.read_bytes

        def denegar(self, *a, **k):
            if self.name == "config.toml":
                raise PermissionError(errno.EACCES, "Permission denied", str(self))
            return leer(self, *a, **k)

        with monkeypatch.context() as m:
            m.setattr(pathlib.Path, "read_bytes", denegar)
            c2, out2, err2 = _ejecutar(["config"], home2)
    assert c2 == 2, err2
    assert str(f2) in err2, err2
    assert "sin permiso de lectura" in err2, err2
    assert "Traceback" not in err2
    assert f2.read_bytes() == original2
    assert not _db(home2).exists()

    # 3. Otro error del sistema al leer.
    home3 = tmp_path / "h3"
    f3 = _escribir_config(home3, valido)
    original3 = f3.read_bytes()
    leer = pathlib.Path.read_bytes

    def fallar(self, *a, **k):
        if self.name == "config.toml":
            raise OSError(errno.EIO, "fallo de E/S simulado")
        return leer(self, *a, **k)

    with monkeypatch.context() as m:
        m.setattr(pathlib.Path, "read_bytes", fallar)
        c3, out3, err3 = _ejecutar(["config"], home3)
    assert c3 == 2, err3
    assert str(f3) in err3, err3
    assert "fallo de E/S simulado" in err3, err3
    assert "Traceback" not in err3
    assert f3.read_bytes() == original3
    assert not _db(home3).exists()


def test_ca6(tmp_path):
    "[CA6] TOML mal formado da error con la ruta y el texto línea 3"
    home = tmp_path / "home"
    fichero = _escribir_config(home, '[correo]\nimap_host = "x"\nimap_port = = 993\n')
    original = fichero.read_bytes()

    codigo, out, err = _ejecutar(["config"], home)

    assert codigo == 2, err
    assert str(fichero) in err, err
    assert "línea 3" in err, err
    assert "Traceback" not in err
    assert fichero.read_bytes() == original
    assert not _db(home).exists()


def test_ca2(tmp_path, tmp_path_factory, monkeypatch):
    "[CA2] En Windows sin APPDATA o LOCALAPPDATA se indica la variable y se sale con 3"
    # Si el código creara algo con rutas relativas, que caiga fuera de tmp_path.
    monkeypatch.chdir(tmp_path_factory.mktemp("cwd_ca2"))
    home = tmp_path / "home"
    appdata = str(tmp_path / "Roaming")
    localappdata = str(tmp_path / "Local")
    falta_app = "ERROR: falta la variable de entorno APPDATA"
    falta_local = "ERROR: falta la variable de entorno LOCALAPPDATA"

    c1, out1, err1 = _ejecutar(["config"], home, {"LOCALAPPDATA": localappdata}, "win32")
    c2, out2, err2 = _ejecutar(
        ["config"], home, {"APPDATA": appdata, "LOCALAPPDATA": ""}, "win32"
    )
    c3, out3, err3 = _ejecutar(["config"], home, {}, "win32")
    cv, outv, errv = _ejecutar(["--version"], home, {}, "win32")
    cs, outs, errs = _ejecutar([], home, {}, "win32")

    assert c1 == 3, err1
    assert falta_app in err1.splitlines(), err1
    assert falta_local not in err1.splitlines(), err1

    assert c2 == 3, err2
    assert falta_local in err2.splitlines(), err2
    assert falta_app not in err2.splitlines(), err2

    assert c3 == 3, err3
    assert falta_app in err3.splitlines(), err3
    assert falta_local in err3.splitlines(), err3

    for err in (err1, err2, err3):
        assert "Traceback" not in err

    assert cv == 0, errv
    assert outv.strip() == f"zex {version('zex')}"
    assert cs == 2
    assert "falta la variable de entorno" not in errs

    assert os.listdir(tmp_path) == []


def test_ca5(tmp_path, monkeypatch):
    "[CA5] Los permisos siguen a la plataforma inyectada"
    from zex.nucleo.almacen import abrir_almacen
    from zex.nucleo.config import crear_config_defecto

    registro = []

    def chmod_falso(ruta, modo, *a, **k):
        registro.append((os.path.abspath(os.fspath(ruta)), modo))

    monkeypatch.setattr(os, "chmod", chmod_falso)

    def crear(plataforma):
        base = tmp_path / plataforma
        cfg = base / "cfg"
        datos = base / "datos"
        crear_config_defecto(cfg / "config.toml", plataforma)
        abrir_almacen(datos / "zex.db", plataforma).close()
        return cfg, datos

    registro.clear()
    cfg, datos = crear("linux")
    en_linux = set(registro)

    registro.clear()
    crear("win32")
    en_windows = list(registro)

    esperado = {
        (os.path.abspath(cfg), 0o700),
        (os.path.abspath(cfg / "config.toml"), 0o600),
        (os.path.abspath(datos), 0o700),
        (os.path.abspath(datos / "zex.db"), 0o600),
    }
    assert en_linux == esperado, f"cambios de modo con linux: {sorted(en_linux)}"
    assert en_windows == [], f"con win32 no debe cambiarse ningún modo: {en_windows}"
