import argparse
import io
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from zex import __version__
from zex.correo.borrador import AvisoEnResumen, UidInexistente, proponer_borrador
from zex.correo.imap import ErrorBorrador, ErrorBuzon, conectar_ssl, obtener_no_leidos
from zex.correo.resumen import formatear, resumir
from zex.nucleo.almacen import abrir_almacen
from zex.nucleo.arranque import por_plataforma
from zex.nucleo.config import (
    ConfigIlegible,
    ConfigInvalida,
    cargar_config,
    crear_config_defecto,
    formatear_config,
)
from zex.nucleo.llm import (
    OLLAMA_URL,
    SENSIBILIDADES,
    BackendClaude,
    BackendOllama,
    Enrutador,
    NubeNoDisponible,
    OllamaNoResponde,
    detectar_claude,
)
from zex.nucleo.rutas import EntornoIncompleto, directorios
from zex.planificador.briefing import formatear as formatear_briefing
from zex.planificador.briefing import generar as generar_briefing
from zex.planificador.briefing import guardar as guardar_briefing
from zex.planificador.briefing import leer as leer_briefing
from zex.planificador.hoy import ranking
from zex.planificador.valores import guardar_valores, leer_valores
from zex.uni.descarga import descargar_https, dominio
from zex.uni.entregas import FEED_INVALIDO, leer_guardadas, obtener_entregas, proximas


def _dias(texto: str) -> int:
    try:
        n = int(texto)
    except ValueError:
        n = 0
    if n < 1:
        raise argparse.ArgumentTypeError("tiene que ser un entero mayor o igual que 1")
    return n


def _leer_config(ruta_config, stderr):
    """Devuelve la config o None tras escribir el error (código 2)."""
    try:
        return cargar_config(ruta_config)
    except ConfigInvalida as e:
        print(f"ERROR: {e.ruta}: línea {e.linea}: {e.mensaje}", file=stderr)
    except ConfigIlegible as e:
        print(f"ERROR: {e.ruta}: no se puede leer: {e.motivo}", file=stderr)
    return None


def _url_https(url: str) -> bool:
    return url.lower().startswith("https://") and bool(dominio(url))


def _local(instante: datetime, zona) -> datetime:
    # astimezone(None) aplica el desfase del sistema en ese instante, no uno fijo.
    return instante.astimezone(zona)


def _fecha(e, zona) -> str:
    if e.dia_completo:
        return f"{e.inicio:%Y-%m-%d}"
    return f"{_local(e.inicio, zona):%Y-%m-%d %H:%M}"


def _linea_entrega(e, zona) -> str:
    return f"{_fecha(e, zona)} | {e.asignatura or '(sin asignatura)'} | {e.titulo}"


def _linea_ranking(i, f, zona) -> str:
    return (
        f"{i}. {_linea_entrega(f.entrega, zona)} | "
        f"faltan {f.dias} días | peso {f.peso} | progreso {f.progreso} % | {f.motivo}"
    )


def _entregas(args, dirs, plataforma, stdout, stderr, descargar, ahora, zona) -> int:
    ruta_config = Path(str(dirs.config)) / "config.toml"
    if not ruta_config.exists():
        crear_config_defecto(ruta_config, plataforma)
    config = _leer_config(ruta_config, stderr)
    if config is None:
        return 2

    poliformat = config.get("poliformat")
    url = poliformat.get("ical_url") if isinstance(poliformat, dict) else None
    if url is None or (isinstance(url, str) and not url.strip()):
        print(
            "ERROR: falta la URL del calendario de PoliformaT. "
            f"Rellena poliformat.ical_url en {ruta_config}.",
            file=stderr,
        )
        return 2
    if not isinstance(url, str) or not _url_https(url.strip()):
        print(
            "ERROR: poliformat.ical_url tiene que ser una URL https. "
            f"Corrígela en {ruta_config}.",
            file=stderr,
        )
        return 2
    url = url.strip()

    con = abrir_almacen(Path(str(dirs.datos)) / "zex.db", plataforma, version=2)
    try:
        resultado = obtener_entregas(url, descargar, con, ahora, zona)
    finally:
        con.close()

    if resultado.fallo is not None:
        if resultado.fallo == FEED_INVALIDO:
            frase = (
                f"lo descargado de {dominio(url)} no es un calendario iCal válido; "
                "revisa poliformat.ical_url."
            )
        else:
            frase = f"no se pudo descargar el calendario de {dominio(url)} ({resultado.fallo})."
        if resultado.ultima_descarga is None:
            print(f"ERROR: {frase} No hay entregas guardadas.", file=stderr)
            return 4
        ultima = _local(resultado.ultima_descarga, zona)
        print(
            f"AVISO: {frase} Se muestran las entregas de la última descarga correcta, "
            f"del {ultima:%Y-%m-%d %H:%M}.",
            file=stderr,
        )

    lista = proximas(resultado.entregas, ahora, args.dias, zona)
    if not lista:
        print(f"No hay entregas en los próximos {args.dias} días", file=stdout)
    for e in lista:
        print(_linea_entrega(e, zona), file=stdout)
    return 0


def _ranking_guardado(args, dirs, plataforma, stderr, ahora, zona):
    """Devuelve (con, filas) o None tras escribir el error (código 4)."""
    con = abrir_almacen(Path(str(dirs.datos)) / "zex.db", plataforma, version=3)
    entregas, ultima = leer_guardadas(con)
    if ultima is None:
        con.close()
        print("ERROR: no hay entregas guardadas. Ejecuta antes `zex entregas`.", file=stderr)
        return None
    return con, ranking(entregas, leer_valores(con), ahora, args.dias, zona)


def _hoy(args, dirs, plataforma, stdout, stderr, ahora, zona) -> int:
    resultado = _ranking_guardado(args, dirs, plataforma, stderr, ahora, zona)
    if resultado is None:
        return 4
    con, filas = resultado
    con.close()
    if not filas:
        print(f"No hay entregas pendientes en los próximos {args.dias} días", file=stdout)
    for i, f in enumerate(filas, 1):
        print(_linea_ranking(i, f, zona), file=stdout)
    return 0


def _entero(texto, minimo, maximo):
    try:
        n = int(texto)
    except (TypeError, ValueError):
        return None
    return n if minimo <= n <= maximo else None


def _entrega(args, dirs, plataforma, stderr, ahora, zona) -> int:
    resultado = _ranking_guardado(args, dirs, plataforma, stderr, ahora, zona)
    if resultado is None:
        return 4
    con, filas = resultado
    try:
        if args.peso is None and args.progreso is None:
            print("ERROR: indica al menos --peso o --progreso.", file=stderr)
            return 2
        peso = progreso = None
        if args.peso is not None and (peso := _entero(args.peso, 1, 5)) is None:
            print("ERROR: --peso tiene que ser un entero de 1 a 5.", file=stderr)
            return 2
        if args.progreso is not None and (progreso := _entero(args.progreso, 0, 100)) is None:
            print("ERROR: --progreso tiene que ser un entero de 0 a 100.", file=stderr)
            return 2
        n = _entero(args.n, 1, len(filas))
        if n is None:
            print(f"ERROR: no hay ninguna entrega en la posición {args.n}.", file=stderr)
            return 2
        fila = filas[n - 1]
        guardar_valores(
            con,
            fila.entrega.uid,
            fila.peso if peso is None else peso,
            fila.progreso if progreso is None else progreso,
        )
    finally:
        con.close()
    return 0


def _llm(args, dirs, plataforma, stdout, stderr, enrutador) -> int:
    if enrutador is None:
        ruta_config = Path(str(dirs.config)) / "config.toml"
        if not ruta_config.exists():
            crear_config_defecto(ruta_config, plataforma)
        config = _leer_config(ruta_config, stderr)
        if config is None:
            return 2
        url = config.get("llm", {}).get("ollama_url", OLLAMA_URL)
        enrutador = Enrutador(
            config, BackendOllama(url), BackendClaude(detectar_claude() or "claude"), stderr
        )
    try:
        print(enrutador.responder(args.prompt, args.contenido), file=stdout)
    except (OllamaNoResponde, NubeNoDisponible) as e:
        print(f"ERROR: {e}", file=stderr)
        return 1
    return 0


def _config_correo(dirs, plataforma, entorno, stderr):
    """Devuelve (config, cfg) o None tras escribir el error (código 2)."""
    ruta_config = Path(str(dirs.config)) / "config.toml"
    if not ruta_config.exists():
        crear_config_defecto(ruta_config, plataforma)
    config = _leer_config(ruta_config, stderr)
    if config is None:
        return None
    cfg = config.get("correo")
    cfg = cfg if isinstance(cfg, dict) else {}

    vacias = [
        f"correo.{k}" for k in ("imap_host", "imap_user")
        if not isinstance(cfg.get(k), str) or not cfg[k].strip()
    ]
    for clave in vacias:
        print(f"ERROR: falta {clave}. Rellénala en {ruta_config}.", file=stderr)
    if vacias:
        return None
    var = cfg.get("imap_password_env")
    if not isinstance(var, str) or not var or not entorno.get(var):
        print(
            f"ERROR: falta la variable de entorno {var or 'correo.imap_password_env'} "
            "con la contraseña del buzón.",
            file=stderr,
        )
        return None
    return config, cfg


def _enrutador_por_defecto(config, stderr):
    return Enrutador(
        config,
        BackendOllama(config.get("llm", {}).get("ollama_url", OLLAMA_URL)),
        BackendClaude(detectar_claude() or "claude"),
        stderr,
    )


def _borrador(args, dirs, plataforma, entorno, stdout, stderr, conectar, enrutador) -> int:
    resultado = _config_correo(dirs, plataforma, entorno, stderr)
    if resultado is None:
        return 2
    config, cfg = resultado
    try:
        texto, carpeta = proponer_borrador(
            args.uid,
            conectar or conectar_ssl,
            enrutador or _enrutador_por_defecto(config, stderr),
            config,
            entorno,
            args.indicacion,
        )
    except UidInexistente:
        print(f"ERROR: no hay ningún correo con ese UID ({args.uid}).", file=stderr)
        return 3
    except ErrorBorrador as e:
        print(f"ERROR: no se pudo guardar el borrador en la carpeta {e.args[0]}.", file=stderr)
        return 4
    except ErrorBuzon:
        print(f"ERROR: no se pudo leer el buzón de {cfg['imap_host']}.", file=stderr)
        return 4
    except AvisoEnResumen as e:
        print(
            f"AVISO: el correo contiene instrucciones para un asistente, no se redacta: {e}",
            file=stderr,
        )
        return 5
    except NubeNoDisponible as e:
        print(f"ERROR: {e}; no se redacta el borrador sin la nube.", file=stderr)
        return 6
    except OllamaNoResponde as e:
        print(f"ERROR: {e}", file=stderr)
        return 1
    print(f"{texto}\n\nBorrador guardado en {carpeta}", file=stdout)
    return 0


def _correo(dirs, plataforma, entorno, stdout, stderr, conectar, enrutador, ahora) -> int:
    resultado = _config_correo(dirs, plataforma, entorno, stderr)
    if resultado is None:
        return 2
    config, cfg = resultado

    try:
        correos = obtener_no_leidos(conectar or conectar_ssl, config, entorno, ahora)
    except ErrorBuzon:
        print(f"ERROR: no se pudo leer el buzón de {cfg['imap_host']}.", file=stderr)
        return 4

    if correos and enrutador is None:
        enrutador = _enrutador_por_defecto(config, stderr)
    try:
        print(formatear(resumir(correos, enrutador)), file=stdout)
    except OllamaNoResponde as e:
        print(f"ERROR: {e}", file=stderr)
        return 1
    return 0


SIN_DESCARGA = "sin entregas descargadas: ejecuta antes `zex entregas`."


def _bloques_locales(dirs, plataforma, ahora, zona):
    """Entregas y ranking desde zex.db, sin descargar. Cada uno es lista de líneas o motivo."""
    con = abrir_almacen(Path(str(dirs.datos)) / "zex.db", plataforma, version=3)
    try:
        guardadas, ultima = leer_guardadas(con)
        if ultima is None:
            return SIN_DESCARGA, SIN_DESCARGA
        lista = proximas(guardadas, ahora, 14, zona)
        filas = ranking(guardadas, leer_valores(con), ahora, 14, zona)
    finally:
        con.close()
    entregas = [_linea_entrega(e, zona) for e in lista]
    filas = [_linea_ranking(i, f, zona) for i, f in enumerate(filas, 1)]
    return (
        entregas or ["No hay entregas en los próximos 14 días"],
        filas or ["No hay entregas pendientes en los próximos 14 días"],
    )


def _bloque_correos(dirs, plataforma, entorno, stderr, conectar, enrutador, ahora):
    motivos = io.StringIO()
    resultado = _config_correo(dirs, plataforma, entorno, motivos)
    if resultado is None:
        primera = motivos.getvalue().splitlines()[0]
        return f"sin resumen: {primera.removeprefix('ERROR: ')}"
    config, cfg = resultado
    try:
        correos = obtener_no_leidos(conectar or conectar_ssl, config, entorno, ahora)
    except ErrorBuzon:
        return f"sin resumen: no se pudo leer el buzón de {cfg['imap_host']}."
    if correos and enrutador is None:
        enrutador = _enrutador_por_defecto(config, stderr)
    try:
        return formatear(resumir(correos, enrutador)).splitlines()
    except (OllamaNoResponde, NubeNoDisponible, OSError) as e:
        return f"sin resumen: {e}"


def _briefing(
    args, dirs, plataforma, entorno, home, stdout, stderr, arranque, conectar, enrutador,
    ahora, zona,
) -> int:
    if args.activar and args.desactivar:
        print("ERROR: --activar y --desactivar no se pueden usar a la vez.", file=stderr)
        return 2
    if args.activar or args.desactivar:
        arranque = arranque or por_plataforma(plataforma, entorno, home)
        if arranque is None:
            print(f"AVISO: el arranque no está disponible en {plataforma}.", file=stdout)
        elif args.activar:
            arranque.activar("zex briefing")
        else:
            arranque.desactivar()
        return 0

    ahora = ahora or datetime.now(UTC)
    local = _local(ahora, zona)
    dia = f"{local:%Y-%m-%d}"
    guardado = leer_briefing(dirs.datos, dia)
    if guardado is not None:
        print(guardado, end="", file=stdout)
        return 0

    entregas, filas = _bloques_locales(dirs, plataforma, ahora, zona)
    correos = _bloque_correos(dirs, plataforma, entorno, stderr, conectar, enrutador, ahora)
    briefing = generar_briefing(entregas, correos, filas, f"{local:%Y-%m-%d %H:%M}")
    texto = formatear_briefing(briefing)
    if briefing.completo:
        guardar_briefing(dirs.datos, dia, texto, plataforma)
    print(texto, end="", file=stdout)
    return 0


def main(
    argv,
    entorno,
    plataforma,
    home,
    stdout,
    stderr,
    *,
    descargar=None,
    ahora=None,
    zona=None,
    enrutador=None,
    conectar=None,
    arranque=None,
) -> int:
    parser = argparse.ArgumentParser(prog="zex")
    parser.add_argument("--version", action="store_true")
    subcomandos = parser.add_subparsers(dest="comando")
    subcomandos.add_parser("config")
    p_correo = subcomandos.add_parser("correo")
    p_borrador = p_correo.add_subparsers(dest="accion").add_parser("borrador")
    p_borrador.add_argument("uid")
    p_borrador.add_argument("--indicacion")
    p_entregas = subcomandos.add_parser("entregas")
    p_entregas.add_argument("--dias", type=_dias, default=14)
    p_hoy = subcomandos.add_parser("hoy")
    p_hoy.add_argument("--dias", type=_dias, default=14)
    p_entrega = subcomandos.add_parser("entrega")
    p_entrega.add_argument("n")
    p_entrega.add_argument("--peso")
    p_entrega.add_argument("--progreso")
    p_entrega.add_argument("--dias", type=_dias, default=14)
    p_briefing = subcomandos.add_parser("briefing")
    p_briefing.add_argument("--activar", action="store_true")
    p_briefing.add_argument("--desactivar", action="store_true")
    p_llm = subcomandos.add_parser("llm")
    p_llm.add_argument("prompt")
    p_llm.add_argument("--contenido", choices=SENSIBILIDADES, required=True)
    args = parser.parse_args(argv)

    if args.version:
        print(f"zex {__version__}", file=stdout)
        return 0
    if args.comando is None:
        parser.print_usage(stderr)
        return 2

    try:
        dirs = directorios(plataforma, entorno, home)
    except EntornoIncompleto as e:
        for variable in e.variables:
            print(f"ERROR: falta la variable de entorno {variable}", file=stderr)
        return 3

    if args.comando == "llm":
        return _llm(args, dirs, plataforma, stdout, stderr, enrutador)

    if args.comando == "correo" and args.accion == "borrador":
        return _borrador(args, dirs, plataforma, entorno, stdout, stderr, conectar, enrutador)

    if args.comando == "correo":
        return _correo(
            dirs, plataforma, entorno, stdout, stderr, conectar, enrutador, ahora
        )

    if args.comando == "briefing":
        return _briefing(
            args, dirs, plataforma, entorno, home, stdout, stderr, arranque, conectar,
            enrutador, ahora, zona,
        )

    if args.comando == "entregas":
        return _entregas(
            args,
            dirs,
            plataforma,
            stdout,
            stderr,
            descargar or descargar_https,
            ahora or datetime.now(UTC),
            zona,
        )

    if args.comando in ("hoy", "entrega"):
        ahora = ahora or datetime.now(UTC)
        if args.comando == "hoy":
            return _hoy(args, dirs, plataforma, stdout, stderr, ahora, zona)
        return _entrega(args, dirs, plataforma, stderr, ahora, zona)

    ruta_config = Path(str(dirs.config)) / "config.toml"
    primera = not ruta_config.exists()
    if primera:
        crear_config_defecto(ruta_config, plataforma)
        print(f"Config creada en {ruta_config}", file=stdout)
    else:
        config = _leer_config(ruta_config, stderr)
        if config is None:
            return 2

    abrir_almacen(Path(str(dirs.datos)) / "zex.db", plataforma).close()

    if not primera:
        lineas, avisos = formatear_config(config, entorno)
        for aviso in avisos:
            print(aviso, file=stderr)
        for linea in lineas:
            print(linea, file=stdout)
    return 0


def principal():
    sys.exit(
        main(sys.argv[1:], dict(os.environ), sys.platform, Path.home(), sys.stdout, sys.stderr)
    )
