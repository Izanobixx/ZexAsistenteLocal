import os


def aplicar_permisos(ruta, modo: int, plataforma: str) -> None:
    if plataforma != "win32":
        os.chmod(ruta, modo)
