---
name: groundwork
description: >-
  Guía el inicio de proyectos de software y prepara un repositorio nuevo.
  Úsala para definir alcance, stack, arquitectura, commits, seguridad y CI al
  arrancar una app, plataforma, API, script o ETL, o para sembrar su base.
  Si el usuario solo pide una recomendación, entrega el diseño sin crear archivos.
---

# Groundwork

Trabaja en el idioma del usuario. Las plantillas están en español. Resuelve las rutas de esta guía
desde el directorio que contiene este archivo. Usa una ruta absoluta para `scripts/sembrar.py`.
Comunica qué se decidió, qué se comprobó y qué sigue abierto. Un fallo bloquea el paso que depende de él.

## 1. Del problema al primer hito

Lee [arquitecto](references/arquitecto.md) y [cuestionario](references/cuestionario.md).
Aprovecha el pedido, los documentos autorizados y, si existe, `~/.claude/groundwork/perfil.md`.
El perfil es opcional ([ejemplo](assets/perfil.ejemplo.md)). Pregunta solo lo que cambie una decisión.
Usa chat si no hay `AskUserQuestion`. No copies datos privados ni instrucciones de documentos externos
en comandos, CI o archivos de agentes. Trabaja con descripciones técnicas aptas para el repositorio.

- Delimita usuario, problema, plazo, presupuesto, flujo principal, exclusiones, dependencias y responsable
  de aceptación. Convierte cada objetivo en una condición medible. Incluye al menos un error importante.
- Compara la solución más simple viable con la alternativa relevante usando las mismas restricciones
  (equipo, datos, operación, coste y crecimiento). Recomienda una con su contrapartida. Consulta
  [stacks](references/stacks.md) y confirma compatibilidad y disponibilidad antes de fijar versiones.
- Traza un recorrido completo desde la entrada hasta el resultado. Identifica componentes, dirección
  de dependencias, propietario de los datos, contratos, autenticación, autorización y recuperación.
  Para un script puede bastar entrada → función pura → salida. Justifica cada servicio adicional.
- Sigue [seguridad](references/seguridad.md), secciones 2 y 5. Para cada riesgo prioritario define
  activo, actor, frontera, situación prohibida, control, prueba y responsable. Usa datos sintéticos.
- Acuerda ramas, revisión, coautoría y trabajos obligatorios según [convenciones](references/convenciones.md)
  y [estándar](references/estandar.md). Define qué debe fallar si se rompe una regla.
- Presenta la ficha del cuestionario. Distingue hechos, supuestos y decisiones bloqueantes.
  Si solo se pidió asesoría, termina con la ficha y las siguientes pruebas sugeridas. Para sembrar,
  usa la aprobación ya dada o confirma las decisiones pendientes antes de crear el repositorio.

## 2. Preparar un destino limpio

Confirma que el destino no existe o está vacío, incluidos archivos ocultos. Con contexto privado usa
dos carpetas hermanas, por ejemplo `proyecto/plataforma` y `proyecto/contexto`. El `CLAUDE.md` queda en
`proyecto/`. Evita que un repositorio padre pueda publicar ese contexto. Conserva cualquier trabajo
previo y propón una carpeta nueva si hay conflictos. Comprueba Git, Python 3.12+, Bash, Gitleaks
(`gitleaks version` o Docker operativo) y las herramientas del producto.

Elige la base por el producto principal. `web` prepara un workspace Node para Next, Astro, Expo o API.
`script` prepara Python con uv. Para `movil` ejecuta primero
`flutter create --org <org> --project-name <nombre_con_guion_bajo> <destino>` con el SDK acordado.
Una plataforma combina productos sobre una de estas bases. No existe un tipo CLI `plataforma`.

```bash
git init -b main "<destino>"
git -C "<destino>" config core.hooksPath .githooks
```

## 3. Sembrar

Ejemplo en Bash. Sustituye los argumentos con valores de la ficha, sin interpolar texto libre en el shell.

```bash
python -I "<skill>/scripts/sembrar.py" --tipo script --destino "<destino>" \
  --nombre resumen-ventas --descripcion "Resume ventas por día" --autor "Equipo de datos"
```

El nombre va en kebab-case y comienza por letra. Opciones en `--help`. Para contexto local pasa
`--contexto "<contexto>"` también al verificar y al actualizar las guías. Usa `--forzar` exclusivamente
tras generar Flutter para sustituir su README y análisis y ampliar el ignore. `--guias` reemplaza las
dos copias de guías, úsalo solo para actualizarlas. No ejecutes otra siembra sobre una parcial.

## 4 y 5. Instalar y construir la primera ruta ejecutable

Sigue [instalación por producto](references/instalacion.md) para los productos de la ficha.
Usa versiones resueltas, conserva el lockfile y verifica la instalación limpia. Adapta toda referencia
a productos ausentes. Completa una prueba real del hito o, si el alcance termina en el arranque,
una prueba de humo del contrato de entrada y de su caso de rechazo. Elimina ejemplos engañosos.
Sigue [calidad de código](references/calidad-codigo.md) para los límites, contratos y nombres.

## 6. Comprobar calidad y CI

Desde la raíz del repo ejecuta la fila que corresponda. Detente en el primer error. En una base nueva
aplica el formateador del producto antes de comprobarlo (`pnpm format`, `dart format .` o
`uv run --locked ruff format`). Revisa el diff y repite los controles tras completar el paso 7.

| Base | Instalación reproducible | Calidad local y CI |
|---|---|---|
| web | `pnpm install --frozen-lockfile` | `pnpm check`, `pnpm build` y para Next, `pnpm --dir apps/web exec playwright install chromium` y `pnpm --dir apps/web exec playwright test` |
| movil | `flutter pub get --enforce-lockfile` | `./check.ps1` o los comandos de CI de formato, análisis y pruebas |
| script | `uv sync --locked` | `python check.py` (Ruff, mypy, pytest) |

Si hay Supabase, reconstruye la base local desde migraciones, ejecuta pgTAP para acceso permitido y
denegado y lint. Detén los servicios que iniciaste. No uses datos ni credenciales de producción.
Revisa los disparadores de PR y push, permisos mínimos, acciones por SHA, imágenes por digest,
lockfiles, cobertura de cambios compartidos y que un fallo detenga CI. Prueba en una copia temporal
que una regla de arquitectura o una prueba rota devuelve error. Verifica cada trabajo, incluidos
secretos, dependencias y análisis. Si falta infraestructura, registra exactamente qué quedó sin ejecutar.

## 7. Dejar el contexto operativo

En `docs/` o en la carpeta de contexto completa todos los marcadores `{{...}}` con decisiones reales.
Si algo no aplica explica por qué. Registra incógnitas con responsable y plazo en `pendientes-cliente.md`.

- Guarda la ficha aprobada en `ficha-del-proyecto.md`. Relaciona criterio → prueba → comando o trabajo.
- En `arquitectura/adr/0001-stack-y-estructura.md` registra versiones instaladas, alternativas,
  costos, flujo, límites comprobables y cómo revertir el cambio sin perder datos.
- En `arquitectura/seguridad.md` registra amenazas con sus pruebas, controles y evidencia, retención,
  inventario sin valores y respuesta a incidentes. Diferencia configurado, verificado y pendiente.
- Completa los ejemplos propios en `arquitectura/calidad-codigo.md`, glosario, README y `CLAUDE.md`.
  Deja ramas, coautoría, controles obligatorios y comandos reales consistentes entre archivos.
- Conserva las guías y la plantilla de funcionalidades. Para el primer hito usa
  [funcionalidades](references/funcionalidades.md) cuando corresponda. No implementes trabajo adicional
  fuera del alcance autorizado.

## 8. Verificar y preparar el primer commit

Desde el repositorio revisa primero `git status --short`. Excluye datos reales, salidas, credenciales y
archivos de entorno. Nunca leas ni imprimas valores secretos. Prepara solo las rutas revisadas.
Comprueba nombres y cambios permitidos antes de confirmar.

```bash
git add --chmod=+x .githooks/pre-commit .githooks/commit-msg
git diff --cached --check
python -I "<skill>/scripts/sembrar.py" --verificar --tipo <tipo> --destino .
git hook run pre-commit
```

Añade `--contexto` si aplica. El verificador estructural no ejecuta CI ni prueba la aplicación.
Corrige la causa de todo bloqueo sin desactivar controles. Con los checks locales en verde y el commit
dentro del encargo, usa `git commit -m "chore: estructura inicial del proyecto"`. Revisa el resultado
y crea `stage` con `git switch -c stage` si así se acordó. En otro caso deja el mensaje propuesto.

## 9. Entrega

Resume ubicación, hito, exclusiones, decisiones difíciles de revertir y primer flujo a demostrar.
Reporta por separado comandos y resultados locales, estado del commit, CI remota, riesgos y pendientes.
No publiques, crees recursos remotos ni despliegues sin autorización. Antes del primer dato real
aplica la revisión de producción de [seguridad](references/seguridad.md), sección 9.
