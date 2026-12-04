"""Tests de aceptación de uni-privacidad-url. Un test por escenario; el docstring es el título."""
import email.message
import io
import urllib.error
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from zex.cli import main

URL = "https://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics"
UTC = ZoneInfo("UTC")
AHORA1 = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
AHORA2 = datetime(2027, 3, 2, 9, 0, tzinfo=timezone.utc)


class Descarga:
    """Doble de descargar(url, timeout): registra cada llamada; respuestas por URL."""

    def __init__(self, respuestas=None, datos=None, error=None):
        self.respuestas = respuestas or {}
        self.datos = datos
        self.error = error
        self.llamadas = []

    def __call__(self, url, timeout):
        self.llamadas.append(url)
        if url in self.respuestas:
            r = self.respuestas[url]
        elif self.error is not None:
            r = self.error
        else:
            r = self.datos
        if isinstance(r, BaseException):
            raise r
        return r

    @property
    def urls(self):
        return list(self.llamadas)


def _ejecutar(argv, home, descargar=None, ahora=AHORA1):
    out, err = io.StringIO(), io.StringIO()
    kw = {}
    if descargar is not None:
        kw = {"descargar": descargar, "ahora": ahora, "zona": UTC}
    try:
        codigo = main(argv, {}, "linux", home, out, err, **kw)
    except SystemExit as e:
        pytest.fail(f"main salió con SystemExit({e.code})\nstderr: {err.getvalue()}")
    except Exception as e:  # noqa: BLE001
        pytest.fail(f"main lanzó {type(e).__name__}: {e}\nstderr: {err.getvalue()}")
    return codigo, out.getvalue(), err.getvalue()


def _escribir_config(home, texto):
    fichero = home / ".config" / "zex" / "config.toml"
    fichero.parent.mkdir(parents=True, exist_ok=True)
    fichero.write_text(texto, encoding="utf-8")


def _config_url(home, url=URL):
    _escribir_config(home, f'[poliformat]\nical_url = "{url}"\n')


def _evento(uid, dtstart, titulo, asignatura):
    return [
        "BEGIN:VEVENT",
        f"UID:{uid}",
        "DTSTAMP:20270101T000000Z",
        dtstart,
        f"SUMMARY:{titulo}",
        f"CATEGORIES:{asignatura}",
        "END:VEVENT",
    ]


def _ical(*eventos):
    lineas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Pruebas//Zex//ES"]
    for ev in eventos:
        lineas.extend(ev)
    lineas.append("END:VCALENDAR")
    return ("\r\n".join(lineas) + "\r\n").encode("utf-8")


def _feed_dos():
    return _ical(
        _evento("a@x", "DTSTART:20270304T100000Z", "Entrega P1", "Redes"),
        _evento("b@x", "DTSTART:20270306T100000Z", "Entrega P2", "Bases de Datos"),
    )


def _redireccion(url, codigo, destino):
    cab = email.message.Message()
    cab["Location"] = destino
    return urllib.error.HTTPError(url, codigo, "Redirect", cab, None)


def _lineas_aviso(err):
    return [l for l in err.splitlines() if l.startswith("AVISO")]


def test_ca1(tmp_path):
    "[CA1] Una URL con token sale solo con esquema y dominio"
    home = tmp_path / "home"
    _escribir_config(
        home,
        '[poliformat]\n'
        'ical_url = "https://poliformat.upv.es/access/calendar/opaq/tok-SECRETO-123/main.ics?k=v"\n'
        '\n[otros]\n'
        'feed_url = "HTTPS://Feeds.Ejemplo.es:8443/u/tok-OTRO-9"\n',
    )

    codigo, out, err = _ejecutar(["config"], home)

    lineas = out.splitlines()
    assert "poliformat.ical_url = https://poliformat.upv.es/****" in lineas, out
    assert "otros.feed_url = https://feeds.ejemplo.es/****" in lineas, out
    for prohibido in ("tok-SECRETO-123", "/access/calendar", "opaq", "main.ics", "k=v", "tok-OTRO-9", "8443"):
        assert prohibido not in out, f"{prohibido} en stdout:\n{out}"
        assert prohibido not in err, f"{prohibido} en stderr:\n{err}"
    assert _lineas_aviso(err) == []
    assert codigo == 0, err


def test_ca2(tmp_path):
    "[CA2] Una URL vacía sale como cadena vacía"
    home = tmp_path / "home"
    _escribir_config(home, '[poliformat]\nical_url = ""\n')

    codigo, out, err = _ejecutar(["config"], home)

    assert 'poliformat.ical_url = ""' in out.splitlines(), out
    assert _lineas_aviso(err) == []
    assert codigo == 0, err


def test_ca3(tmp_path):
    "[CA3] Una redirección a http no se sigue y cuenta como fallo de descarga"
    home = tmp_path / "con_almacen"
    _config_url(home)
    c1, out1, err1 = _ejecutar(["entregas"], home, Descarga(datos=_feed_dos()), AHORA1)
    assert c1 == 0, err1
    assert len(out1.splitlines()) == 2, out1

    destino = "http://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics"
    d2 = Descarga(error=_redireccion(URL, 302, destino))
    c2, out2, err2 = _ejecutar(["entregas"], home, d2, AHORA2)

    home_sin = tmp_path / "sin_almacen"
    _config_url(home_sin)
    d3 = Descarga(error=_redireccion(URL, 302, destino))
    c3, out3, err3 = _ejecutar(["entregas"], home_sin, d3, AHORA2)

    for d in (d2, d3):
        assert not [u for u in d.urls if u.startswith("http://")], d.urls
    for err in (err2, err3):
        assert "conexión sin cifrar" in err, err
        assert "Traceback" not in err
        assert "tok-SECRETO-123" not in err
    assert err2.startswith("AVISO"), err2
    assert out2 == out1
    assert c2 == 0
    assert err3.startswith("ERROR"), err3
    assert c3 == 4


def test_ca4(tmp_path):
    "[CA4] Una redirección a https del mismo dominio se sigue"
    home = tmp_path / "home"
    _config_url(home)
    nuevo = "https://poliformat.ejemplo.es/calendario/nuevo.ics"
    d = Descarga(
        respuestas={URL: _redireccion(URL, 301, nuevo), nuevo: _feed_dos()},
    )

    codigo, out, err = _ejecutar(["entregas"], home, d, AHORA1)

    assert d.urls == [URL, nuevo], d.urls
    assert len(out.splitlines()) == 2, out
    assert not [l for l in err.splitlines() if l.startswith(("AVISO", "ERROR"))], err
    assert codigo == 0, err


def test_ca5(tmp_path):
    "[CA5] Una redirección a otro dominio no se sigue y solo se muestra ese dominio"
    home = tmp_path / "home"
    _config_url(home)
    c1, out1, err1 = _ejecutar(["entregas"], home, Descarga(datos=_feed_dos()), AHORA1)
    assert c1 == 0, err1

    destino = "https://otro.ejemplo.net/robar/tok-SECRETO-123/main.ics"
    d2 = Descarga(error=_redireccion(URL, 302, destino))
    c2, out2, err2 = _ejecutar(["entregas"], home, d2, AHORA2)

    assert d2.urls == [URL], d2.urls
    assert err2.startswith("AVISO"), err2
    assert "otro dominio" in err2
    assert "otro.ejemplo.net" in err2
    for prohibido in ("Traceback", "/robar", "tok-SECRETO-123"):
        assert prohibido not in err2, err2
    assert out2 == out1
    assert c2 == 0


def test_ca6(tmp_path):
    "[CA6] Más de 3 redirecciones se cortan"
    base = "https://poliformat.ejemplo.es/r/"

    def respuestas(n_final=None, feed=None):
        r = {}
        for n in range(0, 10):
            r[f"{base}{n}"] = _redireccion(f"{base}{n}", 302, f"{base}{n + 1}")
        if n_final is not None:
            r[f"{base}{n_final}"] = feed
        return r

    home1 = tmp_path / "corta"
    _config_url(home1, f"{base}0")
    d1 = Descarga(respuestas=respuestas())
    c1, out1, err1 = _ejecutar(["entregas"], home1, d1, AHORA1)

    feed = _ical(_evento("c@x", "DTSTART:20270304T100000Z", "Entrega P1", "Redes"))
    home2 = tmp_path / "justa"
    _config_url(home2, f"{base}0")
    d2 = Descarga(respuestas=respuestas(3, feed))
    c2, out2, err2 = _ejecutar(["entregas"], home2, d2, AHORA1)

    assert d1.urls == [f"{base}{n}" for n in range(4)], d1.urls
    assert err1.startswith("ERROR"), err1
    assert "más de 3 redirecciones" in err1
    assert "Traceback" not in err1
    assert c1 == 4
    assert d2.urls == [f"{base}{n}" for n in range(4)], d2.urls
    assert len(out2.splitlines()) == 1, out2
    assert "Entrega P1" in out2
    assert c2 == 0, err2
