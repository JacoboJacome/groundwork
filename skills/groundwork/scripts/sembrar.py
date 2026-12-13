"""Siembra la base de un proyecto: copia plantillas, llena marcadores y verifica.

Uso:
  python sembrar.py --tipo web|movil|script --destino <carpeta> --nombre <slug> \
      --descripcion "..." [--cliente "..."] [--autor "..."] [--scope <scope-npm>] [--locale es-CO] \
      [--zona-horaria America/Bogota] [--node 24] [--pnpm 11.3.0] [--python 3.13] \
      [--contexto <carpeta>] [--forzar]
  python sembrar.py --verificar --tipo web --destino <carpeta> [--contexto <carpeta>]
  python sembrar.py --guias --tipo web --destino <carpeta> [--contexto <carpeta>]

Además de las plantillas, copia las guías de seguridad y de funcionalidades a `docs/guias/`, para que
el proyecto se entienda sin la skill instalada. `--guias` solo vuelve a copiarlas (con la versión
actual de la skill).

Sin --forzar no sobrescribe archivos existentes (los reporta). En móvil se usa --forzar
después de `flutter create` para reemplazar README y analysis_options.yaml.

Con --contexto (contexto local, fuera del repo), `docs/` se siembra en esa carpeta conservando las
subcarpetas (`docs/arquitectura/adr/` → `<contexto>/arquitectura/adr/`) y `CLAUDE.md` en la carpeta
que contiene al contexto, para que Claude lo lea también dentro del repo.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
PLANTILLAS = SKILL / "assets" / "plantillas"
GUIAS = ("seguridad.md", "funcionalidades.md")
CABECERA_GUIA = (
    "<!-- Copia de la guía de la skill groundwork (https://github.com/JacoboJacome/groundwork), "
    "copiada el {fecha}.\n"
    "     No se edita aquí: lo propio del proyecto va en docs/arquitectura/. Las menciones a «pasos» son "
    "de la skill.\n"
    "     Para traer la versión más reciente: sembrar.py --guias --tipo <tipo> --destino <repo>. -->\n\n"
)

TEXTOS = {
    "web": {
        "COMANDOS": "- `pnpm install` · `pnpm dev` · `pnpm check` (formato, lint, tipos, dependencias, pruebas)\n- `pnpm db:reset` · `pnpm db:test` (Supabase local, servicios mínimos; detener al terminar)",
        "EMPEZAR": "```bash\ngit config core.hooksPath .githooks   # una vez por clon\npnpm install\ncp .env.example apps/web/.env.local   # y llenar valores\npnpm dev\n```",
        "CHECK": "```bash\npnpm check\n```",
        "ESTRUCTURA": "```\npackages/domain          reglas y cálculos puros (sin E/S)\npackages/application     casos de uso y puertos\npackages/infrastructure  Supabase, archivos, servicios externos\napps/web/src/app         rutas de Next.js (delgadas)\napps/web/src/features    una carpeta por funcionalidad\napps/web/src/server      contenedor de composición y sesión\napps/web/src/shared      UI (shadcn), hooks y utilidades comunes\nsupabase/migrations      esquema versionado\n```",
        "STACK": "- pnpm + Turborepo, Node fijado en `.nvmrc`\n- TypeScript estricto, ESLint (typescript-eslint strict, jsx-a11y strict, react-hooks), Prettier\n- Arquitectura limpia vigilada por dependency-cruiser\n- Next.js (App Router) + Tailwind CSS 4 + shadcn/ui; gráficas con shadcn Charts (Recharts)\n- Supabase (Postgres, Auth, RLS), pgTAP\n- Vitest, Playwright + axe\n- GitHub Actions; Vercel desde `main`",
    },
    "movil": {
        "COMANDOS": "- `flutter pub get` · `flutter run` · `./check.ps1` (formato, análisis, pruebas)\n- APK: `flutter build apk --release` (subir el build `+N` en `pubspec.yaml` antes)",
        "EMPEZAR": "```bash\ngit config core.hooksPath .githooks   # una vez por clon\nflutter pub get\nflutter run\n```",
        "CHECK": "```powershell\n./check.ps1\n```",
        "ESTRUCTURA": "```\nlib/app/                     arranque, tema y rutas\nlib/core/                    reloj, conexión, formatos y cliente de Supabase\nlib/design/                  tokens de marca y widgets comunes\nlib/features/<funcionalidad>/\n  data/                      repositorios (lo único que importa supabase_flutter)\n  domain/                    modelos y reglas en Dart puro\n  presentation/              pantallas y controladores de Riverpod\ntest/                        pruebas espejo de lib/, más la prueba de import de las capas\n```",
        "STACK": "- Flutter 3.50 / Dart 3.14 (`environment.sdk: ^3.14.0`), con material_ui y cupertino_ui\n- flutter_riverpod para el estado\n- flutter_lints con análisis estricto (`analysis_options.yaml`)\n- Supabase con supabase_flutter cuando hay datos compartidos; shared_preferences para lo local\n- flutter_launcher_icons\n- GitHub Actions",
    },
    "script": {
        "COMANDOS": "- `uv sync` · `uv run python -m {{PAQUETE}} ...`\n- Check: `uv run ruff format --check && uv run ruff check && uv run mypy && uv run pytest`",
        "EMPEZAR": "```bash\ngit config core.hooksPath .githooks   # una vez por clon\nuv sync\nuv run python -m {{PAQUETE}} --help\n```",
        "CHECK": "```bash\nuv run ruff format --check && uv run ruff check && uv run mypy && uv run pytest\n```",
        "ESTRUCTURA": "```\nsrc/{{PAQUETE}}/   código; entradas y salidas por argumentos\ntests/             pruebas con datos sintéticos\n```",
        "STACK": "- Python fijado en `requires-python`, gestionado con uv\n- ruff (lint y formato), mypy estricto, pytest\n- GitHub Actions",
    },
}

REQUERIDOS = {
    "comun": [".editorconfig", ".gitattributes", ".gitignore", "README.md", "CLAUDE.md",
              "docs/arquitectura/adr/0001-stack-y-estructura.md", "docs/arquitectura/calidad-codigo.md",
              "docs/glosario-codigo.md", ".github/workflows/ci.yml",
              # Seguridad desde el primer commit (references/seguridad.md).
              ".githooks/pre-commit", ".gitleaks.toml", ".github/workflows/seguridad.yml",
              ".github/dependabot.yml", "docs/arquitectura/seguridad.md",
              # Ciclo de cada funcionalidad (references/funcionalidades.md).
              "docs/funcionalidades/_plantilla/spec.md", "docs/funcionalidades/_plantilla/plan.md",
              "docs/funcionalidades/_plantilla/tareas.md",
              *(f"docs/guias/{g}" for g in GUIAS)],
    "web": ["package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml", "turbo.json", ".nvmrc",
            "tsconfig.base.json", "eslint.config.mjs", ".prettierrc.json", ".dependency-cruiser.cjs",
            ".env.example", "packages/domain", "packages/application", "packages/infrastructure", "apps/web"],
    "movil": ["pubspec.yaml", "pubspec.lock", "analysis_options.yaml", "check.ps1", "lib", "test"],
    "script": ["pyproject.toml", "uv.lock", ".python-version", "src", "tests"],
}
MARCADOR = re.compile(r"\{\{[A-Z_]+\}\}")
# Una acción o imagen de CI se fija por SHA de 40 caracteres o por digest; una etiqueta (@v4) puede cambiar.
USES_SIN_FIJAR = re.compile(r"^\s*(?:-\s*)?uses:\s*(?!\./)[^@\s]+@(?![0-9a-f]{40}\b)\S+", re.M)
IMAGEN_SIN_FIJAR = re.compile(r"^\s*[A-Z_]+:\s*[\w./-]+/[\w./-]+:[\w.-]+\s*$", re.M)


def ubicar(rel: str, destino: Path, contexto: Path | None) -> Path:
    """Dónde va un archivo de la plantilla: en el repo o, con contexto local, en el contexto."""
    if contexto is not None:
        if rel.startswith("docs/"):
            return contexto / rel.removeprefix("docs/")
        if rel == "CLAUDE.md":
            return contexto.parent / "CLAUDE.md"
    return destino / rel


def ajustar_rutas(texto: str, out: Path, destino: Path, contexto: Path | None) -> str:
    """Con contexto local, las rutas `docs/…` que citan los textos apuntan al contexto."""
    if contexto is None:
        return texto
    base = Path(os.path.relpath(contexto, destino)) if out.is_relative_to(destino) else Path(contexto.name)
    return texto.replace("`docs/", f"`{base.as_posix()}/")


def copiar(origen: Path, destino: Path, valores: dict[str, str], forzar: bool,
           contexto: Path | None) -> tuple[list[str], list[str]]:
    creados, omitidos = [], []
    for f in sorted(origen.rglob("*")):
        if f.is_dir():
            continue
        rel = f.relative_to(origen)
        out = ubicar(rel.as_posix(), destino, contexto)
        if out.exists() and not forzar:
            omitidos.append(rel.as_posix())
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            texto = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            shutil.copy2(f, out)
        else:
            for _ in range(2):  # dos pasadas: hay textos que contienen marcadores
                for k, v in valores.items():
                    texto = texto.replace("{{" + k + "}}", v)
            out.write_text(ajustar_rutas(texto, out, destino, contexto), encoding="utf-8", newline="\n")
        if rel.parts[0] == ".githooks":
            out.chmod(0o755)  # Linux y macOS exigen permiso de ejecución para correr el gancho.
        creados.append(rel.as_posix())
    return creados, omitidos


def copiar_guias(destino: Path, contexto: Path | None, forzar: bool) -> tuple[list[str], list[str]]:
    """Copia las guías de la skill al proyecto, con una cabecera que dice de dónde vienen."""
    creados, omitidos = [], []
    for guia in GUIAS:
        rel = f"docs/guias/{guia}"
        out = ubicar(rel, destino, contexto)
        if out.exists() and not forzar:
            omitidos.append(rel)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        texto = CABECERA_GUIA.format(fecha=date.today().isoformat())
        texto += (SKILL / "references" / guia).read_text(encoding="utf-8")
        out.write_text(ajustar_rutas(texto, out, destino, contexto), encoding="utf-8", newline="\n")
        creados.append(rel)
    return creados, omitidos


def paquete_python(destino: Path, paquete: str) -> list[str]:
    """Paquete mínimo en src/ para que `uv sync` lo instale y `python -m <paquete>` funcione."""
    base = destino / "src" / paquete
    if base.exists():
        return []
    base.mkdir(parents=True)
    (base / "__init__.py").write_text(f'"""{paquete}."""\n', encoding="utf-8", newline="\n")
    (base / "__main__.py").write_text(
        '"""Punto de entrada: `python -m ' + paquete + '`."""\n\n'
        "import argparse\n\n\n"
        "def main(argv: list[str] | None = None) -> int:\n"
        '    parser = argparse.ArgumentParser(prog="' + paquete + '")\n'
        "    parser.parse_args(argv)\n"
        "    return 0\n\n\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8", newline="\n")
    return [f"src/{paquete}/__init__.py", f"src/{paquete}/__main__.py"]


def verificar(destino: Path, tipo: str, contexto: Path | None) -> int:
    requeridos = REQUERIDOS["comun"] + REQUERIDOS[tipo]
    faltan = [r for r in requeridos if not ubicar(r, destino, contexto).exists()]
    sin_llenar = []
    revisar = [destino] + ([contexto, contexto.parent / "CLAUDE.md"] if contexto else [])
    for raiz in revisar:
        archivos = [raiz] if raiz.is_file() else raiz.rglob("*") if raiz.exists() else []
        for f in archivos:
            if not f.is_file() or any(p in {"node_modules", ".git", "build", ".dart_tool", ".venv"} for p in f.parts):
                continue
            try:
                if MARCADOR.search(f.read_text(encoding="utf-8")):
                    sin_llenar.append(f.as_posix())
            except (UnicodeDecodeError, OSError):
                pass
    git_ok = (destino / ".git").exists()
    gancho_ok = git_ok and _git(destino, "config", "core.hooksPath") == ".githooks"
    sin_fijar = _ci_sin_fijar(destino)
    gitleaks_ok = shutil.which("gitleaks") is not None
    print("## Verificación de la base")
    print("- Faltan: " + (", ".join(faltan) if faltan else "nada"))
    print("- Marcadores sin llenar: " + (", ".join(sin_llenar) if sin_llenar else "ninguno"))
    print("- Repositorio git: " + ("sí" if git_ok else "NO"))
    print("- Gancho de commit activo: " + ("sí" if gancho_ok else "NO (git config core.hooksPath .githooks)"))
    print("- CI fijado por SHA o digest: " + ("sí" if not sin_fijar else "NO: " + "; ".join(sin_fijar)))
    print("- gitleaks instalado: " + ("sí" if gitleaks_ok else "NO (winget install Gitleaks.Gitleaks · brew install gitleaks)"))
    return 1 if faltan or sin_llenar or not git_ok or not gancho_ok or sin_fijar or not gitleaks_ok else 0


def _git(destino: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(destino), *args], capture_output=True, text=True, check=False)
    return r.stdout.strip()


def _ci_sin_fijar(destino: Path) -> list[str]:
    """Acciones e imágenes de los flujos de CI que usan una etiqueta en vez de un SHA o digest."""
    hallazgos = []
    flujos = destino / ".github"
    for f in sorted(flujos.rglob("*.y*ml")) if flujos.exists() else []:
        texto = f.read_text(encoding="utf-8")
        rel = f.relative_to(destino).as_posix()
        hallazgos += [f"{rel}: {m.group(0).strip()}" for m in USES_SIN_FIJAR.finditer(texto)]
        hallazgos += [f"{rel}: {m.group(0).strip()}" for m in IMAGEN_SIN_FIJAR.finditer(texto)
                      if "@sha256:" not in m.group(0) and f.parent.name == "workflows"]
    return hallazgos


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--tipo", required=True, choices=["web", "movil", "script"])
    p.add_argument("--destino", required=True)
    p.add_argument("--verificar", action="store_true")
    p.add_argument("--nombre")
    p.add_argument("--descripcion", default="")
    p.add_argument("--cliente", default="Por definir")
    p.add_argument("--autor", help="por defecto, git config user.name")
    p.add_argument("--locale", default="es-CO", help="idioma de la interfaz y los documentos")
    p.add_argument("--zona-horaria", default="America/Bogota", help="para Dependabot")
    p.add_argument("--guias", action="store_true", help="solo vuelve a copiar las guías a docs/guias/")
    p.add_argument("--scope")
    p.add_argument("--node", default="24")
    p.add_argument("--pnpm", default="11.3.0")
    p.add_argument("--python", default="3.13")
    p.add_argument("--contexto", help="carpeta de contexto local, fuera del repo")
    p.add_argument("--forzar", action="store_true")
    a = p.parse_args()
    destino = Path(a.destino).resolve()
    contexto = Path(a.contexto).resolve() if a.contexto else None
    if contexto is not None and contexto.is_relative_to(destino):
        p.error("--contexto debe quedar fuera del repo (destino)")

    if a.verificar:
        return verificar(destino, a.tipo, contexto)
    if a.guias:
        creados, _ = copiar_guias(destino, contexto, forzar=True)
        print("Guías actualizadas: " + ", ".join(creados))
        return 0
    if not a.nombre:
        p.error("--nombre es obligatorio al sembrar")
    autor = a.autor or _git(Path.cwd(), "config", "user.name")
    if not autor:
        p.error("falta --autor (o configura git config --global user.name)")

    paquete = a.nombre.replace("-", "_")
    valores = {
        "NOMBRE": a.nombre, "DESCRIPCION": a.descripcion, "CLIENTE": a.cliente, "AUTOR": autor,
        "LOCALE": a.locale, "ZONA_HORARIA": a.zona_horaria,
        "FECHA": date.today().isoformat(), "TIPO": a.tipo, "SCOPE": a.scope or a.nombre,
        "NODE": a.node, "PNPM": a.pnpm, "PYTHON": a.python,
        "PYTHON_CORTO": a.python.replace(".", ""), "PAQUETE": paquete,
        **TEXTOS[a.tipo],
    }
    destino.mkdir(parents=True, exist_ok=True)
    creados, omitidos = [], []
    for capa in ("comun", a.tipo):
        c, o = copiar(PLANTILLAS / capa, destino, valores, a.forzar, contexto)
        creados += c
        omitidos += o
    c, o = copiar_guias(destino, contexto, a.forzar)
    creados += c
    omitidos += o
    if a.tipo == "web" and not (destino / ".nvmrc").exists():
        (destino / ".nvmrc").write_text(a.node + "\n", encoding="utf-8", newline="\n")
        creados.append(".nvmrc")
    if a.tipo == "script" and not (destino / ".python-version").exists():
        (destino / ".python-version").write_text(a.python + "\n", encoding="utf-8", newline="\n")
        creados.append(".python-version")
    if a.tipo == "script":
        creados += paquete_python(destino, paquete)
    print(f"Sembrado {a.tipo} en {destino}")
    print("Creados: " + ", ".join(creados))
    if omitidos:
        print("Ya existían (no se tocaron; usa --forzar si deben reemplazarse): " + ", ".join(omitidos))
    return 0


if __name__ == "__main__":
    sys.exit(main())
