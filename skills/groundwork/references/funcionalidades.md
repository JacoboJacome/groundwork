# Cómo se construye una funcionalidad

La skill groundwork deja la base del proyecto. Desde el segundo commit, cada funcionalidad sigue este
ciclo: **especificar → aclarar → planear → tareas → revisión cruzada → implementar → verificar contra la
spec**. Está adaptado de Spec Kit (`github.com/github/spec-kit`, licencia MIT) a las reglas de esta skill: en
español, con su stack, su guía de seguridad y un reparto de trabajo con subagentes.

La idea central: **la spec es la fuente de la verdad y el código es la evidencia**. Lo que se pidió queda
escrito con identificadores (`RF-001`, `CE-001`, `H1-E2`), las tareas y las pruebas los citan, y al final
se comprueba el código real contra la spec, no contra las casillas marcadas.

## Cuándo se usa

| Usa el ciclo completo | Basta con un commit bien hecho |
|---|---|
| Funcionalidad que toca más de una capa (base, servidor, interfaz) | Cambio de texto, estilo o configuración |
| Toca permisos, datos personales, dinero o una entrada externa (sección 5 de `seguridad.md`) | Bug con causa clara y acotada (se arregla con su prueba de regresión) |
| Tarda más de un día o se reparte entre subagentes | Refactor sin cambio de comportamiento (con `check` en verde) |
| El cliente debe aprobar el comportamiento | |

En la duda, se hace la spec: una spec de media página cuesta menos que rehacer una pantalla.

## Dónde viven

```text
docs/funcionalidades/              (o contexto/funcionalidades/ si la ficha dice contexto local)
├── _plantilla/                    spec.md, plan.md, tareas.md: se copian, no se editan
└── 003-aprobar-habilitacion/      número de tres cifras + nombre corto en kebab-case
    ├── spec.md                    qué y por qué (sin tecnología)
    ├── plan.md                    cómo (stack, datos, contratos, seguridad, pruebas)
    └── tareas.md                  pasos con ruta exacta y criterio de terminado
```

El número es el siguiente libre en la carpeta. La rama, si se usa una, puede llamarse igual.

## 1. Especificar (`spec.md`)

Qué debe pasar y por qué, para que lo entienda el cliente. **Sin tecnología**: nada de tablas, endpoints
ni librerías (eso va en el plan).

- **Historias priorizadas** (`H1` = P1, la más importante). Cada una se puede construir, probar y mostrar
  sola: si solo se entrega `H1`, ya sirve. Eso es el producto mínimo de la funcionalidad.
- **Escenarios de aceptación** por historia, en forma «**dado** … **cuando** … **entonces** …», numerados
  `H1-E1`, `H1-E2`. Se convierten casi directo en pruebas e2e, de casos de uso o pgTAP.
- **Requisitos funcionales** `RF-001`, `RF-002`…: cada uno verificable («El sistema debe…»).
- **Criterios de éxito** `CE-001`…: medibles y sin tecnología («el comprador termina el pago en menos de
  dos minutos», «la lista carga en menos de un segundo con 5 000 registros»).
- **Entidades clave**, **casos borde**, **supuestos** (lo que se decidió por defecto porque nadie lo dijo)
  y **fuera de alcance**.
- **Seguridad** si la funcionalidad está en la sección 5 de `seguridad.md`: quién puede hacer qué y qué no
  puede pasar nunca.
- **Máximo tres marcas `[POR ACLARAR: pregunta]`**. Lo demás se decide con un supuesto razonable y se
  escribe en «Supuestos». Prioridad para marcar: alcance > seguridad y privacidad > experiencia > técnica.

Al terminar, la spec pasa su lista de calidad (al final de la plantilla).

## 2. Aclarar

Antes de planear se barre la spec con la lista de la sección «Barrido de ambigüedades» (abajo). Cada tema
queda como claro, parcial o falta. Con lo parcial y lo que falta:

- **Máximo cinco preguntas**, ordenadas por impacto × incertidumbre. Solo las que cambian arquitectura,
  datos, pruebas, experiencia, operación o cumplimiento.
- Con `AskUserQuestion`: opciones excluyentes, la recomendada primero y con su porqué.
- Cada respuesta se escribe en la spec (sección «Aclaraciones», con fecha) y se corrige el requisito que
  cambia. Lo que solo el cliente puede responder va a `pendientes-cliente.md` con su código y bloquea solo
  lo que depende de eso.

## 3. Planear (`plan.md`)

Cómo se construye, dentro de las reglas del proyecto.

- **Contexto técnico:** capas que toca, librerías nuevas (cada una con su porqué), restricciones.
- **Control contra las reglas del proyecto** (compuerta): `CLAUDE.md`, ADR vigentes, `calidad-codigo.md` y
  `seguridad.md`. Si algo se sale, va en «Complejidad justificada» con la alternativa simple que se
  descartó y por qué; si es irreversible, ADR nuevo.
- **Modelo de datos:** tablas, estados y transiciones, RLS por rol, índices, migración.
- **Contratos:** cada frontera (Server Action, función del esquema `api`, Edge Function, webhook, evento)
  con entradas, salidas, errores, idempotencia y quién es el dueño del contrato.
- **Piezas que se reutilizan** del catálogo del proyecto y las nuevas que quedarán compartidas.
- **Seguridad:** amenazas nuevas y los controles de la sección 5 de `seguridad.md` que aplican.
- **Pruebas:** qué prueba cubre cada `RF`, `CE` y escenario, y en qué nivel (dominio, caso de uso, pgTAP, e2e).

## 4. Tareas (`tareas.md`)

Fases: **Preparación → Base** (bloquea todo lo demás) **→ una fase por historia** en orden de prioridad
**→ Cierre** (documentación, seguridad, limpieza). Formato de cada tarea:

```text
- [ ] T007 [P] [H1] Caso de uso ApproveEnablement — packages/application/src/enablement/approve.ts
      Terminado cuando: prueba de contrato en verde y check limpio · Cubre: RF-002, H1-E1
```

- `[P]` = puede ir en paralelo: archivos distintos y sin depender de otra tarea pendiente.
- Ruta exacta y criterio de terminado en cada una: así **cada tarea ya es un encargo** para un subagente.
- Pruebas primero en reglas de negocio, permisos y dinero: la prueba falla, luego se implementa.

## 5. Revisión cruzada (solo lectura, antes de implementar)

Se leen spec, plan y tareas juntos y se reporta (sin editar) una tabla con gravedad:

- Cada `RF`, `CE` y escenario tiene al menos una tarea; cada tarea cubre algo de la spec.
- Adjetivos sin cifra, marcas `[POR ACLARAR]` vivas, requisitos duplicados o contradictorios.
- Términos distintos para lo mismo (contra `docs/glosario-codigo.md`).
- **Choque con las reglas del proyecto = crítico.** Se corrige la spec o el plan, nunca se ignora la regla.

Con cero críticos, se implementa.

## 6. Implementar

- Historia por historia, en orden. Al cerrar cada una, se puede mostrar sola.
- `check` en verde antes de cada commit; mensajes que citan lo que cubren: `feat(habilitacion): aprobar
  con 2FA (RF-002)`.
- Una tarea se marca `[x]` solo con su criterio de terminado cumplido.

## 7. Verificar contra la spec (convergencia)

Al terminar las tareas, con la spec, el plan y las tareas como **única fuente** de lo pedido:

1. Revisar el código y las pruebas reales. **Una casilla marcada no es evidencia.**
2. Por cada `RF`, `CE`, escenario y decisión del plan: cumple, parcial, falta o contradice. También lo que
   el código hace de más, fuera de lo pedido.
3. Lo que no cumple se agrega al final de `tareas.md` como «Fase N: Convergencia» con tareas nuevas que
   citan lo que corrigen. **Nunca** se reescriben ni se renumeran las tareas anteriores.
4. Se implementa y se vuelve a verificar hasta que el resultado sea «Convergió» (sin tareas nuevas).
5. Cierre: si la funcionalidad está en la sección 5 de `seguridad.md`, revisión enfocada con
   la sección 9 de `seguridad.md` antes de producción; y se actualizan glosario, catálogo de piezas
   compartidas, `docs/arquitectura/seguridad.md` y ADR si hubo decisiones nuevas.

## Cuando cambia lo pedido

Primero se distingue: ¿el código no hace lo que dice la spec (defecto) o la spec ya no dice lo que se
quiere (cambio de intención)?

- **Defecto:** se arregla el código con su prueba; la spec no cambia.
- **Cambio de intención:** se cambia primero la spec, luego plan y tareas, revisión cruzada e implementar.
  Nunca queda código que contradiga una spec vigente. Si el cambio viene del cliente, queda con fecha en
  «Aclaraciones».

## Con subagentes (reparto entre modelos)

- **Especificar, aclarar, planear, la revisión cruzada y la verificación** los hace la sesión principal:
  dependen de la conversación y son las decisiones que importan.
- **Las tareas se delegan** si hay subagentes: las de código al de desarrollo, las mecánicas al de
  apoyo (o al tipo general si no hay propios). Cada encargo
  lleva la tarea tal como está (objetivo, ruta, criterio de terminado, lo que cubre) más las reglas del
  `CLAUDE.md`. Las `[P]` van en paralelo, cada una en su worktree si tocan el mismo repo.
- Lo que devuelve un subagente se revisa leyendo el diff y corriendo `check`; la verificación del paso 7
  la hace quien dirige.

## Barrido de ambigüedades

Sirve para la spec de cada funcionalidad y para la ficha del proyecto antes de pedir el «sí».

| Tema | Qué buscar |
|---|---|
| Alcance y comportamiento | Objetivos, roles distintos, qué queda fuera explícitamente |
| Datos | Entidades, qué las hace únicas, estados y transiciones, volumen esperado |
| Flujo e interfaz | Recorridos críticos; estados vacío, cargando y error; accesibilidad; idioma |
| No funcionales | Rendimiento con cifra, disponibilidad, qué se registra, seguridad y privacidad, cumplimiento (ley de datos del país) |
| Integraciones | Servicios externos y qué pasa si fallan o tardan, formatos, versiones |
| Casos borde | Entradas inválidas, límites, dos personas cambiando lo mismo a la vez, reintentos |
| Restricciones | Técnicas, de plazo, de costo; alternativas descartadas y por qué |
| Terminología | El mismo concepto siempre con el mismo nombre (glosario) |
| Señales de terminado | Criterios verificables; qué significa «listo» |
| Pendientes | `TODO`, decisiones abiertas y **adjetivos sin cifra**: «rápido», «seguro», «fácil», «intuitivo», «robusto», «escalable» |

No se pregunta lo que no cambia la implementación ni las pruebas, ni detalles de estilo.
