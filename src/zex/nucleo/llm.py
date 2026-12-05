import json
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

SENSIBILIDADES = ("personal", "resumido")
MODELO_LOCAL = "qwen2.5:3b"
MODELO_NUBE = "haiku"
OLLAMA_URL = "http://localhost:11434"
SISTEMA_NUBE = "Eres un componente interno de Zex. Responde solo con el texto que se te pide."


class OllamaNoResponde(Exception):
    def __init__(self, motivo: str = ""):
        mensaje = "Ollama no responde. Arráncalo con: ollama serve"
        if motivo:
            mensaje += f" ({motivo})"
        super().__init__(mensaje)


class NubeNoDisponible(Exception):
    pass


class LimiteUso(NubeNoDisponible):
    pass


class BackendOllama:
    def __init__(self, url: str = OLLAMA_URL):
        self.url = url.rstrip("/")

    def generar(self, prompt: str, modelo: str) -> str:
        cuerpo = json.dumps({
            "model": modelo,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0, "seed": 42},
        }).encode()
        req = urllib.request.Request(
            f"{self.url}/api/generate",
            data=cuerpo,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())["response"]
        except (OSError, ValueError, KeyError) as e:
            raise OllamaNoResponde(type(e).__name__) from e


def detectar_claude(buscar=shutil.which) -> str | None:
    for nombre in ("claude", "claude.cmd"):
        ruta = buscar(nombre)
        if ruta:
            return ruta
    return None


class BackendClaude:
    def __init__(self, ruta: str = "claude"):
        self.ruta = ruta

    def tiene_sesion(self) -> bool:
        try:
            r = subprocess.run(
                [self.ruta, "auth", "status"], capture_output=True, timeout=10
            )
        except (OSError, subprocess.SubprocessError):
            return False
        return r.returncode == 0

    def generar(self, prompt: str, modelo: str) -> str:
        # El modelo puede recibir contenido externo (correos, webs): sin herramientas, sin MCP,
        # sin settings ni comandos, y en una carpeta vacía para que no lea ningún CLAUDE.md
        # del proyecto (D-009).
        orden = [
            self.ruta, "-p", "--model", modelo,
            "--tools", "", "--strict-mcp-config", "--disable-slash-commands",
            "--setting-sources", "", "--no-session-persistence",
            "--system-prompt", SISTEMA_NUBE,
        ]
        try:
            with tempfile.TemporaryDirectory() as vacia:
                r = subprocess.run(
                    orden,
                    input=prompt,
                    capture_output=True,
                    text=True,
                    timeout=120,
                    cwd=vacia,
                )
        except (OSError, subprocess.SubprocessError) as e:
            raise NubeNoDisponible(type(e).__name__) from e
        if r.returncode != 0:
            err = r.stderr.lower()
            if "usage limit" in err or "rate limit" in err:
                raise LimiteUso(r.stderr.strip())
            raise NubeNoDisponible(r.stderr.strip())
        return r.stdout.strip()


class Enrutador:
    def __init__(self, config, local, nube, aviso=sys.stderr, buscar=shutil.which):
        llm = config.get("llm", {}) if isinstance(config, dict) else {}
        self.modelo_local = llm.get("modelo_local", MODELO_LOCAL)
        self.modelo_nube = llm.get("modelo_nube", MODELO_NUBE)
        self.local = local
        self.nube = nube
        self.aviso = aviso
        self.buscar = buscar
        self._avisado = False
        self.reserva_local = True

    def _avisar(self, motivo: str) -> None:
        if not self.reserva_local:
            raise NubeNoDisponible(motivo)
        if not self._avisado:
            self._avisado = True
            print(f"AVISO: {motivo}. Se responde con el modelo local.", file=self.aviso)

    def responder(self, prompt: str, sensibilidad: str) -> str:
        if sensibilidad not in SENSIBILIDADES:
            raise ValueError(f"sensibilidad no válida: {sensibilidad!r}")
        if sensibilidad == "personal":
            return self.local.generar(prompt, self.modelo_local)
        if detectar_claude(self.buscar) is None:
            self._avisar("claude no está instalado")
        elif not self.nube.tiene_sesion():
            self._avisar("claude no tiene sesión iniciada")
        else:
            try:
                return self.nube.generar(prompt, self.modelo_nube)
            except LimiteUso:
                self._avisar("límite de uso de claude alcanzado")
            except NubeNoDisponible:
                self._avisar("claude no está disponible")
        return self.local.generar(prompt, self.modelo_local)
