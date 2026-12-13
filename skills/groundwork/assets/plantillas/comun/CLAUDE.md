# {{NOMBRE}}

{{DESCRIPCION}}

- **Cliente / para quién:** {{CLIENTE}}
- **Autor:** {{AUTOR}} · **Inicio:** {{FECHA}}
- **Stack:** ver `docs/arquitectura/adr/0001-stack-y-estructura.md`.

## Comandos

{{COMANDOS}}

Antes de cada commit ejecuta el control de calidad indicado arriba. Si falla, no se hace el commit.

## Convenciones

- Código (identificadores, carpetas, paquetes) en inglés. Documentación, interfaz, ADR y mensajes de commit en español ({{LOCALE}}).
- Commits: `tipo(ámbito): descripción en minúscula` (`feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `perf`, `ci`). Un cambio lógico por commit.
- Toda decisión que cambie el stack, la estructura o un patrón va en un ADR nuevo en `docs/arquitectura/adr/`.

- Ramas, revisión y coautoría según la ficha — {{FLUJO_GIT}}
- El ámbito es opcional. Cita el requisito cuando aplique, por ejemplo `fix(reservas): rechazar duplicados (RF-001)`.
- Antes de confirmar, revisa las rutas preparadas y el diff de los archivos permitidos. Mantén activos `pre-commit` y `commit-msg`.

## Calidad del código

Guía completa: `docs/arquitectura/calidad-codigo.md`. Lo que no se negocia:

- **SOLID:** una pieza por intención; lo que va a crecer queda detrás de una interfaz; cada implementación y su falso pasan la misma suite de contrato; un solo lugar arma las implementaciones.
- **Reutilizar antes de escribir:** buscar primero en los paquetes compartidos. A la segunda copia se extrae, en el mismo commit. Un solo mapa por concepto (estado → texto, ícono y color; error → mensaje).
- **Legible:** nombres que dicen la intención; comentarios solo del porqué; documentación en todo lo público; sin código comentado ni `TODO` sueltos. Funciones de menos de unas 40 líneas y archivos de menos de unas 300.
- **Estándares claros:** tipos estrictos sin `any` ni `dynamic`; términos del negocio según `docs/glosario-codigo.md`; números de negocio como parámetros, no en el código.
- **Antes de cada commit:** `check` en verde, diff leído completo y nada repetido.

## Cómo se construye una funcionalidad

Guía: `docs/guias/funcionalidades.md`. Plantillas: `docs/funcionalidades/_plantilla/`.

- Lo que toca más de una capa, permisos, datos personales, dinero o una entrada externa, o tarda más de un día, sigue el ciclo: **especificar → aclarar → planear → tareas → revisión cruzada → implementar → verificar contra la spec**. Un bug acotado o un cambio de texto no lo necesita.
- Cada funcionalidad vive en `docs/funcionalidades/NNN-nombre/` con `spec.md` (qué y por qué, sin tecnología), `plan.md` (cómo) y `tareas.md` (pasos con ruta exacta y criterio de terminado).
- La spec es la fuente de la verdad: requisitos `RF-001`, criterios `CE-001` y escenarios `H1-E1` se citan en tareas, pruebas y commits.
- Máximo tres `[POR ACLARAR]` en la spec y cinco preguntas al aclarar; los adjetivos sin cifra («rápido», «seguro») no se aceptan.
- Al terminar se verifica el código real contra la spec (una casilla marcada no es evidencia); lo que falta se agrega como tareas nuevas, sin reescribir las anteriores.
- Si cambia lo pedido, primero cambia la spec y después el código; nunca queda código que contradiga una spec vigente.

## Seguridad

Modelo de amenazas, controles, inventario de secretos y plan de incidentes: `docs/arquitectura/seguridad.md`.

- **Cuando hay servidor:** cada Server Action, Route Handler, Edge Function o endpoint valida la entrada y comprueba el permiso sobre ese recurso. El proxy y la interfaz no bastan; la RLS es la última palabra.
- **Nunca confiar en lo que manda el cliente** para identidad o permisos (`user_id`, rol, `user_metadata`, cabeceras): salen de la sesión verificada (`getClaims()`/`getUser()`, nunca `getSession()`).
- **Si se usa Supabase:** RLS y prueba pgTAP en cada tabla nueva; vistas con `security_invoker = true`; funciones `security definer` con `search_path = ''` y `revoke execute … from public, anon, authenticated`.
- **Secretos:** solo en el servidor y en el gestor de la plataforma; nunca en `NEXT_PUBLIC_*`, en la app móvil ni en logs. Uno que tocó git o un chat se rota.
- **Si hay webhooks y pagos:** firma verificada, idempotencia y estado consultado al proveedor; nunca aprobar por la URL de retorno.
- **No se desactiva** el gancho `.githooks/pre-commit` ni un trabajo de `seguridad.yml`. Un falso positivo se silencia en el lugar más pequeño posible y con el porqué.
- Al agregar subidas, pagos, exportaciones, crons, IA o URL externas, aplicar los controles de la sección 5 de `docs/guias/seguridad.md` y anotarlos en `docs/arquitectura/seguridad.md`.

## Reglas del proyecto

- Nunca leer ni imprimir valores de `.env*` ni `.dev.vars*`. Las variables se documentan en `.env.example`.
- Datos reales del cliente fuera de git; en el repo solo datos sintéticos.
- No hacer push ni desplegar sin que {{AUTOR}} lo pida.
<!-- Agrega aquí lo que un agente no puede deducir del código: reglas del cliente, orden de despliegue, preferencias. -->
