# ADR-0001: Stack y estructura del proyecto

- **Estado:** {{ESTADO_ADR}} ({{FECHA}})
- **Autor:** {{AUTOR}}

## Contexto

{{DESCRIPCION}}

## Decisión

Se usa el stack estándar de tipo **{{TIPO}}**:

{{STACK}}

Consulta el manifiesto, el archivo de versión del runtime y el lockfile del día de inicio. Para subirlas se hace un commit propio (`chore(deps): …`) con `check` en verde.

### Decisiones difíciles de cambiar

<!-- Las tres de la ficha del proyecto: qué se eligió, por qué y qué se pierde.
     Siempre que aplique: cómo se autentica la gente (y si el panel exige 2FA), quién puede leer y
     escribir cada dato (RLS), y en qué región y con qué proveedores viven los datos personales. -->

| Decisión y versión | Alternativa descartada | Por qué | Costo y cuándo revisar |
|---|---|---|---|
{{DECISIONES}}

### Recorrido del primer hito

{{ARQUITECTURA}}

Indica dónde se valida la entrada, quién autoriza y qué ocurre si falla una dependencia.

| Límite entre componentes | Contrato y dirección permitida | Prueba que detecta una ruptura |
|---|---|---|
{{CONTRATOS}}

### Recuperación

{{RECUPERACION}}

### Fuera de alcance a propósito

{{EXCLUSIONES}}

## Consecuencias

- Cualquier persona o agente puede instalar y verificar el proyecto con dos comandos.
- Salirse del stack (otra base de datos, otra librería de UI) requiere un ADR nuevo que explique el porqué.
