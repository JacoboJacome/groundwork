"""Pruebas sin red en repositorios efímeros. Ejecutar con unittest discover -s tests."""

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "groundwork"
sys.path.insert(0, str(SKILL / "scripts"))
import sembrar

DESCRIPCION = 'Ventas "día" en C:\\informes'
AUTOR = 'Equipo "A"'


class Groundwork(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.base = Path(temporal.name).resolve()
        self.repo = self.base / "mi proyecto"
        self.contexto = self.base / "contexto"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "core.hooksPath", ".githooks")

    def correr(self, *args, ok=True, **opts):
        r = subprocess.run(args, cwd=self.repo, capture_output=True, encoding="utf-8",
                           errors="replace", **opts)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def git(self, *args, **opts):
        return self.correr("git", *args, **opts)

    def sembrar(self, tipo="script", *args, nombre="ventas-dia", ok=True):
        return self.correr(sys.executable, "-I", SKILL / "scripts" / "sembrar.py",
                           "--tipo", tipo, "--destino", self.repo, "--nombre", nombre,
                           "--autor", AUTOR, "--descripcion", DESCRIPCION, *args, ok=ok)

    def test_ci_de_groundwork(self):
        self.comprobar_ci(ROOT)

    def comprobar_ci(self, repo=None):
        repo = repo or self.repo
        for f in (repo / ".github").rglob("*.yml"):
            data = yaml.load(f.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
            if f.name == "dependabot.yml":
                self.assertEqual(data["version"], "2")
                continue
            self.assertIn("pull_request", data["on"])
            self.assertEqual(data["permissions"], {"contents": "read"})
            for job in data["jobs"].values():
                for step in job["steps"]:
                    if "uses" in step:
                        self.assertRegex(step["uses"], r"^[^@]+@[0-9a-f]{40}$")
                        if step["uses"].startswith("actions/checkout@"):
                            self.assertEqual(step["with"]["persist-credentials"], "false")
        self.assertFalse(sembrar._ci_sin_fijar(repo))

    def test_descubrimiento(self):
        meta = yaml.safe_load((SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1])
        plugin, mercado = [json.loads((ROOT / ".claude-plugin" / f"{n}.json").read_text(
            encoding="utf-8")) for n in ("plugin", "marketplace")]
        self.assertEqual(meta["name"], plugin["name"])
        self.assertEqual(plugin["version"], mercado["plugins"][0]["version"])
        self.assertTrue(meta["description"].strip())

    def test_check_se_detiene_al_fallar(self):
        import runpy
        self.sembrar()
        with patch("shutil.which", return_value="/test/uv"), patch("subprocess.run") as run:
            run.side_effect = [subprocess.CompletedProcess([], 0), subprocess.CompletedProcess([], 3)]
            with self.assertRaises(SystemExit) as exc:
                runpy.run_path(str(self.repo / "check.py"), run_name="__main__")
            self.assertEqual(exc.exception.code, 3)
            self.assertEqual(run.call_count, 2)
            for llamada in run.call_args_list:
                self.assertIn("--locked", llamada.args[0])

    def test_script_cli_y_contexto(self):
        self.sembrar("script", "--contexto", self.contexto)
        proyecto = tomllib.loads((self.repo / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        self.assertEqual(proyecto["description"], DESCRIPCION)
        self.assertEqual(proyecto["authors"][0]["name"], AUTOR)
        self.assertFalse((self.repo / "docs").exists())
        self.assertTrue((self.contexto / "ficha-del-proyecto.md").is_file())
        self.assertTrue((self.base / "CLAUDE.md").is_file())
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("../contexto", readme)
        self.assertIn("ventas_dia", readme)
        env = dict(os.environ, PYTHONPATH=str(self.repo / "src"))
        self.correr(sys.executable, "-m", "ventas_dia", "--help", env=env)
        self.correr(sys.executable, "-m", "ventas_dia", "--invalido", env=env, ok=False)
        self.comprobar_ci()

    def test_guias_y_contexto_no_sobrescriben_la_ficha(self):
        salida = self.sembrar("script", "--contexto", self.contexto)
        self.assertIn("../contexto/ficha-del-proyecto.md", salida)
        ficha = self.contexto / "ficha-del-proyecto.md"
        ficha.write_text("Mi alcance")
        guia = self.contexto / "guias/seguridad.md"
        guia.write_text("Guía anterior", encoding="utf-8")
        self.sembrar("script", "--guias", "--contexto", self.contexto)
        self.assertIn("--contexto", guia.read_text(encoding="utf-8"))
        self.assertEqual(ficha.read_text(), "Mi alcance")
        self.assertFalse((self.repo / "docs").exists())

    def test_rechaza_enlaces(self):
        self.contexto.mkdir()
        fuera = self.base / "ajeno"
        fuera.mkdir()
        try:
            (self.contexto / "arquitectura").symlink_to(fuera, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                raise
            self.correr("cmd", "/c", "mklink", "/J", self.contexto / "arquitectura", fuera)
        self.sembrar("script", "--contexto", self.contexto, ok=False)
        self.assertEqual(list(fuera.iterdir()), [])
        self.assertFalse((self.repo / "README.md").exists())

    def test_web(self):
        self.sembrar("web", "--scope", "ventas")
        for f in self.repo.rglob("*.json"):
            data = json.loads(f.read_text(encoding="utf-8"))
            if f.name == "package.json":
                self.assertEqual(data["author"], AUTOR)
        self.comprobar_ci()
        self.git("check-ignore", "datos/clientes.xlsx")
        self.git("check-ignore", "apps/web/src/data/index.ts", ok=False)

    def test_flutter(self):
        for f in ("pubspec.yaml", "README.md", "analysis_options.yaml", ".gitignore"):
            (self.repo / f).write_text("flutter\n")
        self.sembrar("movil", "--forzar")
        self.assertIn("flutter", (self.repo / ".gitignore").read_text())
        self.git("check-ignore", "android/key.properties")
        self.git("check-ignore", "lib/features/test/data/store.dart", ok=False)
        self.comprobar_ci()

    def test_entradas_invalidas_no_escriben(self):
        for nombre in ("../fuera", "a/b", "123", "class", "json", "con", "a--b"):
            self.sembrar(nombre=nombre, ok=False)
        self.sembrar("web", "--scope", "a/b", ok=False)
        self.sembrar("script", "--contexto", self.repo / "docs", ok=False)
        self.sembrar("script", "--zona-horaria", "UTC\nfoo: true", ok=False)
        self.assertEqual(list(self.repo.iterdir()), [self.repo / ".git"])
        self.assertFalse((self.base / "fuera").exists())

    def test_no_sobrescribir(self):
        privado = self.base / "CLAUDE.md"
        privado.write_text("anterior")
        self.sembrar("script", "--contexto", self.contexto, ok=False)
        self.sembrar("script", "--forzar", ok=False)
        self.assertEqual(privado.read_text(), "anterior")
        self.assertFalse((self.repo / ".githooks").exists())
        self.assertFalse(self.contexto.exists())

    def test_ganchos_reales_de_git(self):
        self.sembrar()
        mensaje = self.base / "mensaje"
        for asunto, ok in (("chore: estructura inicial", True), ("fix(cli): validar (RF-002)", True),
                           ("cambios", False), ("feat: ", False), ("fix: fin.", False)):
            mensaje.write_text(asunto + "\n", encoding="utf-8")
            self.git("hook", "run", "commit-msg", "--", str(mensaje), ok=ok)
        for nombre in (".env.example", ".dev.vars.example"):
            (self.repo / nombre).touch()
            self.git("add", nombre)
        self.git("hook", "run", "pre-commit", "--", "--ci")
        for nombre in ("área/.env.local", "ventas.csv", "firma.jks", "datos/real.txt"):
            f = self.repo / nombre
            f.parent.mkdir(exist_ok=True)
            f.touch()
            self.git("add", "-f", nombre)
            for args in ((), ("--", "--ci")):
                salida = self.git("hook", "run", "pre-commit", *args, ok=False)
                self.assertIn("Archivo prohibido" if "datos/" not in nombre else "Datos locales", salida)
            self.git("rm", "-q", "--cached", nombre)

    def test_controles_ci_incompletos(self):
        self.sembrar()
        flujo = self.repo / ".github/workflows/seguridad.yml"
        contenido = flujo.read_text(encoding="utf-8")
        for original, cambio in (("persist-credentials: false", "persist-credentials: true"),
                                 ("contents: read", "contents: write"),
                                 ("  secretos:", "  otro:"),
                                 ("  pull_request:", "  otro_evento:")):
            flujo.write_text(contenido.replace(original, cambio, 1), encoding="utf-8")
            self.assertTrue(sembrar._ci_sin_fijar(self.repo), original)

    def test_sin_escaner_y_archivo_ajeno(self):
        self.sembrar()
        with patch.object(sembrar, "disponible", return_value=False):
            with contextlib.redirect_stdout(io.StringIO()) as salida:
                self.assertEqual(sembrar.verificar(self.repo, "script", None), 1)
            self.assertIn("Gitleaks", salida.getvalue())
        self.sembrar("script", "--guias", "--contexto", self.contexto, ok=False)
        self.assertFalse(self.contexto.exists())

    def test_referencias_mutables(self):
        self.sembrar()
        flujo = self.repo / ".github/workflows/otro.yaml"
        for instruccion in ("- uses: 'actions/checkout@v4'", "image: postgres:latest",
                            "OSV_SCANNER: ghcr.io/a/b:v1@sha256:123", "uses: a/b@" + "a"*40 + "-dev"):
            flujo.write_text(instruccion)
            self.assertTrue(sembrar._ci_sin_fijar(self.repo), instruccion)

    def test_verificacion_y_datos_privados(self):
        self.sembrar()
        (self.repo / "uv.lock").write_text("version = 1\n")
        self.git("add", "--chmod=+x", *sembrar.HOOKS)
        with patch.object(sembrar, "disponible", return_value=True), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sembrar.verificar(self.repo, "script", None), 1)
            for f in self.repo.rglob("*.md"):
                texto = f.read_text(encoding="utf-8")
                f.write_text(sembrar.MARCADOR.sub("ejemplo", texto), encoding="utf-8")
            privado = self.repo / ".env.local"
            privado.write_text("{{PRIVADO}}")
            leer = Path.read_text

            def lectura(ruta, **kw):
                self.assertNotEqual(ruta, privado)
                return leer(ruta, **kw)

            with patch.object(Path, "read_text", lectura):
                self.assertEqual(sembrar.verificar(self.repo, "script", None), 0)
            (self.repo / "docs/ficha-del-proyecto.md").unlink()
            self.assertEqual(sembrar.verificar(self.repo, "script", None), 1)
