-- ============================================================================
-- 01_consolidacion.sql
-- Ejercicio 1.1 - Consolidar los dos planos de ventas (junio y julio 2024)
-- Motor: DuckDB. Los archivos son sinteticos y se generan con python/00_...
-- ============================================================================

CREATE OR REPLACE TABLE fact_ventas AS
SELECT
    fecha,
    mes,
    anio,
    mes_num,
    mes_nombre,
    dia_mes,
    dia_semana_num,
    dia_semana,
    semana_iso,
    festivo,
    festivo_nombre,
    archivo_origen,
    oficina_ventas,
    canal_cod,
    canal_distribucion,
    marketing_cod,
    marketing,
    zona_cod,
    zona_ventas,
    cliente_cod,
    cliente,
    nombre_comercial,
    material_cod,
    material,
    producto_maestro,
    categoria,
    jerarquia_producto,
    marca_cod,
    marca,
    negocio,
    unidad_medida,
    peso,
    mililitros,
    ventas_netas
FROM read_parquet('data/staging/ventas.parquet');

CREATE OR REPLACE TABLE dim_fecha AS
SELECT DISTINCT
    CAST(strftime(fecha, '%Y%m%d') AS INTEGER) AS fecha_key,
    fecha,
    anio,
    mes_num,
    mes_nombre,
    dia_mes,
    dia_semana_num,
    dia_semana,
    semana_iso,
    festivo,
    festivo_nombre
FROM fact_ventas;

CREATE OR REPLACE TABLE dim_material AS
SELECT DISTINCT
    material_cod,
    material,
    producto_maestro,
    categoria,
    jerarquia_producto,
    marca_cod,
    marca,
    negocio,
    unidad_medida,
    peso,
    mililitros
FROM fact_ventas;

CREATE OR REPLACE TABLE dim_cliente AS
WITH base AS (
    SELECT
        cliente_cod,
        cliente,
        nombre_comercial,
        canal_cod,
        canal_distribucion,
        marketing_cod,
        marketing,
        zona_cod,
        zona_ventas,
        oficina_ventas,
        SUM(ventas_netas) AS ventas
    FROM fact_ventas
    GROUP BY ALL
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY cliente_cod ORDER BY ventas DESC) AS rn
    FROM base
)
SELECT
    cliente_cod,
    cliente,
    nombre_comercial,
    canal_cod,
    canal_distribucion,
    marketing_cod,
    marketing,
    zona_cod,
    zona_ventas,
    oficina_ventas
FROM ranked
WHERE rn = 1;

CREATE OR REPLACE TABLE dim_canal AS
SELECT DISTINCT canal_cod, canal_distribucion FROM fact_ventas;

CREATE OR REPLACE TABLE dim_marketing AS
SELECT DISTINCT marketing_cod, marketing FROM fact_ventas;
