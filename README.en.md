# Groundwork

[Español](README.md) · **English**

Groundwork is a [Claude Code skill](skills/groundwork/SKILL.md) for deciding what to build first and setting up a repository where the team can test it. It starts with users, constraints and risks. The result includes a project brief, architecture decisions, tests, Git conventions and continuous integration (CI) workflows.

## Try it on a project

```text
/groundwork:groundwork
We need a booking app for two locations. Reception staff must be able
to book the last slot without double-booking it. Payments can wait.
Two people have three weeks. Propose a scope and stack before creating files.
```

For this example, one acceptance criterion could be that two simultaneous requests for the final slot produce one booking and one rejection. The brief names the person who accepts the outcome. An architecture decision record (ADR) explains where the system enforces exclusivity. An integration test checks the result and CI runs it on each proposed change.

You can request a design only. Once authorized to create files, the skill works in a new or empty directory. Publishing, provisioning remote resources and deploying require separate authorization.

## Installation

Install the plugin in Claude Code and invoke it with `/groundwork:groundwork`.

```text
/plugin marketplace add JacoboJacome/groundwork
/plugin install groundwork@groundwork
```

For a manual installation, run these commands in Bash if the skill directory does not already exist. Invoke it with `/groundwork`.

```bash
git clone https://github.com/JacoboJacome/groundwork.git
mkdir -p ~/.claude/skills
cp -R groundwork/skills/groundwork ~/.claude/skills/
```

You need Git, Bash (included with Git for Windows) and Python 3.12 or later. The generator uses the standard library. Commits require [Gitleaks](https://github.com/gitleaks/gitleaks) or a running Docker daemon. The hook blocks the commit if neither works.

The [profile](skills/groundwork/assets/perfil.ejemplo.md) is optional. Copy the example to `~/.claude/groundwork/perfil.md` to save your author name, project directory, language, region and preferences. The instructions and templates are in Spanish. Keep secrets out of the profile.

## What the project gets

| Area | Decisions and evidence |
|---|---|
| [Scope](skills/groundwork/references/cuestionario.md) | The brief names owners, the first milestone, exclusions, assumptions and measurable criteria with positive and negative tests. |
| [Stack](skills/groundwork/references/stacks.md) | Compare options against constraints, operating costs and compatibility. Record versions and verify installation against the lockfile. |
| [Architecture](skills/groundwork/references/arquitecto.md) | ADR-0001 records data flow, contracts, component boundaries, rejected options and recovery steps. |
| [Commits](skills/groundwork/references/convenciones.md) | Agree on branches, review and co-authorship. Keep one logical change per commit. The hook checks the subject format, for example `fix(bookings): prevent duplicates (RF-001)`. |
| [Security](skills/groundwork/references/seguridad.md) | Map each priority threat to a control and a test. Record data handling, permissions, secret names without values and incident response. |
| [CI](skills/groundwork/references/estandar.md) | GitHub Actions checks pull requests and pushes to `main` and `stage`. The security workflow also runs Gitleaks, OSV-Scanner and Semgrep weekly. Dependabot proposes updates. |

Documentation lives in `docs/`. For private context, `--contexto` puts documentation in a sibling directory and `CLAUDE.md` in the parent. Keep the parent outside other repositories. Enable the hooks in each clone with `git config core.hooksPath .githooks`.

## Available starting points

| `--tipo` | What the generator creates | What the agent completes |
|---|---|---|
| `web` | A pnpm and Turbo workspace, TypeScript packages, dependency rules and CI. The default baseline uses Node 24 and pnpm 11. | Create the selected apps, install dependencies and run `pnpm check` and `pnpm build`. Add Playwright and axe for Next. Add migrations, RLS and pgTAP tests for Supabase. |
| `movil` | Analysis rules, `check.ps1`, ignore patterns and CI for a fresh Flutter 3.50 project. | Align the SDK and lockfile, adapt the app and run `./check.ps1` with PowerShell or the equivalent CI commands. |
| `script` | A Python package, CLI, smoke test, uv configuration and `check.py`. | Implement the first validation, generate `uv.lock` with `uv sync` and run `python check.py` for Ruff, mypy and pytest. |

A multi-product platform combines starting points. Astro, Expo and Node APIs require [workspace adjustments](skills/groundwork/references/instalacion.md). The script alone does not produce a finished application.

## How to assess readiness

1. The team can demonstrate the agreed milestone and explain outstanding risks and limitations.
2. `sembrar.py --verificar` checks required files, placeholders, hooks in Git, scanner availability and CI references in the template formats. Run `python -I skills/groundwork/scripts/sembrar.py --help` for options.
3. Report local checks, commit status and remote jobs separately. Passing structural checks does not establish that GitHub Actions ran.
4. Before handling real data, follow section 9 of the security guide. For the next milestone, use the [feature workflow](skills/groundwork/references/funcionalidades.md) from specification through verification.

## Testing Groundwork

From the repository root, run the suite in a development environment with Python 3.12 or later, Git and Bash.

```bash
python -m pip install PyYAML==6.0.2
python -X utf8 -m unittest discover -s tests -v
```

Tests generate temporary projects, parse manifests and workflows, run the sample CLI and exercise hooks through Git. A Linux integration job also installs the generated Python project and runs its quality checks and secret scanning hook. When changing versions, also install and test the affected stack.

## Credits and license

Groundwork adapts parts of two MIT-licensed projects.

- **Cloudflare’s [security-audit](https://github.com/cloudflare/security-audit-skill)** contributed the approach to threat modeling, trust boundaries, high-risk flow reviews and verification of findings. Groundwork applies it during design and before production. [Cloudflare license](https://github.com/cloudflare/security-audit-skill/blob/main/LICENSE).
- **GitHub’s [Spec Kit](https://github.com/github/spec-kit)** contributed the specification, clarification, planning, task breakdown and cross-checking process, including traceability from requirements to tests. [GitHub license](https://github.com/github/spec-kit/blob/main/LICENSE).

Both external tools are optional. Groundwork is released under the [MIT license](LICENSE).
