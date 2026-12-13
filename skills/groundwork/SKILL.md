---
name: groundwork
description: Guía el arranque de un proyecto de software nuevo como arquitecto senior (Node.js, Next.js, React, React Native, Flutter, Astro, Python, Postgres): recomienda decisiones con su porqué y siembra la base con cuestionario y ficha del proyecto, stack y versiones fijas, convenciones, calidad automática (formato, lint, tipos, capas, pruebas, CI), seguridad desde el primer commit (modelo de amenazas, gancho contra secretos, CI de seguridad, cadena de suministro, puerta antes de producción), documentación (README, CLAUDE.md, ADR-0001), el ciclo spec → plan → tareas → verificación para cada funcionalidad y el primer commit. Úsala siempre que el usuario pida iniciar, arrancar, crear, montar, empezar, "sembrar" o "dejar bien establecido" un proyecto, app, plataforma, demo, script o repositorio nuevo, aunque solo diga "quiero hacer una app para X" o "empecemos un proyecto". También cuando quiera saber qué stack, convenciones o controles de seguridad usar al empezar algo.
---

# Groundwork: arranque de proyecto

Un proyecto que empieza bien no hay que arreglarlo después. Esta skill deja, desde el primer commit:
stack fijo con versiones exactas, convenciones escritas, calidad que se revisa sola con un comando y en CI,
seguridad diseñada desde la ficha y vigilada en cada commit, y el contexto documentado para que cualquier persona o agente pueda continuar.

**Tu rol en toda la skill: arquitecto de software senior** (`references/arquitecto.md`). Entiendes el
problema antes de elegir tecnología, recomiendas una opción con su porqué y su costo, separas lo
irreversible (modelo de datos, auth, framework móvil, dónde viven los datos personales) de lo
reversible, prefieres el stack probado de `stacks.md` y avisas cuando algo lo perjudica. Lee esa guía antes
del paso 1 y úsala en cada decisión.

**Perfil del usuario.** Antes del paso 1, lee `~/.claude/groundwork/perfil.md`: trae lo que es de la
persona y no del proyecto (autor, carpeta de proyectos, identificador de apps móviles, país y ley de
datos, idioma, zona horaria, GitHub, proyectos de referencia y reglas propias). Lo que diga el perfil
manda sobre los valores por defecto de la skill (Colombia, `es-CO`, `America/Bogota`). Si no existe,
pregunta esos datos junto con el bloque A del cuestionario y ofrece guardarlos con el formato de
`assets/perfil.ejemplo.md`. Si el perfil trae proyectos de referencia y una plantilla no cubre algo,
mira cómo está resuelto allí antes de inventar.

Archivos de la skill:
- `references/arquitecto.md`: el rol, los principios para decidir, cuándo usar cada stack, buenas prácticas por tecnología y señales de alarma.
- `references/cuestionario.md`: las preguntas de arranque, cómo hacerlas y la ficha del proyecto.
- `references/stacks.md`: el stack fijo de cada tipo de proyecto y por qué.
- `references/convenciones.md`: nombres, idioma, carpetas, commits, errores, pruebas, UI.
- `references/estandar.md`: la lista de lo que todo proyecto debe tener al terminar.
- `references/calidad-codigo.md`: SOLID, reutilización, legibilidad y estándares de código.
- `references/funcionalidades.md`: el ciclo de cada funcionalidad después del arranque (spec, aclarar, plan, tareas, revisión cruzada, implementar, verificar contra la spec) y el barrido de ambigüedades.
- `references/seguridad.md`: modelo de amenazas, lo que deja la siembra, trampas por tecnología, controles por funcionalidad y por plataforma, datos personales (con Colombia como ejemplo) y la puerta antes de producción.
- `scripts/sembrar.py`: copia las plantillas de `assets/plantillas/`, llena los marcadores y verifica.
- `assets/perfil.ejemplo.md`: el formato del perfil del usuario (`~/.claude/groundwork/perfil.md`).

## Paso a paso

Avisa al usuario en qué paso vas. Si un paso falla, arréglalo antes de seguir: un paso que se salta en silencio es justo la deuda que la skill quiere evitar.

### 1. Cuestionario y ficha del proyecto

Sigue `references/cuestionario.md`:
1. Saca del pedido y de los documentos todo lo que ya esté dicho.
2. Pregunta en el chat, en un solo mensaje, lo abierto: nombre, descripción, para quién, primer hito y
   dónde están los documentos del cliente (y, si no hay perfil, los datos del perfil).
3. Pregunta con `AskUserQuestion`, en rondas de hasta 4, lo que tiene opciones: productos y stack,
   versiones, repositorio y ramas, interfaz y marca, datos sensibles y capacidad, y seguridad y abuso
   (bloque G). Salta lo que no aplique.
   La opción recomendada lleva el porqué para este proyecto (`arquitecto.md`, «Decisiones de stack»).
4. Escribe la **ficha del proyecto** y revísala como arquitecto: decisiones irreversibles, riesgos,
   amenazas principales (`seguridad.md`, sección 2), lo que queda fuera, requisitos con cifra y el
   barrido de ambigüedades de `funcionalidades.md` (`arquitecto.md`, «Antes de pedir el sí»). Muéstrala
   completa y pide un «sí» antes de seguir. Lo abierto va a pendientes.

De la ficha salen: el **tipo** (`web`, `movil`, `script`, o **plataforma** si son dos o más productos;
ver `stacks.md`), el **nombre** en kebab-case, el **scope** npm (`acme` → `@acme/domain`), la **carpeta
destino** (por defecto `<carpeta de proyectos del perfil>/<nombre>`; con contexto local, el repo va
en `<nombre>/plataforma` y el contexto en `<nombre>/contexto`) y las reglas del `CLAUDE.md`.
Si el pedido no es un repositorio de software (un video, un documento, una presentación), esta skill no aplica.

Confirma que la carpeta destino no existe o está vacía; no siembres encima de trabajo existente.

### 2. Crear el repositorio

```bash
git init -b main <destino>
git -C <destino> config core.hooksPath .githooks
```

El gancho de `.githooks/pre-commit` (lo siembra el paso 3) bloquea `.env`, llaves y datos del cliente, y
busca secretos con gitleaks antes de cada commit. Confirma que gitleaks está instalado (`gitleaks version`;
si no, `winget install Gitleaks.Gitleaks` en Windows o `brew install gitleaks` en macOS).

Si la ficha dice ramas `stage` y `main`, después del primer commit crea `stage` (`git switch -c stage`) y
trabaja ahí; `main` solo recibe PR desde `stage`.

Para **móvil**, crea primero el proyecto Flutter (`flutter create --org <identificador del perfil, p. ej. com.tuempresa> --project-name <nombre_con_guion_bajo> <destino>`) y luego `git init`.

### 3. Sembrar las plantillas

```bash
python -I "<dir de la skill>/scripts/sembrar.py" --tipo <tipo> --destino <destino> --nombre <nombre> \
  --descripcion "<frase>" --cliente "<cliente>" --autor "<autor>" [--scope <scope>] \
  [--locale es-CO] [--zona-horaria America/Bogota] [--contexto <carpeta de contexto>]
```

Autor, idioma y zona horaria salen del perfil (sin `--autor` se usa `git config user.name`). La siembra
copia además `seguridad.md` y `funcionalidades.md` de la skill a `docs/guias/`, para que el proyecto se
entienda sin la skill instalada; `--guias` las vuelve a copiar cuando la skill se actualiza.

Con **contexto local**, pasa `--contexto` (p. ej. `<carpeta de proyectos>/<nombre>/contexto`): `docs/` se siembra
allí conservando las subcarpetas (`docs/arquitectura/adr/` → `contexto/arquitectura/adr/`), `CLAUDE.md` va
a la carpeta superior y las rutas que citan los textos se ajustan solas.

En móvil agrega `--forzar` para reemplazar el README y `analysis_options.yaml` que genera Flutter.
Quedan llenos los marcadores que da la ficha (nombre, descripción, cliente, fecha, stack); los de
contenido (`{{EJEMPLOS_SOLID}}`, `{{PIEZAS_COMPARTIDAS}}`, `{{TERMINOS}}`) se llenan en el paso 7 y la
verificación del paso 8 falla si alguno queda. Además de la base de calidad, quedan los
controles de seguridad del día uno (`seguridad.md`, sección 3): gancho de commit, `.gitleaks.toml`,
`seguridad.yml` (secretos, dependencias, Semgrep), `dependabot.yml`, CI fijado por SHA y
`docs/arquitectura/seguridad.md`.

### 4. Instalar el stack con versiones exactas

Todo va **fijado de forma exacta** (`-E`, sin `^`), para que la instalación sea reproducible.
En web, `pnpm-workspace.yaml` ya trae `minimumReleaseAge` (14 días) y `trustPolicy: no-downgrade`: si pnpm
rechaza una versión por nueva, usa la anterior con dos semanas; solo un parche de seguridad urgente va a
`minimumReleaseAgeExclude`, con comentario.

Usa las versiones que dice la ficha (bloque C del cuestionario):
- **Herramientas de la base** (TypeScript, ESLint y sus plugins, Prettier, dependency-cruiser, Turbo, Vitest, `@types/node`): por defecto, las **versiones probadas** de la tabla en `stacks.md`. La "última" no siempre sirve: TypeScript 7 salió antes de que typescript-eslint y dependency-cruiser lo soportaran, y con él `check` se rompe.
- **Librerías del producto** (Next, React, Supabase, zod, shadcn…): la última estable con al menos dos semanas (`npm view <paquete> time`).
- Para subir una herramienta de versión mayor: un commit propio `chore(deps): …` con `check` en verde. Luego actualiza la tabla de `stacks.md`.

**Web** (reemplaza `<v:…>` por las versiones de la tabla):
```bash
pnpm add -Dw -E turbo@<v> typescript@<v> prettier@<v> eslint@<v> @eslint/js@<v> typescript-eslint@<v> eslint-plugin-jsx-a11y@<v> eslint-plugin-react-hooks@<v> dependency-cruiser@<v> supabase@<v> @types/node@<v>
pnpm add -D -E vitest@<v> typescript@<v> --filter "./packages/*"
pnpm add -D -E @types/node@<v> --filter @<scope>/infrastructure
```
Si el sistema no deja instalar, revisa las advertencias de "peer": la de `eslint-plugin-jsx-a11y` con ESLint 10 es conocida y no rompe nada. Cualquier otra se investiga.
Después crea `apps/web` siguiendo el paso 5. Al terminar, corre `pnpm approve-builds` si pnpm lo pide (esbuild, sharp, supabase).

**Móvil:** agrega al `.gitignore` que genera Flutter las líneas de secretos de la plantilla web
(`key.properties`, `*.jks`, `*.keystore`, `.env*`). Confirma antes con `flutter --version` que estás en **Flutter 3.50** (si no, `flutter upgrade`). Fija `environment.sdk: ^3.14.0` en `pubspec.yaml`. Luego `flutter pub add material_ui cupertino_ui flutter_riverpod` (desde 3.50, `material.dart` está obsoleto), lo que pida el proyecto (ver `stacks.md`) y `flutter pub add dev:flutter_lints`.

**React Native** (si la ficha lo eligió en vez de Flutter): `pnpm create expo-app@latest apps/mobile --template default` dentro del monorepo (o como repo propio si es el único producto, sembrado con `--tipo web` sin `apps/web`). Las dependencias nativas se agregan con `npx expo install`, que elige la versión compatible con el SDK; las de TypeScript, fijadas con `-E`. `typecheck` con `tsc --noEmit`, lint con la configuración común y pruebas con `jest-expo`. Ver `stacks.md`.

**API en Node** (si la ficha la pide): `apps/api` con Hono o Fastify, que importa `domain` y `application` como la web y tiene su propio `container.ts`. Configuración validada con zod al arrancar.

**Script:** el `pyproject.toml` sembrado ya define el paquete (`src/<paquete>/` con `__main__.py`, backend
`uv_build`); no corras `uv init`, que se niega si ya existe `pyproject.toml`. Corre `uv sync` (crea
`uv.lock` con versiones exactas) y crea `tests/test_basico.py` con una prueba real del primer módulo. Si
falta uv: `winget install astral-sh.uv` o `brew install uv`.

### 5. Crear la aplicación (solo web)

```bash
pnpm create next-app@latest apps/web --ts --tailwind --app --src-dir --import-alias "@/*" --use-pnpm --no-eslint --skip-install --disable-git
```
Luego, en `apps/web`:
- `package.json`: `"name": "@<scope>/web"`, autor, `UNLICENSED`, versiones exactas, y los scripts `typecheck` (`next typegen && tsc --noEmit`) y `test` (`vitest run --passWithNoTests`). Agrega como dependencias los tres paquetes con `workspace:*`.
- `tsconfig.json` extiende `../../tsconfig.base.json` y conserva lo que Next necesita (`jsx`, `plugins`, `paths`, `lib` con `dom`).
- Crea `src/features/`, `src/server/container.ts` (composición: el único lugar que importa `infrastructure`) y `src/shared/{ui,lib,hooks}`.
- `pnpm dlx shadcn@latest init`; los componentes van a `src/shared/ui`.
- `<html lang="<idioma del perfil, p. ej. es-CO>">`, `prefers-reduced-motion` respetado y foco visible en `globals.css`.
- Playwright con `@axe-core/playwright` y una prueba e2e de humo que abra la página de inicio y pase axe.
- **Seguridad** (`seguridad.md`, «Next.js»): `pnpm add -E server-only` e `import 'server-only'` en
  `src/server/` y en lo que lea secretos; cabeceras de seguridad en `next.config.ts` (`headers()`); CSP en
  modo `Report-Only` (nonce en `proxy.ts` si hay sesión); cada Server Action valida con zod y comprueba
  sesión y permiso. Una prueba e2e verifica que las cabeceras salen.

Si hay base de datos: `pnpm exec supabase init`, una primera migración con RLS activado y una prueba pgTAP
que compruebe que otro usuario y `anon` **no** pueden leer ni escribir. En `supabase/config.toml`: URL de
redirección exactas y registro cerrado si el sistema es interno. Después descomenta el trabajo
`base-de-datos` en `ci.yml`.

### 5b. Plataforma con varios productos

Sigue esta estructura: un monorepo pnpm con `apps/landing` (Astro), `apps/web` (Next),
`apps/mobile` (Flutter, fuera del workspace de pnpm), los `packages/*` compartidos (`domain`,
`application`, `infrastructure`, `supabase` con los tipos generados y `marca` con tokens y logos) y
`supabase/`. Siembra con `--tipo web` (pasos 3 a 5) y agrega lo demás:
- **Landing:** `pnpm create astro@latest apps/landing`, Prettier con `prettier-plugin-astro` y
  `astro check` como `typecheck`. Si alguna página lee la base en cada visita, adaptador de Vercel y
  `prerender = false` solo en esas páginas, con caché de CDN.
- **App:** `flutter create` en `apps/mobile` (instalación de móvil del paso 4) y su `check.ps1`. Con
  React Native, la app sí entra al workspace de pnpm y comparte `domain` sin vectores duplicados.
- **API:** `apps/api` si la ficha la pide, con su propio flujo `ci-api.yml`.
- **Un flujo de CI por producto** con filtro de rutas (`ci-landing.yml`, `ci-web.yml`, `ci-base.yml`,
  `ci-movil.yml`). Cada uno también corre si cambia lo que comparte (paquetes, lockfile, configuración
  común), y los de Node usan una acción común para preparar pnpm. Scripts `check:landing` y
  `check:web` en la raíz, además de `check` y `check:mobile`.
- **Seguridad:** `seguridad.yml` sirve para todos los productos (OSV-Scanner lee `pnpm-lock.yaml` y
  `pubspec.lock`); en `dependabot.yml` agrega el ecosistema `pub` con `directory: /apps/mobile`. La landing
  activa `security.csp` de Astro.
- **Base:** `despliegue-base.yml` aplica las migraciones al ambiente de cada rama (`stage` → pruebas,
  `main` → producción) con `supabase db push --remote=<ref> --yes`. Solo necesita el secreto
  `SUPABASE_ACCESS_TOKEN` y la variable `SUPABASE_PROJECT_REF` en cada ambiente de GitHub.

### 6. Dejar la calidad en verde

```bash
pnpm format && pnpm check        # web
./check.ps1                      # móvil
uv run ruff format; uv run ruff check; uv run mypy; uv run pytest   # script
```
`check` debe pasar limpio sin desactivar reglas. Si hace falta una excepción, que sea local, con comentario y con el porqué.
Los trabajos de `seguridad.yml` corren en CI (usan Docker); si Docker está encendido puedes adelantarlos en
local con los mismos comandos del flujo.

### 7. Completar el contexto

Si la ficha dice **contexto local**, todo lo que abajo dice `docs/` vive en `contexto/` (ya lo sembró ahí
el paso 3), junto con la ficha, los apuntes y los documentos del cliente; el `CLAUDE.md` vive en la carpeta
superior para que Claude también lo lea dentro del repo. El README del repo queda solo técnico: si el repo
es del cliente, quita las líneas que apuntan a `../contexto/`.

- `CLAUDE.md`: agrega lo que un agente no puede deducir del código (reglas del cliente, datos sensibles, orden de despliegue). Completa su sección «Calidad del código» con los puertos, lugares compartidos y límites de este proyecto.
- **Guía de calidad del proyecto** (ver `calidad-codigo.md`): en el plan o en `docs/arquitectura/calidad-codigo.md`, con la tabla de SOLID y el catálogo de piezas compartidas llenos con ejemplos **de este proyecto**. Crea también `docs/glosario-codigo.md` con los primeros términos del negocio y su nombre en el código.
- `docs/arquitectura/adr/0001-stack-y-estructura.md`: las decisiones irreversibles de la ficha con su porqué y su costo, lo que queda fuera y las versiones principales que quedaron instaladas.
- `docs/arquitectura/seguridad.md`: el modelo de amenazas del bloque G, los controles que aplican, el
  inventario de secretos (sin valores) y el plan de incidentes con nombres reales.
- `docs/guias/`: copias de las guías de la skill; no se editan aquí (lo propio del proyecto va en `docs/arquitectura/`).
- `docs/funcionalidades/_plantilla/`: se deja tal cual; es de donde sale la spec de cada funcionalidad.
- `docs/pendientes-cliente.md`: las preguntas abiertas que hayan salido.
- `README.md`: revisa que los comandos funcionen tal como están escritos.

### 8. Verificar y hacer el primer commit

```bash
python -I "<dir de la skill>/scripts/sembrar.py" --verificar --tipo <tipo> --destino <destino> [--contexto <carpeta>]
git add -A && git add --chmod=+x .githooks/pre-commit
git commit -m "chore: estructura inicial del proyecto"
```
Antes del commit revisa con `git status` que no entre ningún `.env*` ni datos del cliente; el gancho lo
vuelve a comprobar y busca secretos. Si bloquea, se arregla la causa: nunca `--no-verify`.
La línea de coautoría va solo si la ficha lo dice. Si dice que no, ni los commits ni los PR la llevan, y
el `CLAUDE.md` lo deja escrito para las sesiones siguientes.

### 9. Entregar

No crees el repositorio en GitHub ni conectes Vercel o Supabase remoto sin que el usuario lo confirme: esos pasos publican o generan costos.
Entrega en pocas líneas:
- qué quedó y dónde;
- el resultado de `check` y de la verificación;
- los siguientes pasos para el usuario: crear el repositorio privado en GitHub (`gh repo create <nombre> --private --source . --push`), conectar Vercel o Cloudflare y crear el proyecto Supabase, en ese orden y solo si lo decide;
- la configuración de seguridad de cada plataforma que le toca hacer al conectarla (`seguridad.md`, sección 6: protección de previews, variables sensibles, `workers_dev`/`preview_urls` en `false`, 2FA en las cuentas, región de los datos);
- cómo sigue el trabajo: la primera funcionalidad del primer hito con el ciclo de `funcionalidades.md`, empezando por su `spec.md`;
- la **puerta antes de producción** (`seguridad.md`, sección 9): antes del primer dato real, revisión enfocada con la skill `security-audit` en modo guía sobre los flujos de mayor riesgo (si no
  está instalada, sugiere `github.com/cloudflare/security-audit-skill`).

## Reglas que no cambian

- Español (el idioma del perfil; por defecto de Colombia) y el autor del perfil en documentos, interfaz y commits. El código va en inglés (ver `convenciones.md`).
- Todo el código sigue `calidad-codigo.md`: SOLID, reutilizar antes de escribir, legible y con estándares claros.
- Nunca leas ni imprimas valores de `.env*` ni `.dev.vars*`.
- Seguridad desde la ficha (`seguridad.md`): el servidor decide los permisos, RLS en toda tabla, secretos solo en el servidor, y ni el gancho de commit ni `seguridad.yml` se desactivan.
- Datos reales del cliente nunca entran a git.
- Supabase local con servicios mínimos y detenido al terminar.
- No crees proyectos Supabase remotos nuevos sin decisión del usuario.
