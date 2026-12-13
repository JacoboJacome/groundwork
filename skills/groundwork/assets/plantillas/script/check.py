"""Ejecuta las mismas comprobaciones en local y en CI con el lockfile vigente."""

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHECKS = (("ruff", "format", "--check"), ("ruff", "check"), ("mypy",), ("pytest",))

if __name__ == "__main__":
    uv = shutil.which("uv")
    if uv is None:
        raise SystemExit("Instala uv antes de ejecutar el control de calidad.")
    for check in CHECKS:
        # S603: comandos constantes del proyecto, sin shell ni entrada del usuario.
        args = [uv, "run", "--locked", *check]
        result = subprocess.run(args, cwd=ROOT, check=False)  # noqa: S603
        if result.returncode:
            raise SystemExit(result.returncode)
