"""Tests de aceptación de plan-hoy. Un test por escenario; el docstring es el título."""
import io
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from zex.cli import main

URL = "https://poliformat.ejemplo.es/access/calendar/opaq/tok-abc/main.ics"
UTC = ZoneInfo("UTC")
AHORA = datetime(2027, 3, 1, 9, 0, tzinfo=timezone.utc)
FIXTURE = Path(__file__).resolve().parent.parent / "fixtures" / "plan_hoy.ics"


class Descarga:
    """Doble de descargar(url, timeout): registra cada llamada y devuelve los datos."""

    def __init__(self, datos=None):
        self.datos = datos
        self.llamadas = []

    def __call__(self, url, timeout):
        self.llamadas.append((url, timeout))
        return self.datos


def _ejecutar(argv, home, descargar=None, ahora=AHORA, zona=UTC):
    out, err = io.StringIO(), io.StringIO()
    try:
        codigo = main(
            argv,
            {},
            "linux",
            home,
            out,
            err,
            descargar=descargar if descargar is not None else Descarga(datos=b""),
            ahora=ahora,
            zona=zona,
        )
    except SystemExit as e:
        pytest.fail(f"main salió con SystemExit({e.code})\nstderr: {err.getvalue()}")
    except Exception as e:  # noqa: BLE001
        pytest.fail(f"main lanzó {type(e).__name__}: {e}\nstderr: {err.getvalue()}")
    return codigo, out.getvalue(), err.getvalue()


def _config_url(home):
    fichero = home / ".config" / "zex" / "config.toml"
    fichero.parent.mkdir(parents=True, exist_ok=True)
    fichero.write_text(f'[poliformat]\nical_url = "{URL}"\n', encoding="utf-8")


def _db(home):
    return home / ".local" / "share" / "zex" / "zex.db"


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


def _sembrar(home, feed):
    """Descarga el feed con zex entregas, que deja las entregas guardadas."""
    _config_url(home)
    codigo, _, err = _ejecutar(["entregas"], home, Descarga(datos=feed))
    assert codigo == 0, f"la siembra con zex entregas falló: {err}"


def _lineas(out):
    return [linea for linea in out.splitlines() if linea.strip()]


def _valores(home):
    con = sqlite3.connect(_db(home))
    try:
        return con.execute(
            "SELECT uid, peso, progreso FROM pesos_entrega ORDER BY uid"
        ).fetchall()
    finally:
        con.close()


def test_ca1(tmp_path):
    "[CA1] Sin pesos ni progresos guardados salen las entregas con peso 1 y progreso 0"
    home = tmp_path / "home"
    _sembrar(home, FIXTURE.read_bytes())

    codigo, out, err = _ejecutar(["hoy"], home)

    lineas = _lineas(out)
    assert len(lineas) == 2, out
    assert "Entrega P1" in lineas[0], out
    assert "Entrega P2" in lineas[1], out
    for linea in lineas:
        assert "peso 1" in linea, linea
        assert "progreso 0 %" in linea, linea
    assert codigo == 0, err


def test_ca2(tmp_path):
    "[CA2] Con igual peso y progreso sale antes la que vence antes"
    home = tmp_path / "home"
    feed = _ical(
        _evento("tarde@x", "DTSTART:20270306T100000Z", "Alfa", "Redes"),
        _evento("pronto@x", "DTSTART:20270303T100000Z", "Zeta", "Redes"),
    )
    _sembrar(home, feed)

    codigo, out, err = _ejecutar(["hoy"], home)

    lineas = _lineas(out)
    assert len(lineas) == 2, out
    assert lineas[0].startswith("1.") and "Zeta" in lineas[0], out
    assert "faltan 2 días" in lineas[0], out
    assert lineas[1].startswith("2.") and "Alfa" in lineas[1], out
    assert "faltan 5 días" in lineas[1], out
    assert codigo == 0, err


def test_ca3(tmp_path):
    "[CA3] El mismo día sale antes la de más peso y, con igual peso, la de menos progreso"
    home = tmp_path / "home"
    feed = _ical(
        _evento("a@x", "DTSTART:20270305T100000Z", "Alfa", "Redes"),
        _evento("b@x", "DTSTART:20270305T100000Z", "Beta", "Redes"),
    )
    _sembrar(home, feed)

    # Con valores por defecto el desempate es por título: Alfa, Beta.
    _, out0, _ = _ejecutar(["hoy"], home)
    assert "Alfa" in _lineas(out0)[0], out0

    c1, _, err1 = _ejecutar(["entrega", "2", "--peso", "3"], home)
    assert c1 == 0, err1
    c2, out, err = _ejecutar(["hoy"], home)
    lineas = _lineas(out)
    assert len(lineas) == 2, out
    assert "Beta" in lineas[0] and "peso 3" in lineas[0], out
    assert "Alfa" in lineas[1] and "peso 1" in lineas[1], out
    assert c2 == 0, err

    # Mismo peso 3 en las dos: Alfa con progreso 50, Beta con progreso 0.
    c3, _, err3 = _ejecutar(["entrega", "2", "--peso", "3", "--progreso", "50"], home)
    assert c3 == 0, err3
    c4, out, err = _ejecutar(["hoy"], home)
    lineas = _lineas(out)
    assert len(lineas) == 2, out
    assert "Beta" in lineas[0] and "progreso 0 %" in lineas[0], out
    assert "Alfa" in lineas[1] and "progreso 50 %" in lineas[1], out
    assert c4 == 0, err


def test_ca4(tmp_path):
    "[CA4] Una entrega con progreso 100 no sale"
    home = tmp_path / "home"
    _sembrar(home, FIXTURE.read_bytes())

    codigo, _, err = _ejecutar(["entrega", "1", "--progreso", "100"], home)
    assert codigo == 0, err
    codigo, out, err = _ejecutar(["hoy"], home)

    assert "Entrega P1" not in out, out
    lineas = _lineas(out)
    assert len(lineas) == 1, out
    assert "Entrega P2" in lineas[0], out
    assert codigo == 0, err


def test_ca5(tmp_path):
    "[CA5] Una entrega pasada o fuera del horizonte no sale"
    home = tmp_path / "home"
    feed = _ical(
        _evento("ayer@x", "DTSTART:20270228T100000Z", "Ayer", "Redes"),
        _evento("veinte@x", "DTSTART:20270321T100000Z", "Veinte", "Redes"),
        _evento("tres@x", "DTSTART:20270304T100000Z", "Tres", "Redes"),
    )
    _sembrar(home, feed)

    codigo, out, err = _ejecutar(["hoy"], home)

    lineas = _lineas(out)
    assert len(lineas) == 1, out
    assert "Tres" in lineas[0], out
    assert "Ayer" not in out, out
    assert "Veinte" not in out, out
    assert codigo == 0, err


def test_ca6(tmp_path):
    "[CA6] Sin entregas pendientes lo dice con el número de días"
    home = tmp_path / "home"
    feed = _ical(
        _evento("ayer@x", "DTSTART:20270228T100000Z", "Ayer", "Redes"),
        _evento("diez@x", "DTSTART:20270311T100000Z", "Diez", "Redes"),
    )
    _sembrar(home, feed)

    codigo, out, err = _ejecutar(["hoy", "--dias", "7"], home)

    assert out.rstrip("\n") == "No hay entregas pendientes en los próximos 7 días", out
    assert codigo == 0, err


def test_ca7(tmp_path):
    "[CA7] Cada línea lleva días, peso, progreso y motivo"
    home = tmp_path / "home"
    _sembrar(home, _ical(_evento("u@x", "DTSTART:20270304T100000Z", "Entrega P1", "Redes")))

    c1, _, err1 = _ejecutar(["entrega", "1", "--peso", "4"], home)
    assert c1 == 0, err1
    codigo, out, err = _ejecutar(["hoy"], home)

    lineas = _lineas(out)
    assert len(lineas) == 1, out
    linea = lineas[0]
    assert linea.startswith("1."), linea
    assert "faltan 3 días" in linea, linea
    assert "peso 4" in linea, linea
    assert "progreso 0 %" in linea, linea
    assert "vence en 3 días, peso alto, sin empezar" in linea, linea
    assert codigo == 0, err


def test_ca8(tmp_path):
    "[CA8] Los valores válidos se guardan y los inválidos dan código 2 sin cambiar nada"
    home = tmp_path / "home"
    _sembrar(home, FIXTURE.read_bytes())
    descarga = Descarga(datos=FIXTURE.read_bytes())

    c0, _, err0 = _ejecutar(["entrega", "1", "--peso", "3", "--progreso", "40"], home, descarga)
    assert c0 == 0, err0
    assert _valores(home) == [("p1@plan-hoy", 3, 40)]

    for argv in (
        ["entrega", "9", "--peso", "3"],
        ["entrega", "1", "--peso", "6"],
        ["entrega", "1", "--progreso", "101"],
    ):
        codigo, out, err = _ejecutar(argv, home, descarga)
        assert codigo == 2, f"{argv}: código {codigo}, stderr: {err}"
        assert err.strip() != "", f"{argv}: stderr vacío"
        assert "Traceback" not in err
        assert _valores(home) == [("p1@plan-hoy", 3, 40)], f"{argv} cambió el almacén"

    assert descarga.llamadas == [], f"se descargó: {descarga.llamadas}"


def test_ca9(tmp_path):
    "[CA9] Tras volver a descargar el feed se conservan los valores de la entrega que sigue"
    home = tmp_path / "home"
    _sembrar(home, FIXTURE.read_bytes())
    c0, _, err0 = _ejecutar(["entrega", "1", "--peso", "3", "--progreso", "40"], home)
    assert c0 == 0, err0

    # Nueva descarga: el mismo feed, la entrega sigue con el mismo uid.
    c1, _, err1 = _ejecutar(["entregas"], home, Descarga(datos=FIXTURE.read_bytes()))
    assert c1 == 0, err1
    codigo, out, err = _ejecutar(["hoy"], home)
    lineas = _lineas(out)
    assert len(lineas) == 2, out
    linea = next(l for l in lineas if "Entrega P1" in l)
    assert "peso 3" in linea and "progreso 40 %" in linea, linea
    assert codigo == 0, err

    # Otra descarga donde p1 ya no está.
    sin_p1 = _ical(_evento("p2@plan-hoy", "DTSTART:20270309T120000Z", "Entrega P2", "Bases de Datos"))
    c2, _, err2 = _ejecutar(["entregas"], home, Descarga(datos=sin_p1))
    assert c2 == 0, err2
    codigo, out, err = _ejecutar(["hoy"], home)
    assert "Entrega P1" not in out, out
    assert len(_lineas(out)) == 1, out
    assert codigo == 0, err


def test_ca10(tmp_path):
    "[CA10] Sin descarga previa pide ejecutar zex entregas y no descarga"
    home = tmp_path / "home"
    _config_url(home)
    descarga = Descarga(datos=FIXTURE.read_bytes())

    codigo, out, err = _ejecutar(["hoy"], home, descarga)

    assert codigo == 4, err
    assert "zex entregas" in err, err
    assert "Traceback" not in err
    assert descarga.llamadas == [], f"se descargó: {descarga.llamadas}"
