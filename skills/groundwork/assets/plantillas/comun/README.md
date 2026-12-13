# {{NOMBRE}}

{{DESCRIPCION}}

## Empezar

{{EMPEZAR}}

## Calidad

Un solo comando revisa todo lo que revisa CI:

{{CHECK}}

## Seguridad

Una vez por clon, activa el gancho que bloquea secretos y archivos prohibidos antes de cada commit
(necesita gitleaks: `winget install Gitleaks.Gitleaks` en Windows, `brew install gitleaks` en macOS):

```bash
git config core.hooksPath .githooks
```

En CI, `.github/workflows/seguridad.yml` busca secretos, vulnerabilidades en dependencias y patrones
inseguros. Modelo de amenazas, secretos y plan de incidentes: `docs/arquitectura/seguridad.md`.

## Estructura

{{ESTRUCTURA}}

## Despliegue

Pendiente de configurar. Anota aquí el destino, el orden de pasos y quién lo ejecuta.

## Documentación

- Decisiones: `docs/arquitectura/adr/`
- Seguridad: `docs/arquitectura/seguridad.md`
- Funcionalidades (spec, plan y tareas de cada una): `docs/funcionalidades/`
- Guías de seguridad y del ciclo de funcionalidades: `docs/guias/`
- Preguntas abiertas al cliente: `docs/pendientes-cliente.md`

---

Autor: {{AUTOR}}.
