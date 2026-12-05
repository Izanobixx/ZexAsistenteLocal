import email
import imaplib
import re
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from email import policy
from email.utils import parsedate_to_datetime

MESES = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


class ErrorBuzon(Exception):
    """Fallo de conexión o de autenticación. No lleva datos del servidor."""


class ErrorBorrador(ErrorBuzon):
    """El servidor rechazó el APPEND. El argumento es el nombre de la carpeta."""


@dataclass(frozen=True)
class Correo:
    remitente: str
    asunto: str
    fecha: datetime | None
    cuerpo: str
    uid: str = ""


def conectar_ssl(host, puerto=993):
    return imaplib.IMAP4_SSL(host, puerto)


def leer_mensaje(crudo: bytes, uid: str = "") -> Correo:
    msg = email.message_from_bytes(crudo, policy=policy.default)
    parte = msg.get_body(preferencelist=("plain",))
    try:
        cuerpo = parte.get_content() if parte is not None else ""
    except (LookupError, ValueError):
        cuerpo = ""
    try:
        fecha = parsedate_to_datetime(str(msg["Date"]))
        if fecha.tzinfo is None:
            fecha = fecha.replace(tzinfo=UTC)
    except (TypeError, ValueError):
        fecha = None
    return Correo(str(msg["From"] or ""), str(msg["Subject"] or ""), fecha, cuerpo, uid)


def _crudo(datos) -> bytes | None:
    for d in datos or []:
        if isinstance(d, tuple) and len(d) > 1 and isinstance(d[1], bytes):
            return d[1]
    return None


def _uid_de(datos) -> str:
    for d in datos or []:
        if isinstance(d, tuple) and isinstance(d[0], bytes):
            m = re.search(rb"UID (\d+)", d[0])
            if m:
                return m[1].decode()
    return ""


def obtener_no_leidos(conectar, config, entorno, ahora=None) -> list[Correo]:
    cfg = config.get("correo", {})
    ahora = ahora or datetime.now(UTC)
    ayer = ahora - timedelta(days=1)
    desde = f"{ayer.day:02d}-{MESES[ayer.month - 1]}-{ayer.year}"
    clave = entorno[cfg["imap_password_env"]]
    try:
        sesion = conectar(cfg["imap_host"], cfg.get("imap_port", 993))
        sesion.login(cfg["imap_user"], clave)
        try:
            sesion.select("INBOX", readonly=True)
            _, datos = sesion.search(None, "UNSEEN", "SINCE", desde)
            correos = []
            for num in (datos[0] or b"").split():
                _, partes = sesion.fetch(num, "(UID BODY.PEEK[])")
                crudo = _crudo(partes)
                if crudo is None:
                    continue
                correo = leer_mensaje(crudo, _uid_de(partes))
                if correo.fecha is None or correo.fecha >= ayer:
                    correos.append(correo)
        finally:
            try:
                sesion.logout()
            except (OSError, imaplib.IMAP4.error):
                pass
    except (OSError, imaplib.IMAP4.error) as e:
        raise ErrorBuzon(type(e).__name__) from None
    return correos


def obtener_por_uid(conexion, uid: str):
    """Mensaje de INBOX con ese UID (sin marcarlo leído) o None si no existe."""
    conexion.select("INBOX", readonly=True)
    _, partes = conexion.uid("FETCH", uid, "(BODY.PEEK[])")
    crudo = _crudo(partes)
    if crudo is None:
        return None
    return email.message_from_bytes(crudo, policy=policy.default)


def guardar_borrador(conexion, carpeta: str, mensaje) -> None:
    try:
        estado, _ = conexion.append(
            carpeta, "(\\Draft)", imaplib.Time2Internaldate(time.time()), mensaje.as_bytes()
        )
    except (OSError, imaplib.IMAP4.error):
        estado = "NO"
    if estado != "OK":
        raise ErrorBorrador(carpeta)
