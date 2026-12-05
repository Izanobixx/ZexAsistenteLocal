# planificador Specification

## Purpose

TBD - created by archiving change plan-hoy. Update Purpose after archive.

## Requirements

### Requirement: Lista de entregas pendientes con valores por defecto
El sistema MUST mostrar con `zex hoy` las entregas guardadas pendientes dentro del horizonte, con peso 1 y progreso 0 cuando no hay valores guardados, y terminar con código 0.

#### Scenario: [CA1] Sin pesos ni progresos guardados salen las entregas con peso 1 y progreso 0
- **WHEN** el almacén tiene 2 entregas de una descarga, sin pesos ni progresos, y se ejecuta `zex hoy`
- **THEN** stdout lista las 2 entregas con peso 1 y progreso 0 y el código de salida es 0

### Requirement: Orden por urgencia
El sistema MUST ordenar las entregas por puntuación descendente, con puntuación = peso * (1 - progreso/100) / (días + 1), donde días es el número de días naturales, en la zona local, entre hoy y la fecha de entrega. A igual puntuación, MUST salir antes la que vence antes y luego la de título menor en orden alfabético.

#### Scenario: [CA2] Con igual peso y progreso sale antes la que vence antes
- **WHEN** dos entregas con peso 1 y progreso 0 vencen en 2 y en 5 días y se ejecuta `zex hoy`
- **THEN** la que vence en 2 días sale en la posición 1 y la otra en la 2

### Requirement: Peso y progreso en el orden
El sistema MUST dar prioridad a mayor peso y a menor progreso cuando la fecha de vencimiento coincide.

#### Scenario: [CA3] El mismo día sale antes la de más peso y, con igual peso, la de menos progreso
- **WHEN** dos entregas vencen el mismo día con el mismo progreso, una con peso 3 y otra con peso 1, y se ejecuta `zex hoy`
- **THEN** la de peso 3 sale antes; y con el mismo peso, sale antes la de menor progreso

### Requirement: Entregas completadas fuera de la lista
El sistema SHALL excluir de `zex hoy` las entregas con progreso 100.

#### Scenario: [CA4] Una entrega con progreso 100 no sale
- **WHEN** una entrega tiene progreso 100 y se ejecuta `zex hoy`
- **THEN** no aparece en stdout

### Requirement: Horizonte de días
El sistema MUST mostrar solo entregas que no han pasado y vencen dentro de `--dias` días (14 por defecto), con el mismo criterio que `zex entregas`.

#### Scenario: [CA5] Una entrega pasada o fuera del horizonte no sale
- **WHEN** hay una entrega de ayer, otra dentro de 20 días y otra dentro de 3 días, y se ejecuta `zex hoy` sin `--dias`
- **THEN** solo sale la de dentro de 3 días

### Requirement: Lista vacía
El sistema MUST indicar en stdout `No hay entregas pendientes en los próximos N días`, con N el horizonte usado, cuando no hay nada que mostrar, y terminar con código 0.

#### Scenario: [CA6] Sin entregas pendientes lo dice con el número de días
- **WHEN** hay entregas guardadas pero ninguna pendiente en el horizonte y se ejecuta `zex hoy --dias 7`
- **THEN** stdout dice `No hay entregas pendientes en los próximos 7 días` y el código de salida es 0

### Requirement: Línea con datos y motivo
El sistema MUST escribir cada entrega en una línea con su posición, los días que faltan, el peso, el progreso y un motivo de una frase generada por plantilla en código. El motivo MUST empezar por `vence hoy`, `vence mañana` o `vence en N días`, seguir con `, peso alto` si el peso es 4 o 5 y con `, sin empezar` si el progreso es 0.

#### Scenario: [CA7] Cada línea lleva días, peso, progreso y motivo
- **WHEN** hay una entrega con peso 4 y progreso 0 que vence en 3 días y se ejecuta `zex hoy`
- **THEN** su línea empieza por `1.`, contiene `faltan 3 días`, `peso 4`, `progreso 0 %` y el motivo `vence en 3 días, peso alto, sin empezar`

### Requirement: Cambiar peso y progreso de una entrega
El sistema MUST guardar en el almacén local, con `zex entrega <n> --peso P --progreso X`, el peso y el progreso de la entrega que ocupa la posición n de `zex hoy` (con el mismo `--dias`), sin ninguna petición de red. Cada opción es opcional pero MUST darse al menos una; la que no se da conserva su valor. MUST terminar con código 2, explicar en stderr y no cambiar nada si n no existe, el peso no es un entero de 1 a 5, el progreso no es un entero de 0 a 100 o no se da ninguna opción.

#### Scenario: [CA8] Los valores válidos se guardan y los inválidos dan código 2 sin cambiar nada
- **WHEN** se ejecuta `zex entrega 1 --peso 3 --progreso 40` y luego `zex entrega 9 --peso 3`, `zex entrega 1 --peso 6` y `zex entrega 1 --progreso 101`
- **THEN** la primera termina con código 0 y deja peso 3 y progreso 40 en el almacén, y las otras tres terminan con código 2 con un mensaje en stderr y los valores siguen en 3 y 40

### Requirement: Peso y progreso sobreviven a una nueva descarga
El sistema MUST guardar el peso y el progreso en una tabla propia indexada por uid, de modo que una descarga que reemplaza las entregas no los borre. Los valores de un uid que ya no está en las entregas MUST ignorarse.

#### Scenario: [CA9] Tras volver a descargar el feed se conservan los valores de la entrega que sigue
- **WHEN** una entrega tiene peso 3 y progreso 40, `zex entregas` descarga de nuevo un feed donde sigue con el mismo uid, y se ejecuta `zex hoy`
- **THEN** su línea muestra peso 3 y progreso 40, y si en otra descarga el uid desaparece, `zex hoy` no lo muestra ni falla

### Requirement: Sin entregas guardadas
El sistema MUST terminar con código 4 y avisar en stderr de que hay que ejecutar `zex entregas` primero cuando nunca se ha descargado el feed, y SHALL NOT descargar nada.

#### Scenario: [CA10] Sin descarga previa pide ejecutar zex entregas y no descarga
- **WHEN** el almacén no tiene ninguna descarga guardada y se ejecuta `zex hoy` con un descargador que registra sus llamadas
- **THEN** el código de salida es 4, stderr menciona `zex entregas` y el descargador no se ha llamado
