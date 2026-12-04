import socket
import subprocess

import pytest


@pytest.fixture(autouse=True)
def sin_red_ni_procesos(monkeypatch):
    def bloquear_connect(self, *a, **k):
        raise AssertionError("intento de conexión de red real")

    def bloquear_popen(*a, **k):
        raise AssertionError("intento de lanzar un proceso real")

    monkeypatch.setattr(socket.socket, "connect", bloquear_connect)
    monkeypatch.setattr(subprocess, "Popen", bloquear_popen)
