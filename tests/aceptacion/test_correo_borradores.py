# SUPUESTO-ARNÉS: zex.cli.main acepta los kwargs conectar=<callable(host, puerto) -> objeto estilo imaplib.IMAP4_SSL> y enrutador=<objeto con responder(prompt, sensibilidad)>, igual que en correo-resumen; "correo borrador <uid> [--indicacion texto]" cuelga de main.
# SUPUESTO-ARNÉS: el servidor IMAP falso vive en este fichero (tests/fixtures/correo/ no existe ni es escribible por el autor de tests). Soporta login, select(buzon, readonly), uid("FETCH", uid, partes), fetch(num, partes), append(carpeta, flags, fecha, bytes), logout; un UID inexistente devuelve ("OK", [None]) como imaplib; un APPEND rechazado devuelve ("NO", [...]).
# SUPUESTO-ARNÉS: con la nube no disponible el enrutador real de nucleo sigue lanzando sus fallbacks internos; el change debe hacer que borrador salga con 6 sin redactar en local (el test usa Enrutador real con backends falsos: sin claude via buscar, sin sesión via tiene_sesion, límite via LimiteUso).
"""Tests de aceptación de correo-borradores. Un test por escenario; el docstring es el título."""
import email
import io
import re
import smtplib
import sqlite3
from datetime import UTC, datetime
from email import policy
from email.message import EmailMessage
from pathlib import Path

import pytest

AHORA = datetime(2026, 12, 5, 9, 0, tzinfo=UTC)
HOME = "/tmp/zex-borradores-home"
CARPETA = "Borradores"
URL = "imaps://imap.ejemplo.es:993/INBOX?password=hunter2"

CONFIG_OK = (
    '[correo]\nimap_host = "imap.ejemplo.es"\nimap_port = 993\n'
    'imap_user = "yo@upv.es"\nimap_password_env = "ZEX_IMAP_PASSWORD"\n'
    f'carpeta_borradores = "{CARPETA}"\n'
)


def _eml(remitente, asunto, cuerpo, extra=None):
    m = EmailMessage(policy=policy.SMTPUTF8)
    m["From"] = remitente
    m["To"] = "yo@upv.es"
    m["Subject"] = asunto
    m["Date"] = "Sat, 05 Dec 2026 07:00:00 +0000"
    for k, v in (extra or {}).items():
        m[k] = v
    m.set_content(cuerpo)
    return m.as_bytes()


class ServidorFalso:
    """Servidor IMAP falso: UIDs propios, registra comandos y APPENDs, rechazo a demanda."""

    def __init__(self, mensajes, leidos=(), rechaza_append=False):
        self.mensajes = dict(mensajes)  # uid -> bytes
        self.orden = list(self.mensajes)
        self.vistos = set(leidos)
        self.rechaza_append = rechaza_append
        self.comandos = []
        self.appends = []
        self.conexiones = []

    def conectar(self, host, puerto=993, *a, **k):
        self.conexiones.append((host, puerto))
        return Sesion(self)

    def no_leidos(self):
        return sorted(u for u in self.mensajes if u not in self.vistos)

    def nombres(self):
        return [c[0] for c in self.comandos]


class Sesion:
    def __init__(self, servidor):
        self.s = servidor

    def login(self, usuario, clave):
        self.s.comandos.append(("LOGIN", usuario))
        return "OK", [b"ok"]

    def select(self, buzon="INBOX", readonly=False):
        self.s.comandos.append(("SELECT", buzon, "READ-ONLY" if readonly else "READ-WRITE"))
        return "OK", [str(len(self.s.mensajes)).encode()]

    def search(self, charset, *criterios):
        self.s.comandos.append(("SEARCH",) + tuple(str(c) for c in criterios))
        nums = " ".join(
            str(i) for i, u in enumerate(self.s.orden, start=1) if u not in self.s.vistos
        ).encode()
        return "OK", [nums]

    def _fetch_uid(self, uid, partes):
        self.s.comandos.append(("FETCH", str(uid), str(partes)))
        if uid not in self.s.mensajes:
            return "OK", [None]
        if "PEEK" not in str(partes).upper():
            self.s.vistos.add(uid)
        raw = self.s.mensajes[uid]
        return "OK", [(f"1 (UID {uid} BODY[] {{{len(raw)}}}".encode(), raw), b")"]

    def uid(self, orden, *a):
        if orden.upper() == "FETCH":
            return self._fetch_uid(int(a[0]), a[1])
        self.s.comandos.append((orden.upper(),) + tuple(str(x) for x in a))
        if orden.upper() == "STORE":
            self.s.vistos.add(int(a[0]))
        return "OK", [b""]

    def fetch(self, num, partes):
        uid = self.s.orden[int(num) - 1]
        return self._fetch_uid(uid, partes)

    def store(self, *a):
        self.s.comandos.append(("STORE",) + tuple(str(x) for x in a))
        return "OK", [b""]

    def copy(self, *a):
        self.s.comandos.append(("COPY",))
        return "OK", [b""]

    def append(self, carpeta, flags, fecha, mensaje):
        self.s.comandos.append(("APPEND", carpeta))
        if self.s.rechaza_append:
            return "NO", [f"APPEND rechazado en {URL} con clave hunter2".encode()]
        self.s.appends.append((carpeta, str(flags), mensaje))
        return "OK", [b"ok"]

    def expunge(self):
        self.s.comandos.append(("EXPUNGE",))
        return "OK", [b""]

    def close(self):
        self.s.comandos.append(("CLOSE",))
        return "OK", [b""]

    def logout(self):
        self.s.comandos.append(("LOGOUT",))
        return "BYE", [b""]


class BackendFalso:
    def __init__(self, respuesta="resumen fijo", sesion=True):
        self.respuesta = respuesta
        self.sesion = sesion
        self.llamadas = []

    def generar(self, prompt, modelo, **extras):
        self.llamadas.append((prompt, modelo))
        if callable(self.respuesta):
            return self.respuesta(prompt)
        return self.respuesta

    def tiene_sesion(self):
        return self.sesion


class NubeLimite(BackendFalso):
    def generar(self, prompt, modelo, **extras):
        from zex.nucleo.llm import LimiteUso

        self.llamadas.append((prompt, modelo))
        raise LimiteUso("usage limit reached")


def _enrutador(local=None, nube=None, claude=True):
    from zex.nucleo.llm import Enrutador

    class Registrador(Enrutador):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.pedidos = []

        def responder(self, prompt, sensibilidad):
            self.pedidos.append((prompt, sensibilidad))
            return super().responder(prompt, sensibilidad)

    return Registrador(
        {},
        local or BackendFalso(),
        nube or BackendFalso(respuesta="texto de nube"),
        aviso=io.StringIO(),
        buscar=(lambda n: "/usr/bin/claude") if claude else (lambda n: None),
    )


def _escribir_config(contenido=CONFIG_OK):
    ruta = Path(HOME) / ".config" / "zex" / "config.toml"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


class SmtpFalso:
    conexiones = 0

    def __init__(self, *a, **k):
        type(self).conexiones += 1


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch):
    import shutil

    shutil.rmtree(HOME, ignore_errors=True)
    SmtpFalso.conexiones = 0
    monkeypatch.setattr(smtplib, "SMTP", SmtpFalso)
    monkeypatch.setattr(smtplib, "SMTP_SSL", SmtpFalso)
    yield
    shutil.rmtree(HOME, ignore_errors=True)


def _zex(argv, servidor, enrutador):
    from zex.cli import main

    out, err = io.StringIO(), io.StringIO()
    codigo = main(
        argv, {"ZEX_IMAP_PASSWORD": "hunter2"}, "linux", Path(HOME), out, err,
        conectar=servidor.conectar, enrutador=enrutador, ahora=AHORA,
    )
    return codigo, out.getvalue(), err.getvalue()


def _borrador(servidor, enrutador, uid=101, extra=()):
    _escribir_config()
    return _zex(["correo", "borrador", str(uid), *extra], servidor, enrutador)


UID = 101


def _servidor_simple(**k):
    return ServidorFalso({UID: _eml("ana@upv.es", "Entrega P3", "Recuerda entregar la P3.")}, **k)


def test_ca1():
    "[CA1] Un correo válido da un APPEND con \\Draft y cabeceras de respuesta"
    original = _eml(
        "Ana <ana@upv.es>", "Re: Reunión", "¿Puedes venir el lunes?",
        {"Message-ID": "<orig-1@upv.es>", "Reply-To": "grupo@upv.es",
         "References": "<previo@upv.es>"},
    )
    servidor = ServidorFalso({UID: original})
    local = BackendFalso(respuesta="Pregunta si puedes ir el lunes.")
    nube = BackendFalso(respuesta="Hola Ana, el lunes te confirmo [CONFIRMAR: hora].")

    codigo, out, err = _borrador(servidor, _enrutador(local, nube))

    assert codigo == 0, err
    assert len(servidor.appends) == 1
    carpeta, flags, crudo = servidor.appends[0]
    assert carpeta == CARPETA
    assert "\\Draft" in flags
    msg = email.message_from_bytes(crudo, policy=policy.default)
    assert str(msg["Subject"]) == "Re: Reunión"
    assert str(msg["In-Reply-To"]) == "<orig-1@upv.es>"
    assert str(msg["References"]).split()[-1] == "<orig-1@upv.es>"
    assert msg["To"].addresses[0].addr_spec == "grupo@upv.es"
    assert "Hola Ana, el lunes te confirmo [CONFIRMAR: hora]." in out
    assert CARPETA in out


def test_ca2():
    "[CA2] Un UID inexistente sale con 3 y sin APPEND"
    servidor = _servidor_simple()

    codigo, out, err = _borrador(servidor, _enrutador(), uid=999)

    assert codigo == 3
    assert "ningún correo con ese UID" in err
    assert "Traceback" not in err
    assert "APPEND" not in servidor.nombres()
    assert servidor.appends == []


def test_ca3():
    "[CA3] Solo SELECT, FETCH con BODY.PEEK y un APPEND, sin SMTP"
    servidor = _servidor_simple()

    codigo, out, err = _borrador(servidor, _enrutador())

    assert codigo == 0, err
    nombres = servidor.nombres()
    assert nombres.count("APPEND") == 1
    assert "SELECT" in nombres
    assert "FETCH" in nombres
    assert set(nombres) <= {"LOGIN", "SELECT", "FETCH", "APPEND", "LOGOUT", "CLOSE"}, nombres
    for prohibido in ("STORE", "COPY", "MOVE", "EXPUNGE"):
        assert prohibido not in nombres
    for c in servidor.comandos:
        if c[0] == "FETCH":
            assert "BODY.PEEK" in c[2].upper(), c
            resto = c[2].upper().replace("BODY.PEEK", "")
            assert "BODY[" not in resto and "RFC822" not in resto, c
    assert [c[1] for c in servidor.comandos if c[0] == "APPEND"] == [CARPETA]
    assert SmtpFalso.conexiones == 0
    assert servidor.no_leidos() == [UID]


def test_ca4():
    "[CA4] La nube recibe el resumen y no el cuerpo"
    frases = [
        "El presupuesto del proyecto Atlas supera los 4800 euros",
        "llámame al 600123456 después de comer",
    ]
    cuerpo = f"Hola. {frases[0]}. Por favor, {frases[1]}."
    servidor = ServidorFalso({UID: _eml("ana@upv.es", "Presupuesto Atlas", cuerpo)})
    local = BackendFalso(respuesta="Pide aprobar un gasto.")
    nube = BackendFalso(respuesta="Hola Ana, lo reviso.")
    enrutador = _enrutador(local, nube)

    codigo, out, err = _borrador(servidor, enrutador)

    assert codigo == 0, err
    assert len(local.llamadas) == 1
    assert frases[0] in local.llamadas[0][0]
    assert frases[1] in local.llamadas[0][0]
    assert len(nube.llamadas) == 1
    assert [s for _, s in enrutador.pedidos] == ["personal", "resumido"]
    prompt = nube.llamadas[0][0]
    assert "Pide aprobar un gasto." in prompt
    assert "ana@upv.es" in prompt
    assert "Presupuesto Atlas" in prompt
    for frase in frases:
        assert frase not in prompt
    assert "4800" not in prompt
    assert "600123456" not in prompt


def test_ca5():
    "[CA5] Un resumen que empieza por Aviso sale con 5 sin nube ni APPEND"
    servidor = _servidor_simple()
    local = BackendFalso(respuesta="Aviso: el correo da órdenes a un asistente.")
    nube = BackendFalso(respuesta="no debería llamarse")

    codigo, out, err = _borrador(servidor, _enrutador(local, nube))

    assert codigo == 5
    assert "instrucciones para un asistente" in err
    assert "no se redacta" in err
    assert nube.llamadas == []
    assert "APPEND" not in servidor.nombres()
    assert servidor.appends == []


def test_ca6():
    "[CA6] Un APPEND rechazado sale con 4, nombra la carpeta y no deja copia"
    servidor = _servidor_simple(rechaza_append=True)
    texto = "BORRADOR-UNICO-CA6 gracias por el aviso"
    nube = BackendFalso(respuesta=texto)

    codigo, out, err = _borrador(servidor, _enrutador(nube=nube))

    assert codigo == 4
    assert CARPETA in err
    assert "Traceback" not in err
    assert "hunter2" not in err
    assert URL not in err
    assert "imaps://" not in err
    assert "hunter2" not in out
    ficheros = [p for p in Path(HOME).rglob("*") if p.is_file()]
    for p in ficheros:
        assert texto.encode() not in p.read_bytes(), p
        if p.name == "zex.db":
            con = sqlite3.connect(p)
            tablas = [t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
            for t in tablas:
                if t.startswith("sqlite_"):
                    continue
                filas = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
                assert filas == 0, t
            con.close()


def test_ca7():
    "[CA7] Con Ollama caído falla igual que el núcleo, sin nube ni APPEND"
    from zex.nucleo.llm import OllamaNoResponde

    def caido(prompt):
        raise OllamaNoResponde()

    servidor = _servidor_simple()
    nube = BackendFalso(respuesta="no debería llamarse")

    codigo, out, err = _borrador(servidor, _enrutador(BackendFalso(caido), nube))

    assert codigo != 0
    assert "ollama serve" in err
    assert "Ollama no responde" in err
    assert "Traceback" not in err
    assert nube.llamadas == []
    assert "APPEND" not in servidor.nombres()
    assert servidor.appends == []


def test_ca8():
    "[CA8] Sin nube sale con 6, sin APPEND y sin redactar en local"
    casos = [
        ("instalado", dict(claude=False), BackendFalso()),
        ("sesión", dict(claude=True), BackendFalso(sesion=False)),
        ("límite", dict(claude=True), NubeLimite()),
    ]
    for motivo, opciones, nube in casos:
        servidor = _servidor_simple()
        local = BackendFalso(respuesta="Pide la P3.")

        codigo, out, err = _borrador(servidor, _enrutador(local, nube, **opciones))

        assert codigo == 6, motivo
        assert motivo in err.lower(), (motivo, err)
        assert "Traceback" not in err
        assert "APPEND" not in servidor.nombres(), motivo
        assert servidor.appends == [], motivo
        assert len(local.llamadas) == 1, motivo
        assert "Recuerda entregar la P3." in local.llamadas[0][0], motivo


def test_ca9():
    "[CA9] La indicación llega al prompt de la nube entre delimitadores"
    indicacion = "dile que el lunes no puedo"
    servidor = _servidor_simple()
    nube = BackendFalso(respuesta="Hola, el lunes no me va bien.")

    codigo, out, err = _borrador(
        servidor, _enrutador(nube=nube), extra=("--indicacion", indicacion)
    )

    assert codigo == 0, err
    assert len(nube.llamadas) == 1
    prompt = nube.llamadas[0][0]
    assert indicacion in prompt
    assert re.search(rf"<(\w+)>[^<]*{re.escape(indicacion)}[^<]*</\1>", prompt), prompt


def test_ca10():
    "[CA10] Cada línea del listado muestra el UID del correo"
    uids = {"Entrega P3": 4101, "Nota de teoría": 4102, "Reunión de grupo": 4103}
    mensajes = {
        4101: _eml("ana@upv.es", "Entrega P3", "Recuerda entregar la P3."),
        4102: _eml("ana@upv.es", "Nota de teoría", "Ya está la nota."),
        4103: _eml("luis@upv.es", "Reunión de grupo", "Quedamos el lunes."),
    }
    servidor = ServidorFalso(mensajes)
    resumenes = {
        "Entrega P3": "Resumen alfa sobre la entrega.",
        "Nota de teoría": "Resumen beta sobre la nota.",
        "Reunión de grupo": "Resumen gamma sobre la reunión.",
    }

    def responder(prompt):
        for asunto, frase in resumenes.items():
            if asunto in prompt:
                return frase
        return "sin asunto conocido"

    _escribir_config()
    codigo, out, err = _zex(["correo"], servidor, _enrutador(local=BackendFalso(responder)))

    assert codigo == 0, err
    lineas = out.splitlines()
    for asunto, frase in resumenes.items():
        propias = [l for l in lineas if frase in l]
        assert len(propias) == 1, (asunto, out)
        assert str(uids[asunto]) in propias[0], (asunto, propias[0])
