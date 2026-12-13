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

Se comprueban las colisiones antes de copiar. --forzar solo sustituye el README y las
opciones de análisis de un proyecto Flutter recién generado.

Con --contexto (contexto local, fuera del repo), `docs/` se siembra en esa carpeta conservando las
subcarpetas (`docs/arquitectura/adr/` → `<contexto>/arquitectura/adr/`) y `CLAUDE.md` en la carpeta
que contiene al contexto, para que Claude lo lea también dentro del repo.
"""

from __future__ import annotations

import argparse
import json
import keyword
import os
import re
import shutil
import subprocess
import sys
import tomllib
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
PLANTILLAS = SKILL / "assets" / "plantillas"
GUIAS = ("seguridad.md", "funcionalidades.md")
CABECERA_GUIA = (
    "<!-- Copia de la guía de la skill groundwork (https://github.com/JacoboJacome/groundwork), "
    "copiada el {fecha}.\n"
    "     No se edita aquí: lo propio del proyecto va en `docs/arquitectura/`. Las menciones a «pasos» son "
    "de la skill.\n"
    "     Para traer la versión más reciente: sembrar.py --guias --tipo <tipo> --destino <repo>. -->\n\n"
)

TEXTOS = {
    "web": {
        "COMANDOS": "- `pnpm install --frozen-lockfile` · `pnpm dev` · `pnpm check` (formato, lint, tipos, dependencias, pruebas)\n- `pnpm db:reset` · `pnpm db:test` (Supabase local, servicios mínimos; detener al terminar)",
        "EMPEZAR": "```bash\ngit config core.hooksPath .githooks   # una vez por clon\npnpm install --frozen-lockfile\ncp .env.example apps/web/.env.local   # y llenar valores\npnpm dev\n```",
        "CHECK": "```bash\npnpm check\n```",
        "ESTRUCTURA": "```\npackages/domain          reglas y cálculos puros (sin E/S)\npackages/application     casos de uso y puertos\npackages/infrastructure  Supabase, archivos, servicios externos\napps/web/src/app         rutas de Next.js (delgadas)\napps/web/src/features    una carpeta por funcionalidad\napps/web/src/server      contenedor de composición y sesión\napps/web/src/shared      UI (shadcn), hooks y utilidades comunes\nsupabase/migrations      esquema versionado\n```",
        "STACK": "- pnpm + Turborepo, Node fijado en `.nvmrc`\n- TypeScript estricto, ESLint (typescript-eslint strict, jsx-a11y strict, react-hooks), Prettier\n- Arquitectura limpia vigilada por dependency-cruiser\n- Next.js (App Router) + Tailwind CSS 4 + shadcn/ui; gráficas con shadcn Charts (Recharts)\n- Supabase (Postgres, Auth, RLS), pgTAP\n- Vitest, Playwright + axe\n- GitHub Actions; Vercel desde `main`",
    },
    "movil": {
        "COMANDOS": "- `flutter pub get --enforce-lockfile` · `flutter run` · `./check.ps1` (formato, análisis, pruebas)\n- APK: `flutter build apk --release` (subir el build `+N` en `pubspec.yaml` antes)",
        "EMPEZAR": "```bash\ngit config core.hooksPath .githooks   # una vez por clon\nflutter pub get --enforce-lockfile\nflutter run\n```",
        "CHECK": "```powershell\n./check.ps1\n```",
        "ESTRUCTURA": "```\nlib/app/                     arranque, tema y rutas\nlib/core/                    reloj, conexión, formatos y cliente de Supabase\nlib/design/                  tokens de marca y widgets comunes\nlib/features/<funcionalidad>/\n  data/                      repositorios (lo único que importa supabase_flutter)\n  domain/                    modelos y reglas en Dart puro\n  presentation/              pantallas y controladores de Riverpod\ntest/                        pruebas espejo de lib/, más la prueba de import de las capas\n```",
        "STACK": "- Flutter 3.50 / Dart 3.14 (`environment.sdk: ^3.14.0`), con material_ui y cupertino_ui\n- flutter_riverpod para el estado\n- flutter_lints con análisis estricto (`analysis_options.yaml`)\n- Supabase con supabase_flutter cuando hay datos compartidos; shared_preferences para lo local\n- flutter_launcher_icons\n- GitHub Actions",
    },
    "script": {
        "COMANDOS": "- `uv sync --locked` · `uv run --locked python -m {{PAQUETE}} ...`\n- Check: `python check.py`",
        "EMPEZAR": "```bash\ngit config core.hooksPath .githooks   # una vez por clon\nuv sync --locked\nuv run --locked python -m {{PAQUETE}} --help\n```",
        "CHECK": "```bash\npython check.py\n```",
        "ESTRUCTURA": "```\nsrc/{{PAQUETE}}/   código; entradas y salidas por argumentos\ntests/             pruebas con datos sintéticos\n```",
        "STACK": "- Python fijado en `.python-version`, gestionado con uv\n- ruff (lint y formato), mypy estricto, pytest\n- GitHub Actions",
    },
}

REQUERIDOS = {
    "comun": [".editorconfig", ".gitattributes", ".gitignore", "README.md", "CLAUDE.md",
              "docs/arquitectura/adr/0001-stack-y-estructura.md", "docs/arquitectura/calidad-codigo.md",
              "docs/glosario-codigo.md", "docs/ficha-del-proyecto.md", "docs/pendientes-cliente.md",
              ".github/workflows/ci.yml", ".githooks/commit-msg",
              # Seguridad desde el primer commit (references/seguridad.md).
              ".githooks/pre-commit", ".gitleaks.toml", ".github/workflows/seguridad.yml",
              ".github/dependabot.yml", "docs/arquitectura/seguridad.md",
              # Ciclo de cada funcionalidad (references/funcionalidades.md).
              "docs/funcionalidades/_plantilla/spec.md", "docs/funcionalidades/_plantilla/plan.md",
              "docs/funcionalidades/_plantilla/tareas.md",
              *(f"docs/guias/{g}" for g in GUIAS)],
    "web": ["package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml", "turbo.json", ".nvmrc",
            "tsconfig.base.json", "eslint.config.mjs", ".prettierrc.json", ".dependency-cruiser.cjs",
            ".env.example", *(f"packages/{p}/package.json" for p in ("domain", "application", "infrastructure"))],
    "movil": ["pubspec.yaml", "pubspec.lock", "analysis_options.yaml", "check.ps1", "lib/main.dart"],
    "script": ["pyproject.toml", "uv.lock", ".python-version", "check.py"],
}
MARCADOR = re.compile(r"\{\{([A-Z][A-Z_0-9]*)\}\}")
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
RESERVADO = re.compile(r"con|prn|aux|nul|(?:com|lpt)[1-9]")
HOOKS = (".githooks/pre-commit", ".githooks/commit-msg")


def ruta_segura(ruta: Path) -> bool:
    """No seguir enlaces ni junctions hacia datos externos, incluso si el destino aún no existe."""
    return all(not (p.is_symlink() or p.is_junction()) for p in (ruta, *ruta.parents))


def renderizar(texto: str, valores: dict[str, str], sufijo: str) -> str:
    # Los marcadores de TEXTOS se expanden antes de insertar datos del usuario.
    def valor(m: re.Match[str]) -> str:
        dato = valores.get(m[1], m[0])
        if sufijo in {".json", ".toml"}:
            return json.dumps(dato, ensure_ascii=False)[1:-1]
        return dato

    return MARCADOR.sub(valor, texto)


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
        return texto.replace("<!-- docs -->", "").replace("<!-- fin docs -->", "")
    if out == destino / "README.md":
        # El repositorio se puede compartir sin publicar el contexto privado.
        return re.sub(r"<!-- docs -->.*?<!-- fin docs -->", "", texto, flags=re.S)
    base = Path(os.path.relpath(contexto, destino)) if out.is_relative_to(destino) else Path(contexto.name)
    return texto.replace("`docs/", f"`{base.as_posix()}/")


def mostrar(rel: str, destino: Path, contexto: Path | None) -> str:
    return Path(os.path.relpath(ubicar(rel, destino, contexto), destino)).as_posix()


def copiar(origen: Path, destino: Path, valores: dict[str, str], contexto: Path | None) -> list[str]:
    creados = []
    for f in sorted(origen.rglob("*")):
        if f.is_dir():
            continue
        rel = f.relative_to(origen)
        out = ubicar(rel.as_posix(), destino, contexto)
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            texto = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            shutil.copy2(f, out)
        else:
            texto = renderizar(texto, valores, f.suffix)
            out.write_text(ajustar_rutas(texto, out, destino, contexto), encoding="utf-8", newline="\n")
        if rel.parts[0] == ".githooks":
            out.chmod(0o755)  # Linux y macOS exigen permiso de ejecución para correr el gancho.
        creados.append(mostrar(rel.as_posix(), destino, contexto))
    return creados


def copiar_guias(destino: Path, contexto: Path | None) -> list[str]:
    """Copia las guías de la skill al proyecto, con una cabecera que dice de dónde vienen."""
    creados = []
    for guia in GUIAS:
        rel = f"docs/guias/{guia}"
        out = ubicar(rel, destino, contexto)
        out.parent.mkdir(parents=True, exist_ok=True)
        texto = CABECERA_GUIA.format(fecha=date.today().isoformat())
        if contexto:
            texto = texto.replace("--destino <repo>", "--destino <repo> --contexto <contexto>")
        texto += (SKILL / "references" / guia).read_text(encoding="utf-8")
        out.write_text(ajustar_rutas(texto, out, destino, contexto), encoding="utf-8", newline="\n")
        creados.append(mostrar(rel, destino, contexto))
    return creados


def paquete_python(destino: Path, paquete: str) -> list[str]:
    """Paquete mínimo en src/ para que `uv sync --locked` lo instale y `python -m <paquete>` funcione."""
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
    pruebas = destino / "tests"
    pruebas.mkdir()
    (pruebas / "test_cli.py").write_text(
        f"from {paquete}.__main__ import main\n\n\n"
        "def test_cli() -> None:\n"
        "    assert main([]) == 0\n", encoding="utf-8", newline="\n")
    return [f"src/{paquete}/__init__.py", f"src/{paquete}/__main__.py", "tests/test_cli.py"]


def archivo(ruta: Path) -> bool:
    return ruta_segura(ruta) and ruta.is_file() and ruta.stat().st_size > 0


def _git(destino: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(destino), *args], capture_output=True,
                           encoding="utf-8", errors="replace", check=False)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def disponible(*cmd: str) -> bool:
    try:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=10, check=False).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _ci_sin_fijar(destino: Path) -> list[str]:
    """Revisa las formas de YAML de las plantillas. No sustituye a un validador de Actions."""
    hallazgos = []
    flujos = destino / ".github" / "workflows"
    if not ruta_segura(flujos):
        return ["directorio de flujos enlazado"]
    for f in sorted([*flujos.glob("*.yml"), *flujos.glob("*.yaml")]):
        if not archivo(f):
            hallazgos.append(f.name)
            continue
        texto = f.read_text(encoding="utf-8")
        if f.name in {"ci.yml", "seguridad.yml"}:
            for clave in ("pull_request", "push", "jobs", "permissions"):
                if not re.search(rf"^ *{clave}:", texto, re.M):
                    hallazgos.append(f"{f.name}: falta {clave}")
            if not re.search(r"^ +contents: *read\b", texto, re.M):
                hallazgos.append(f"{f.name}: revisar permisos de lectura")
            if f.name == "seguridad.yml":
                for job in ("secretos", "dependencias", "analisis"):
                    if not re.search(rf"^  {job}:", texto, re.M):
                        hallazgos.append(f"{f.name}: falta {job}")
            checkouts = re.split(r"^ *- *uses: *['\"]?actions/checkout@", texto, flags=re.M)[1:]
            if not checkouts or any(
                not re.search(r"^ +persist-credentials: *false\b", bloque.split("\n      - ")[0], re.M)
                for bloque in checkouts
            ):
                hallazgos.append(f"{f.name}: revisar checkout sin credenciales persistentes")
        for i, linea in enumerate(texto.splitlines(), 1):
            m = re.match(r"""^\s*(?:-\s*)?['"]?([\w-]+)['"]?\s*:\s*(.*)$""", linea)
            if not m:
                continue
            clave, valor = m.groups()
            valor = re.split(r"\s+#", valor)[0].strip().strip("'\"")
            if clave == "uses" and not valor.startswith("docker://"):
                if valor.startswith("./") or re.fullmatch(r"[^@\s]+@[0-9a-f]{40}", valor):
                    continue
            elif clave in {"image", "GITLEAKS", "OSV_SCANNER", "SEMGREP"} or (
                clave == "container" and valor or valor.startswith("docker://")
                or clave.isupper() and re.match(r"[\w./-]+/[\w.-]+[:@]", valor)
            ):
                if re.fullmatch(r"[^\s]+@sha256:[0-9a-f]{64}", valor):
                    continue
            else:
                continue
            hallazgos.append(f"{f.name}:{i} ({clave})")
    return hallazgos


def verificar(destino: Path, tipo: str, contexto: Path | None) -> int:
    requeridos = REQUERIDOS["comun"] + REQUERIDOS[tipo]
    problemas = []
    if tipo == "script":
        ruta = destino / "pyproject.toml"
        if archivo(ruta):
            try:
                nombre = tomllib.loads(ruta.read_text(encoding="utf-8"))["project"]["name"]
                if not SLUG.fullmatch(nombre):
                    raise ValueError
                paquete = nombre.replace("-", "_")
                requeridos += [f"src/{paquete}/{f}.py" for f in ("__init__", "__main__")]
            except (KeyError, ValueError, TypeError):
                problemas.append("pyproject.toml inválido")
        if not any(archivo(p) for p in (destino / "tests").glob("test_*.py")):
            problemas.append("falta una prueba tests/test_*.py")
    elif tipo == "movil":
        if not any(archivo(p) for p in (destino / "test").rglob("*_test.dart")):
            problemas.append("falta una prueba test/**/*_test.dart")
    else:
        apps = [f for f in (destino / "apps").glob("*/package.json") if archivo(f)]
        if not apps:
            problemas.append("falta apps/<producto>/package.json")
        requeridos.extend(f.relative_to(destino).as_posix() for f in apps)

    # Solo archivos conocidos. No recorrer los datos del cliente, .env, builds ni dependencias.
    for rel in requeridos:
        f = ubicar(rel, destino, contexto)
        rel = mostrar(rel, destino, contexto)
        if not archivo(f):
            problemas.append(f"falta, vacío o enlazado: {rel}")
            continue
        if f.suffix not in {".md", ".json", ".yml", ".toml", ".cjs"}:
            continue
        texto = f.read_text(encoding="utf-8")
        for marca in sorted(set(MARCADOR.findall(texto))):
            problemas.append(f"{rel}: falta completar {marca}")
        if f.suffix == ".json":
            try:
                datos = json.loads(texto)
                if not isinstance(datos, dict):
                    raise ValueError
                if rel == "package.json" or rel.startswith("apps/"):
                    scripts = datos.get("scripts", {})
                    for comando in (("check", "build") if rel == "package.json" else ("typecheck", "test")):
                        if not isinstance(scripts, dict) or not scripts.get(comando):
                            problemas.append(f"{rel}: falta el script {comando}")
            except ValueError:
                problemas.append(f"JSON inválido: {rel}")

    if not (destino / ".git").exists() or _git(destino, "rev-parse", "--is-inside-work-tree") != "true":
        problemas.append("repositorio Git inválido")
    if _git(destino, "config", "core.hooksPath") != ".githooks":
        problemas.append("activar git config core.hooksPath .githooks")
    for hook in HOOKS:
        if not os.access(destino / hook, os.X_OK):
            problemas.append(f"gancho no ejecutable: {hook}")
        if not _git(destino, "ls-files", "--stage", "--", hook).startswith("100755 "):
            problemas.append(f"ejecutar git add --chmod=+x {hook}")
    problemas.extend("revisar CI: " + item for item in _ci_sin_fijar(destino))
    if not disponible("gitleaks", "version") and not disponible("docker", "info"):
        problemas.append("Gitleaks no se puede ejecutar y Docker no responde")

    print("Verificación estructural (no ejecuta las pruebas, los ganchos ni CI)")
    for problema in problemas:
        print("- " + problema)
    if not problemas:
        print("Estructura verificada.")
    return int(bool(problemas))


def comprobar_salidas(p: argparse.ArgumentParser, destino: Path, contexto: Path | None,
                       tipo: str, forzar: bool, guias: bool) -> None:
    rutas = [f"docs/guias/{g}" for g in GUIAS]
    reemplazos = set()
    if guias and not archivo(ubicar("docs/ficha-del-proyecto.md", destino, contexto)) and not archivo(
        ubicar("docs/guias/seguridad.md", destino, contexto)
    ):
        p.error("--guias requiere un proyecto ya sembrado. Comprueba también --contexto.")
    if not guias and destino.is_dir() and (tipo != "movil" or not forzar):
        if any(f.name != ".git" for f in destino.iterdir()):
            p.error("destino ocupado, elige un directorio vacío o recién inicializado con Git")
    if not guias:
        if forzar:
            if tipo != "movil" or not archivo(destino / "pubspec.yaml"):
                p.error("--forzar solo se usa después de flutter create")
            reemplazos = {"README.md", "analysis_options.yaml"}
        for capa in ("comun", tipo):
            base = PLANTILLAS / capa
            rutas.extend(f.relative_to(base).as_posix() for f in base.rglob("*") if f.is_file())
        if tipo == "script":
            rutas.extend([".python-version", "src", "tests"])
        if tipo == "web":
            rutas.extend([".nvmrc", "apps"])
    for rel in rutas:
        ruta = ubicar(rel, destino, contexto)
        if not ruta_segura(ruta) or any(x.exists() and not x.is_dir() for x in ruta.parents):
            p.error(f"ruta no segura o bloqueada: {ruta}")
        if ruta.exists():
            if not (guias or rel in reemplazos) or not ruta.is_file() or ruta.stat().st_nlink != 1:
                p.error(f"ya existe, no se reemplaza: {ruta}")
    if tipo == "movil" and not guias:
        ignorar = destino / ".gitignore"
        if not ruta_segura(ignorar) or (ignorar.exists() and (
            not ignorar.is_file() or ignorar.stat().st_nlink != 1 or not forzar
        )):
            p.error("revisa el .gitignore generado por Flutter antes de sembrar")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--tipo", required=True, choices=["web", "movil", "script"])
    p.add_argument("--destino", required=True)
    modo = p.add_mutually_exclusive_group()
    modo.add_argument("--verificar", action="store_true")
    p.add_argument("--nombre")
    p.add_argument("--descripcion", default="")
    p.add_argument("--cliente", default="Por definir")
    p.add_argument("--autor", help="por defecto, git config user.name")
    p.add_argument("--locale", default="es-CO", help="idioma de la interfaz y los documentos")
    p.add_argument("--zona-horaria", default="America/Bogota", help="para Dependabot")
    modo.add_argument("--guias", action="store_true", help="solo vuelve a copiar las guías a docs/guias/")
    p.add_argument("--scope")
    p.add_argument("--node", default="24")
    p.add_argument("--pnpm", default="11.3.0")
    p.add_argument("--python", default="3.13")
    p.add_argument("--contexto", help="carpeta de contexto local, fuera del repo")
    modo.add_argument("--forzar", action="store_true")
    a = p.parse_args()
    destino = Path(os.path.abspath(a.destino))
    contexto = Path(os.path.abspath(a.contexto)) if a.contexto else None
    if not ruta_segura(destino) or (contexto and not ruta_segura(contexto)):
        p.error("usa rutas físicas sin enlaces para el destino y el contexto")
    if contexto and (contexto.parent != destino.parent or contexto == destino):
        p.error("--contexto debe ser una carpeta hermana del repositorio")
    if a.verificar:
        return verificar(destino, a.tipo, contexto)
    comprobar_salidas(p, destino, contexto, a.tipo, a.forzar, a.guias)
    if a.guias:
        print("Guías actualizadas: " + ", ".join(copiar_guias(destino, contexto)))
        return 0
    if not a.nombre or not SLUG.fullmatch(a.nombre) or RESERVADO.fullmatch(a.nombre):
        p.error("--nombre debe estar en kebab-case y comenzar con una letra (ej. mi-app)")
    if a.scope is not None and not SLUG.fullmatch(a.scope):
        p.error("--scope debe ser un identificador en kebab-case sin @")
    if not re.fullmatch(r"\d{2}", a.node) or not re.fullmatch(r"\d+\.\d+\.\d+", a.pnpm):
        p.error("usa una versión mayor de Node y una versión exacta de pnpm")
    if not re.fullmatch(r"3\.1[2-9]", a.python):
        p.error("--python debe tener formato 3.12 o posterior")
    if not re.fullmatch(r"(?:UTC|[A-Za-z_]+(?:/[\w+-]+)+)", a.zona_horaria):
        p.error("--zona-horaria debe ser un identificador IANA")
    autor = a.autor or _git(destino if destino.is_dir() else Path.cwd(), "config", "user.name")
    if not autor.strip():
        p.error("falta --autor o git config user.name")
    for dato in (autor, a.descripcion, a.cliente, a.locale):
        if not dato.isprintable() or MARCADOR.search(dato):
            p.error("usa texto de una sola línea sin marcadores de plantilla")

    paquete = a.nombre.replace("-", "_")
    if a.tipo == "script" and (keyword.iskeyword(paquete) or paquete in sys.stdlib_module_names):
        p.error("el nombre del paquete colisiona con Python o su biblioteca estándar")
    valores = {
        "NOMBRE": a.nombre, "DESCRIPCION": a.descripcion, "CLIENTE": a.cliente, "AUTOR": autor,
        "LOCALE": a.locale, "ZONA_HORARIA": a.zona_horaria,
        "FECHA": date.today().isoformat(), "TIPO": a.tipo, "SCOPE": a.scope or a.nombre,
        "NODE": a.node, "PNPM": a.pnpm, "PYTHON": a.python,
        "PYTHON_CORTO": a.python.replace(".", ""), "PAQUETE": paquete,
        **{k: v.replace("{{PAQUETE}}", paquete) for k, v in TEXTOS[a.tipo].items()},
    }
    destino.mkdir(parents=True, exist_ok=True)
    creados = []
    for capa in ("comun", a.tipo):
        creados.extend(copiar(PLANTILLAS / capa, destino, valores, contexto))
    creados.extend(copiar_guias(destino, contexto))
    reglas = (SKILL / "assets" / "gitignore-seguridad.txt").read_text(encoding="utf-8")
    with (destino / ".gitignore").open("a", encoding="utf-8", newline="\n") as f:
        f.write("\n" + reglas)
    if a.tipo == "movil":
        creados.append(".gitignore")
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
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, UnicodeError) as exc:
        sys.exit(f"No se pudo procesar el proyecto: {exc}")
