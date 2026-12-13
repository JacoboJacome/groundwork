# Spec: [nombre de la funcionalidad]

- **Número:** [NNN] · **Estado:** borrador | aclarada | aprobada | implementada · **Creada:** [AAAA-MM-DD]
- **Pedido original:** «[lo que se pidió, tal cual]» · **Lo pidió:** [quién]
- Guía del ciclo: `docs/guias/funcionalidades.md`

<!-- Qué y por qué, sin tecnología: nada de tablas, endpoints ni librerías (eso va en plan.md).
     Máximo tres marcas [POR ACLARAR: pregunta]; lo demás se resuelve con un supuesto escrito abajo. -->

## Historias y escenarios

### H1: [título corto] (prioridad 1)

[El recorrido en lenguaje simple: quién, qué quiere lograr y para qué.]

- **Por qué esta prioridad:** [el valor que entrega]
- **Se prueba sola así:** [cómo se demuestra sin las demás historias]

Escenarios:

- **H1-E1** · Dado [estado inicial], cuando [acción], entonces [resultado esperado].
- **H1-E2** · Dado […], cuando […], entonces […].

### H2: [título corto] (prioridad 2)

[…]

- **H2-E1** · Dado […], cuando […], entonces […].

<!-- Agrega historias según haga falta; cada una se puede construir, probar y mostrar sola. -->

## Casos borde

- ¿Qué pasa cuando [límite o entrada inválida]?
- ¿Qué pasa si dos personas [cambian lo mismo] a la vez?
- ¿Qué pasa si [el servicio externo] falla o tarda?

## Requisitos funcionales

- **RF-001:** El sistema debe [capacidad verificable].
- **RF-002:** [Rol] debe poder [acción].
- **RF-003:** El sistema debe [regla de datos o de negocio].

## Criterios de éxito

<!-- Medibles y sin tecnología. -->

- **CE-001:** [p. ej. «el usuario termina el registro en menos de dos minutos»]
- **CE-002:** [p. ej. «la lista responde en menos de un segundo con 5 000 registros»]

## Entidades clave

- **[Entidad]:** qué representa, datos importantes y con qué se relaciona.

## Seguridad

<!-- Si la funcionalidad está en la sección 5 de la guía de seguridad (cuentas, panel, subidas, pagos,
     notificaciones, crons, exportaciones, URL externas, IA, tiempo real, formularios públicos). -->

- **Quién puede hacer qué:** […]
- **Qué no puede pasar nunca:** […]
- **Datos personales que toca:** […] · finalidad: […]

## Supuestos

- [Lo que se decidió por defecto porque nadie lo dijo.]

## Fuera de alcance

- [Lo que no se hace ahora, a propósito.]

## Aclaraciones

<!-- Una línea por pregunta respondida: fecha, pregunta, respuesta y qué requisito cambió. -->

- [AAAA-MM-DD] P: […] → R: […] (cambia RF-00X)

## Lista de calidad de la spec

- [ ] Sin detalles de implementación (lenguajes, tablas, endpoints, librerías)
- [ ] Se entiende sin saber programar; dice el valor para el usuario o el negocio
- [ ] Cada requisito es verificable y no ambiguo; sin adjetivos sin cifra
- [ ] Criterios de éxito medibles y sin tecnología
- [ ] Cada historia tiene escenarios y se puede probar sola
- [ ] Casos borde, supuestos y fuera de alcance escritos
- [ ] Seguridad escrita si aplica
- [ ] Sin marcas [POR ACLARAR] vivas (o pasadas a pendientes del cliente)
