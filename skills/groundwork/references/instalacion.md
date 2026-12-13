# 4. Instalar el stack con versiones exactas

Para paquetes de npm usa `-E` sin `^`. Verifica la versión de cada generador antes de ejecutarlo y sustituye `<v>` por una versión exacta. Revisa sus cambios y scripts de instalación. No actualices herramientas globales ni la skill instalada al iniciar un proyecto.
En web, `pnpm-workspace.yaml` ya trae `minimumReleaseAge` (14 días) y `trustPolicy: no-downgrade`: si pnpm
rechaza una versión por nueva, usa la anterior con dos semanas; solo un parche de seguridad urgente va a
`minimumReleaseAgeExclude`, con comentario.

Usa las versiones que dice la ficha (bloque C del cuestionario):
- **Herramientas de la base** (TypeScript, ESLint y sus plugins, Prettier, dependency-cruiser, Turbo, Vitest, `@types/node`): por defecto, las **versiones probadas** de la tabla en `stacks.md`. La "última" no siempre sirve: TypeScript 7 salió antes de que typescript-eslint y dependency-cruiser lo soportaran, y con él `check` se rompe.
- **Librerías del producto** (Next, React, Supabase, zod, shadcn…): la última estable con al menos dos semanas (`npm view <paquete> time`).
- Para subir una herramienta de versión mayor: un commit propio `chore(deps): …` con `check` en verde. Registra las versiones que funcionaron en el ADR.

**Web** (reemplaza `<v:…>` por las versiones de la tabla):
```bash
pnpm add -Dw -E turbo@<v> typescript@<v> prettier@<v> eslint@<v> @eslint/js@<v> typescript-eslint@<v> eslint-plugin-jsx-a11y@<v> eslint-plugin-react-hooks@<v> dependency-cruiser@<v> supabase@<v> @types/node@<v>
pnpm add -D -E vitest@<v> typescript@<v> --filter "./packages/*"
pnpm add -D -E @types/node@<v> --filter @<scope>/infrastructure
```
Si el sistema no deja instalar, revisa las advertencias de "peer": la de `eslint-plugin-jsx-a11y` con ESLint 10 es conocida y no rompe nada. Cualquier otra se investiga.
Crea solo las apps elegidas. Aprueba scripts de instalación con `pnpm approve-builds` solo después de revisar el paquete y el motivo. Omite Supabase si no hay base, también en scripts y documentación.

**Móvil:** confirma `flutter --version` y alinea la versión exacta del SDK en CI. La siembra agrega exclusiones al `.gitignore` de Flutter. Fija `environment.sdk: ^3.14.0` en `pubspec.yaml`. Luego `flutter pub add material_ui cupertino_ui flutter_riverpod` (desde 3.50, `material.dart` está obsoleto), lo que pida el proyecto (ver `stacks.md`) y `flutter pub add dev:flutter_lints`.

**React Native** (si la ficha lo eligió en vez de Flutter): `pnpm dlx create-expo-app@<v> apps/mobile --template default` dentro del monorepo (o como repo propio si es el único producto, sembrado con `--tipo web` sin `apps/web`). Las dependencias nativas se agregan con `npx expo install`, que elige la versión compatible con el SDK; las de TypeScript, fijadas con `-E`. `typecheck` con `tsc --noEmit`, lint con la configuración común y pruebas con `jest-expo`. Ver `stacks.md`.

**API en Node** (si la ficha la pide): `apps/api` con Hono o Fastify, que importa `domain` y `application` como la web y tiene su propio `container.ts`. Configuración validada con zod al arrancar.

**Script:** el `pyproject.toml` sembrado ya define el paquete (`src/<paquete>/` con `__main__.py`, backend
`uv_build`); no corras `uv init`, que se niega si ya existe `pyproject.toml`. Corre `uv sync` (crea
`uv.lock` con versiones exactas) y amplía `tests/test_cli.py` con una prueba real del primer módulo y otra de entrada inválida. Si
falta uv: `winget install astral-sh.uv` o `brew install uv`.

## 5. Crear la aplicación Next.js (solo si está en la ficha)

```bash
pnpm dlx create-next-app@<v> apps/web --ts --tailwind --app --src-dir --import-alias "@/*" --use-pnpm --no-eslint --skip-install --disable-git
```
Luego, en `apps/web`:
- `package.json`: `"name": "@<scope>/web"`, autor, `UNLICENSED`, versiones exactas, y los scripts `typecheck` (`next typegen && tsc --noEmit`) y `test` (`vitest run --exclude 'e2e/**'` con al menos una prueba de la app). Agrega como dependencias los tres paquetes con `workspace:*`.
- `tsconfig.json` extiende `../../tsconfig.base.json` y conserva lo que Next necesita (`jsx`, `plugins`, `paths`, `lib` con `dom`).
- Crea `src/features/`, `src/server/container.ts` (composición: el único lugar que importa `infrastructure`) y `src/shared/{ui,lib,hooks}`.
- `pnpm dlx shadcn@<v> init`; los componentes van a `src/shared/ui`.
- `<html lang="<idioma del perfil, p. ej. es-CO>">`, `prefers-reduced-motion` respetado y foco visible en `globals.css`.
- Instala `@playwright/test` y `@axe-core/playwright` en `apps/web`. Configura `playwright.config.ts` con `testDir: './e2e'`, `baseURL` local y `webServer` que ejecute `pnpm start` tras el build. Prueba con Chromium que abre la portada, tiene las cabeceras previstas y pasa axe. Usa un estado sintético sin credenciales de producción. Si necesita servicios, arráncalos en ese mismo trabajo de CI.
- **Seguridad** (`seguridad.md`, «Next.js»): `pnpm add -E server-only` e `import 'server-only'` en
  `src/server/` y en lo que lea secretos; cabeceras de seguridad en `next.config.ts` (`headers()`); CSP en
  modo `Report-Only` (nonce en `proxy.ts` si hay sesión); cada Server Action valida con zod y comprueba
  sesión y permiso. Una prueba e2e verifica que las cabeceras salen.

Si hay base de datos: `pnpm exec supabase init`, una primera migración con RLS activado y una prueba pgTAP
que compruebe que otro usuario y `anon` **no** pueden leer ni escribir. En `supabase/config.toml`: URL de
redirección exactas y registro cerrado si el sistema es interno. El trabajo `base-de-datos` se activa con `supabase/config.toml`. Comprueba que hay pruebas reales en `supabase/tests/`.

## 5b. Plataforma con varios productos

Elige solo los productos del hito. La estructura de referencia es un monorepo pnpm con `apps/landing` (Astro), `apps/web` (Next),
`apps/mobile` (Flutter, fuera del workspace de pnpm), los `packages/*` compartidos (`domain`,
`application`, `infrastructure`, `supabase` con los tipos generados y `marca` con tokens y logos) y
`supabase/`. La base `web` cubre el workspace de Node. Agrega lo que falte.
- **Landing:** `pnpm dlx create-astro@<v> apps/landing`, Prettier con `prettier-plugin-astro` y
  `astro check` como `typecheck`. Si alguna página lee la base en cada visita, adaptador de Vercel y
  `prerender = false` solo en esas páginas, con caché de CDN.
- **App:** `flutter create` en `apps/mobile` (instalación de móvil del paso 4) y su `check.ps1`. Con
  React Native, la app sí entra al workspace de pnpm y comparte `domain` sin vectores duplicados.
- **API:** `apps/api` si la ficha la pide, con su propio flujo `ci-api.yml`.
- **Conserva `ci.yml` para la calidad común** y añade trabajos o flujos por producto con filtro de rutas (`ci-landing.yml`, `ci-web.yml`, `ci-base.yml`,
  `ci-movil.yml`). Cada uno también corre si cambia lo que comparte (paquetes, lockfile, configuración
  común), y los de Node usan una acción común para preparar pnpm. Scripts `check:landing` y
  `check:web` en la raíz, además de `check` y `check:mobile`.
- **Seguridad:** `seguridad.yml` sirve para todos los productos (OSV-Scanner lee `pnpm-lock.yaml` y
  `pubspec.lock`); en `dependabot.yml` agrega el ecosistema `pub` con `directory: /apps/mobile`. La landing
  activa `security.csp` de Astro.
- **Base** — Deja las migraciones locales, la validación y el plan de recuperación. El despliegue remoto requiere un pedido explícito y ambientes separados.

## Adaptar la base cuando no hay Next.js

Para Astro, Expo o API Node por separado usa `--tipo web` y crea solo `apps/landing`, `apps/mobile` o `apps/api`.
Define sus scripts de desarrollo, build o empaquetado, tipos y pruebas. Ajusta ESLint, las reglas de
capas y el alcance de `deps:check` a las carpetas reales. Comprueba que analiza módulos de la app y que
una importación prohibida en una copia temporal falla. Adapta `.env.example`, comandos, README y ADR.
El trabajo de Playwright de Next solo se activa para `apps/web`. Añade la prueba de humo equivalente
para los demás productos y comprueba el resultado en CI.

Para Flutter dentro de un monorepo añade su configuración de análisis, el check y la CI móvil con
directorio de trabajo explícito. Para Python adicional aísla el proyecto uv y su lockfile y crea
un trabajo independiente. Si no hay Node usa como raíz el producto principal de la ficha.
Comprueba cada producto y sus dependencias compartidas por separado. El verificador cubre la base
elegida y no acredita la integración de componentes adicionales.
