# Medidas DAX — modelo demo

Todas las medidas están en español, organizadas por carpetas de visualización.  
La tabla de hechos es `Ventas`; `Compania` se usa solo para la participación del canal.

| Tabla | Medida | Expresión |
|---|---|---|
| Ventas | Ventas Netas | `SUM ( Ventas[ventas_netas] )` |
| Ventas | Ventas Junio | `CALCULATE ( [Ventas Netas], Calendario[mes_num] = 6 )` |
| Ventas | Ventas Julio | `CALCULATE ( [Ventas Netas], Calendario[mes_num] = 7 )` |
| Ventas | Var % vs Junio | `DIVIDE ( [Ventas Julio] - [Ventas Junio], [Ventas Junio] )` |
| Ventas | Clientes Activos | `DISTINCTCOUNT ( Ventas[cliente_cod] )` |
| Ventas | SKUs | `DISTINCTCOUNT ( Ventas[material_cod] )` |
| Ventas | Ticket Promedio Cliente | `DIVIDE ( [Ventas Netas], [Clientes Activos] )` |
| Ventas | Ventas Brutas | `CALCULATE ( [Ventas Netas], Ventas[ventas_netas] > 0 )` |
| Ventas | Devoluciones | `CALCULATE ( [Ventas Netas], Ventas[ventas_netas] < 0 )` |
| Ventas | Tasa Devolución | `DIVIDE ( - [Devoluciones], [Ventas Brutas] )` |
| Ventas | Ventas sin Cadena Demo 02 | `CALCULATE ( [Ventas Netas], FILTER ( ALL ( Cadenas ), Cadenas[nombre_comercial] <> "CADENA DEMO 02" ) )` |
| Ventas | Participación Compañía | Divide ventas del canal entre ventas de `Compania` según el mes seleccionado |
| Ventas | Ventas del canal | `"$" & FORMAT ( [Ventas Netas], "#,##0", "es-CO" )` |
| Clientes | Oportunidad Identificada | Suma `oportunidad_estimada` para prioridad Alta, Media, Reactivar y Desarrollar |
| Clientes | Clientes Prioridad Alta | `CALCULATE ( COUNTROWS ( Clientes ), Clientes[prioridad] = "Alta" )` |
| Clientes | Pipeline comercial | `"$" & FORMAT ( [Oportunidad Identificada], "#,##0", "es-CO" )` |
| Cadenas | Var % Cadena | `DIVIDE ( SUM ( Cadenas[ventas_julio] ) - SUM ( Cadenas[ventas_junio] ), SUM ( Cadenas[ventas_junio] ) )` |
| Cadenas | Share Cadena | `DIVIDE ( SUM ( Cadenas[ventas_total] ), CALCULATE ( SUM ( Cadenas[ventas_total] ), ALL ( Cadenas ) ) )` |

## Detalle de las dos medidas de presentación

Las tarjetas usan `Ventas del canal` y `Pipeline comercial` porque Power BI abrevia
automáticamente las tarjetas numéricas. Para un tablero ejecutivo es mejor ver la
cifra completa; estas medidas devuelven texto formateado y se usan solo en las
tarjetas.

## Validación

Las medidas se contrastaron con las vistas SQL y con el libro Excel:

| Medida | Valor demo |
|---|---:|
| Ventas Netas | $13.600.000.000 |
| Var % vs Junio | −1,86% |
| Clientes Activos | 286 |
| SKUs | 135 |
| Oportunidad Identificada / Pipeline comercial | $1.436.816.999 |
| Viernes | $4.290.468.673 |
