# Ventas Canal Moderno — demo sintética

**SQL · Python · Excel · Power BI**  
Caso de analista de distribución: consolidar dos meses de ventas, construir una vista por día/material/cliente/canal, filtrar el Canal Moderno y convertirlo en un tablero con oportunidades, productos, días de la semana y cinco conclusiones.

> **Datos 100 % ficticios.** Este repositorio es una vitrina de portafolio. El generador crea desde cero una empresa inventada (“Alimentos Demo S.A.”), cadenas genéricas (`CADENA DEMO 01`…), puntos (`PUNTO DEMO`), marcas (`MARCA DEMO`) y cifras propias. No lee, copia ni transforma datos reales y no contiene información confidencial ni nombres de empresas reales.

![Dashboard resumen](docs/dashboard-resumen.png)

## Ver el tablero

- [Vista previa en PDF (2 páginas)](docs/guia-demo.pdf) — ábrela sin instalar nada.
- [Resumen ejecutivo](docs/dashboard-resumen.png) y [Clientes y días](docs/dashboard-clientes-dias.png) en PNG.
- [Modelo estrella](docs/modelo-estrella.png) y [medidas DAX](docs/medidas-dax.md).
- Proyecto de Power BI: [`powerbi/VentasCanalModerno.pbip`](powerbi/VentasCanalModerno.pbip). En Windows con **Power BI Desktop 2024+**, clónalo en `C:\demo\ventas-canal-moderno` para que la ruta por defecto encuentre los CSV; si lo clonas en otra ruta, edita el parámetro `RutaDatos` (Transformar datos → Editar parámetros) a la carpeta `powerbi/data` de tu copia y pulsa **Refrescar**. Power BI valida la ruta al abrir. **En macOS no hay Power BI Desktop**: usa el PDF/capturas o Fabric en el navegador.

## El caso en una mirada

| Indicador | Valor (demo) |
|---|---:|
| Filas consolidadas | 67.794 |
| Venta neta compañía jun–jul | $126.887.300.801 |
| Variación compañía | −5,89% |
| Venta neta Canal Moderno | $13.600.000.000 |
| Participación del canal | 10,72% |
| Variación del Canal Moderno | −1,86% |
| Clientes / SKUs del canal | 286 / 135 |
| Top 3 cadenas | 73,4% del canal |
| Pipeline comercial identificado | $1.436.816.999 (10,6% del canal) |

### Cinco hallazgos de la demo

1. **El canal resiste mejor que la compañía, pero está concentrado.** Cae 1,86% frente a 5,89% del total; tres cadenas genéricas (`CADENA DEMO 01`, `02` y `03`) reúnen 73,4% (HHI 2.018).
2. **La caída tiene foco.** `CADENA DEMO 03` pierde $298,1 M (−21,5%) y `CADENA DEMO 05` $115,9 M (−23,5%). Sin ambas, el canal crece 5,8% (de $4.984 M a $5.270 M).
3. **El portafolio depende de pocos SKUs.** El SKU líder vende $2.082 M, pesa 15,3% y crece 1,0%; 21 SKUs explican 80% del canal. Atunes crece 749% y mascotas cae 11,8%.
4. **El día de la semana es ciclo de pedidos, no demanda.** Viernes concentra 31,5%, pero `CADENA DEMO 02` aporta 51,3% de ese viernes. Sin esa cadena, el viernes cae a 20,7% y martes (22,9%) y miércoles (21,2%) lideran.
5. **Hay un pipeline accionable, pero antes hay que depurar el maestro.** 10 clientes de prioridad Alta concentran $1.102 M; se suman 13 perdidos y 10 nuevos. Además, 143 puntos solo tienen devoluciones y 70 son de `CADENA DEMO 07`.

## Qué se construyó

### 1) Pipeline reproducible

```
00_generar_datos_sinteticos.py  → 4 fuentes CSV sintéticas + maestra + control
01_ingesta_limpieza.py           → staging Parquet, validaciones y festivos
02_modelo_sql.py                 → DuckDB + 4 scripts SQL + vista agrupada y filtrada
03_analisis.py                   → KPIs, oportunidades, Pareto, días y resumen JSON
04_excel.py                      → Excel de 12 hojas
05_preparar_powerbi.py           → CSV listos para el modelo semántico
```

- **SQL requerido:** `sql/02_vista_agrupada.sql` (día del mes, material, cliente, canal y ventas netas) y `sql/03_vista_canal_moderno.sql` (mismo grano, `Marketing = 'MODERNO'`).
- **Canal Moderno:** `Marketing = 'T02'`; no se usa `Cuentas Claves` de distribución porque mezcla canales. El dataset demo tiene 11 cadenas genéricas y 286 puntos en T02.
- **Ventas netas:** incluyen notas crédito. Sin unidades ni kilos: análisis monetario. El estado de cliente se calcula con facturación bruta para no confundir devoluciones con churn.
- **Días:** se excluyen festivos del promedio y se compara el total del canal contra el total sin `CADENA DEMO 02` para separar ciclo de pedidos de demanda.
- **Oportunidad:** recuperación vs. junio + brecha de cobertura (días vs. mediana de la cadena) + brecha de surtido (SKUs vs. mediana), acotada a una vez la venta actual. Es un ranking de gestión, no un presupuesto.

### 2) Modelo de Power BI

- 6 tablas: `Ventas` (hecho, 18.026 filas), `Calendario` (61), `Clientes` (286), `Productos` (135), `Cadenas` (11) y `Compania` (1).
- 4 relaciones 1:N, 18 medidas DAX y 2 páginas: **Resumen** y **Clientes y días**.
- Fuente por `RutaDatos` (parámetro M) y CSV incluidos en `powerbi/data/`. Si el repo no está en `C:\demo\ventas-canal-moderno`, edita `RutaDatos` a la carpeta `powerbi/data` de tu copia y pulsa **Refrescar**.
- Medidas validadas por DAX contra SQL: $13.600.000.000 · −1,86% · 286 clientes · $1.436.816.999 de pipeline.

### 3) Excel y documentación

- **Excel:** `output/Informe_Ventas_Canal_Moderno_DEMO.xlsx` — 12 hojas: Portada, Resumen, Cadenas, Clientes, Productos, Categorías, Días, Devoluciones, Conclusiones, Vista_Canal_Moderno, Consolidado y Metodología.
- **Presentación:** `docs/guia-demo.pdf` (2 páginas) y `docs/modelo-estrella.png`.
- **DAX:** `docs/medidas-dax.md`.

## Cómo reproducirlo

Requisitos: Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate          # macOS / Linux
pip install -r requirements.txt
python python/00_generar_datos_sinteticos.py
python python/01_ingesta_limpieza.py
python python/02_modelo_sql.py
python python/03_analisis.py
python python/04_excel.py
python python/05_preparar_powerbi.py
```

Todas las rutas se resuelven desde la raíz del proyecto con `pathlib`, de modo que funciona igual en Windows, macOS o Linux. En macOS usa `python3` si no existe el alias `python`.

## Estructura

```
.
├── README.md
├── LICENSE
├── requirements.txt
├── data/
│   ├── raw/                Fuentes sintéticas y control reproducible
│   ├── staging/            ventas.parquet
│   ├── curated/            Vistas SQL y análisis en CSV
│   └── demo/               Base DuckDB (se reconstruye)
├── python/                 00 a 05, pipeline completo
├── sql/                    01 consolidación · 02 vista agrupada · 03 filtro · 04 vistas
├── powerbi/                Proyecto PBIP + modelo TMDL + datos
├── output/                 Excel demo
├── docs/                   Capturas, PDF, modelo estrella y medidas DAX
└── logs/                   Evidencia de validación
```

## Privacidad y datos

- El generador **no lee datos reales**. Usa una semilla fija para que cualquier persona reproduzca exactamente el mismo dataset sintético.
- No hay nombres, logos, códigos ni cifras reales. Empresas, cadenas, puntos de venta, marcas y productos son inventados y usan etiquetas explícitas (`DEMO`).
- Las proporciones, crecimientos, conteos y patrones también se diseñaron de forma independiente: 11 cadenas, 286 puntos, $13.600 M de venta Moderno, 10,72% de participación y viernes 31,5%.
- Si quieres reutilizar esta arquitectura con datos reales, hazlo en un repositorio privado y separa la capa de secretos/datos del código.

## Limitaciones

- Dos meses no permiten analizar estacionalidad anual.
- Sin unidades ni kilos no se descompone precio/volumen.
- Sin sell-out ni inventario se mide facturación a la cadena, no consumo final.
- La oportunidad es una estimación para priorizar gestión comercial; requiere validación del negocio.
- En macOS no se abre Power BI Desktop; usa la vista previa PDF/capturas o el servicio en la nube.

## Licencia

Código y documentación bajo licencia [MIT](LICENSE). Los datos son 100 % ficticios y se distribuyen como ejemplo educativo.
