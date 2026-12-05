# SUPUESTO-ARNÉS: BackendOllama(url) es el constructor; hace POST con urllib.request.urlopen y el cuerpo JSON lleva "model" y "options" (igual que en test_nucleo_llm_hibrido).
"""Tests de aceptación de nucleo-modelo-local. Un test por escenario; el docstring es el título."""
import io
import json
import tomllib


class _Respuesta:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return json.dumps({"response": "hola", "message": {"content": "hola"}}).encode()


class _Nube:
    def generar(self, prompt, modelo):
        raise AssertionError("no debe llamarse a la nube")

    def tiene_sesion(self):
        return False


def _llamar_local(monkeypatch, config):
    import urllib.request

    from zex.nucleo.llm import BackendOllama, Enrutador

    peticiones = []

    def falso_urlopen(req, *a, **k):
        peticiones.append(req)
        return _Respuesta()

    monkeypatch.setattr(urllib.request, "urlopen", falso_urlopen)
    e = Enrutador(config, BackendOllama("http://localhost:11434"), _Nube(),
                  aviso=io.StringIO(), buscar=lambda n: None)
    e.responder("hola", "personal")
    assert len(peticiones) == 1
    return json.loads(peticiones[0].data)


def test_ca1(tmp_path, monkeypatch):
    "[CA1] Sin modelo_local en la configuración se pide qwen2.5:3b"
    from zex.nucleo.config import cargar_config

    fichero = tmp_path / "config.toml"
    fichero.write_text('[llm]\nmodelo_nube = "haiku"\n', encoding="utf-8")
    config = cargar_config(fichero)

    cuerpo = _llamar_local(monkeypatch, config)

    assert cuerpo["model"] == "qwen2.5:3b"
    assert cuerpo["model"] != "llama3.2:3b"


def test_ca2(tmp_path):
    "[CA2] zex config crea el fichero con qwen2.5:3b"
    from zex.cli import main

    home = tmp_path / "home"
    home.mkdir()
    fichero = home / ".config" / "zex" / "config.toml"
    out, err = io.StringIO(), io.StringIO()

    codigo = main(["config"], {}, "linux", home, out, err)

    assert codigo == 0
    assert fichero.exists()
    texto = fichero.read_text(encoding="utf-8")
    assert 'modelo_local = "qwen2.5:3b"' in texto
    valores = tomllib.loads(texto)
    assert valores["llm"]["modelo_local"] == "qwen2.5:3b"


def test_ca3(monkeypatch):
    "[CA3] Toda llamada local lleva temperatura 0 y semilla 42"
    cuerpo = _llamar_local(monkeypatch, {})

    assert cuerpo["options"]["temperature"] == 0
    assert cuerpo["options"]["seed"] == 42


def test_ca4(tmp_path, monkeypatch):
    "[CA4] Un modelo_local explícito manda sobre el valor por defecto"
    from zex.nucleo.config import cargar_config

    fichero = tmp_path / "config.toml"
    fichero.write_text('[llm]\nmodelo_local = "otro-modelo"\n', encoding="utf-8")
    config = cargar_config(fichero)

    cuerpo = _llamar_local(monkeypatch, config)

    assert cuerpo["model"] == "otro-modelo"
    assert cuerpo["model"] != "qwen2.5:3b"
