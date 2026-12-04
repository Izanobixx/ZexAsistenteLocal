"""Tests de aceptación de uni-entregas-ical. Un test por escenario; el docstring es el título."""
import email.message
import io
import sqlite3
import urllib.error
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from zex.cli import main

URL = "https://poliformat.ejemplo.es/access/calendar/opaq/tok-abc/main.ics"
HTML = b"<!DOCTYPE html><html><head><title>Login</title></head><body>Acceso</body></html>"
UTC = ZoneInfo("UTC")


class Descarga:
    """Doble de descargar(url, timeout): registra cada llamada y devuelve o lanza."""

    def __init__(self, datos=None, error=None):
        self.datos = datos
        self.error = error
        self.llamadas = []

    def __call__(self, url, timeout):
        self.llamadas.append((url, timeout))
        if self.error is not None:
            raise self.error
        return self.datos


def _ejecutar(argv, home, descargar, ahora, zona, entorno=None):
    out, err = io.StringIO(), io.StringIO()
    try:
        codigo = main(
            argv,
            dict(entorno or {}),
            "linux",
            home,
            out,
            err,
            descargar=descargar,
            ahora=ahora,
            zona=zona,
        )
    except SystemExit as e:
        pytest.fail(f"main salió con SystemExit({e.code})\nstderr: {err.getvalue()}")
    except Exception as e:  # noqa: BLE001
        pytest.fail(f"main lanzó {type(e).__name__}: {e}\nstderr: {err.getvalue()}")
    return codigo, out.getvalue(), err.getvalue()


def _ruta_config(home):
    return home / ".config" / "zex" / "config.toml"


def _escribir_config(home, texto):
    fichero = _ruta_config(home)
    fichero.parent.mkdir(parents=True, exist_ok=True)
    fichero.write_text(texto, encoding="utf-8")
    return fichero


def _config_url(home, url=URL):
    return _escribir_config(home, f'[poliformat]\nical_url = "{url}"\n')


def _db(home):
    return home / ".local" / "share" / "zex" / "zex.db"


def _evento(uid, dtstart, titulo=None, asignatura=None):
    lineas = ["BEGIN:VEVENT", f"UID:{uid}", "DTSTAMP:20270101T000000Z", dtstart]
    if titulo is not None:
        lineas.append(f"SUMMARY:{titulo}")
    if asignatura is not None:
        lineas.append(f"CATEGORIES:{asignatura}")
    lineas.append("END:VEVENT")
    return lineas


def _ical(*eventos):
    lineas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Pruebas//Zex//ES"]
    for ev in eventos:
        lineas.extend(ev)
    lineas.append("END:VCALENDAR")
    return ("\r\n".join(lineas) + "\r\n").encode("utf-8")


def _http_error(url, codigo):
    return urllib.error.HTTPError(url, codigo, "Error", email.message.Message(), None)


def _tablas(home):
    con = sqlite3.connect(_db(home))
    try:
        entregas = con.execute("SELECT * FROM entregas ORDER BY 1, 2, 3, 4, 5").fetchall()
        estado = con.execute("SELECT * FROM estado ORDER BY 1, 2").fetchall()
    finally:
        con.close()
    return entregas, estado


def test_ca1(tmp_path):
    "[CA1] Sin ical_url se explica qué rellenar y no se descarga nada"
    ahora = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    home_vacia = tmp_path / "vacia"
    ruta_vacia = _escribir_config(home_vacia, '[poliformat]\nical_url = ""\n')
    home_sin = tmp_path / "sin_clave"
    ruta_sin = _escribir_config(home_sin, '[poliformat]\n\n[correo]\nimap_host = "h"\n')
    descarga = Descarga(datos=_ical())

    c1, out1, err1 = _ejecutar(["entregas"], home_vacia, descarga, ahora, UTC)
    c2, out2, err2 = _ejecutar(["entregas"], home_sin, descarga, ahora, UTC)

    for codigo, err, ruta in ((c1, err1, ruta_vacia), (c2, err2, ruta_sin)):
        assert "poliformat.ical_url" in err, err
        assert str(ruta) in err, f"falta la ruta {ruta} en stderr:\n{err}"
        assert "Traceback" not in err
        assert codigo == 2, err
    assert descarga.llamadas == [], f"se llamó a la descarga: {descarga.llamadas}"


def test_ca2(tmp_path):
    "[CA2] Una URL que no es https da error sin descargar"
    ahora = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    home = tmp_path / "home"
    _config_url(home, "http://poliformat.ejemplo.es/calendario.ics")
    descarga = Descarga(datos=_ical())

    codigo, out, err = _ejecutar(["entregas"], home, descarga, ahora, UTC)

    assert "https" in err, err
    assert "poliformat.ical_url" in err, err
    assert "Traceback" not in err
    assert codigo == 2, err
    assert descarga.llamadas == [], f"se llamó a la descarga: {descarga.llamadas}"


def test_ca3(tmp_path):
    "[CA3] Solo salen las entregas del horizonte, ordenadas por fecha"
    ahora = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    home = tmp_path / "home"

    # Almacén de versión 1 creado por zex config, con una tabla de prueba.
    c0, _, err0 = _ejecutar(["config"], home, Descarga(datos=_ical()), ahora, UTC)
    assert c0 == 0, err0
    con = sqlite3.connect(_db(home))
    con.execute("CREATE TABLE prueba (texto TEXT)")
    con.execute("INSERT INTO prueba (texto) VALUES ('fila de prueba')")
    con.commit()
    assert con.execute("SELECT version FROM schema_version").fetchall() == [(1,)]
    con.close()

    _config_url(home)
    feed = _ical(
        _evento("pasada@x", "DTSTART:20270226T100000Z", "Practica 0", "Algoritmia"),
        _evento("diez@x", "DTSTART:20270311T100000Z", "Entrega P2", "Redes"),
        _evento("dos@x", "DTSTART:20270303T100000Z", "Entrega P1", "Bases de Datos"),
        _evento("veinte@x", "DTSTART:20270321T100000Z", "Memoria TFG", "Proyecto"),
    )
    descarga = Descarga(datos=feed)

    c1, out1, err1 = _ejecutar(["entregas"], home, descarga, ahora, UTC)
    c2, out2, err2 = _ejecutar(["entregas", "--dias", "30"], home, descarga, ahora, UTC)

    assert out1.splitlines() == [
        "2027-03-03 10:00 | Bases de Datos | Entrega P1",
        "2027-03-11 10:00 | Redes | Entrega P2",
    ], out1
    assert out2.splitlines() == [
        "2027-03-03 10:00 | Bases de Datos | Entrega P1",
        "2027-03-11 10:00 | Redes | Entrega P2",
        "2027-03-21 10:00 | Proyecto | Memoria TFG",
    ], out2
    for out in (out1, out2):
        assert "Practica 0" not in out, out
    assert c1 == 0, err1
    assert c2 == 0, err2

    con = sqlite3.connect(_db(home))
    try:
        assert con.execute("SELECT version FROM schema_version").fetchall() == [(2,)]
        tablas = {
            fila[0]
            for fila in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        assert "entregas" in tablas, f"tablas en zex.db: {sorted(tablas)}"
        assert con.execute("SELECT texto FROM prueba").fetchall() == [("fila de prueba",)]
    finally:
        con.close()


def test_ca4(tmp_path):
    "[CA4] Un evento con TZID se convierte a la zona local y uno de día completo sale sin hora"
    ahora = datetime(2027, 3, 1, 12, 0, tzinfo=timezone.utc)
    home = tmp_path / "home"
    _config_url(home)
    feed = _ical(
        _evento("completo@x", "DTSTART;VALUE=DATE:20270308", "Examen parcial", "Fisica"),
        _evento(
            "madrid@x", "DTSTART;TZID=Europe/Madrid:20270305T235500", "Entrega P3", "Redes"
        ),
    )

    codigo, out, err = _ejecutar(
        ["entregas"], home, Descarga(datos=feed), ahora, ZoneInfo("Asia/Tokyo")
    )

    lineas = out.splitlines()
    assert len(lineas) == 2, out
    assert lineas[0].startswith("2027-03-06 07:55 | "), out
    assert lineas[1].startswith("2027-03-08 | "), out
    assert codigo == 0, err


def test_ca5(tmp_path):
    "[CA5] Un evento sin asignatura sale con (sin asignatura)"
    ahora = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    home = tmp_path / "home"
    _config_url(home)
    feed = _ical(
        _evento("memoria@x", "DTSTART:20270305T100000Z", "Memoria final"),
        _evento("otra@x", "DTSTART:20270306T100000Z", "Entrega P1", "Redes"),
    )

    codigo, out, err = _ejecutar(["entregas"], home, Descarga(datos=feed), ahora, UTC)

    assert any(
        "| (sin asignatura) | Memoria final" in linea for linea in out.splitlines()
    ), out
    assert codigo == 0, err


def test_ca6(tmp_path):
    "[CA6] Un feed sin entregas en el horizonte lo dice con el número de días"
    ahora = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    home = tmp_path / "home"
    _config_url(home)
    feed = _ical(
        _evento("pasada@x", "DTSTART:20270220T100000Z", "Practica 0", "Algoritmia"),
        _evento("pasada2@x", "DTSTART;VALUE=DATE:20270228", "Test 1", "Fisica"),
        _evento("lejana@x", "DTSTART:20270415T100000Z", "Memoria TFG", "Proyecto"),
        _evento("lejana2@x", "DTSTART;VALUE=DATE:20270501", "Examen final", "Redes"),
    )
    descarga = Descarga(datos=feed)

    c1, out1, err1 = _ejecutar(["entregas"], home, descarga, ahora, UTC)
    c2, out2, err2 = _ejecutar(["entregas", "--dias", "30"], home, descarga, ahora, UTC)

    assert out1.rstrip("\n") == "No hay entregas en los próximos 14 días", out1
    assert out2.rstrip("\n") == "No hay entregas en los próximos 30 días", out2
    assert c1 == 0, err1
    assert c2 == 0, err2


def test_ca7(tmp_path):
    "[CA7] Si falla la descarga se muestran las entregas guardadas"
    primera = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    despues = datetime(2027, 3, 2, 9, 0, tzinfo=timezone.utc)
    home = tmp_path / "home"
    _config_url(home)
    feed = _ical(
        _evento("p1@x", "DTSTART:20270304T100000Z", "Entrega P1", "Redes"),
        _evento("p2@x", "DTSTART:20270306T120000Z", "Entrega P2", "Bases de Datos"),
    )

    c0, out0, err0 = _ejecutar(["entregas"], home, Descarga(datos=feed), primera, UTC)
    assert c0 == 0, err0
    assert out0.splitlines() == [
        "2027-03-04 10:00 | Redes | Entrega P1",
        "2027-03-06 12:00 | Bases de Datos | Entrega P2",
    ], out0

    errores = [
        urllib.error.URLError("sin red"),
        _http_error(URL, 500),
        TimeoutError("timed out"),
    ]
    for error in errores:
        codigo, out, err = _ejecutar(
            ["entregas"], home, Descarga(error=error), despues, UTC
        )
        nombre = type(error).__name__
        assert err.startswith("AVISO"), f"{nombre}: stderr:\n{err}"
        assert "2027-03-01 09:00" in err, f"{nombre}: stderr:\n{err}"
        assert out == out0, f"{nombre}: stdout:\n{out}"
        assert codigo == 0, f"{nombre}: {err}"

    otro = tmp_path / "otro"
    _config_url(otro)
    codigo, out, err = _ejecutar(
        ["entregas"], otro, Descarga(error=urllib.error.URLError("sin red")), despues, UTC
    )
    assert err.startswith("ERROR"), err
    assert "Traceback" not in err
    assert codigo == 4, err


def test_ca8(tmp_path):
    "[CA8] Un feed no válido no toca las entregas guardadas"
    primera = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    despues = datetime(2027, 3, 2, 9, 0, tzinfo=timezone.utc)
    home = tmp_path / "home"
    _config_url(home)
    feed = _ical(
        _evento("p1@x", "DTSTART:20270304T100000Z", "Entrega P1", "Redes"),
        _evento("p2@x", "DTSTART;VALUE=DATE:20270306", "Examen", "Fisica"),
    )

    c0, out0, err0 = _ejecutar(["entregas"], home, Descarga(datos=feed), primera, UTC)
    assert c0 == 0, err0
    entregas_antes, estado_antes = _tablas(home)
    assert len(entregas_antes) == 2, entregas_antes

    codigo, out, err = _ejecutar(["entregas"], home, Descarga(datos=HTML), despues, UTC)

    assert err.startswith("AVISO"), err
    assert "no es un calendario iCal válido" in err, err
    entregas_despues, estado_despues = _tablas(home)
    assert entregas_despues == entregas_antes
    assert estado_despues == estado_antes
    assert codigo == 0, err

    otro = tmp_path / "otro"
    _config_url(otro)
    codigo, out, err = _ejecutar(["entregas"], otro, Descarga(datos=HTML), despues, UTC)
    assert err.startswith("ERROR"), err
    assert "no es un calendario iCal válido" in err, err
    assert "Traceback" not in err
    assert codigo == 4, err


def test_ca9(tmp_path):
    "[CA9] Ningún mensaje de fallo contiene el token de la URL"
    ahora = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
    url = "https://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics"
    url_http = "http://poliformat.ejemplo.es/access/calendar/opaq/tok-SECRETO-123/main.ics"
    html_con_url = (
        f'<!DOCTYPE html><html><body><a href="{url}">{url}</a></body></html>'
    ).encode("utf-8")
    casos = [
        ("URLError", url, Descarga(error=urllib.error.URLError(f"no se pudo abrir {url}"))),
        ("HTTPError 403", url, Descarga(error=_http_error(url, 403))),
        ("TimeoutError", url, Descarga(error=TimeoutError(f"timed out {url}"))),
        ("HTML", url, Descarga(datos=html_con_url)),
        ("http", url_http, Descarga(datos=_ical())),
    ]

    for i, (nombre, url_config, descarga) in enumerate(casos):
        home = tmp_path / f"home{i}"
        _config_url(home, url_config)
        codigo, out, err = _ejecutar(["entregas"], home, descarga, ahora, UTC)
        for prohibido in ("tok-SECRETO-123", "/access/calendar", "opaq"):
            assert prohibido not in out, f"{nombre}: {prohibido} en stdout:\n{out}"
            assert prohibido not in err, f"{nombre}: {prohibido} en stderr:\n{err}"
        if nombre != "http":
            assert "poliformat.ejemplo.es" in err, f"{nombre}: falta el dominio:\n{err}"
