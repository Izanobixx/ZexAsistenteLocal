# SUPUESTO-ARNÉS: zex.cli.main acepta el kwarg arranque=<objeto con activar(comando) y desactivar()> (task 3.1).
# SUPUESTO-ARNÉS: zex.nucleo.arranque.Linux(config: Path) escribe <config>/autostart/zex-briefing.desktop y Windows(inicio: Path) escribe <inicio>/zex-briefing.lnk.
# SUPUESTO-ARNÉS: sin arranque inyectado y con plataforma "darwin", main avisa en stdout con "arranque" y "no está disponible" y devuelve 0.
# SUPUESTO-ARNÉS: el briefing se imprime con los encabezados "Entregas próximas", "Correos no leídos" y "Ranking" y la primera línea "Creado: AAAA-MM-DD HH:MM".
"""Tests de aceptación de briefing-inicio. Un test por escenario; el docstring es el título."""
import io
import os
import stat
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from zex.cli import main

URL = "https://poliformat.ejemplo.es/access/calendar/opaq/tok-abc/main.ics"
UTC = ZoneInfo("UTC")
AHORA = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
FIXTURE = Path(__file__).resolve().parent.parent / "fixtures" / "plan_hoy.ics"

CONFIG_CORREO = (
    '[correo]\nimap_host = "imap.ejemplo.es"\nimap_port = 993\n'
    'imap_user = "yo@upv.es"\nimap_password_env = "ZEX_IMAP_PASSWORD"\n'
)
ENTORNO = {"ZEX_IMAP_PASSWORD": "hunter2"}


def _eml(remitente, asunto, cuerpo):
    return (
        f"From: {remitente}\r\nTo: yo@upv.es\r\nSubject: {asunto}\r\n"
        f"Date: Mon, 01 Mar 2027 07:00:00 +0000\r\n"
        f"Content-Type: text/plain; charset=utf-8\r\n\r\n{cuerpo}\r\n"
    ).encode()


class Descarga:
    def __init__(self, datos=b""):
        self.datos = datos
        self.llamadas = []

    def __call__(self, url, timeout):
        self.llamadas.append((url, timeout))
        return self.datos


class ServidorFalso:
    def __init__(self, mensajes=()):
        self.mensajes = dict(enumerate(mensajes, start=1))
        self.comandos = []
        self.conexiones = []

    def conectar(self, host, puerto=993, *a, **k):
        self.conexiones.append((host, puerto))
        return Sesion(self)


class Sesion:
    def __init__(self, s):
        self.s = s

    def login(self, usuario, clave):
        self.s.comandos.append(("LOGIN",))
        return "OK", [b"ok"]

    def select(self, buzon="INBOX", readonly=False):
        self.s.comandos.append(("SELECT", "READ-ONLY" if readonly else "READ-WRITE"))
        return "OK", [b"1"]

    def search(self, charset, *criterios):
        self.s.comandos.append(("SEARCH",))
        return "OK", [" ".join(str(n) for n in self.s.mensajes).encode()]

    def fetch(self, num, partes):
        self.s.comandos.append(("FETCH", str(partes)))
        raw = self.s.mensajes[int(num)]
        return "OK", [(f"{num} (BODY[] {{{len(raw)}}}".encode(), raw), b")"]

    def store(self, *a):
        self.s.comandos.append(("STORE",))
        return "OK", [b""]

    def copy(self, *a):
        self.s.comandos.append(("COPY",))
        return "OK", [b""]

    def append(self, *a):
        self.s.comandos.append(("APPEND",))
        return "OK", [b""]

    def expunge(self):
        self.s.comandos.append(("EXPUNGE",))
        return "OK", [b""]

    def close(self):
        return "OK", [b""]

    def logout(self):
        return "BYE", [b""]


class BackendFalso:
    def __init__(self, respuesta="resumen fijo", error=None):
        self.respuesta = respuesta
        self.error = error
        self.llamadas = []

    def generar(self, prompt, modelo, **extras):
        self.llamadas.append((prompt, modelo))
        if self.error:
            raise self.error
        return self.respuesta

    def tiene_sesion(self):
        return True


def _enrutador(local=None, nube=None):
    from zex.nucleo.llm import Enrutador

    return Enrutador(
        {},
        local or BackendFalso(),
        nube or BackendFalso(respuesta="desde nube"),
        aviso=io.StringIO(),
        buscar=lambda n: "/usr/bin/claude",
    )


def _datos(home):
    return home / ".local" / "share" / "zex"


def _config(home, correo=True):
    fichero = home / ".config" / "zex" / "config.toml"
    fichero.parent.mkdir(parents=True, exist_ok=True)
    fichero.write_text(
        f'[poliformat]\nical_url = "{URL}"\n' + (CONFIG_CORREO if correo else ""),
        encoding="utf-8",
    )


def _ejecutar(argv, home, ahora=AHORA, **kw):
    out, err = io.StringIO(), io.StringIO()
    plataforma = kw.pop("plataforma", "linux")
    kw.setdefault("descargar", Descarga())
    kw.setdefault("enrutador", _enrutador())
    kw.setdefault("conectar", ServidorFalso().conectar)
    try:
        codigo = main(argv, ENTORNO, plataforma, home, out, err, ahora=ahora, zona=UTC, **kw)
    except SystemExit as e:
        pytest.fail(f"main salió con SystemExit({e.code})\nstderr: {err.getvalue()}")
    except Exception as e:  # noqa: BLE001
        pytest.fail(f"main lanzó {type(e).__name__}: {e}\nstderr: {err.getvalue()}")
    return codigo, out.getvalue(), err.getvalue()


def _sembrar(home, correo=True):
    _config(home, correo)
    codigo, _, err = _ejecutar(["entregas"], home, descargar=Descarga(FIXTURE.read_bytes()))
    assert codigo == 0, f"la siembra con zex entregas falló: {err}"


def _bloques(out):
    """Devuelve las líneas de cada bloque, separadas por sus encabezados."""
    i1, i2, i3 = out.index("Entregas próximas"), out.index("Correos no leídos"), out.index("Ranking")
    assert i1 < i2 < i3, out
    tramos = (out[i1:i2], out[i2:i3], out[i3:])
    return [[l for l in t.splitlines()[1:] if l.strip()] for t in tramos]


def _ficheros(raiz):
    return {p for p in raiz.rglob("*") if p.is_file()}


def _briefing(home, dia="2027-03-01"):
    return _datos(home) / "briefings" / f"{dia}.txt"


def _tres():
    return [_eml("ana@upv.es", "Entrega P3", "Recuerda la P3 el viernes.")]


def test_ca1(tmp_path):
    "[CA1] El briefing guarda un fichero con los tres bloques en orden"
    home = tmp_path / "home"
    _sembrar(home)
    local = BackendFalso(respuesta="Pide entregar la P3 el viernes.")

    codigo, out, err = _ejecutar(
        ["briefing"], home, enrutador=_enrutador(local=local),
        conectar=ServidorFalso(_tres()).conectar,
    )

    assert codigo == 0, err
    fichero = _briefing(home)
    assert fichero.is_file(), list(_datos(home).rglob("*"))
    texto = fichero.read_text(encoding="utf-8")
    assert texto.splitlines()[0] == "Creado: 2027-03-01 09:00", texto
    entregas, correos, ranking = _bloques(texto)
    assert any("Entrega P1" in l for l in entregas), texto
    assert any("Pide entregar la P3 el viernes." in l for l in correos), texto
    assert any("Entrega P1" in l for l in ranking), texto
    assert any("peso 1" in l for l in ranking), texto


def test_ca2(tmp_path):
    "[CA2] La segunda ejecución del día muestra lo guardado sin llamar al modelo"
    home = tmp_path / "home"
    _sembrar(home)
    c0, _, err0 = _ejecutar(
        ["briefing"], home, conectar=ServidorFalso(_tres()).conectar
    )
    assert c0 == 0, err0
    local, servidor = BackendFalso(), ServidorFalso(_tres())

    codigo, out, err = _ejecutar(
        ["briefing"], home, ahora=datetime(2027, 3, 1, 11, 30, tzinfo=timezone.utc),
        enrutador=_enrutador(local=local), conectar=servidor.conectar,
    )

    assert codigo == 0, err
    assert "Creado: 2027-03-01 09:00" in out, out
    assert "Entregas próximas" in out and "Correos no leídos" in out and "Ranking" in out, out
    assert local.llamadas == []
    assert servidor.conexiones == []


def test_ca3(tmp_path):
    "[CA3] Sin feed descargado el bloque de entregas pide zex entregas"
    home = tmp_path / "home"
    _config(home)
    descarga = Descarga(FIXTURE.read_bytes())

    codigo, out, err = _ejecutar(
        ["briefing"], home, descargar=descarga, conectar=ServidorFalso(_tres()).conectar,
        enrutador=_enrutador(local=BackendFalso(respuesta="Pide entregar la P3.")),
    )

    assert codigo == 0, err
    entregas, correos, ranking = _bloques(out)
    assert any("zex entregas" in l for l in entregas), out
    assert any("Pide entregar la P3." in l for l in correos), out
    assert ranking, out
    assert descarga.llamadas == []


def test_ca4(tmp_path):
    "[CA4] Un fallo del correo o de Ollama deja una línea de motivo y el resto sale"

    def caida(host, puerto=993, *a, **k):
        raise OSError("sin respuesta")

    casos = {
        "sin_correo": dict(correo=False, conectar=ServidorFalso().conectar, local=BackendFalso()),
        "imap": dict(correo=True, conectar=caida, local=BackendFalso()),
        "ollama": dict(
            correo=True,
            conectar=ServidorFalso(_tres()).conectar,
            local=BackendFalso(error=ConnectionError("ollama no responde")),
        ),
    }
    for nombre, c in casos.items():
        home = tmp_path / nombre
        _sembrar(home, correo=c["correo"])

        codigo, out, err = _ejecutar(
            ["briefing"], home, conectar=c["conectar"], enrutador=_enrutador(local=c["local"]),
        )

        assert codigo == 0, f"{nombre}: {err}"
        entregas, correos, ranking = _bloques(out)
        assert len(correos) == 1, f"{nombre}: {correos}"
        assert "Traceback" not in out + err
        assert any("Entrega P1" in l for l in entregas), f"{nombre}: {out}"
        assert any("Entrega P1" in l for l in ranking), f"{nombre}: {out}"


def test_ca5(tmp_path):
    "[CA5] Activar crea la entrada de arranque, desactivar la borra y una plataforma sin soporte avisa"
    from zex.nucleo.arranque import Linux, Windows

    casos = (
        ("linux", Linux(tmp_path / "cfg"), tmp_path / "cfg" / "autostart" / "zex-briefing.desktop"),
        ("windows", Windows(tmp_path / "Inicio"), tmp_path / "Inicio" / "zex-briefing.lnk"),
    )
    for plataforma, arranque, entrada in casos:
        home = tmp_path / ("home-" + plataforma)

        codigo, _, err = _ejecutar(["briefing", "--activar"], home, plataforma=plataforma, arranque=arranque)
        assert codigo == 0, f"{plataforma}: {err}"
        assert entrada.exists(), f"{plataforma}: falta {entrada}"

        codigo, _, err = _ejecutar(["briefing", "--desactivar"], home, plataforma=plataforma, arranque=arranque)
        assert codigo == 0, f"{plataforma}: {err}"
        assert not entrada.exists(), f"{plataforma}: sigue {entrada}"

    codigo, out, err = _ejecutar(["briefing", "--activar"], tmp_path / "home-darwin", plataforma="darwin")
    assert codigo == 0, err
    assert "arranque" in out and "no está disponible" in out, out
    assert "Traceback" not in err


def test_ca6(tmp_path):
    "[CA6] El briefing no usa la nube, no escribe fuera y crea solo su fichero con permisos 600"
    home = tmp_path / "home"
    _sembrar(home)
    antes = _ficheros(home)
    nube = BackendFalso(respuesta="desde nube")
    servidor = ServidorFalso(_tres())
    descarga = Descarga(FIXTURE.read_bytes())

    codigo, out, err = _ejecutar(
        ["briefing"], home, descargar=descarga, conectar=servidor.conectar,
        enrutador=_enrutador(nube=nube),
    )

    assert codigo == 0, err
    assert nube.llamadas == []
    assert descarga.llamadas == []
    escritura = {"STORE", "COPY", "APPEND", "EXPUNGE"}
    assert not escritura & {c[0] for c in servidor.comandos}, servidor.comandos
    nuevos = _ficheros(home) - antes
    assert nuevos == {_briefing(home)}, nuevos
    assert stat.S_IMODE(os.stat(_briefing(home)).st_mode) == 0o600


def test_ca7(tmp_path):
    "[CA7] En un día nuevo se genera otro briefing y el anterior se conserva"
    home = tmp_path / "home"
    _sembrar(home)
    ayer = datetime(2027, 2, 28, 9, 0, tzinfo=timezone.utc)
    c0, _, err0 = _ejecutar(["briefing"], home, ahora=ayer, conectar=ServidorFalso(_tres()).conectar)
    assert c0 == 0, err0
    previo = _briefing(home, "2027-02-28")
    assert previo.is_file()
    contenido = previo.read_bytes()
    local = BackendFalso(respuesta="Resumen de hoy.")

    codigo, out, err = _ejecutar(
        ["briefing"], home, enrutador=_enrutador(local=local),
        conectar=ServidorFalso(_tres()).conectar,
    )

    assert codigo == 0, err
    assert len(local.llamadas) >= 1
    hoy = _briefing(home)
    assert hoy.is_file()
    assert "Creado: 2027-03-01 09:00" in hoy.read_text(encoding="utf-8")
    assert previo.read_bytes() == contenido
