# Tareas: [nombre de la funcionalidad]

- **Spec:** [spec.md](./spec.md) · **Plan:** [plan.md](./plan.md)

<!-- Formato: - [ ] T001 [P] [H1] Qué se hace — ruta exacta
                   Terminado cuando: … · Cubre: RF-00X, H1-E1
     [P] = puede ir en paralelo (archivos distintos, sin depender de otra tarea pendiente).
     Cada tarea debe servir tal cual como encargo para un subagente.
     Se marca [x] solo con el criterio de terminado cumplido y check en verde.
     La verificación final agrega «Fase N: Convergencia» al final; nunca se reescriben las tareas anteriores. -->

## Fase 1: Preparación

- [ ] T001 [Qué se hace] — [ruta]
      Terminado cuando: […]

## Fase 2: Base (bloquea las historias)

- [ ] T002 Migración con tablas, RLS y prueba pgTAP de cada permiso — `supabase/migrations/…`, `supabase/tests/…`
      Terminado cuando: `supabase test db` en verde (el dueño puede, otro no, anon no) · Cubre: […]

## Fase 3: H1 [título] (prioridad 1, producto mínimo)

- [ ] T003 [P] [H1] Prueba de [regla] que falla primero — [ruta]
      Terminado cuando: la prueba existe y falla por la razón esperada · Cubre: RF-001
- [ ] T004 [H1] [Implementación] — [ruta]
      Terminado cuando: T003 en verde y check limpio · Cubre: RF-001, H1-E1

**Punto de control:** H1 funciona y se puede mostrar sola.

## Fase 4: H2 [título] (prioridad 2)

- [ ] T005 [P] [H2] […] — [ruta]
      Terminado cuando: […] · Cubre: […]

## Fase final: Cierre

- [ ] T0XX Actualizar glosario, catálogo de piezas compartidas y `docs/arquitectura/seguridad.md`
- [ ] T0XX Verificación contra la spec (paso 7 de la guía) y, si aplica, revisión de la sección 9 de la guía de seguridad
