# Cuestionario de arranque

Se hace **antes de crear cualquier archivo**. Cada respuesta cambia algo concreto de la siembra
(columna «Qué cambia»); si una pregunta no cambia nada en este proyecto, no se hace.

## Cómo preguntar

1. **Primero saca lo que ya dijo el usuario** y lo que trae su perfil, en el pedido, en documentos adjuntos o en la carpeta del
   proyecto. No preguntes lo que ya está escrito; muéstralo en la ficha para que lo confirme.
2. **Lo abierto va en un solo mensaje de chat** (bloque A): nombre, descripción, para quién y
   plazo. Son textos libres; no se pueden ofrecer como opciones.
3. **Lo que tiene opciones va con `AskUserQuestion`**, en rondas de hasta 4 preguntas (bloques B
   a G). La opción recomendada va primero y con «(Recomendado)». Cada pregunta se entiende sola,
   sin depender de lo que escribiste antes.
4. **Salta los bloques que no aplican**: un script no pregunta por marca ni por modo oscuro; un
   proyecto propio sin datos personales no pregunta por la ley de datos.
5. **Preguntas como arquitecto** (`arquitecto.md`): en cada pregunta con opciones, la recomendada
   lleva en su descripción el porqué para **este** proyecto, no uno genérico. Si una respuesta choca
   con lo que ya se sabe (una PWA con push en iOS, dinero sin panel con 2FA), lo dices antes de seguir.
6. Con lo esencial respondido, presenta la ficha. Respeta la autorización existente y confirma solo decisiones bloqueantes antes de sembrar.
   La ficha es la fuente de los argumentos de `sembrar.py`, del ADR-0001 y del `CLAUDE.md`.

## A. Identidad (chat, texto libre)

| Pregunta | Qué cambia |
|---|---|
| Nombre del proyecto (se pasa a kebab-case; para web, el scope npm corto) | Carpeta, paquetes, README |
| Qué es, en una o dos frases, y qué problema resuelve | README, ADR-0001, CLAUDE.md |
| Para quién: proyecto propio, cliente (nombre de la empresa y quién firma) o interno | Autor, pendientes del cliente, reglas de confidencialidad |
| Fecha de entrega o primer hito, si la hay | Plan por hitos, alcance de la siembra |
| ¿Hay especificación, maquetas o documentos del cliente? ¿Dónde están? | Se leen antes de sembrar; se citan en CLAUDE.md |

### Alcance verificable

Define el primer resultado que alguien pueda demostrar y quién lo acepta. Separa lo imprescindible
de lo aplazado. Por cada flujo anota un identificador, un rol, una precondición, una acción, el
resultado observable y la prueba. Pide el límite real cuando cambie una decisión. Si el plazo
es fijo y no alcanza, propone qué recortar y qué riesgo queda.

Por ejemplo, para reservas, RF-001 permite a recepción reservar un cupo libre. Si llegan dos
solicitudes simultáneas por el último cupo, una se acepta y la otra recibe un conflicto.
Una prueba de integración comprueba que queda una sola reserva. Los pagos pueden quedar fuera del hito.

## B. Productos y stack (`AskUserQuestion`)

| Pregunta | Opciones | Qué cambia |
|---|---|---|
| ¿Qué productos lleva? (multiSelect) | Web app (Next.js) · Landing pública (Astro) · App móvil · Servicio o script (API en Node, Python) | Base `web` para Node, `movil` para Flutter o `script` para Python. Una plataforma combina productos sobre una base (ver `instalacion.md`) |
| ¿Con qué se hace la app móvil? (si hay app) | Flutter (Recomendado por defecto) · React Native con Expo · Web instalable (PWA) | `apps/mobile`, CI móvil, cómo se comparte la lógica. Recomienda según `arquitecto.md` y di el porqué en la descripción de cada opción |
| ¿Dónde vive la lógica del servidor? | Supabase: RLS y funciones en el esquema `api` (Recomendado) · API propia en Node (Hono o Fastify) · Servicio en Python (FastAPI) | `supabase/`, `apps/api`, contrato entre productos |
| ¿Necesita base de datos y cuentas? | Supabase con Auth y RLS (Recomendado) · Solo archivos locales · Sin datos | `supabase/`, pgTAP, flujo de despliegue de la base |
| ¿Quién entra y cómo? (si hay cuentas) | Correo con código · Correo y redes (Google, Apple, Facebook) · Solo un equipo interno · Sin cuentas | Pantallas de acceso y roles de RLS |
| ¿Hay un panel de administración? | Sí, con 2FA (TOTP) obligatorio (Recomendado si maneja dinero o datos personales) · Sí, sin 2FA · No | `/panel`, `aal2` en RLS, auditoría |

## C. Versiones (`AskUserQuestion`)

| Pregunta | Opciones | Qué cambia |
|---|---|---|
| ¿Qué versiones de las herramientas? | Las probadas de la tabla de `stacks.md` (Recomendado) · La última estable con al menos dos semanas · Las mismas de un proyecto de referencia | Versiones exactas que se instalan |
| ¿Qué versiones de las librerías del producto (Next, React, Supabase, Flutter)? | La última estable con al menos dos semanas (Recomendado) · Las del proyecto de referencia | Igual, siempre con `-E` |

Si elige «la última», confirma con `npm view <paquete> time` que tiene dos semanas o más. Cualquier
versión mayor nueva de una herramienta (TypeScript, ESLint, Flutter) se prueba con `check` antes de
quedarse; si falla, vuelve a la de la tabla y anótalo en el ADR del proyecto.

## D. Repositorio y flujo (`AskUserQuestion`)

| Pregunta | Opciones | Qué cambia |
|---|---|---|
| ¿Dónde vive el repositorio? | GitHub propio, privado (Recomendado) · GitHub del cliente · Solo local por ahora | Remoto y permisos; no se crea sin su «sí» |
| ¿Cómo se trabaja con las ramas? | `stage` (pruebas) con push directo y PR a `main` (producción) solo al aprobar (Recomendado si hay cliente) · Solo `main` | Ramas, ambientes de GitHub, despliegue por rama |
| ¿El contexto del proyecto (plan, ADR, pendientes, apuntes de reunión, documentos del cliente) va en el repo? | No: carpeta local `contexto/` fuera del repo (Recomendado si el repo es del cliente) · Sí, en `docs/` | Dónde se escriben `CLAUDE.md`, ADR y pendientes |
| ¿Los commits llevan la línea de coautoría de Claude? | Según la política del equipo · Sí · No | Mensajes de commit y PR |

Documenta qué trabajos bloquean una integración, quién revisa cambios de permisos o migraciones,
qué pasa si falla CI y cómo volver al último estado válido. En proyectos locales indica qué
comandos sustituyen la revisión remota y quién comprueba el resultado.

## E. Interfaz y marca (`AskUserQuestion`, si hay interfaz)

| Pregunta | Opciones | Qué cambia |
|---|---|---|
| Idiomas | Solo español (Recomendado) · Español e inglés | i18n desde el día uno o nunca |
| Modo de color | Solo claro · Claro y oscuro diseñados | Tokens y pruebas visuales |
| Marca | El cliente entrega el manual · La diseñamos nosotros · Por definir | Paquete `marca`, tokens, tipografía |
| ¿Propuestas de diseño para que el cliente escoja? | Sí, dos demos con selector (Recomendado para landings) · No, una sola dirección | Selector de demos que se borra al escoger |

## F. Datos, dinero y capacidad (`AskUserQuestion`, si hay datos, servicios o archivos)

| Pregunta | Opciones | Qué cambia |
|---|---|---|
| ¿Qué datos sensibles maneja? (multiSelect) | Datos personales (ley de datos del país) · Documentos de identidad o KYC · Dinero o pagos · Ninguno | Almacenamiento privado, URL firmadas, auditoría inmutable, política de datos |
| ¿Mueve dinero? | Cobros con pasarela · Pagos directos entre usuarios · No | Puerto de medio de pago, comprobantes, pesos enteros |
| ¿Cuánta gente a la vez en el pico? | Menos de 100 · Cientos · Miles o más (pedir cifra) | ADR de capacidad, caché de CDN, pruebas de carga |
| ¿Qué necesita además? (multiSelect) | Tiempo real (subastas, chat, tableros) · Funcionar sin conexión · Notificaciones push · Nada de esto | Realtime, modelo de datos para sincronizar, FCM y APNs |
| ¿Hay presupuesto para planes pagos? | Solo planes gratis por ahora · Supabase Pro · GitHub Pro o Team | Un solo proyecto Supabase o dos; protección automática de ramas o disciplina propia |

## G. Seguridad y abuso (`AskUserQuestion`, si hay usuarios, datos o dinero)

Sus respuestas alimentan el modelo de amenazas (`seguridad.md`, sección 2) y activan los controles por
funcionalidad (sección 5). Un script local sin datos personales solo responde la última.

| Pregunta | Opciones | Qué cambia |
|---|---|---|
| ¿Qué sería lo peor que podría pasar? (multiSelect) | Que alguien vea datos de otro · Que se apruebe un pago o cambio sin permiso · Que se filtren documentos o datos personales · Que el servicio se caiga o lo abusen bots | Las frases de «qué no puede pasar nunca» y sus pruebas (pgTAP, Vitest, e2e) |
| ¿Qué entra desde afuera? (multiSelect) | Formularios públicos sin cuenta · Subida de archivos · Webhooks de pasarelas u otros sistemas · URL o contenido que da el usuario (vistas previas, importar) | Turnstile y límites de tasa, Storage privado con URL firmadas, verificación de firma e idempotencia, protección contra SSRF |
| ¿Usa inteligencia artificial? | No · Sí, solo genera texto para el usuario · Sí, y ejecuta acciones o lee documentos (agente, RAG) | Llave solo en el servidor, tope de gasto, permisos del que pidió en cada herramienta, confirmación antes de acciones irreversibles |
| ¿Dónde se despliega? (multiSelect) | Vercel · Cloudflare (Workers o Pages) · Tiendas de apps (Play Store, App Store) · Solo local | Lista de configuración de plataforma (`seguridad.md`, sección 6) que se entrega en el paso 9 |

Si la respuesta a «lo peor» incluye dinero o datos personales y no hay panel con 2FA, o hay webhooks de
pago sin que se haya hablado de verificar el estado con el proveedor, dilo antes de seguir.

## Ficha del proyecto

Presenta la ficha en el chat antes de sembrar. En el paso 7 completa el archivo `ficha-del-proyecto.md` generado en `contexto/` o en `docs/`. Conserva los campos relevantes de este resumen.

```markdown
# <Nombre> · ficha del proyecto

- **Qué es:** …
- **Para quién:** … (firma: …)
- **Primer hito:** … · **Documentos del cliente:** …
- **Incluido y excluido del hito** — …
- **Criterios** — ID, rol, acción, resultado esperado, prueba positiva y de rechazo, responsable
- **Productos** — … · Base de siembra `web`, `movil` o `script` · Integraciones adicionales …
- **Arquitectura** — entrada → componentes → almacenamiento → respuesta, fallos y recuperación
- **Calidad y CI** — comando por producto, eventos, trabajos obligatorios, evidencia y revisión
- **Datos y cuentas:** … · **Panel:** … · **Datos sensibles:** … · **Dinero:** …
- **Versiones:** herramientas … · librerías …
- **Repositorio:** … · **Ramas:** … · **Contexto:** local | docs/ · **Coautoría en commits:** sí | no
- **Interfaz:** idiomas … · modo … · marca … · demos …
- **Capacidad y presupuesto:** … · **Tiempo real / sin conexión / push:** …
- **Requisitos con cifra:** pico …, respuesta …, costo mensual tope …, accesibilidad AA
- **Seguridad:** lo peor que podría pasar … · entradas externas … · IA … · despliegue en …
- **Preguntas abiertas para el cliente:** … (van a pendientes)

## Decisiones del arquitecto

- **Irreversibles:** 1. … → recomendación y porqué (ADR-0001) · 2. … · 3. …
- **Riesgos:** 1. … → cómo se reduce desde la siembra · 2. … · 3. …
- **Amenazas principales:** 1. quién, por dónde, qué no puede pasar → control y prueba · 2. … · 3. …
- **Fuera de alcance a propósito:** …
```
