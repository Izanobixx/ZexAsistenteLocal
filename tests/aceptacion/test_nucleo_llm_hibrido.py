# SUPUESTO-ARNÉS: BackendClaude (y su doble) expone tiene_sesion() -> bool, que el Enrutador consulta tras buscar("claude").
# SUPUESTO-ARNÉS: zex.cli.main acepta el kwarg enrutador=<Enrutador> para inyectarlo en "zex llm".
# SUPUESTO-ARNÉS: zex.nucleo.llm.detectar_claude(buscar) -> str | None devuelve la ruta de claude o claude.cmd.
# SUPUESTO-ARNÉS: BackendOllama(url) es el constructor; hace POST con urllib.request.urlopen y el cuerpo JSON lleva "model".
# SUPUESTO-ARNÉS: OllamaNoResponde() sin argumentos tiene un mensaje por defecto que incluye "ollama serve".
"""Tests de aceptación de nucleo-llm-hibrido. Un test por escenario; el docstring es el título."""
import io
import json
import socket
import subprocess

import pytest


class Intentos:
    def __init__(self):
        self.lista = []


@pytest.fixture(autouse=True)
def intentos(monkeypatch):
    registro = Intentos()

    def bloquear_connect(self, *a, **k):
        registro.lista.append(("connect", a))
        raise AssertionError("intento de conexión de red real")

    def bloquear_popen(*a, **k):
        registro.lista.append(("popen", a))
        raise AssertionError("intento de lanzar un proceso real")

    monkeypatch.setattr(socket.socket, "connect", bloquear_connect)
    monkeypatch.setattr(subprocess, "Popen", bloquear_popen)
    return registro


class BackendFalso:
    def __init__(self, respuesta="respuesta", error=None, sesion=True):
        self.respuesta = respuesta
        self.error = error
        self.sesion = sesion
        self.llamadas = []

    def generar(self, prompt, modelo):
        self.llamadas.append((prompt, modelo))
        if self.error is not None:
            raise self.error
        return self.respuesta

    def tiene_sesion(self):
        return self.sesion


def _con_claude(nombre):
    return "/usr/bin/claude" if nombre == "claude" else None


def _sin_claude(nombre):
    return None


def test_ca1():
    "[CA1] Una llamada personal va a local aunque la nube esté disponible"
    from zex.nucleo.llm import Enrutador

    local = BackendFalso(respuesta="desde local")
    nube = BackendFalso(respuesta="desde nube")
    avisos = io.StringIO()
    e = Enrutador({}, local, nube, aviso=avisos, buscar=_con_claude)

    r = e.responder("mi nota privada", "personal")

    assert r == "desde local"
    assert len(local.llamadas) == 1
    assert local.llamadas[0][0] == "mi nota privada"
    assert len(nube.llamadas) == 0


def test_ca5():
    "[CA5] Personal con Ollama caído falla con instrucciones"
    from zex.cli import main
    from zex.nucleo.llm import Enrutador, OllamaNoResponde

    local = BackendFalso(error=OllamaNoResponde())
    nube = BackendFalso()
    e = Enrutador({}, local, nube, aviso=io.StringIO(), buscar=_con_claude)
    out, err = io.StringIO(), io.StringIO()

    codigo = main(
        ["llm", "mi nota privada", "--contenido", "personal"],
        {}, "linux", __import__("pathlib").Path("/tmp/zex-ca5-home"), out, err,
        enrutador=e,
    )

    assert codigo != 0
    assert "ollama serve" in err.getvalue()
    assert "Traceback" not in err.getvalue()
    assert len(nube.llamadas) == 0


def test_ca2():
    "[CA2] Una llamada resumida va a la nube con el modelo por defecto"
    from zex.nucleo.llm import Enrutador

    local = BackendFalso(respuesta="desde local")
    nube = BackendFalso(respuesta="desde nube")
    e = Enrutador({}, local, nube, aviso=io.StringIO(), buscar=_con_claude)

    r = e.responder("resume esto", "resumido")

    assert r == "desde nube"
    assert nube.llamadas == [("resume esto", "haiku")]
    assert len(local.llamadas) == 0


def test_ca3():
    "[CA3] Sin claude responde local y el aviso sale una vez"
    from zex.nucleo.llm import Enrutador

    local = BackendFalso(respuesta="desde local")
    nube = BackendFalso(respuesta="desde nube")
    avisos = io.StringIO()
    e = Enrutador({}, local, nube, aviso=avisos, buscar=_sin_claude)

    r1 = e.responder("primero", "resumido")
    r2 = e.responder("segundo", "resumido")

    assert r1 == "desde local"
    assert r2 == "desde local"
    assert [p for p, _ in local.llamadas] == ["primero", "segundo"]
    assert len(nube.llamadas) == 0
    lineas = [x for x in avisos.getvalue().splitlines() if x.strip()]
    assert len(lineas) == 1, avisos.getvalue()
    assert "claude" in lineas[0].lower()


def test_ca4():
    "[CA4] Límite de uso de la nube cae a local con aviso"
    from zex.nucleo.llm import Enrutador, LimiteUso

    local = BackendFalso(respuesta="desde local")
    nube = BackendFalso(error=LimiteUso("usage limit"))
    avisos = io.StringIO()
    e = Enrutador({}, local, nube, aviso=avisos, buscar=_con_claude)

    r = e.responder("resume esto", "resumido")

    assert r == "desde local"
    assert len(local.llamadas) == 1
    assert "límite de uso" in avisos.getvalue().lower()


def test_ca6(tmp_path, monkeypatch):
    "[CA6] El modelo local sale de la configuración"
    import urllib.request

    from zex.nucleo.config import cargar_config
    from zex.nucleo.llm import BackendOllama, Enrutador

    fichero = tmp_path / "config.toml"
    fichero.write_text('[llm]\nmodelo_local = "otro-modelo"\n', encoding="utf-8")
    config = cargar_config(fichero)

    peticiones = []

    class Respuesta:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps({"response": "hola", "message": {"content": "hola"}}).encode()

    def falso_urlopen(req, *a, **k):
        peticiones.append(req)
        return Respuesta()

    monkeypatch.setattr(urllib.request, "urlopen", falso_urlopen)
    e = Enrutador(config, BackendOllama("http://localhost:11434"), BackendFalso(),
                  aviso=io.StringIO(), buscar=_sin_claude)

    e.responder("hola", "personal")

    assert len(peticiones) == 1
    cuerpo = json.loads(peticiones[0].data)
    assert cuerpo["model"] == "otro-modelo"
    assert "llama3.2:3b" not in peticiones[0].data.decode()


def test_ca8():
    "[CA8] claude.cmd se detecta como claude"
    from zex.nucleo.llm import detectar_claude

    ruta = "C:\\Users\\a\\AppData\\Roaming\\npm\\claude.cmd"

    def buscar(nombre):
        return ruta if nombre == "claude.cmd" else None

    r = detectar_claude(buscar)

    assert r is not None
    assert r == ruta


def test_ca7(intentos):
    "[CA7] La suite no llama a ningún backend real"
    from zex.nucleo.llm import Enrutador

    local = BackendFalso(respuesta="desde local")
    nube = BackendFalso(respuesta="desde nube")
    e = Enrutador({}, local, nube, aviso=io.StringIO(), buscar=_con_claude)

    assert e.responder("a", "personal") == "desde local"
    assert e.responder("b", "resumido") == "desde nube"

    assert intentos.lista == []
    # el bloqueo está activo: un intento real quedaría registrado y fallaría
    with pytest.raises(AssertionError):
        subprocess.Popen(["claude", "--version"])
    assert [t for t, _ in intentos.lista] == ["popen"]
