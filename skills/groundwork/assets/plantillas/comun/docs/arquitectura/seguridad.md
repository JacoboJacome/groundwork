# Seguridad de {{NOMBRE}}

- **Autor:** {{AUTOR}} · **Creado:** {{FECHA}}
- Guía general: `docs/guias/seguridad.md`. Aquí va lo de **este** proyecto.

## 1. Modelo de amenazas

<!-- Se llena con el bloque G del cuestionario, antes de sembrar. Corto y concreto. -->

| Qué se protege | Quién podría atacar | Por dónde entra | Qué no puede pasar nunca | Control que lo impide | Prueba |
|---|---|---|---|---|---|
| | | | | | |

**Fronteras de confianza:** <!-- navegador → Next (Server Actions) → Supabase (RLS); app → Edge Function; pasarela → webhook… -->

## 2. Controles del proyecto

| Control | Estado | Dónde vive |
|---|---|---|
| Gancho de commit (secretos y archivos prohibidos) | activo | `.githooks/pre-commit` |
| CI de seguridad: secretos, dependencias, análisis | activo | `.github/workflows/seguridad.yml` |
| Dependabot con espera de 14 días | activo | `.github/dependabot.yml` |
| RLS y pruebas pgTAP por permiso | <!-- activo / no aplica --> | `supabase/` |
| Cabeceras de seguridad y CSP | <!-- report-only / aplicada / no aplica --> | |
| 2FA en el panel | <!-- --> | |
| Límites de tasa y Turnstile | <!-- --> | |

Funcionalidades de riesgo (sección 5 de la guía) que tiene el proyecto y sus controles:

<!-- p. ej. «Pagos con Wompi: firma verificada, idempotencia por id de evento, estado consultado al proveedor». -->

## 3. Inventario de secretos

Nunca el valor; solo dónde vive y quién lo cuida.

| Variable | Para qué | Dónde vive (por ambiente) | Quién la rota | Última rotación |
|---|---|---|---|---|
| | | | | |

## 4. Datos personales

- **Qué datos y para qué:** <!-- finalidad por dato -->
- **Dónde viven:** <!-- región de Supabase y proveedores encargados -->
- **Autorización y política de tratamiento:** <!-- dónde se guarda la autorización y dónde está publicada la política -->
- **Retención y borrado:** <!-- cuánto tiempo y cómo se borra o anonimiza -->

## 5. Si pasa algo (plan de incidentes)

1. Avisar a {{AUTOR}} y al responsable del cliente: <!-- nombre y canal -->.
2. Contener: rotar las llaves comprometidas en este orden: <!-- … --> y cerrar las sesiones afectadas.
3. Revisar la bitácora y los logs para saber qué se vio o cambió y desde cuándo.
4. Corregir la causa, con prueba que lo cubra.
5. Informar a los titulares y, si aplica, a la SIC; anotar aquí qué pasó y qué se cambió.

## 6. Revisiones antes de producción

| Fecha | Alcance | Resultado | Pendientes |
|---|---|---|---|
| | | | |
