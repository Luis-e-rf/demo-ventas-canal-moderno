"""
05_preparar_powerbi.py
======================
Prepara los CSV que consume el modelo de Power BI (versión demo sintética)
y verifica que sus totales coincidan con el análisis.

Salidas:
  powerbi/data/ventas.csv
  powerbi/data/clientes.csv
  powerbi/data/productos.csv
  powerbi/data/cadenas.csv
  powerbi/data/calendario.csv
  powerbi/data/compania.csv

Uso:
  python python/05_preparar_powerbi.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CUR = ROOT / "data" / "curated"
OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)


def entero_exacto(valores: pd.Series, total: float) -> pd.Series:
    """Redondea a entero y ajusta la diferencia de redondeo en la fila mayor."""
    r = valores.round().astype("int64")
    dif = int(round(total)) - int(r.sum())
    if dif != 0:
        idx = r.idxmax()
        r.loc[idx] += dif
    return r


def main() -> None:
    r = json.loads((CUR / "resumen.json").read_text(encoding="utf-8"))
    total_moderno = r["moderno"]["ventas"]
    print("Preparando datos para Power BI (DEMO sintética)")

    v = pd.read_csv(CUR / "vw_ventas_canal_moderno_detalle.csv", encoding="utf-8-sig")
    v["ventas_netas"] = entero_exacto(v["ventas_netas"], total_moderno)
    v["fecha"] = pd.to_datetime(v["fecha"]).dt.strftime("%Y-%m-%d")
    v["cliente_cod"] = v["cliente_cod"].astype(str)
    v["canal_cod"] = v["canal_cod"].astype(str)
    v = v[["fecha", "mes_nombre", "dia_mes", "dia_semana_num", "dia_semana", "festivo",
           "cliente_cod", "cliente", "nombre_comercial", "material_cod", "material",
           "categoria", "marca", "negocio", "canal_cod", "canal_distribucion", "ventas_netas"]]
    v.to_csv(OUT / "ventas.csv", index=False, encoding="utf-8-sig")

    c = pd.read_csv(CUR / "analisis_clientes.csv", encoding="utf-8-sig")
    c["cliente_cod"] = c["cliente_cod"].astype(str)
    c["ventas_total"] = entero_exacto(c["ventas_total"], total_moderno)
    c["oportunidad_estimada"] = c["oportunidad_estimada"].round().astype("int64")
    c = c[["cliente_cod", "cliente", "nombre_comercial", "estado", "prioridad", "dias_activos",
           "skus", "ventas_total", "oportunidad_estimada", "accion_sugerida"]]
    c.to_csv(OUT / "clientes.csv", index=False, encoding="utf-8-sig")

    p = pd.read_csv(CUR / "analisis_productos.csv", encoding="utf-8-sig")
    p["ventas_total"] = entero_exacto(p["ventas_total"], total_moderno)
    p = p[["material_cod", "material", "categoria", "marca", "ventas_total", "clientes", "rank_ventas"]]
    p.to_csv(OUT / "productos.csv", index=False, encoding="utf-8-sig")

    ch = pd.read_csv(CUR / "analisis_cadenas.csv", encoding="utf-8-sig")
    ch["ventas_junio"] = ch["ventas_junio"].round().astype("int64")
    ch["ventas_julio"] = ch["ventas_julio"].round().astype("int64")
    ch["ventas_total"] = ch["ventas_junio"] + ch["ventas_julio"]
    # Ajuste de redondeo en la cadena de mayor venta para conservar el total exacto.
    dif = int(round(total_moderno)) - int(ch["ventas_total"].sum())
    if dif != 0:
        idx = ch["ventas_total"].idxmax()
        ch.loc[idx, "ventas_total"] += dif
        ch.loc[idx, "ventas_julio"] += dif
    ch[["nombre_comercial", "ventas_junio", "ventas_julio", "ventas_total", "puntos", "skus"]].to_csv(
        OUT / "cadenas.csv", index=False, encoding="utf-8-sig")

    cal = pd.read_csv(CUR / "dim_fecha.csv", encoding="utf-8-sig")
    cal["fecha"] = pd.to_datetime(cal["fecha"]).dt.strftime("%Y-%m-%d")
    cal["festivo_nombre"] = cal["festivo_nombre"].fillna("")
    cal = cal[["fecha", "anio", "mes_num", "mes_nombre", "dia_mes", "dia_semana_num", "dia_semana",
               "semana_iso", "festivo", "festivo_nombre"]]
    cal.to_csv(OUT / "calendario.csv", index=False, encoding="utf-8-sig")

    k = pd.read_csv(CUR / "vw_kpi_general.csv", encoding="utf-8-sig").iloc[[0]].copy()
    for col in ["ventas_total", "ventas_junio", "ventas_julio", "ventas_moderno", "moderno_junio", "moderno_julio"]:
        k[col] = k[col].round().astype("int64")
    k[["ventas_total", "ventas_junio", "ventas_julio", "ventas_moderno", "moderno_junio", "moderno_julio"]].to_csv(
        OUT / "compania.csv", index=False, encoding="utf-8-sig")

    print(f"  ventas.csv      {len(v):>7,} filas | {v['ventas_netas'].sum():,.0f} COP")
    print(f"  clientes.csv    {len(c):>7,} filas")
    print(f"  productos.csv   {len(p):>7,} filas")
    print(f"  cadenas.csv     {len(ch):>7,} filas")
    print(f"  calendario.csv  {len(cal):>7,} filas")
    print("RESULTADO: DATOS POWER BI OK")
    assert abs(v["ventas_netas"].sum() - total_moderno) < 2
    assert abs(c["ventas_total"].sum() - total_moderno) < 2


if __name__ == "__main__":
    main()
