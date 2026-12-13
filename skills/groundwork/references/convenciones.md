# Convenciones

Se escriben una vez aquí para que no se decidan de nuevo en cada proyecto.

## Idioma

| Qué | Idioma | Ejemplo |
|---|---|---|
| Identificadores, carpetas, paquetes, rutas de código | Inglés | `features/capture`, `getReportCharts` |
| Términos del negocio sin traducción clara | Se dejan en español dentro del inglés | `calcDtvc`, `stopRecord` |
| Interfaz, mensajes de error al usuario, documentación, ADR | Español (el del perfil; por defecto de Colombia) | "No se pudo guardar el registro." |
| Mensajes de commit y nombres de trabajos de CI | Español | `feat(captura): …`, `calidad` |
| Comentarios | Español, solo para explicar el porqué | `// La hoja redondea a 2 decimales; igual aquí.` |

Las rutas que ve el usuario (URLs) van en español: `/informe`, `/tablero`, `/ingresar`.

## Nombres

- TypeScript: `camelCase` para variables y funciones, `PascalCase` para tipos y componentes, `SCREAMING_SNAKE` solo para constantes reales del entorno.
- Archivos: `kebab-case.ts`, y los componentes también (`report-view.tsx`). Una exportación principal por archivo.
- Dart: lo que pide `flutter_lints` (`snake_case.dart`, `PascalCase` en clases).
- Python: PEP 8 (`snake_case`), módulos cortos.
- SQL: `snake_case`; esquemas por dominio (`captura`, `calc`, `auditoria`), nunca todo en `public`.

## Carpetas (web)

- `app/`: rutas delgadas. Leen la sesión, llaman un caso de uso y entregan datos a un componente de `features/`.
- `features/<funcionalidad>/`: `components/`, `actions.ts` (server actions), `schema.ts` (zod), y lo que sea propio de esa funcionalidad.
- `shared/`: solo lo que usan dos o más funcionalidades.
- `server/container.ts`: el único lugar donde se crean las implementaciones de `infrastructure` y se inyectan en los casos de uso.

## Código

- **Validar en el borde**: toda entrada externa (formulario, API, archivo) pasa por zod (o el equivalente) antes de llegar al dominio. Dentro del dominio los tipos ya son confiables.
- **Errores**: el dominio devuelve `Result` para errores esperados; las excepciones quedan para fallas inesperadas. Al usuario nunca se le muestra un stack trace, sino un mensaje en español que diga qué hacer.
- **Sin `any`, sin `console.log`** (lint los rompe). Para registrar eventos, la bitácora de auditoría o el logger del servidor.
- **Funciones cortas y puras** en el dominio; la E/S queda en los bordes.
- **Funciones de más de unas 40 líneas y archivos de más de unas 300** se dividen por responsabilidad. SOLID, reutilización y legibilidad están en `calidad-codigo.md`.
- **Dependencias**: antes de agregar una librería, revisa si el stack ya resuelve el problema. Cada dependencia nueva se instala con versión exacta.

## Pruebas

- El dominio se prueba con datos sintéticos que reproduzcan las reglas y límites del negocio.
- Pruebas de integración contra la base local, nunca contra producción.
- En web, prueba de humo con axe y una por flujo crítico. En una CLI cubre la salida esperada y el rechazo de entradas inválidas.
- Una prueba que falla no se desactiva: se arregla, o se marca `skip` con la razón y un pendiente.

## Git

- Según la ficha, usa solo `main` o integra desde `stage` a `main` por PR revisado. Publicar, desplegar y migrar ambientes remotos requiere autorización.
- Coautoría de Claude en commits y PR solo si la ficha lo dice; en proyectos de cliente, por defecto no.
- `tipo(ámbito): descripción` en minúscula y sin punto final. Tipos: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`, `ci`. El ámbito es opcional, en español y corto (`captura`, `graficas`, `auth`).
- Un cambio lógico por commit, con `check` en verde. Nada valioso se queda varios días sin confirmar.
- Las versiones se suben en commits propios: `chore(deps): …`.
- Si el cambio sale de una spec (`funcionalidades.md`), el mensaje cita lo que cubre: `feat(habilitacion): aprobar con 2FA (RF-002)`.
- Nunca `--no-verify`: si el gancho de `.githooks/` bloquea, se arregla la causa.

### Antes de integrar

1. Agrupa una intención y sus pruebas. Separa los cambios de dependencias y evita mezclar refactors
   ajenos. Ejemplos válidos — `chore: estructura inicial del proyecto`, `ci(web): ejecutar pruebas de humo`.
2. Revisa las rutas preparadas y el diff permitido. Verifica el comando de calidad y el caso negativo.
   `pre-commit` examina rutas y secretos. `commit-msg` comprueba tipo, ámbito opcional y descripción
   sin punto final. El idioma, el alcance y el requisito se revisan al leer el diff.
3. En el PR indica criterio, riesgo, evidencia y recuperación. Exige controles en verde y revisión
   del dueño de los datos para cambios de permisos o migraciones. Cuando esté disponible configura
   la protección de rama acordada y confirma los nombres de los trabajos requeridos.
4. Para revertir, identifica el último estado verificado, revierte el cambio lógico y repite los
   controles. Una migración aplicada requiere una estrategia de datos aparte, ensayada en pruebas.

## Interfaz

- Tailwind 4 + shadcn/ui; no se usan componentes hechos a mano si shadcn ya tiene uno.
- Gráficas siempre con shadcn Charts: animación (respetando movimiento reducido), tooltip, `aria-label` y una tabla equivalente.
- Contraste AA, foco visible y todo usable con teclado. `jsx-a11y` en modo estricto.
- Modo oscuro diseñado de verdad, no una simple inversión de colores.
- En maquetas y datos de ejemplo, nombres de personas inventados.

## Documentación

- ADR: `NNNN-titulo-en-kebab.md` con Estado, Autor, Contexto, Decisión y Consecuencias. Uno por decisión, y se escribe en el mismo commit que la aplica.
- `CLAUDE.md` corto: lo que no se deduce del código. Si crece, se mueve a `docs/` y se enlaza.
