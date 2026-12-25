"""
02_modelo_sql.py
================
Construye la base DuckDB de la demo sintética, ejecuta los scripts SQL y
exporta las vistas a CSV. Todas las rutas son relativas al proyecto, para que
funcione igual en Windows, macOS o Linux.

Uso:
  python python/02_modelo_sql.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)  # DuckDB resuelve las rutas del SQL relativas al proyecto
DB = ROOT / "data" / "demo" / "ventas_demo.duckdb"
CURATED = ROOT / "data" / "curated"
LOGS = ROOT / "logs"
SQL = ROOT / "sql"
CONTROL = ROOT / "data" / "raw" / "control_sintetico.json"
for d in (DB.parent, CURATED, LOGS):
    d.mkdir(parents=True, exist_ok=True)

LOG: list[str] = []
EXPORTAR = [
    ("dim_fecha", "SELECT * FROM dim_fecha ORDER BY fecha"),
    ("dim_material", "SELECT * FROM dim_material ORDER BY material_cod"),
    ("dim_cliente", "SELECT * FROM dim_cliente ORDER BY cliente_cod"),
    ("dim_canal", "SELECT * FROM dim_canal ORDER BY canal_cod"),
    ("dim_marketing", "SELECT * FROM dim_marketing ORDER BY marketing_cod"),
    ("vw_ventas_agrupadas", "SELECT * FROM vw_ventas_agrupadas"),
    ("vw_ventas_canal_moderno", "SELECT * FROM vw_ventas_canal_moderno"),
    ("vw_ventas_canal_moderno_detalle", "SELECT * FROM vw_ventas_canal_moderno_detalle"),
    ("vw_kpi_general", "SELECT * FROM vw_kpi_general"),
    ("vw_marketing_resumen", "SELECT * FROM vw_marketing_resumen ORDER BY ventas_total DESC"),
    ("vw_cadenas_moderno", "SELECT * FROM vw_cadenas_moderno ORDER BY ventas_total DESC"),
    ("vw_clientes_moderno", "SELECT * FROM vw_clientes_moderno ORDER BY ventas_total DESC"),
    ("vw_productos_moderno", "SELECT * FROM vw_productos_moderno ORDER BY ventas_total DESC"),
    ("vw_categorias_moderno", "SELECT * FROM vw_categorias_moderno ORDER BY ventas_total DESC"),
    ("vw_marcas_moderno", "SELECT * FROM vw_marcas_moderno ORDER BY ventas_total DESC"),
    ("vw_dias_semana_moderno", "SELECT * FROM vw_dias_semana_moderno ORDER BY dia_semana_num"),
    ("vw_diario_moderno", "SELECT * FROM vw_diario_moderno ORDER BY fecha"),
    ("vw_cliente_material_moderno", "SELECT * FROM vw_cliente_material_moderno"),
    ("vw_cadena_categoria_moderno", "SELECT * FROM vw_cadena_categoria_moderno"),
    ("vw_dia_categoria_moderno", "SELECT * FROM vw_dia_categoria_moderno"),
]


def log(msg: str = "") -> None:
    print(msg)
    LOG.append(msg)


def main() -> None:
    log("=" * 78)
    log("MODELO SQL — DEMO SINTÉTICA")
    log("=" * 78)
    control = json.loads(CONTROL.read_text(encoding="utf-8"))
    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))

    log("\n[1] Ejecutando scripts SQL")
    for archivo in ["01_consolidacion.sql", "02_vista_agrupada.sql",
                    "03_vista_canal_moderno.sql", "04_kpis_y_analisis.sql"]:
        log(f"  -> {archivo}")
        con.execute((SQL / archivo).read_text(encoding="utf-8"))

    log("\n[2] Validaciones de cuadre")
    filas_fact, total_fact = con.execute("SELECT COUNT(*), SUM(ventas_netas) FROM fact_ventas").fetchone()
    filas_agr, total_agr = con.execute("SELECT COUNT(*), SUM(ventas_netas) FROM vw_ventas_agrupadas").fetchone()
    filas_mod, total_mod = con.execute("SELECT COUNT(*), SUM(ventas_netas) FROM vw_ventas_canal_moderno").fetchone()
    log(f"  fact_ventas:                 {filas_fact:>9,} filas | {total_fact:>20,.2f} COP")
    log(f"  vw_ventas_agrupadas:         {filas_agr:>9,} filas | {total_agr:>20,.2f} COP")
    log(f"  vw_ventas_canal_moderno:     {filas_mod:>9,} filas | {total_mod:>20,.2f} COP")
    log(f"  Diferencia consolidado:      {total_agr - total_fact:,.2f}")
    log(f"  Participación Canal Moderno: {total_mod / total_fact * 100:.2f}%")

    assert filas_fact == control["filas_total"], "Filas del hecho inconsistentes"
    assert abs(total_fact - control["ventas_total"]) < 0.05, "Total del hecho no cuadra"
    assert abs(total_agr - total_fact) < 0.01, "La vista agrupada no cuadra"
    assert abs(total_mod - control["moderno"]["moderno_neto"]) < 0.05, "Total Moderno no cuadra"
    assert con.execute("SELECT COUNT(DISTINCT cliente_cod) FROM fact_ventas WHERE marketing = 'MODERNO'").fetchone()[0] == 286
    assert con.execute("SELECT COUNT(DISTINCT material_cod) FROM fact_ventas WHERE marketing = 'MODERNO'").fetchone()[0] == 135
    assert con.execute("SELECT COUNT(DISTINCT nombre_comercial) FROM fact_ventas WHERE marketing = 'MODERNO'").fetchone()[0] == 11

    log("\n[3] Exportando vistas para análisis / Excel")
    for nombre, consulta in EXPORTAR:
        df = con.execute(consulta).df()
        df.to_csv(CURATED / f"{nombre}.csv", index=False, encoding="utf-8-sig")
        log(f"  {nombre:<36} {len(df):>9,} filas")

    log("\n[4] KPIs generales")
    kpi = con.execute("SELECT * FROM vw_kpi_general").df().iloc[0]
    for k, v in kpi.items():
        if isinstance(v, (int, float)):
            log(f"  {k:<30} {v:>20,.2f}")
        else:
            log(f"  {k:<30} {v}")
    con.close()
    log(f"\nBase creada: {DB.relative_to(ROOT)}")
    log("RESULTADO: MODELO SQL OK")
    log("=" * 78)
    (LOGS / "validacion_sql.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        log(f"\nERROR DE VALIDACIÓN: {exc}")
        (LOGS / "validacion_sql.txt").write_text("\n".join(LOG), encoding="utf-8")
        sys.exit(1)
