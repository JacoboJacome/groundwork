# Stacks por tipo de proyecto

Son los stacks probados de esta skill. Elegir otro necesita una razón escrita en el ADR-0001 del proyecto.

## Versiones probadas de las herramientas (web)

Se probaron juntas y pasan `check` en proyectos reales y en la siembra de prueba de la skill (noviembre de 2026).
Confirma disponibilidad y compatibilidad antes de usarlas. Para subir una, haz un commit aparte con `check` en verde y registra la versión en el ADR.

| Paquete | Versión | Nota |
|---|---|---|
| node (`.nvmrc`) | 24 | `engines` acepta ≥ 22 para desarrollo local. Node 26 es LTS desde oct-2026 y 24 pasó a mantenimiento (hasta abr-2028): un proyecto nuevo puede ir en 26 si `check` pasa; si se prueba, actualizar esta fila |
| pnpm | 11.3.0 | En uso desde el 19-nov-2026 en una plataforma con varios productos (antes 10.24.0) |
| typescript | 6.0.3 | En uso desde el 19-nov-2026 con typescript-eslint, Next 16 y Astro, con `check` en verde. Al instalar dependency-cruiser, confirmar que lo soporta. **No 7.x**: typescript-eslint y dependency-cruiser aún no lo soportan |
| @types/node | 24 (última 24.x) | Misma versión mayor que Node |
| eslint | 10.14.0 | |
| @eslint/js | 10.0.1 | |
| typescript-eslint | 8.72.1 | |
| eslint-plugin-jsx-a11y | 6.10.2 | Advertencia de peer con ESLint 10: conocida, no afecta |
| eslint-plugin-react-hooks | 7.1.1 | |
| prettier | 3.10.1 | Con `prettier-plugin-astro` 0.14.1 si hay landing |
| dependency-cruiser | 18.7.2 | La 17 no lee TypeScript 6: con ella revisa 0 módulos sin avisar |
| turbo | 2.11.11 | |
| vitest | 4.1.12 | |
| supabase (CLI) | 3.2.0 | Durante el arranque usa una base local. Documenta el entorno y la recuperación antes de cualquier migración remota. |
| astro | 7.4.13 | Landing; con `@astrojs/check` 0.9.12 y, si hay páginas en servidor, `@astrojs/vercel` 11.0.20 |
| tailwindcss / @tailwindcss/postcss | 4.3.3 | |
| @playwright/test | 1.64.1 | |
| @axe-core/playwright | 4.14.0 | |

Las librerías del producto (Next, React, Supabase JS, zod, shadcn) van en la versión estable compatible con la espera acordada, también fijadas de forma exacta.

### Acciones de CI y herramientas de seguridad

Fijadas el 12-dic-2026 por SHA (acciones) y por digest (imágenes de `seguridad.yml`). Aún sin correr en
el CI de un proyecto real: la primera siembra que pase CI en verde lo confirma aquí. Dependabot sube las
acciones; las imágenes se suben a mano con un commit `chore(deps): …` (versión **y** digest).

| Pieza | Versión | Fijada como |
|---|---|---|
| actions/checkout | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| actions/setup-node | v7.2.0 | `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` |
| pnpm/action-setup | v6.1.1 (la v6 es la que soporta pnpm 11) | `73e46992e05b19abd31f2f3c20e0e7370d762115` |
| subosito/flutter-action | v2.23.0 | `1a449444c387b1966244ae4d4f8c696479add0b2` |
| astral-sh/setup-uv | v10.4.2 | `36300bab3f61b84e19f32b6bd26b7897f3c7e951` |
| gitleaks (imagen y `winget install Gitleaks.Gitleaks` en local) | 8.30.1 | `sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f` |
| OSV-Scanner | 2.7.1 | `sha256:a70ffffc2bfd33482953e5d6b64c6fcdb30239717a07b0f0d3ab2859ce3e4cde` |
| Semgrep CE | 1.189.0 | `sha256:2408c330d17e5454690bb878ecbe48161ca20dca131c763128f0dc4b01e27d40` |

Para sacar el SHA de una etiqueta: `git ls-remote https://github.com/<dueño>/<acción> "refs/tags/<vX.Y.Z>^{}"`
(si no devuelve nada, sin `^{}`). Nunca una etiqueta suelta (`@v7`): puede apuntar a otro código mañana.
Versiones de referencia del 7-nov-2026: next 16.4.2, react 19.3.1, @supabase/supabase-js 2.118.0, @supabase/ssr 0.12.7, zod 4.6.7, recharts 3.8.0.

## Aplicación web o plataforma para un cliente (lo más común)

- **Monorepo** pnpm (`packageManager` fijado) + Turborepo. Node fijado en `.nvmrc` (≥ 22).
- **Capas** (arquitectura limpia, dependencias hacia adentro):
  - `packages/domain`: reglas y cálculos puros. Sin E/S, sin `node:*`, corre también en el navegador.
  - `packages/application`: casos de uso; solo depende del dominio y de puertos (interfaces).
  - `packages/infrastructure`: Supabase/Postgres, archivos, servicios externos; implementa los puertos.
  - `apps/web`: Next.js (App Router), organizado por `features/` y `shared/`.
  - Las reglas se vigilan con **dependency-cruiser** (`pnpm deps:check`), no con buena voluntad.
- **UI**: Tailwind CSS 4 + shadcn/ui. Gráficas siempre con el `ChartContainer` de shadcn sobre Recharts, con animación (respetando movimiento reducido), tooltip, `aria-label` y una tabla equivalente. Nunca gráficas en HTML suelto.
- **Datos**: Supabase (Postgres, Auth, RLS). Migraciones en `supabase/migrations`, pruebas de base con pgTAP (`supabase test db`) y `supabase db lint` sin avisos. Un solo proyecto Supabase remoto mientras no haya plan pago; desarrollo local con Docker y servicios mínimos.
- **Pruebas**: Vitest en paquetes; Playwright para punta a punta; axe para accesibilidad.
- **Despliegue**: Vercel desde `main`. Según la ficha:
  - **Solo `main`** (proyecto propio o sin ambiente de pruebas): push a `main` con la migración aplicada antes.
  - **`stage` y `main`** (cliente con ambiente de pruebas): push directo a `stage`, que despliega a pruebas,
    y PR a `main` solo cuando el cliente aprueba. Cada rama tiene su proyecto Supabase y su ambiente de
    GitHub. Sin GitHub Pro no hay protección automática en un repo privado: la regla («a `main` solo por
    PR, con los flujos en verde, nunca push directo ni forzado») se escribe en el README y en `CLAUDE.md`.

Para una demo o prototipo de venta: el mismo stack pero puede ir en un solo paquete si dura poco; documenta en el README que es demo y qué la separa de producción.

## Plataforma con varios productos

Landing, web app, app móvil y base en un monorepo.

- **Landing pública** con Astro: casi todo estático; las páginas que leen la base en cada visita
  (documentos legales editables, enlaces para compartir) van en servidor con caché de CDN. Enlaces
  universales y App Links en `/.well-known` si hay app.
- **Web app** con Next.js: portal de usuarios en la raíz y panel de administración en `/panel`, en un
  mismo dominio. El panel exige 2FA (`aal2`) en el proxy y otra vez en la RLS.
- **App móvil** con Flutter en `apps/mobile`, fuera del workspace de pnpm, con su propio `check`.
- **Base** en `supabase/`, expuesta solo por el esquema `api` (vistas y funciones por intención).
- **Paquetes compartidos**: `domain`, `application`, `infrastructure`, `supabase` (tipos generados) y
  `marca` (tokens, logos e íconos que usan las webs y la app). Las reglas con cálculo tienen vectores
  de prueba compartidos que leen TypeScript, Dart y pgTAP.
- **CI**: un flujo por producto con filtro de rutas, para que solo corra lo que cambió.

## Aplicación móvil

- **Flutter 3.50 / Dart 3.14** (estable desde el 11-nov-2026), con `environment.sdk: ^3.14.0` en `pubspec.yaml` y `flutter-version: 3.50.0` en CI. Para subir de versión: un commit propio `chore(deps): …` con `check` en verde, y registrar el cambio en el ADR.
- Desde 3.50, `package:flutter/material.dart` y `cupertino.dart` están obsoletos: en proyectos nuevos se usan los paquetes `material_ui` y `cupertino_ui` (`flutter pub add material_ui`). Los proyectos anteriores se migran con la guía oficial cuando suban a 3.50.
- Estado con `flutter_riverpod` 3.
- `flutter_lints`, `analysis_options.yaml` estricto.
- Supabase con `supabase_flutter` cuando hay datos compartidos; `shared_preferences` para lo local.
- Íconos con `flutter_launcher_icons`; versión `x.y.z+build` en `pubspec.yaml`, subiendo el build en cada APK que se entrega.
- `check` = `dart format --set-exit-if-changed . && flutter analyze && flutter test`.
- El APK de entrega se documenta en el README (ruta y cómo generarlo); no se versiona.

## Aplicación móvil con React Native

Sin referencia propia todavía: el primer proyecto que lo use deja aquí sus versiones probadas.
Cuándo elegirla en vez de Flutter: ver `arquitecto.md`.

- **Expo** con prebuild (CNG): las carpetas `android/` e `ios/` se generan y no se editan a mano; lo
  nativo se configura en `app.config.ts` y con plugins de Expo.
- Referencia del 19-nov-2026: Expo SDK 58 (desde el 29-sep-2026, con React Native 0.88). El SDK fija
  la versión de React Native y de las librerías nativas: se instalan con `npx expo install`, no con
  versiones elegidas a mano.
- Navegación con `expo-router`; datos del servidor con TanStack Query y estado local con Zustand;
  sesión de Supabase guardada en `expo-secure-store`.
- Builds y entregas con EAS (un perfil por ambiente); actualizaciones por aire con EAS Update solo para
  JavaScript, nunca para saltarse la revisión de las tiendas con cambios nativos.
- `check` = `tsc --noEmit`, ESLint con la configuración común (más `eslint-plugin-react-native` si
  aporta) y `jest-expo` con Testing Library. Pruebas de punta a punta con Maestro si hacen falta.
- En el monorepo, `domain` y `application` se importan tal cual: la regla vive una sola vez.

## API o servicio en Node.js

Solo si la ficha lo pide (ver `arquitecto.md`); por defecto la lógica del servidor va en Supabase.

- `apps/api` en el monorepo, en TypeScript con las mismas reglas de capas que la web: la API es otro
  adaptador de entrada sobre `application`.
- **Hono** para funciones (Vercel, Edge) y **Fastify** para un servidor de larga vida. NestJS solo
  con un equipo grande que necesite una estructura impuesta. Referencia del 19-nov-2026: fastify
  5.12.x, hono 4.13.x, @nestjs/core 12.x (confirmar con `npm view` que la versión tenga dos semanas).
- Entradas y salidas validadas con zod; contrato publicado en OpenAPI si otro equipo lo consume.
- Configuración validada al arrancar, logs estructurados (pino) sin datos personales, `GET /salud`.
- Pruebas con Vitest contra la base local; el mismo `check` del monorepo.

## Scripts, ETL y automatizaciones

- Python ≥ 3.12 con `uv`, `pyproject.toml`, `ruff` (lint y formato), `mypy` estricto, `pytest`.
- Si es un servicio HTTP: FastAPI con `pydantic` en entradas y salidas y el mismo contrato escrito que
  usan los demás productos.
- Entradas y salidas por argumentos; nada de rutas fijas a un disco dentro del código.
- Los archivos del cliente (Excel, PDF) viven fuera del repo; el repo solo tiene datos sintéticos de ejemplo.

