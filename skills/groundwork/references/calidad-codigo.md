# Calidad del código

Todo proyecto sembrado con esta skill se escribe con cuatro criterios: **principios SOLID, reutilizar código lo más posible, todo legible y estándares claros**.

Al sembrar un proyecto, el plan o los docs del proyecto deben quedar con su propia versión de esta guía: la misma estructura, pero con **ejemplos de ese proyecto** (sus casos de uso, sus puertos, sus componentes). Una tabla de SOLID con ejemplos genéricos no le sirve a nadie. El resumen corto va en la sección «Calidad del código» del `CLAUDE.md`.

## 1. SOLID aplicado

Se escribe como tabla, con un ejemplo concreto del proyecto en cada fila:

| Principio | Qué significa aquí | Ejemplos típicos |
|---|---|---|
| **S** · Responsabilidad única | Una cosa por pieza | Un caso de uso por intención (`PublishReport`, `ApproveEnablement`). Una función de Postgres por regla de negocio. Un controlador por pantalla. Un webhook por Edge Function. Un importador no parsea, valida, guarda y avisa a la vez |
| **O** · Abierto/cerrado | Lo que va a crecer se agrega, no se edita | Lo que cambia (medios de pago, proveedores externos, canales de aviso, indicadores, tipos de formulario) queda detrás de una interfaz o de un registro de definiciones. Agregar uno nuevo no toca el código que los usa |
| **L** · Sustitución de Liskov | Toda implementación cumple el contrato | La implementación real de un puerto y su falso de pruebas pasan **la misma suite de contrato** |
| **I** · Segregación de interfaces | Puertos pequeños | Lector aparte de escritor (`ResultReader` / `ResultWriter`). Quien solo muestra datos no depende de quien los cambia |
| **D** · Inversión de dependencias | Lo de adentro no conoce lo de afuera | Casos de uso y controladores dependen de puertos. **Un solo lugar** arma las implementaciones: `apps/web/src/server/container.ts` en la web; los providers de `data/` en Flutter. Las pruebas reemplazan ese lugar por falsos |

## 2. Reutilizar antes de escribir

- **Antes de crear algo, se busca si ya existe** en los paquetes compartidos (`packages/domain`, `packages/ui`, `shared/`, `lib/core`, `lib/design`) y en las funciones auxiliares de la base.
- **Regla de la segunda copia:** cuando algo aparece por segunda vez, se extrae a su lugar compartido en el mismo commit. No hay tercera copia.
- **Un solo mapa por concepto:** estado → texto, ícono y color; código de error → mensaje en español; parámetro → nombre en el código. Si el mismo `switch` aparece en dos archivos, falta ese mapa.
- **Catálogo de piezas compartidas** en el plan del proyecto: tabla con la pieza, dónde vive y quién la usa (componentes de UI y funciones de dominio, por separado). Se llena al planear, antes de construir pantallas, porque ahí se ve qué se repite.
- **Gemelos solo donde hacen falta:** si una regla tiene que existir en dos lenguajes (SQL y TypeScript, TypeScript y Dart), las copias comparten vectores de prueba en un JSON común. La que manda es la del servidor.
- **Composición antes que configuración:** componentes pequeños que se combinan, no uno con 30 parámetros.

## 3. Estándares

- **Nombres:** código en inglés; base, interfaz y mensajes en español (ver `convenciones.md`). La traducción ocurre en un solo lugar (los repositorios). Un glosario `docs/glosario-codigo.md` fija cómo se traduce cada término del negocio, para que siempre se llame igual.
- **TypeScript:** `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`. Sin `any`; `as` solo en bordes y con comentario del porqué. ESLint estricto, Prettier, dependency-cruiser y `knip` para código y dependencias sin uso.
- **Dart:** `strict-casts`, `strict-inference` y `strict-raw-types` y las reglas de `analysis_options.yaml` de la plantilla. Sin `dynamic`. Estados con `enum` o `sealed class` y `switch` exhaustivo. Una prueba de `import` vigila las capas. Los `build` se dividen en widgets pequeños, no en métodos que devuelven widgets.
- **Python:** `ruff` (formato y lint), `mypy` estricto y tipos en todo lo público.
- **SQL:** `snake_case`; esquemas por dominio; RLS en toda tabla expuesta; funciones `security definer` con `set search_path = ''`; funciones pequeñas para que un cambio reemplace solo la que toca (`create or replace`); `supabase db lint` sin avisos.
- **Tamaño:** funciones de menos de unas 40 líneas y archivos de menos de unas 300. Si crece, se divide por responsabilidad.
- **Sin números mágicos:** los números de negocio son parámetros (en la base o en configuración); las constantes técnicas llevan nombre y comentario.
- **Errores:** `Result` para lo esperado y excepciones solo para lo inesperado. Al usuario, un mensaje en español que dice qué pasó y cómo seguir.
- **Cada regla de arquitectura se prueba con un archivo que la viola.** En un proyecto real, dependency-cruiser estuvo en verde con una regla que no atrapaba nada.
- **Se automatiza lo que se pueda:** lo que una herramienta puede revisar (formato, lint, capas, código sin uso) no queda en una lista para revisar a mano.

## 4. Legibilidad y documentación

- Los nombres dicen la intención. Si hace falta un comentario para entender **qué** hace algo, se renombra.
- Los comentarios explican el **por qué** y citan la regla de origen (la celda del Excel, el código de la regla del cliente, el hallazgo).
- Documentación en todo lo público: TSDoc en lo exportado de los paquetes, `///` en Dart, docstrings en Python.
- Sin código comentado y sin `TODO` sueltos: lo pendiente va a `docs/pendientes-cliente.md` o al plan.
- Un README técnico por paquete y por app: qué es, cómo correrlo y cómo probarlo.

## 5. Revisión antes de cada commit

1. `check` en verde.
2. Leer el diff completo, no el resumen.
3. ¿Hay algo repetido que ya existía o que ahora está dos veces? Se extrae.
4. ¿Cada función y cada archivo caben en los límites de tamaño?
5. ¿Las pruebas nuevas dicen qué regla cubren?
6. `git status`: no entra `.env*`, credenciales ni datos del cliente (el gancho de `.githooks/` lo vuelve a comprobar y busca secretos).
7. Si el cambio toca permisos, datos personales, dinero o una entrada externa: ¿el servidor lo autoriza y hay una prueba de que otro usuario **no** puede? (`seguridad.md`)
