# Seguridad desde el primer commit

La seguridad que se deja para el final sale cara: cambiar quién puede leer qué, dónde viven los datos
personales o cómo se firma un webhook obliga a tocar el modelo de datos y todas las pantallas. Esta guía
dice qué se decide en la ficha, qué deja la siembra, qué se activa cuando aparece una funcionalidad de
riesgo y qué se revisa antes de salir a producción.

Sale de la skill `security-audit` (de Cloudflare), que sirve para **auditar** código que ya existe. Aquí se
usa al revés: sus clases de ataque se convierten en controles que se ponen antes de escribir el código.
La revisión de la sección 9 se puede hacer con la guía local. El uso de la skill externa es opcional.

## 1. Principios

| Principio | En la práctica |
|---|---|
| Negado por defecto | Toda tabla con RLS, todo bucket privado, toda ruta con sesión salvo las que se marcan públicas a propósito |
| El servidor decide | Permisos, dinero, estados y cupos se verifican en la RLS o en el caso de uso. El proxy, la app y la interfaz solo ayudan a la experiencia |
| Mínimo privilegio | Cada llave, rol y token puede lo justo. La `service_role` y las llaves de pasarelas solo en el servidor, y solo donde se usan |
| Secretos fuera del código | En el gestor de la plataforma (Vercel, Cloudflare, GitHub), uno por ambiente, con dueño y forma de rotarlos |
| Validar al entrar y codificar al salir | zod o pydantic en el borde; nada de HTML crudo; consultas parametrizadas |
| Falla cerrado | Si falta una variable, una firma o un permiso, se rechaza. Nunca «si no hay configuración, se deja pasar» |
| Lo automático gana | Secretos, dependencias y patrones inseguros se revisan en el gancho de commit y en CI, no de memoria |
| Registrar sin exponer | Bitácora de lo sensible (quién, qué, cuándo), sin datos personales, tokens ni contraseñas en los logs |

## 2. Modelo de amenazas en quince minutos (paso 1 de la skill, bloque G del cuestionario)

Se decide en la ficha y se guarda después de sembrar en `docs/arquitectura/seguridad.md` o su equivalente local.

1. **Qué hay que proteger:** datos personales, documentos, dinero, cuentas, el panel, la reputación del cliente.
2. **Quién podría atacar:** un visitante anónimo, un usuario registrado que quiere ver lo de otro, un
   empleado con más permisos de los que necesita, un bot que abusa de formularios, alguien que roba una llave.
3. **Por dónde entra cada uno:** formularios, API, Server Actions, webhooks, subidas, enlaces profundos,
   el panel, la app instalada, el repositorio y CI.
4. **Qué no puede pasar nunca** (cinco frases máximo): «un comprador ve los datos de otro», «alguien marca
   un pago como aprobado sin pagar», «un empleado borra la bitácora».
5. **Qué control lo impide y cómo se prueba:** cada frase del punto 4 termina en una política RLS, un caso
   de uso o una regla de CI, con su prueba (pgTAP, Vitest, Playwright).

Las tres amenazas más graves van a «Decisiones del arquitecto» de la ficha junto a los riesgos.

## 3. Lo que deja la siembra (día uno)

| Control | Dónde | Cómo se verifica |
|---|---|---|
| Gancho de commit que bloquea secretos y archivos prohibidos (`.env`, llaves, Excel del cliente) | `.githooks/pre-commit` + `git config core.hooksPath .githooks` | `git hook run pre-commit` y prueba con archivos sintéticos |
| Escaneo de secretos de todo el historial | `seguridad.yml`, trabajo `secretos` (gitleaks) | CI en verde |
| Vulnerabilidades conocidas en dependencias | `seguridad.yml`, trabajo `dependencias` (OSV-Scanner lee `pnpm-lock`, `pubspec.lock`, `uv.lock`) | CI en verde |
| Patrones inseguros en el código | `seguridad.yml`, trabajo `analisis` (Semgrep, reglas `p/default`, sin cuenta y sin métricas) | CI en verde |
| Acciones e imágenes de CI fijadas por SHA o digest, `permissions: contents: read`, `persist-credentials: false` | `.github/workflows/*.yml` | Verificar referencias con `sembrar.py --verificar` y revisar permisos y credenciales en el YAML |
| Dependabot semanal con espera de 14 días (las alertas de seguridad no esperan) | `.github/dependabot.yml` | PR de Dependabot |
| Cuarentena de paquetes recién publicados: 14 días, y bloqueo si un paquete pierde su firma de origen | `pnpm-workspace.yaml` (`minimumReleaseAge`, `trustPolicy`) | `pnpm install` |
| Scripts de instalación de dependencias bloqueados salvo los aprobados | `allowBuilds` (pnpm 11, con `pnpm approve-builds`) | `pnpm install` |
| Lint de seguridad: sin `eval` ni `dangerouslySetInnerHTML`; `ruff` con reglas `S` (bandit) en Python | `eslint.config.mjs`, `pyproject.toml` | `check` |
| `.gitignore` con `.env*`, `.dev.vars*`, llaves (`*.pem`, `*.jks`, `key.properties`) y datos del cliente | `.gitignore` | Gancho de commit |
| Documento de seguridad del proyecto: amenazas, controles, inventario de secretos, plan de incidentes | `docs/arquitectura/seguridad.md` | Revisión de la ficha |

**Excepciones:** un falso positivo se silencia en el lugar más pequeño posible y con el porqué:
`.gitleaks.toml` (allowlist), `osv-scanner.toml` (`[[IgnoredVulns]]` con `ignoreUntil` y razón) o
`// nosemgrep: <regla> — <porqué>`. Nunca se apaga el trabajo entero.

## 4. Trampas por tecnología

### Next.js

- **Las Server Actions y los Route Handlers son endpoints públicos.** Cualquiera puede llamarlos con un
  POST armado a mano. Cada uno valida la entrada con zod, lee la sesión en el servidor y verifica el
  permiso sobre **ese** recurso. Que el botón no se vea no protege nada.
- **El proxy (`proxy.ts`) es la primera barrera, no la única.** Ya hubo un fallo de Next que permitía
  saltárselo (CVE-2025-29927). La página o la acción vuelve a comprobar, y la RLS decide qué datos salen.
- **En el servidor, `getClaims()` o `getUser()`; nunca `getSession()`** para decidir permisos: la sesión
  sale de la cookie sin verificar la firma.
- **`import 'server-only'`** en `src/server/`, en el contenedor y en todo lo que lea secretos; así un
  componente de cliente que lo importe rompe el build en vez de filtrar la llave.
- Solo `NEXT_PUBLIC_*` llega al navegador: nunca un secreto con ese prefijo.
- **Cabeceras de seguridad** en todas las respuestas, en `next.config.ts` (`headers()`):
  `Strict-Transport-Security` (solo HTTPS, con `max-age` de un año), `X-Content-Type-Options: nosniff`,
  `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` sin cámara, micrófono ni
  ubicación salvo que se usen, y `X-Frame-Options: DENY`.
- **Política de contenido (CSP)**, que le dice al navegador qué scripts puede ejecutar. Con sesión y
  páginas dinámicas: nonce por petición generado en `proxy.ts` (guía oficial de Next). Si casi todo es
  estático: `experimental.sri` con hashes. Mínimo siempre: `frame-ancestors 'none'`, `object-src 'none'`,
  `base-uri 'self'`, `form-action 'self'`. Se empieza en `Content-Security-Policy-Report-Only`, se corrige
  lo que se rompa y luego se aplica.
- Redirecciones con `next`, `returnTo` o `url`: solo rutas internas (empiezan por `/` y no por `//`).
- Los mensajes de error al usuario no dicen si una cuenta existe ni muestran detalles internos.
- `serverActions.bodySizeLimit` solo se sube en las acciones que lo necesitan; lo demás se sube directo
  a Storage con URL firmada.

### Supabase y Postgres

- **RLS en toda tabla**, también en las que «solo usa el servidor». El `grant` a `authenticated` o `anon`
  se escribe explícito, en la misma migración que la política (en proyectos recientes de Supabase las
  tablas nuevas ya no se exponen solas en la Data API; no se depende de ese comportamiento en ningún sentido).
- **Las vistas se saltan la RLS** salvo que se creen con `with (security_invoker = true)`.
- **Funciones:** `security invoker` por defecto. Las `security definer` llevan `set search_path = ''`,
  validan dentro quién llama (`auth.uid()`, rol, `aal`) y se les quita la ejecución pública en la misma
  migración: `revoke execute on function … from public, anon, authenticated;` y luego `grant` solo al rol
  que la necesita. Un `revoke` solo de `public` no basta en Supabase.
- **Nunca confiar en `user_id`, `role` o `tenant_id` que mande el cliente.** Salen de `auth.uid()` o de los
  claims. El rol vive en una tabla que el usuario no puede escribir, no en `user_metadata`, que el usuario
  sí puede cambiar.
- **Storage:** buckets privados por defecto, políticas sobre `storage.objects` por dueño y carpeta, URL
  firmadas de vida corta (minutos), límite de tamaño y tipo en el bucket.
- **Auth:** URL de redirección exactas por ambiente (sin comodines en producción), confirmación de correo,
  registro cerrado si el sistema es interno, CAPTCHA (Turnstile) en registro y acceso si es público,
  2FA (`aal2`) para el panel, exigido en el proxy **y** en la RLS.
- **Pruebas pgTAP por permiso:** por cada tabla, que el dueño puede, que otro usuario no puede y que
  `anon` no puede. Así se prueba que la RLS hace lo que dice.
- **`supabase db lint` y el Security Advisor** sin avisos antes de cada despliegue de la base.
- Llaves nuevas: la *publishable* en el cliente y la *secret* (o `service_role`) solo en el servidor.

### Flutter y React Native (apps en tiendas)

- **Todo lo que va en el binario es público.** Solo la URL y la llave publicable de Supabase; nada de
  llaves de pasarelas, de correo o de IA. Lo que necesita secreto pasa por una Edge Function o la API.
- Tokens y sesión en almacenamiento seguro (`flutter_secure_storage` o `expo-secure-store`), no en
  `SharedPreferences` ni `AsyncStorage`.
- Builds de entrega con `--obfuscate --split-debug-info` (Flutter); sin logs de depuración.
- Enlaces profundos verificados (App Links con `assetlinks.json`, Universal Links con
  `apple-app-site-association`). Un enlace nunca ejecuta una acción sensible sin sesión y confirmación.
- Android: `android:allowBackup="false"` o reglas de respaldo que excluyan tokens; tráfico solo HTTPS.
- Llave de firma (`*.jks`, `key.properties`) fuera de git, con copia segura y dueño definido; Play App
  Signing activo.
- Si la app crea cuentas, las tiendas exigen **borrar la cuenta desde la app**: se diseña desde el inicio
  (borra o anonimiza datos y cierra sesiones).
- Formularios de privacidad de las tiendas (Data safety en Google Play, etiquetas de privacidad en Apple)
  coherentes con la política de tratamiento de datos.

### Astro (landing)

- `security.csp` de Astro (estable desde Astro 6): genera los hashes de scripts y estilos; las cabeceras
  restantes, en la plataforma (Vercel o Cloudflare).
- Formularios públicos con Turnstile y validación en el servidor; nunca una llave secreta en el cliente.

### API en Node y servicios en Python

- Configuración validada al arrancar (falla si falta un secreto); CORS con lista exacta de orígenes, nunca
  `*` con credenciales; límite de tamaño del cuerpo; timeouts en cada llamada externa.
- Python: `subprocess` sin `shell=True`, nada de `pickle` ni `yaml.load` con datos externos, rutas de
  archivo resueltas y verificadas dentro de la carpeta permitida.

## 5. Por funcionalidad: cuando aparece, se activa

| Funcionalidad | Controles obligatorios |
|---|---|
| **Cuentas y acceso** | Límite de intentos (Supabase Auth ya trae uno; los endpoints propios, el suyo), mensajes que no revelan si el correo existe, cierre de las demás sesiones al cambiar la contraseña, enlaces de recuperación de un solo uso armados con la URL configurada (nunca con la cabecera `Host`) |
| **Panel de administración** | 2FA obligatorio (`aal2`) en proxy y RLS, expiración por inactividad, bitácora de solo inserción de cada cambio, roles con mínimo privilegio, Cloudflare Access delante si solo lo usa un equipo |
| **Subidas de archivos** | Directo a Storage con URL firmada; tamaño máximo; tipo verificado por el contenido, no por la extensión; nombre aleatorio; sin SVG ni HTML servidos desde el dominio de la app; quitar metadatos (EXIF con ubicación) de las fotos |
| **Pagos y webhooks** (Wompi, ePayco, Stripe…) | Verificar la firma con comparación de tiempo constante; rechazar eventos viejos (marca de tiempo); idempotencia por id de evento; **consultar el estado al proveedor** antes de aprobar: nunca confiar en los parámetros de la URL de retorno; montos en enteros y calculados en el servidor |
| **Correos, SMS y notificaciones** | Plantillas sin HTML del usuario; límite por usuario y por destino; nada de datos sensibles en el asunto ni en la vista previa del push |
| **Crons y trabajos programados** | `Authorization: Bearer ${CRON_SECRET}` verificado en el endpoint; idempotentes; con límite de tiempo y de lote |
| **Exportar, reportes y búsqueda** | Filtrar por permiso **cada fila** del resultado, no solo la consulta inicial; paginación con tope; registrar quién exportó qué |
| **URL que da el usuario** (vistas previas, webhooks salientes, importar desde URL) | Lista de dominios permitidos o bloqueo de IP privadas y de metadatos (SSRF); no seguir redirecciones a otro dominio; timeout |
| **IA y agentes** | Llave del proveedor solo en el servidor; tope de gasto por usuario y global; las herramientas que llama el modelo verifican el permiso de **quien pidió**, no el de la cuenta de servicio; la salida del modelo se trata como entrada no confiable (sin HTML crudo); confirmación del usuario atada a la acción exacta antes de algo irreversible; no enviar datos personales al proveedor sin base legal; el texto recuperado (RAG) nunca da permisos |
| **Tiempo real** | Canales autorizados por RLS (Realtime Authorization); el cliente nunca decide quién gana ni el estado final |
| **Formularios públicos** | Turnstile (o BotID en Vercel), validación en el servidor y límite por IP en el borde |

## 6. Plataformas

**Vercel**
- *Deployment Protection* activa para previews; las previews no usan las llaves de producción.
- Variables marcadas como *Sensitive*; un juego por ambiente (Production, Preview, Development).
- `CRON_SECRET` si hay crons; despliegues de ramas `dependabot/**` desactivados en `vercel.json`.
- Firewall: reglas de tasa para acceso, registro, formularios y webhooks; Attack Challenge Mode a mano si
  hay ataque. Tope de gasto configurado (*Spend Management*).

**Cloudflare (Workers y Pages)**
- Secretos con `wrangler secret put` (o `bindings.secret()`); los locales en `.dev.vars`, que no se versiona.
- `workers_dev = false` y `preview_urls = false` en producción, explícitos en la configuración: el WAF y
  las reglas del dominio solo protegen el dominio propio, no `*.workers.dev`.
- WAF administrado, reglas de tasa en las rutas sensibles, Turnstile en formularios públicos y Access
  (gratis hasta 50 usuarios) delante del panel y de los ambientes de pruebas.
- Alertas de uso y de facturación; `observability` activo sin registrar cuerpos con datos personales.

**Tiendas de apps**
- Cuentas de desarrollador con 2FA y más de un dueño; llave de subida respaldada.
- Revisar permisos del manifiesto (`AndroidManifest.xml`, `Info.plist`): solo los que se usan, con el texto
  que explica para qué.

**GitHub**
- Cuenta con 2FA. En repos privados sin plan pago no hay protección de ramas: la regla «a `main` solo por
  PR con CI en verde» queda escrita en el README y en `CLAUDE.md`.
- Nunca `pull_request_target` ni `workflow_run` con código de un PR; secretos solo en *Environments* con
  aprobación para producción.

**Supabase (plataforma)**
- Organización con 2FA; un proyecto por ambiente cuando haya plan pago; región elegida a propósito y
  anotada en el ADR-0001 (dónde viven los datos personales).
- Respaldos: confirmar qué incluye el plan contratado. Si no hay respaldos automáticos suficientes, un
  `pg_dump` programado a un almacenamiento privado, y **una restauración probada** antes de producción.

## 7. Datos personales (ejemplo: Colombia, Ley 1581 de 2012)

Es la lista para Colombia. En otro país se cambia por su ley y se revisa la versión vigente (por
ejemplo, el RGPD en la Unión Europea, la LGPD en Brasil o la LFPDPPP en México); la estructura es la
misma: autorización, política publicada, mínimo de datos, derechos del titular y encargados.


- Autorización previa, expresa e informada, guardada con fecha, versión del texto y finalidad.
- Política de tratamiento y aviso de privacidad publicados antes de recoger el primer dato real.
- Solo los datos que la finalidad necesita; retención definida y borrado o anonimización cuando se cumple.
- Canal para consultas y reclamos (conocer, actualizar, rectificar, suprimir), con su plazo.
- Proveedores (Supabase, Vercel, Cloudflare, el de correo o de IA) como encargados del tratamiento; la
  transferencia o transmisión internacional queda descrita en la política.
- Documentos de identidad y datos de KYC en bucket privado aparte, con acceso registrado.
- Confirmar con el cliente si debe registrar las bases en el RNBD de la SIC y reportar incidentes allí.

## 8. Secretos e incidentes

- **Inventario** en `docs/arquitectura/seguridad.md`: nombre de la variable, para qué sirve, dónde vive,
  quién la rota y cuándo se rotó. Nunca el valor.
- **Un secreto que tocó git, un log, un chat o una captura se rota**: borrarlo no basta.
- **Plan de incidentes de una página:** a quién se avisa (el responsable del proyecto, el cliente), cómo se rotan las llaves
  en orden, cómo se cierran las sesiones (Supabase: cerrar sesiones o rotar las llaves de firma del JWT),
  cómo se revisa la bitácora y qué se le dice a los titulares de los datos.

## 9. Puerta antes del primer despliegue a producción

Antes de que entre el primer dato real, en este orden:

1. Comprueba calidad y seguridad. Con Supabase, revisa también `supabase db lint` y el Security Advisor.
2. Recorrer las secciones 4 a 7 contra lo que se construyó y marcar en `docs/arquitectura/seguridad.md`
   lo que aplica, lo que se hizo y lo que queda pendiente con su porqué.
3. Revisa cada flujo prioritario desde la entrada hasta el dato protegido. Registra permiso esperado,
   control efectivo, resultado de la prueba negativa y evidencia sin secretos. Pide una segunda revisión
   de las decisiones de riesgo alto. Si está disponible, puedes usar
   [security-audit de Cloudflare](https://github.com/cloudflare/security-audit-skill) con el alcance
   autorizado. Si una comprobación crítica falla o falta, bloquea la salida y asigna responsable.
   Repite la prueba al corregir el fallo.
4. Si corresponde, ensaya restauración y rotación con recursos de pruebas.
5. Anotar fecha, alcance y resultado en `docs/arquitectura/seguridad.md`.

Se repite (pasos 1, 3 y 5) cuando entra una funcionalidad de la sección 5 que no existía.

## 10. Señales de alarma

Detente y dilo si aparece alguna:

- Una Server Action, Route Handler o función `security definer` que no comprueba quién llama.
- Un permiso o rol que se lee de lo que manda el cliente (`user_metadata`, cuerpo, query, cabecera).
- Una vista sin `security_invoker`, un bucket público con datos personales o una función ejecutable por `anon` sin intención.
- Un pago aprobado por la URL de retorno o un webhook sin verificar la firma.
- Una llave secreta en `NEXT_PUBLIC_*`, en la app móvil, en el historial o en un log.
- Un trabajo de CI desactivado o una regla de seguridad silenciada sin el porqué.
- Una acción de IA que actúa con la cuenta de servicio sin comprobar el permiso de quien pidió.
