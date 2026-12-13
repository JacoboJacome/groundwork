# ADR-0001: Stack y estructura del proyecto

- **Estado:** aceptada ({{FECHA}})
- **Autor:** {{AUTOR}}

## Contexto

{{DESCRIPCION}}

## Decisión

Se usa el stack estándar de tipo **{{TIPO}}**:

{{STACK}}

Las versiones quedan fijadas de forma exacta en el manifiesto y el lockfile del día de inicio. Para subirlas se hace un commit propio (`chore(deps): …`) con `check` en verde.

### Decisiones difíciles de cambiar

<!-- Las tres de la ficha del proyecto: qué se eligió, por qué y qué se pierde.
     Siempre que aplique: cómo se autentica la gente (y si el panel exige 2FA), quién puede leer y
     escribir cada dato (RLS), y en qué región y con qué proveedores viven los datos personales. -->

| Decisión | Por qué | Costo |
|---|---|---|
| | | |

### Fuera de alcance a propósito

<!-- Lo que se decidió no hacer todavía, para que no entre sin un ADR nuevo. -->

## Consecuencias

- Cualquier persona o agente puede instalar y verificar el proyecto con dos comandos.
- Salirse del stack (otra base de datos, otra librería de UI) requiere un ADR nuevo que explique el porqué.
