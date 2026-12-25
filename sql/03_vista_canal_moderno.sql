-- ============================================================================
-- 03_vista_canal_moderno.sql
-- Ejercicio 1.3 - Filtrar la vista anterior unicamente al CANAL MODERNO.
-- Definicion: Marketing = 'MODERNO' (T02), validada contra la composicion de
-- clientes: 13 cadenas ficticias, 277 puntos y 135 SKUs en el dataset demo.
-- ============================================================================

CREATE OR REPLACE VIEW vw_ventas_canal_moderno AS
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
WHERE marketing = 'MODERNO'
GROUP BY ALL;

-- Detalle a nivel de fecha: soporte del tablero y del analisis de dias.
CREATE OR REPLACE VIEW vw_ventas_canal_moderno_detalle AS
SELECT
    fecha,
    mes_nombre,
    dia_mes,
    dia_semana_num,
    dia_semana,
    festivo,
    cliente_cod,
    cliente,
    nombre_comercial,
    material_cod,
    material,
    categoria,
    marca,
    negocio,
    canal_cod,
    canal_distribucion,
    ventas_netas
FROM fact_ventas
WHERE marketing = 'MODERNO';
