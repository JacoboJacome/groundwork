# Plan: [nombre de la funcionalidad]

- **Spec:** [spec.md](./spec.md) · **Fecha:** [AAAA-MM-DD]

## Resumen

[El requisito principal y el enfoque técnico en dos o tres frases.]

## Contexto técnico

- **Capas que toca:** [domain · application · infrastructure · apps/web · supabase · apps/mobile]
- **Librerías nuevas:** [ninguna | nombre@versión exacta y por qué el stack no lo resolvía]
- **Restricciones:** [rendimiento con cifra, límites del plan, plazos]

## Control contra las reglas del proyecto

<!-- Compuerta: se revisa antes de diseñar y otra vez al terminar el plan. -->

| Regla | Fuente | ¿Cumple? | Nota |
|---|---|---|---|
| Capas y dependencias hacia adentro | `CLAUDE.md`, ADR-0001 | | |
| Reutilizar antes de escribir; un solo mapa por concepto | `calidad-codigo.md` | | |
| El servidor decide; RLS y prueba pgTAP por permiso | `seguridad.md` | | |
| Controles de la sección 5 de la guía de seguridad que aplican | `seguridad.md` | | |
| Accesibilidad AA, textos en español ({{LOCALE}}) | `CLAUDE.md` | | |

## Modelo de datos

- **Tablas y campos:** […]
- **Estados y transiciones:** […] (validadas en el servidor)
- **Permisos (RLS) por rol:** […]
- **Migración:** `supabase/migrations/[fecha]_[nombre].sql` · índices: […]

## Contratos

<!-- Una fila por frontera: Server Action, función del esquema api, Edge Function, webhook, evento. -->

| Frontera | Entradas (validación) | Salida | Errores | Idempotencia | Dueño |
|---|---|---|---|---|---|
| | | | | | |

## Piezas compartidas

- **Se reutilizan:** […]
- **Nuevas que quedan compartidas:** […] (se agregan al catálogo del proyecto)

## Seguridad

- **Amenazas nuevas:** […]
- **Controles:** […]

## Pruebas

| Cubre | Prueba | Nivel |
|---|---|---|
| RF-001, H1-E1 | [nombre de la prueba] | dominio · caso de uso · pgTAP · e2e |

## Complejidad justificada

<!-- Solo si algo se sale de las reglas del proyecto. Si es irreversible, ADR nuevo. -->

| Qué se sale | Por qué hace falta | Alternativa simple descartada y por qué |
|---|---|---|
| | | |
