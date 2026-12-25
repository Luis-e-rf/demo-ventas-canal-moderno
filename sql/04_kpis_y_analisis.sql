-- ============================================================================
-- 04_kpis_y_analisis.sql
-- Vistas de apoyo: KPIs, clientes, productos, categorias, dias y mix.
-- Todas las vistas del Canal Moderno usan Marketing = 'MODERNO'.
-- ============================================================================

CREATE OR REPLACE VIEW vw_kpi_general AS
WITH base AS (
    SELECT
        COUNT(*)                                             AS filas,
        COUNT(DISTINCT cliente_cod)                          AS clientes,
        COUNT(DISTINCT nombre_comercial)                     AS cadenas,
        COUNT(DISTINCT material_cod)                         AS skus,
        COUNT(DISTINCT fecha)                                AS dias,
        SUM(ventas_netas)                                    AS ventas_total,
        SUM(CASE WHEN mes_num = 6 THEN ventas_netas ELSE 0 END) AS ventas_junio,
        SUM(CASE WHEN mes_num = 7 THEN ventas_netas ELSE 0 END) AS ventas_julio,
        SUM(CASE WHEN marketing = 'MODERNO' THEN ventas_netas ELSE 0 END) AS ventas_moderno,
        SUM(CASE WHEN marketing = 'MODERNO' AND mes_num = 6 THEN ventas_netas ELSE 0 END) AS moderno_junio,
        SUM(CASE WHEN marketing = 'MODERNO' AND mes_num = 7 THEN ventas_netas ELSE 0 END) AS moderno_julio,
        COUNT(DISTINCT CASE WHEN marketing = 'MODERNO' THEN cliente_cod END) AS clientes_moderno,
        COUNT(DISTINCT CASE WHEN marketing = 'MODERNO' THEN material_cod END) AS skus_moderno
    FROM fact_ventas
)
SELECT
    *,
    ventas_moderno / NULLIF(ventas_total, 0) * 100                    AS share_moderno_pct,
    (ventas_julio / NULLIF(ventas_junio, 0) - 1) * 100                AS var_total_pct,
    (moderno_julio / NULLIF(moderno_junio, 0) - 1) * 100              AS var_moderno_pct,
    ventas_moderno / NULLIF(clientes_moderno * dias, 0)               AS venta_promedio_cliente_dia
FROM base;

CREATE OR REPLACE VIEW vw_marketing_resumen AS
WITH base AS (
    SELECT
        marketing_cod,
        marketing,
        SUM(CASE WHEN mes_num = 6 THEN ventas_netas ELSE 0 END) AS ventas_junio,
        SUM(CASE WHEN mes_num = 7 THEN ventas_netas ELSE 0 END) AS ventas_julio,
        COUNT(DISTINCT cliente_cod)                             AS clientes,
        COUNT(DISTINCT material_cod)                            AS skus
    FROM fact_ventas
    GROUP BY 1, 2
)
SELECT
    *,
    ventas_junio + ventas_julio                                 AS ventas_total,
    (ventas_julio / NULLIF(ventas_junio, 0) - 1) * 100           AS var_pct,
    (ventas_junio + ventas_julio) / SUM(ventas_junio + ventas_julio) OVER () * 100 AS share_pct
FROM base;

CREATE OR REPLACE VIEW vw_cadenas_moderno AS
WITH base AS (
    SELECT
        nombre_comercial,
        SUM(CASE WHEN mes_num = 6 THEN ventas_netas ELSE 0 END) AS ventas_junio,
        SUM(CASE WHEN mes_num = 7 THEN ventas_netas ELSE 0 END) AS ventas_julio,
        COUNT(DISTINCT cliente_cod)                             AS puntos,
        COUNT(DISTINCT CASE WHEN ventas_netas > 0 THEN cliente_cod END) AS puntos_activos,
        COUNT(DISTINCT CASE WHEN mes_num = 7 AND ventas_netas > 0 THEN cliente_cod END) AS puntos_julio,
        COUNT(DISTINCT material_cod)                            AS skus,
        COUNT(DISTINCT categoria)                               AS categorias,
        COUNT(DISTINCT fecha)                                   AS dias_con_venta
    FROM fact_ventas
    WHERE marketing = 'MODERNO'
    GROUP BY 1
)
SELECT
    *,
    ventas_junio + ventas_julio                                  AS ventas_total,
    (ventas_julio / NULLIF(ventas_junio, 0) - 1) * 100            AS var_pct,
    (ventas_junio + ventas_julio) / SUM(ventas_junio + ventas_julio) OVER () * 100 AS share_pct,
    (ventas_junio + ventas_julio) / NULLIF(puntos_julio, 0)       AS venta_por_punto_activo
FROM base;

CREATE OR REPLACE VIEW vw_clientes_moderno AS
WITH base AS (
    SELECT
        cliente_cod,
        cliente,
        nombre_comercial,
        canal_distribucion,
        zona_ventas,
        MAX(oficina_ventas)                                     AS oficina_ventas,
        SUM(CASE WHEN mes_num = 6 THEN ventas_netas ELSE 0 END) AS ventas_junio,
        SUM(CASE WHEN mes_num = 7 THEN ventas_netas ELSE 0 END) AS ventas_julio,
        SUM(ventas_netas)                                       AS ventas_total,
        SUM(CASE WHEN mes_num = 6 AND ventas_netas > 0 THEN ventas_netas ELSE 0 END) AS bruto_junio,
        SUM(CASE WHEN mes_num = 7 AND ventas_netas > 0 THEN ventas_netas ELSE 0 END) AS bruto_julio,
        SUM(CASE WHEN mes_num = 6 AND ventas_netas < 0 THEN ventas_netas ELSE 0 END) AS devoluciones_junio,
        SUM(CASE WHEN mes_num = 7 AND ventas_netas < 0 THEN ventas_netas ELSE 0 END) AS devoluciones_julio,
        COUNT(DISTINCT fecha)                                   AS dias_activos,
        COUNT(DISTINCT material_cod)                            AS skus,
        COUNT(DISTINCT categoria)                               AS categorias,
        MIN(fecha)                                               AS primera_venta,
        MAX(fecha)                                               AS ultima_venta,
        SUM(CASE WHEN ventas_netas < 0 THEN ventas_netas ELSE 0 END) AS devoluciones
    FROM fact_ventas
    WHERE marketing = 'MODERNO'
    GROUP BY 1, 2, 3, 4, 5
)
SELECT
    *,
    (ventas_julio / NULLIF(ventas_junio, 0) - 1) * 100            AS var_pct,
    ventas_total / NULLIF(dias_activos, 0)                        AS venta_promedio_dia,
    ventas_total / NULLIF(skus, 0)                                AS venta_promedio_sku
FROM base;

CREATE OR REPLACE VIEW vw_productos_moderno AS
WITH base AS (
    SELECT
        material_cod,
        material,
        categoria,
        marca,
        negocio,
        unidad_medida,
        peso,
        SUM(CASE WHEN mes_num = 6 THEN ventas_netas ELSE 0 END) AS ventas_junio,
        SUM(CASE WHEN mes_num = 7 THEN ventas_netas ELSE 0 END) AS ventas_julio,
        SUM(ventas_netas)                                       AS ventas_total,
        COUNT(DISTINCT cliente_cod)                             AS clientes,
        COUNT(DISTINCT fecha)                                   AS dias_con_venta
    FROM fact_ventas
    WHERE marketing = 'MODERNO'
    GROUP BY 1, 2, 3, 4, 5, 6, 7
)
SELECT
    *,
    (ventas_julio / NULLIF(ventas_junio, 0) - 1) * 100            AS var_pct,
    ventas_total / SUM(ventas_total) OVER () * 100                AS share_pct
FROM base;

CREATE OR REPLACE VIEW vw_categorias_moderno AS
WITH base AS (
    SELECT
        categoria,
        SUM(CASE WHEN mes_num = 6 THEN ventas_netas ELSE 0 END) AS ventas_junio,
        SUM(CASE WHEN mes_num = 7 THEN ventas_netas ELSE 0 END) AS ventas_julio,
        SUM(ventas_netas)                                       AS ventas_total,
        COUNT(DISTINCT material_cod)                            AS skus,
        COUNT(DISTINCT cliente_cod)                             AS clientes
    FROM fact_ventas
    WHERE marketing = 'MODERNO'
    GROUP BY 1
)
SELECT
    *,
    (ventas_julio / NULLIF(ventas_junio, 0) - 1) * 100            AS var_pct,
    ventas_total / SUM(ventas_total) OVER () * 100                AS share_pct
FROM base;

CREATE OR REPLACE VIEW vw_marcas_moderno AS
WITH base AS (
    SELECT
        marca_cod,
        marca,
        negocio,
        SUM(CASE WHEN mes_num = 6 THEN ventas_netas ELSE 0 END) AS ventas_junio,
        SUM(CASE WHEN mes_num = 7 THEN ventas_netas ELSE 0 END) AS ventas_julio,
        SUM(ventas_netas)                                       AS ventas_total,
        COUNT(DISTINCT material_cod)                            AS skus,
        COUNT(DISTINCT cliente_cod)                             AS clientes
    FROM fact_ventas
    WHERE marketing = 'MODERNO'
    GROUP BY 1, 2, 3
)
SELECT
    *,
    (ventas_julio / NULLIF(ventas_junio, 0) - 1) * 100            AS var_pct,
    ventas_total / SUM(ventas_total) OVER () * 100                AS share_pct
FROM base;

CREATE OR REPLACE VIEW vw_dias_semana_moderno AS
WITH calendario AS (
    SELECT
        dia_semana_num,
        dia_semana,
        COUNT(*)                                          AS dias_calendario,
        SUM(CASE WHEN NOT festivo THEN 1 ELSE 0 END)      AS dias_no_festivos,
        SUM(CASE WHEN NOT festivo AND dia_semana_num <= 5 THEN 1 ELSE 0 END) AS dias_habiles
    FROM dim_fecha
    GROUP BY 1, 2
),
ventas AS (
    SELECT
        dia_semana_num,
        SUM(ventas_netas)                                             AS ventas_total,
        SUM(CASE WHEN NOT festivo THEN ventas_netas ELSE 0 END)       AS ventas_no_festivo,
        SUM(CASE WHEN NOT festivo AND dia_semana_num <= 5 THEN ventas_netas ELSE 0 END) AS ventas_habiles,
        COUNT(DISTINCT fecha)                                         AS dias_con_registro
    FROM fact_ventas
    WHERE marketing = 'MODERNO'
    GROUP BY 1
)
SELECT
    c.dia_semana_num,
    c.dia_semana,
    c.dias_calendario,
    c.dias_no_festivos,
    c.dias_habiles,
    v.dias_con_registro,
    v.ventas_total,
    v.ventas_no_festivo,
    v.ventas_habiles,
    v.ventas_total / NULLIF(c.dias_calendario, 0)     AS promedio_calendario,
    v.ventas_no_festivo / NULLIF(c.dias_no_festivos, 0) AS promedio_no_festivo,
    v.ventas_habiles / NULLIF(c.dias_habiles, 0)      AS promedio_dia_habil,
    v.ventas_total / SUM(v.ventas_total) OVER () * 100 AS share_pct
FROM calendario c
JOIN ventas v USING (dia_semana_num)
ORDER BY c.dia_semana_num;

CREATE OR REPLACE VIEW vw_diario_moderno AS
SELECT
    fecha,
    mes_nombre,
    dia_mes,
    dia_semana_num,
    dia_semana,
    festivo,
    festivo_nombre,
    SUM(ventas_netas)               AS ventas_netas,
    COUNT(*)                        AS filas,
    COUNT(DISTINCT cliente_cod)     AS clientes,
    COUNT(DISTINCT material_cod)    AS skus
FROM fact_ventas
WHERE marketing = 'MODERNO'
GROUP BY ALL
ORDER BY fecha;

CREATE OR REPLACE VIEW vw_cliente_material_moderno AS
SELECT
    cliente_cod,
    cliente,
    nombre_comercial,
    material_cod,
    material,
    categoria,
    SUM(ventas_netas)   AS ventas_netas,
    COUNT(DISTINCT fecha) AS dias_con_venta
FROM fact_ventas
WHERE marketing = 'MODERNO'
GROUP BY ALL;

CREATE OR REPLACE VIEW vw_cadena_categoria_moderno AS
SELECT
    nombre_comercial,
    categoria,
    SUM(ventas_netas) AS ventas_netas
FROM fact_ventas
WHERE marketing = 'MODERNO'
GROUP BY ALL;

CREATE OR REPLACE VIEW vw_dia_categoria_moderno AS
SELECT
    dia_semana_num,
    dia_semana,
    categoria,
    SUM(ventas_netas) AS ventas_netas
FROM fact_ventas
WHERE marketing = 'MODERNO' AND NOT festivo
GROUP BY ALL;
