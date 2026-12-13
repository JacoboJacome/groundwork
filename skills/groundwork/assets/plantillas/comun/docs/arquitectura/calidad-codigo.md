# Calidad del código · {{NOMBRE}}

Criterios: **principios SOLID, reutilizar código lo más posible, todo legible y estándares claros**. Cada sección usa ejemplos de este proyecto.

## SOLID aplicado

| Principio | Aplicación en este proyecto |
|---|---|
{{EJEMPLOS_SOLID}}

## Reutilizar antes de escribir

- Antes de crear algo, se busca si ya existe en los paquetes compartidos.
- **Regla de la segunda copia:** cuando algo aparece por segunda vez, se extrae a su lugar compartido en el mismo commit.
- **Un solo mapa por concepto:** estado → texto, ícono y color; código de error → mensaje en español.
- Composición antes que configuración: componentes pequeños que se combinan.

Piezas compartidas:

| Pieza | Dónde vive | La usan |
|---|---|---|
{{PIEZAS_COMPARTIDAS}}

## Estándares

- Código en inglés; base, interfaz y mensajes en español. Los términos del negocio se nombran según `docs/glosario-codigo.md`.
- Tipos estrictos: sin `any` en TypeScript, sin `dynamic` en Dart, `mypy` estricto en Python.
- Funciones de menos de unas 40 líneas y archivos de menos de unas 300.
- Números de negocio como parámetros; constantes técnicas con nombre y comentario.
- `Result` para errores esperados; excepciones solo para lo inesperado; mensajes al usuario en español.
- Cada regla de arquitectura se prueba con un archivo que la viola.

## Legibilidad y documentación

- Nombres que dicen la intención; comentarios solo del porqué, citando la regla de origen.
- Documentación en todo lo público (TSDoc, `///` o docstrings).
- Sin código comentado y sin `TODO` sueltos: lo pendiente va a `docs/pendientes-cliente.md`.

## Revisión antes de cada commit

1. `check` en verde.
2. Diff leído completo.
3. Nada repetido: lo que se copió, se extrae.
4. Funciones y archivos dentro de los límites.
5. Las pruebas nuevas dicen qué regla cubren.
6. `git status` sin `.env*`, credenciales ni datos del cliente.
