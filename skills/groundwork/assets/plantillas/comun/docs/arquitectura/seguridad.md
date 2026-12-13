# Seguridad de {{NOMBRE}}

- **Autor:** {{AUTOR}} · **Creado:** {{FECHA}}
- Guía general: `docs/guias/seguridad.md`. Aquí va lo de **este** proyecto.

## 1. Modelo de amenazas

<!-- Se llena con el bloque G del cuestionario, al completar la ficha. Corto y concreto. -->

| Qué se protege | Quién podría atacar | Por dónde entra | Qué no puede pasar nunca | Control que lo impide | Prueba |
|---|---|---|---|---|---|
{{AMENAZAS}}

**Fronteras de confianza** — {{FRONTERAS}} <!-- navegador → Next (Server Actions) → Supabase (RLS); app → Edge Function; pasarela → webhook… -->

## 2. Controles del proyecto

| Control | Estado | Dónde vive |
|---|---|---|
| Gancho de commit (secretos y archivos prohibidos) | por verificar | `.githooks/pre-commit` |
| CI de seguridad: secretos, dependencias, análisis | por verificar | `.github/workflows/seguridad.yml` |
| Dependabot con espera de 14 días | por verificar | `.github/dependabot.yml` |
| RLS y pruebas pgTAP por permiso | <!-- activo / no aplica --> | `supabase/` |
| Cabeceras de seguridad y CSP | <!-- report-only / aplicada / no aplica --> | |
| 2FA en el panel | <!-- --> | |
| Límites de tasa y Turnstile | <!-- --> | |

Funcionalidades de riesgo (sección 5 de la guía) que tiene el proyecto y sus controles:

<!-- p. ej. «Pagos con Wompi: firma verificada, idempotencia por id de evento, estado consultado al proveedor». -->

Registra la evidencia y la fecha de cada control. Un flujo escrito queda por verificar hasta que se ejecute.

## 3. Inventario de secretos

Nunca el valor; solo dónde vive y quién lo cuida.

| Variable | Para qué | Dónde vive (por ambiente) | Quién la rota | Última rotación |
|---|---|---|---|---|
{{INVENTARIO}}

## 4. Datos personales

{{DATOS_Y_RETENCION}}

## 5. Si pasa algo (plan de incidentes)

1. Avisar a {{AUTOR}} y al responsable del cliente: {{CONTACTO_INCIDENTES}}.
2. Contener: rotar las llaves comprometidas en este orden: {{CONTENCION}} y cerrar las sesiones afectadas.
3. Revisar la bitácora y los logs para saber qué se vio o cambió y desde cuándo.
4. Corregir la causa, con prueba que lo cubra.
5. Informar a los titulares y, si aplica, a la autoridad competente; anotar aquí qué pasó y qué se cambió.

## 6. Revisiones antes de producción

| Fecha | Alcance | Resultado | Pendientes |
|---|---|---|---|
| | | | |
