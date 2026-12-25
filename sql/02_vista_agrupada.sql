-- ============================================================================
-- 02_vista_agrupada.sql
-- Ejercicio 1.2 - Vista agrupada por: dia del mes, material, cliente,
-- canal de distribucion y ventas netas.
-- ============================================================================

CREATE OR REPLACE VIEW vw_ventas_agrupadas AS
SELECT
    dia_mes,
    material_cod,
    material,
    cliente_cod,
    cliente,
    canal_cod,
    canal_distribucion,
    SUM(ventas_netas) AS ventas_netas
FROM fact_ventas
GROUP BY ALL;

-- Variante enriquecida para analisis (incluye mes y atributos de negocio).
CREATE OR REPLACE VIEW vw_ventas_agrupadas_detalle AS
SELECT
    mes_nombre,
    dia_mes,
    material_cod,
    material,
    categoria,
    marca,
    cliente_cod,
    cliente,
    nombre_comercial,
    canal_cod,
    canal_distribucion,
    marketing,
    SUM(ventas_netas) AS ventas_netas
FROM fact_ventas
GROUP BY ALL;
