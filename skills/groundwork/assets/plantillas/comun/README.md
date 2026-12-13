# {{NOMBRE}}

{{DESCRIPCION}}

## Empezar

{{EMPEZAR}}

## Calidad

Ejecuta el control de calidad local antes de cada commit.

{{CHECK}}

## Seguridad

Una vez por clon activa ambos ganchos con Bash y Gitleaks o Docker disponibles.

```bash
git config core.hooksPath .githooks
```

En CI, `.github/workflows/seguridad.yml` busca secretos, vulnerabilidades en dependencias y patrones
inseguros.<!-- docs --> Modelo de amenazas, secretos y plan de incidentes: `docs/arquitectura/seguridad.md`.<!-- fin docs -->

## Contribuir

{{FLUJO_GIT}}

Un cambio por commit. Usa `tipo(ámbito): descripción` sin punto final. El ámbito es opcional.
Se admiten `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf` y `ci`.
Ejemplo — `test(reservas): cubrir duplicados (RF-001)`.

## Estructura

{{ESTRUCTURA}}

## Despliegue

Pendiente de configurar. Anota aquí el destino, el orden de pasos y quién lo ejecuta.

<!-- docs -->## Documentación

- Alcance y aceptación en `docs/ficha-del-proyecto.md`
- Decisiones: `docs/arquitectura/adr/`
- Seguridad: `docs/arquitectura/seguridad.md`
- Funcionalidades (spec, plan y tareas de cada una): `docs/funcionalidades/`
- Guías de seguridad y del ciclo de funcionalidades: `docs/guias/`
- Preguntas abiertas al cliente: `docs/pendientes-cliente.md`
<!-- fin docs -->
---

Autor: {{AUTOR}}.
