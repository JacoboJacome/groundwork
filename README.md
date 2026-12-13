# groundwork

Una skill para [Claude Code](https://claude.com/claude-code) que arranca proyectos de software con la base
bien puesta desde el primer commit. Claude trabaja como arquitecto senior: pregunta lo necesario,
recomienda con su porqué y deja sembrado el stack, la calidad automática, la seguridad y la
documentación, para que cualquier persona o agente pueda continuar el proyecto.

La skill está en español (de Colombia, por defecto). [English summary below](#english-summary).

## Qué deja en cada proyecto

| Área | Qué queda |
|---|---|
| Decisiones | Cuestionario corto, ficha del proyecto revisada como arquitecto y ADR-0001 con lo irreversible |
| Stack | Versiones exactas y probadas juntas: Next.js 16 + Supabase en monorepo pnpm con Turborepo, Flutter 3.50, Astro, Python con uv |
| Calidad | Formato, lint, tipos, reglas de capas (dependency-cruiser), pruebas y CI con un solo comando `check` |
| Seguridad | Modelo de amenazas, gancho de commit con gitleaks, CI de seguridad (gitleaks, OSV-Scanner, Semgrep), acciones fijadas por SHA, Dependabot con espera de 14 días, RLS con pruebas pgTAP y una puerta antes de producción |
| Documentación | README, `CLAUDE.md` para agentes, guía de calidad, glosario, seguridad del proyecto y preguntas abiertas |
| Funcionalidades | Un ciclo para cada una: spec → aclarar → plan → tareas → revisión cruzada → implementar → verificar contra la spec |

Tipos de proyecto: aplicación web, plataforma con varios productos (landing, web app, app móvil y base),
app móvil y script o ETL en Python.

## Instalación

**Como plugin** (recomendado; se actualiza con `/plugin`):

```text
/plugin marketplace add JacoboJacome/groundwork
/plugin install groundwork@groundwork
```

**A mano:**

```bash
git clone https://github.com/JacoboJacome/groundwork.git
cp -r groundwork/skills/groundwork ~/.claude/skills/groundwork
```

### Requisitos

- Claude Code, git y Python 3.12 o más reciente (el script de siembra solo usa la librería estándar).
- [gitleaks](https://github.com/gitleaks/gitleaks) para el gancho de commit: `winget install Gitleaks.Gitleaks`
  en Windows o `brew install gitleaks` en macOS. Sin gitleaks, el gancho usa Docker si está encendido.
- Según el proyecto: Node 24 y pnpm 11 (web), Flutter 3.50 (móvil), [uv](https://docs.astral.sh/uv/) (Python).

Está probada en Windows. En macOS y Linux funciona igual, salvo `check.ps1` de los proyectos móviles, que
necesita PowerShell 7 (`pwsh`).

## Tu perfil

Copia [`skills/groundwork/assets/perfil.ejemplo.md`](skills/groundwork/assets/perfil.ejemplo.md) a
`~/.claude/groundwork/perfil.md` y llénalo: autor, carpeta de proyectos, identificador de apps móviles,
país y ley de datos, idioma, zona horaria, tus proyectos de referencia y tus reglas propias. Si no lo
tienes, la skill te pregunta esos datos la primera vez. El perfil vive fuera de la skill para que una
actualización no lo borre.

## Uso

Pídelo con tus palabras: «quiero arrancar una app para gestionar reservas», «empecemos un proyecto
nuevo», «siembra un script que lea estos Excel». También puedes invocarla directo con `/groundwork`
(`/groundwork:groundwork` si la instalaste como plugin).

La skill sigue nueve pasos: cuestionario y ficha, repositorio, plantillas, stack con versiones exactas,
la aplicación, calidad en verde, contexto, verificación con primer commit y entrega. Nunca crea repos
remotos, proyectos en la nube ni despliega sin tu confirmación.

Después del arranque, cada funcionalidad sigue el ciclo de
[`references/funcionalidades.md`](skills/groundwork/references/funcionalidades.md), y antes del primer
dato real, la puerta de [`references/seguridad.md`](skills/groundwork/references/seguridad.md) (sección 9).

## Cómo está organizada

```text
skills/groundwork/
├── SKILL.md                 # el paso a paso
├── references/              # arquitecto, cuestionario, stacks, convenciones, estándar,
│                            # calidad, funcionalidades y seguridad
├── assets/plantillas/       # comun/, web/, movil/, script/
├── assets/perfil.ejemplo.md
└── scripts/sembrar.py       # copia las plantillas, llena los marcadores y verifica
```

## Créditos

- El ciclo de funcionalidades adapta ideas de [Spec Kit](https://github.com/github/spec-kit) (GitHub, MIT):
  spec con historias priorizadas, aclaraciones acotadas, control del plan contra las reglas del proyecto,
  tareas con criterio de terminado y verificación contra la spec.
- La puerta antes de producción usa, si la tienes instalada, la skill
  [security-audit](https://github.com/cloudflare/security-audit-skill) de Cloudflare (MIT). No viene
  incluida aquí.

## Contribuir

Issues y PR son bienvenidos. Si cambias una versión del stack, prueba la siembra completa con `check` en
verde y actualiza la tabla de [`references/stacks.md`](skills/groundwork/references/stacks.md).

## Licencia

[MIT](LICENSE)

---

## English summary

**groundwork** is a Claude Code skill (in Spanish) that bootstraps new software projects the way a senior
architect would. It asks a short questionnaire, writes a project brief, and seeds pinned stack versions
(Next.js + Supabase monorepo, Flutter, Astro, Python/uv), automated quality checks, day-one security (a
gitleaks pre-commit hook, CI with gitleaks, OSV-Scanner and Semgrep, SHA-pinned actions, a Dependabot
cooldown, RLS with pgTAP tests), and documentation for humans and agents. After setup, every feature
follows a spec → clarify → plan → tasks → analyze → implement → verify cycle adapted from GitHub's Spec
Kit.

Install with `/plugin marketplace add JacoboJacome/groundwork` and then
`/plugin install groundwork@groundwork`, or copy `skills/groundwork` into `~/.claude/skills/`. Put your
personal defaults (author, folders, locale, data-protection law) in `~/.claude/groundwork/perfil.md`,
using `assets/perfil.ejemplo.md` as the template. MIT licensed.
