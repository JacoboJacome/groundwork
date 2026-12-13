# Groundwork

**Español** · [English](README.en.md)

Groundwork es una [skill de Claude Code](skills/groundwork/SKILL.md) para decidir qué construir primero y preparar un repositorio donde el equipo pueda probarlo. La conversación parte de los usuarios, las restricciones y el riesgo. El resultado incluye una ficha de alcance, decisiones de arquitectura, pruebas, reglas de Git y flujos de integración continua (CI).

## Pruébala con un proyecto

```text
/groundwork:groundwork
Necesito una app de reservas para dos sedes. Recepción debe poder ocupar
el último cupo sin duplicarlo. Los pagos quedan para después. Tenemos
tres semanas y dos personas. Propón el alcance y el stack antes de crear archivos.
```

En este ejemplo, el primer criterio de aceptación puede ser que dos solicitudes simultáneas por el último cupo produzcan una reserva y un rechazo. La ficha identifica quién lo acepta. El registro de decisión de arquitectura (ADR) explica dónde se garantiza la exclusión. Una prueba de integración comprueba el resultado y CI la ejecuta en cada propuesta de cambio.

Puedes pedir solo el diseño. Al autorizar la creación, la skill trabaja en un destino nuevo o vacío. La publicación, los recursos remotos y el despliegue requieren autorización aparte.

## Instalación

En Claude Code, instala el plugin y usa `/groundwork:groundwork`.

```text
/plugin marketplace add JacoboJacome/groundwork
/plugin install groundwork@groundwork
```

Para la instalación manual, ejecuta lo siguiente en Bash si todavía no existe la carpeta de la skill. Invócala con `/groundwork`.

```bash
git clone https://github.com/JacoboJacome/groundwork.git
mkdir -p ~/.claude/skills
cp -R groundwork/skills/groundwork ~/.claude/skills/
```

Necesitas Git, Bash (incluido en Git para Windows) y Python 3.12 o posterior. El generador usa la biblioteca estándar. Los commits requieren [Gitleaks](https://github.com/gitleaks/gitleaks) o Docker operativo. Si ninguno funciona, el gancho bloquea el commit.

El [perfil](skills/groundwork/assets/perfil.ejemplo.md) es opcional. Copia el ejemplo a `~/.claude/groundwork/perfil.md` para guardar autor, carpeta, idioma, región y preferencias. La guía y las plantillas están en español. No incluyas secretos.

## Qué queda en el proyecto

| Área | Decisión y evidencia |
|---|---|
| [Alcance](skills/groundwork/references/cuestionario.md) | La ficha identifica responsables, primer hito, exclusiones, supuestos y criterios medibles con pruebas de éxito y rechazo. |
| [Stack](skills/groundwork/references/stacks.md) | Se comparan alternativas por restricciones, coste de operación y compatibilidad. Se registran versiones y se comprueba la instalación con el lockfile. |
| [Arquitectura](skills/groundwork/references/arquitecto.md) | El ADR-0001 registra el flujo de datos, contratos, límites entre componentes, alternativas descartadas y recuperación ante fallos. |
| [Commits](skills/groundwork/references/convenciones.md) | Se acuerdan ramas, revisión y coautoría. Un cambio lógico por commit. El gancho valida el formato, por ejemplo `fix(reservas): impedir duplicados (RF-001)`. |
| [Seguridad](skills/groundwork/references/seguridad.md) | Cada amenaza prioritaria se vincula con un control y una prueba. Se documentan datos, permisos, inventario sin valores y respuesta a incidentes. |
| [CI](skills/groundwork/references/estandar.md) | GitHub Actions revisa calidad en PR y push a `main` y `stage`. El flujo de seguridad añade revisión semanal con Gitleaks, OSV-Scanner y Semgrep. Dependabot propone actualizaciones. |

La documentación vive en `docs/`. Para contexto privado, `--contexto` coloca la documentación en una carpeta hermana del repositorio y `CLAUDE.md` en el directorio padre. Mantén ese directorio fuera de otros repositorios. En cada clon activa los ganchos con `git config core.hooksPath .githooks`.

## Bases disponibles

| `--tipo` | Qué prepara el generador | Qué completa el agente |
|---|---|---|
| `web` | Workspace pnpm y Turbo, paquetes TypeScript, reglas de capas y CI. Referencia inicial de Node 24 y pnpm 11. | Crea las apps elegidas, instala dependencias y ejecuta `pnpm check` y `pnpm build`. Para Next añade Playwright y axe. Con Supabase añade migraciones, RLS y pruebas pgTAP. |
| `movil` | Análisis, `check.ps1`, exclusiones y CI sobre un proyecto recién creado con Flutter 3.50. | Alinea el SDK y el lockfile, adapta la app y ejecuta `./check.ps1` con PowerShell o los comandos de CI. |
| `script` | Paquete Python, CLI, prueba de humo, configuración de uv y `check.py`. | Implementa la primera validación, genera `uv.lock` con `uv sync` y ejecuta `python check.py` para Ruff, mypy y pytest. |

Una plataforma combina bases. Astro, Expo y API Node requieren [adaptar el workspace](skills/groundwork/references/instalacion.md). El script no crea por sí solo una aplicación terminada.

## Cómo saber si está listo

1. El equipo puede demostrar el primer hito acordado y explicar los límites y riesgos pendientes.
2. `sembrar.py --verificar` comprueba archivos requeridos, marcadores, ganchos en Git, disponibilidad del escáner y referencias de CI en los formatos de las plantillas. Ejecuta `python -I skills/groundwork/scripts/sembrar.py --help` para ver las opciones.
3. Se reportan por separado los resultados locales, el commit y los trabajos remotos. Una verificación estructural correcta no acredita que GitHub Actions haya corrido.
4. Antes de usar datos reales, revisa la sección 9 de la guía de seguridad. Para el siguiente hito sigue el [ciclo de funcionalidades](skills/groundwork/references/funcionalidades.md) desde la especificación hasta la verificación.

## Pruebas de Groundwork

Desde la raíz del repositorio, con Python 3.12 o posterior, Git y Bash disponibles, ejecuta la suite en un entorno de desarrollo.

```bash
python -m pip install PyYAML==6.0.2
python -X utf8 -m unittest discover -s tests -v
```

Las pruebas generan proyectos temporales, analizan manifiestos y flujos, ejecutan la CLI de ejemplo y prueban los ganchos con Git. El trabajo de integración en Linux también instala la base Python y ejecuta su control de calidad y el gancho de secretos. Para cambiar versiones, comprueba además la instalación y las pruebas del stack afectado.

## Créditos y licencia

Groundwork tomó y adaptó partes de dos proyectos con licencia MIT.

- De **security-audit** de [Cloudflare](https://github.com/cloudflare/security-audit-skill) tomó el análisis de amenazas y fronteras de confianza, la revisión de flujos de riesgo y la verificación de hallazgos. Groundwork aplica esas ideas desde el diseño y antes de producción. [Licencia de Cloudflare](https://github.com/cloudflare/security-audit-skill/blob/main/LICENSE).
- De **[Spec Kit](https://github.com/github/spec-kit) de GitHub** adaptó la secuencia de especificación, aclaración, plan, tareas y revisión cruzada, con trazabilidad entre requisitos y pruebas. [Licencia de GitHub](https://github.com/github/spec-kit/blob/main/LICENSE).

Ambas herramientas externas son opcionales. Groundwork se distribuye bajo la [licencia MIT](LICENSE).
