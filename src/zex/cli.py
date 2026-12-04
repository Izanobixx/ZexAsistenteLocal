import argparse
import os
import sys
from pathlib import Path

from zex import __version__
from zex.nucleo.almacen import abrir_almacen
from zex.nucleo.config import (
    ConfigIlegible,
    ConfigInvalida,
    cargar_config,
    crear_config_defecto,
    formatear_config,
)
from zex.nucleo.rutas import EntornoIncompleto, directorios


def main(argv, entorno, plataforma, home, stdout, stderr) -> int:
    parser = argparse.ArgumentParser(prog="zex")
    parser.add_argument("--version", action="store_true")
    parser.add_argument("comando", nargs="?", choices=["config"])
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
    ruta_config = Path(str(dirs.config)) / "config.toml"
    primera = not ruta_config.exists()
    if primera:
        crear_config_defecto(ruta_config, plataforma)
        print(f"Config creada en {ruta_config}", file=stdout)
    else:
        try:
            config = cargar_config(ruta_config)
        except ConfigInvalida as e:
            print(f"ERROR: {e.ruta}: línea {e.linea}: {e.mensaje}", file=stderr)
            return 2
        except ConfigIlegible as e:
            print(f"ERROR: {e.ruta}: no se puede leer: {e.motivo}", file=stderr)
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
