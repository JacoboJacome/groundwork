# Estándar mínimo de un proyecto

Cada punto dice **qué** y **por qué**. El por qué importa: si un proyecto tiene una buena razón para saltarse algo, se anota en un ADR en vez de forzarlo.

## 1. Reproducibilidad

| Qué | Por qué |
|---|---|
| Gestor de paquetes y versión fijados (`packageManager`, lockfile versionado) | Que CI y otra máquina instalen exactamente lo mismo. |
| Runtime fijado (`.nvmrc`, `engines`, `environment.sdk`, `requires-python`) | Evita "en mi máquina funciona". |
| `.editorconfig` y `.gitattributes` (`* text=auto eol=lf`) | En Windows, sin esto los finales de línea ensucian los diffs. |
| `.env.example` con todos los nombres de variables y sin valores reales | Documenta la configuración sin filtrar secretos. |

## 2. Calidad automática

- **Formato** (Prettier / `dart format` / `ruff format`) con `format:check` en CI.
- **Lint** estricto: ESLint con `typescript-eslint`, `react-hooks` y `jsx-a11y`; `flutter_lints`; `ruff`.
- **Tipos**: TypeScript `strict`, con `typecheck` separado del build.
- **Arquitectura vigilada**: reglas de dependencias (dependency-cruiser) cuando hay capas.
- **Pruebas**: unitarias para el dominio; integración contra la base local; e2e de los flujos críticos.
- **Un solo comando `check`** que encadena todo lo anterior. Es lo que corre CI y lo que se corre antes de cada commit; así nadie tiene que recordar cinco comandos.
- **Calidad del código escrita para el proyecto** (`calidad-codigo.md`): tabla de SOLID con ejemplos propios, catálogo de piezas compartidas, glosario de nombres y la revisión antes de cada commit. Las herramientas atrapan el formato; la guía cubre el diseño.

## 3. Integración continua

GitHub Actions en `.github/workflows/ci.yml`, en `push` a las ramas largas (`main`, y `stage` si la hay) y en `pull_request`, con `permissions: contents: read`, acciones fijadas por SHA (con la versión en comentario) y `persist-credentials: false` en el checkout. Aparte, `.github/workflows/seguridad.yml` (ver la sección 6). En una plataforma con varios productos, un flujo por producto con filtro de rutas (`ci-landing.yml`, `ci-web.yml`, `ci-base.yml`, `ci-movil.yml`) para que solo corra lo que cambió. Trabajos con nombres en español:

- `calidad` instala con el lockfile vigente y corre los controles del producto. En web también compila y ejecuta Playwright cuando existe `apps/web`.
- `base-de-datos` (si hay Supabase): `supabase db start`, `supabase test db`, `supabase db lint --fail-on warning`.
- Si la prueba de humo requiere base, usa servicios locales y semilla sintética en el mismo trabajo.

## 4. Documentación y contexto

| Archivo | Contenido |
|---|---|
| `README.md` | Qué es, para quién, cómo correrlo en 5 comandos, cómo desplegar, dónde está cada cosa. |
| `CLAUDE.md` | Lo que un agente necesita y no deduce del código: reglas del cliente, datos que no van a git, orden de despliegue, preferencias (p. ej. gráficas shadcn), comandos. Corto. |
| `docs/ficha-del-proyecto.md` | Primer hito, criterios de aceptación, límites, decisiones y responsables. |
| `docs/arquitectura/adr/NNNN-titulo.md` | Una decisión por archivo: Estado, Autor, Contexto, Decisión, Consecuencias. El 0001 registra el stack elegido. |
| `docs/pendientes-cliente.md` | Preguntas abiertas al cliente, si hay cliente. |
| `docs/funcionalidades/` | Plantilla y, por cada funcionalidad, `spec.md`, `plan.md` y `tareas.md` (ver `funcionalidades.md`). La spec es la fuente de la verdad de lo pedido. |

## 5. Git

- Rama `main`, o `stage` (pruebas) y `main` (producción) si la ficha lo dice; a `main` solo por PR desde `stage`. Mensajes en español con formato `tipo(ámbito): descripción en minúscula` (`feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `perf`, `ci`). Un cambio lógico por commit.
- `.gitignore` que excluya `.env*` (menos `.env.example`), `node_modules`, `build`, `.turbo`, `.vercel`, salidas y datos del cliente.
- Ritmo sano: commits pequeños y frecuentes en lugar de pocos commits gigantes, y nada valioso solo en local. Varios días con cambios sin confirmar es una señal que el diagnóstico debe mencionar.

## 6. Seguridad

La guía completa está en `seguridad.md`. Lo mínimo que todo proyecto tiene desde el primer commit:

| Qué | Por qué |
|---|---|
| `docs/arquitectura/seguridad.md` con modelo de amenazas, controles, inventario de secretos y plan de incidentes | Las amenazas se deciden antes del código; un incidente a las 11 p. m. no es momento de pensar qué llave se rota primero. |
| Gancho `.githooks/pre-commit` (archivos prohibidos y gitleaks) activo con `core.hooksPath` | Un secreto que llega a un commit hay que rotarlo; es más barato que no llegue. |
| `seguridad.yml`: secretos en todo el historial, vulnerabilidades en dependencias (OSV-Scanner) y patrones inseguros (Semgrep), también cada lunes | Las vulnerabilidades aparecen aunque el código no cambie. |
| Dependabot con espera de 14 días y cuarentena de pnpm (`minimumReleaseAge`, `trustPolicy`) | Los paquetes comprometidos suelen detectarse en los primeros días tras publicarse. |
| Ningún secreto en el repo ni en el historial | Si aparece, se rota; borrarlo no basta. |
| RLS en toda tabla con prueba pgTAP por permiso; `service_role` solo en el servidor | La base es la última barrera; una prueba demuestra que lo es. |
| Cada Server Action, endpoint y función `security definer` valida y autoriza por sí misma | Son públicos aunque la interfaz no los muestre. |
| Cabeceras de seguridad y CSP (al menos en `Report-Only`) en las webs | Cortan clickjacking y reducen el daño de un XSS. |
| Bitácora de auditoría de solo inserción para acciones sensibles en sistemas de clientes | Saber quién hizo qué es la mitad de responder a un incidente. |
| Puerta antes de producción con la sección 9 de `seguridad.md` | Una segunda mirada enfocada en los flujos de mayor riesgo antes del primer dato real. |

## 7. Accesibilidad y UX (si hay interfaz)

- `jsx-a11y` en lint y axe en e2e; foco visible; contraste AA; `prefers-reduced-motion` respetado.
- Textos de la interfaz en el idioma del perfil (por defecto, español de Colombia).
