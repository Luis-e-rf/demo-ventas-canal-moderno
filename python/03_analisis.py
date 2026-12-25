"""
03_analisis.py
==============
DEMO SINTÉTICA — misma lógica de análisis que el proyecto original.
Calcula los hallazgos del Canal Moderno a partir de las vistas SQL y deja
tablas listas para Excel, Power BI y el documento de conclusiones.

Salidas en data/curated/:
  analisis_cadenas.csv
  analisis_clientes.csv
  analisis_productos.csv
  analisis_categorias.csv
  analisis_marcas.csv
  analisis_dias.csv
  analisis_diario.csv
  resumen.json

Uso:
  python python/03_analisis.py
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "demo" / "ventas_demo.duckdb"
CURATED = ROOT / "data" / "curated"
LOGS = ROOT / "logs"

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 50)

LOG: list[str] = []


def log(msg: str = "") -> None:
    print(msg)
    LOG.append(msg)


def num(x):
    """Convierte tipos numpy a tipos JSON."""
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if np.isnan(x) else float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def cargar() -> dict[str, pd.DataFrame]:
    con = duckdb.connect(str(DB), read_only=True)
    datos = {
        "kpi": con.execute("SELECT * FROM vw_kpi_general").df(),
        "marketing": con.execute("SELECT * FROM vw_marketing_resumen").df(),
        "cadenas": con.execute("SELECT * FROM vw_cadenas_moderno").df(),
        "clientes": con.execute("SELECT * FROM vw_clientes_moderno").df(),
        "productos": con.execute("SELECT * FROM vw_productos_moderno").df(),
        "categorias": con.execute("SELECT * FROM vw_categorias_moderno").df(),
        "marcas": con.execute("SELECT * FROM vw_marcas_moderno").df(),
        "dias": con.execute("SELECT * FROM vw_dias_semana_moderno").df(),
        "diario": con.execute("SELECT * FROM vw_diario_moderno").df(),
    }
    # Serie diaria excluyendo Cadena Demo 02 (para separar el efecto calendario de pedidos).
    datos["diario_ex"] = con.execute(
        """
        SELECT fecha,
               dia_semana_num,
               dia_semana,
               SUM(CASE WHEN nombre_comercial NOT LIKE 'CADENA DEMO 02%' THEN ventas_netas ELSE 0 END) AS ventas_ex_c2
        FROM fact_ventas
        WHERE marketing = 'MODERNO'
        GROUP BY ALL
        ORDER BY fecha
        """
    ).df()
    # Día de semana excluyendo Cadena Demo 02.
    datos["dias_ex"] = con.execute(
        """
        SELECT dia_semana_num, dia_semana,
               SUM(CASE WHEN nombre_comercial NOT LIKE 'CADENA DEMO 02%' THEN ventas_netas ELSE 0 END) AS ventas_ex_c2
        FROM fact_ventas
        WHERE marketing = 'MODERNO' AND NOT festivo
        GROUP BY ALL
        """
    ).df()
    # Devoluciones por cadena.
    datos["devoluciones"] = con.execute(
        """
        SELECT nombre_comercial,
               SUM(CASE WHEN ventas_netas > 0 THEN ventas_netas ELSE 0 END) AS bruto,
               SUM(CASE WHEN ventas_netas < 0 THEN ventas_netas ELSE 0 END) AS devoluciones,
               SUM(ventas_netas) AS neto
        FROM fact_ventas
        WHERE marketing = 'MODERNO'
        GROUP BY 1
        """
    ).df()
    con.close()
    return datos


def enriquecer_cadenas(cad: pd.DataFrame, cli: pd.DataFrame) -> pd.DataFrame:
    cad = cad.copy().sort_values("ventas_total", ascending=False).reset_index(drop=True)
    cad["rank_ventas"] = cad.index + 1
    cad["rank_var"] = cad["var_pct"].rank(ascending=False, method="min").astype(int)
    cad["crecimiento_abs"] = cad["ventas_julio"] - cad["ventas_junio"]
    cad["gap_recuperacion"] = (cad["ventas_junio"] - cad["ventas_julio"]).clip(lower=0)

    # Métricas promedio por punto, calculadas sobre clientes con facturación
    # (no sobre códigos históricos ni solo devoluciones).
    activos = cli[cli["estado"].isin(["Activo", "Nuevo"])]
    prom = (
        activos.groupby("nombre_comercial")
        .agg(
            dias_promedio_cliente=("dias_activos", "mean"),
            skus_promedio_cliente=("skus", "mean"),
            ticket_promedio_cliente=("ventas_total", "mean"),
            puntos_con_facturacion=("cliente_cod", "size"),
        )
        .reset_index()
    )
    cad = cad.merge(prom, on="nombre_comercial", how="left").fillna(
        {"dias_promedio_cliente": 0, "skus_promedio_cliente": 0,
         "ticket_promedio_cliente": 0, "puntos_con_facturacion": 0}
    )
    cad["share_acumulado"] = cad["ventas_total"].cumsum() / cad["ventas_total"].sum() * 100
    cad["hhi_aporte"] = cad["share_pct"] ** 2

    mediana = cad["ventas_total"].median()
    cad["cuadrante"] = np.select(
        [
            (cad["ventas_total"] >= mediana) & (cad["var_pct"] >= 0),
            (cad["ventas_total"] >= mediana) & (cad["var_pct"] < 0),
            (cad["ventas_total"] < mediana) & (cad["var_pct"] >= 0),
        ],
        ["Proteger", "Recuperar", "Desarrollar"],
        default="Revisar",
    )
    cad["accion"] = cad["cuadrante"].map(
        {
            "Proteger": "Defender participación y asegurar abasto",
            "Recuperar": "Plan de recuperación comercial (60 días)",
            "Desarrollar": "Escalar surtido y frecuencia",
            "Revisar": "Validar continuidad / rentabilidad",
        }
    )
    return cad


def enriquecer_clientes(cli: pd.DataFrame) -> pd.DataFrame:
    cli = cli.copy()
    # Un cliente se considera perdido/nuevo por actividad de facturación (bruto),
    # no por venta neta: un mes con solo devoluciones no equivale a un cliente nuevo.
    cli["estado"] = np.select(
        [
            (cli["bruto_junio"] > 0) & (cli["bruto_julio"] == 0),
            (cli["bruto_junio"] == 0) & (cli["bruto_julio"] > 0),
            (cli["bruto_junio"] == 0) & (cli["bruto_julio"] == 0),
        ],
        ["Perdido", "Nuevo", "Solo devoluciones"],
        default="Activo",
    )
    cli["recuperacion"] = (cli["ventas_junio"] - cli["ventas_julio"]).clip(lower=0)
    cli["var_bruto_pct"] = np.where(
        cli["bruto_junio"] > 0, (cli["bruto_julio"] / cli["bruto_junio"] - 1) * 100, np.nan
    )
    cli["tasa_devolucion_pct"] = np.where(
        (cli["bruto_junio"] + cli["bruto_julio"]) > 0,
        -cli["devoluciones"] / (cli["bruto_junio"] + cli["bruto_julio"]) * 100,
        np.nan,
    )
    cli["alerta_devoluciones"] = cli["tasa_devolucion_pct"] > 10

    # Benchmark: mediana de días activos y SKUs de la misma cadena.
    med = (
        cli.groupby("nombre_comercial")
        .agg(med_dias_cadena=("dias_activos", "median"), med_skus_cadena=("skus", "median"))
        .reset_index()
    )
    cli = cli.merge(med, on="nombre_comercial", how="left")
    cli["gap_dias"] = (cli["med_dias_cadena"] - cli["dias_activos"]).clip(lower=0)
    cli["gap_skus"] = (cli["med_skus_cadena"] - cli["skus"]).clip(lower=0)

    # Brechas en COP, acotadas a 1 vez la venta actual para evitar proyecciones absurdas.
    techo = cli["ventas_total"].clip(lower=0)
    cli["brecha_cobertura"] = np.minimum(cli["gap_dias"] * cli["venta_promedio_dia"], techo)
    cli["brecha_surtido"] = np.minimum(cli["gap_skus"] * cli["venta_promedio_sku"], techo)
    cli[["brecha_cobertura", "brecha_surtido"]] = cli[["brecha_cobertura", "brecha_surtido"]].fillna(0)

    cli["oportunidad_estimada"] = np.where(
        cli["estado"] == "Activo",
        cli["recuperacion"] + cli["brecha_cobertura"] + cli["brecha_surtido"],
        np.where(cli["estado"] == "Perdido", cli["bruto_junio"], cli["bruto_julio"]),
    )
    activos = cli["estado"] == "Activo"
    max_op = cli.loc[activos, "oportunidad_estimada"].max()
    cli["indice_oportunidad"] = np.where(
        activos, cli["oportunidad_estimada"] / max_op * 100 if max_op else 0, np.nan
    )

    activos_idx = cli[cli["estado"] == "Activo"].sort_values(
        "oportunidad_estimada", ascending=False
    ).index
    orden = {idx: i + 1 for i, idx in enumerate(activos_idx)}
    cli["rank_oportunidad"] = cli.index.map(orden)
    cli["prioridad"] = np.select(
        [
            cli["estado"] == "Perdido",
            cli["estado"] == "Nuevo",
            cli["estado"] == "Solo devoluciones",
            (cli["estado"] == "Activo") & (cli["rank_oportunidad"] <= 10) & (cli["ventas_total"] >= 20e6),
            (cli["estado"] == "Activo") & (cli["rank_oportunidad"] <= 25),
        ],
        ["Reactivar", "Desarrollar", "Depurar", "Alta", "Media"],
        default="Baja",
    )

    def accion(row):
        if row["estado"] == "Perdido":
            return "Contactar, validar continuidad y recuperar pedido"
        if row["estado"] == "Nuevo":
            return "Plan de surtido y frecuencia para consolidar"
        if row["estado"] == "Solo devoluciones":
            return "Depurar maestro: validar si el punto sigue activo"
        if row["recuperacion"] >= 20e6:
            return "Plan de recuperación comercial"
        if row["brecha_cobertura"] >= 20e6:
            return "Aumentar frecuencia de pedido"
        if row["brecha_surtido"] >= 20e6:
            return "Ampliar surtido"
        return "Monitorear"

    cli["accion_sugerida"] = cli.apply(accion, axis=1)
    cli["participacion_canal_pct"] = cli["ventas_total"] / cli["ventas_total"].sum() * 100
    return cli.sort_values(
        ["estado", "oportunidad_estimada"], ascending=[True, False]
    ).reset_index(drop=True)


def enriquecer_productos(pr: pd.DataFrame) -> pd.DataFrame:
    pr = pr.copy().sort_values("ventas_total", ascending=False).reset_index(drop=True)
    pr["rank_ventas"] = pr.index + 1
    pr["share_acumulado"] = pr["ventas_total"].cumsum() / pr["ventas_total"].sum() * 100
    pr["pareto_80"] = pr["share_acumulado"] <= 80
    mediana = pr["ventas_total"].median()
    pr["cuadrante"] = np.select(
        [
            (pr["ventas_total"] >= mediana) & (pr["var_pct"] >= 0),
            (pr["ventas_total"] >= mediana) & (pr["var_pct"] < 0),
            (pr["ventas_total"] < mediana) & (pr["var_pct"] >= 0),
        ],
        ["Estrella", "Maduro", "Crecimiento"],
        default="Rezagado",
    )
    pr["accion"] = pr["cuadrante"].map(
        {
            "Estrella": "Proteger abasto y visibilidad",
            "Maduro": "Sostener y optimizar mix/precio",
            "Crecimiento": "Escalar en más cadenas",
            "Rezagado": "Revisar precio, surtido o descontinuar",
        }
    )
    pr["var_abs"] = pr["ventas_julio"] - pr["ventas_junio"]
    return pr


def enriquecer_dias(dias: pd.DataFrame, dias_ex: pd.DataFrame) -> pd.DataFrame:
    d = dias.copy().merge(dias_ex, on=["dia_semana_num", "dia_semana"], how="left")
    d["promedio_ex_c2"] = d["ventas_ex_c2"] / d["dias_no_festivos"]
    d["share_ex_c2_pct"] = d["ventas_ex_c2"] / d["ventas_ex_c2"].sum() * 100
    d["indice_vs_promedio"] = d["promedio_no_festivo"] / d["promedio_no_festivo"].mean() * 100
    d["ranking"] = d["ventas_total"].rank(ascending=False, method="min").astype(int)
    return d


def main() -> None:
    log("=" * 78)
    log("ANÁLISIS — CANAL MODERNO")
    log("=" * 78)

    datos = cargar()
    kpi = datos["kpi"].iloc[0]

    clientes = enriquecer_clientes(datos["clientes"])
    cadenas = enriquecer_cadenas(datos["cadenas"], clientes)
    productos = enriquecer_productos(datos["productos"])
    categorias = datos["categorias"].copy().sort_values("ventas_total", ascending=False)
    categorias["share_acumulado"] = categorias["ventas_total"].cumsum() / categorias["ventas_total"].sum() * 100
    marcas = datos["marcas"].copy().sort_values("ventas_total", ascending=False)
    dias = enriquecer_dias(datos["dias"], datos["dias_ex"])

    diario = datos["diario"].copy()
    diario["fecha"] = pd.to_datetime(diario["fecha"])
    diario = diario.merge(datos["diario_ex"][["fecha", "ventas_ex_c2"]], on="fecha", how="left")
    diario["media_movil_7d"] = diario["ventas_netas"].rolling(7, min_periods=1).mean()
    diario["ventas_ex_c2"] = diario["ventas_ex_c2"].fillna(0)

    dev = datos["devoluciones"].copy()
    dev["tasa_devolucion_pct"] = -dev["devoluciones"] / dev["bruto"].replace(0, np.nan) * 100
    dev = dev.sort_values("devoluciones").reset_index(drop=True)

    # --- Métricas de concentración y Pareto --------------------------------
    top1 = cadenas["share_pct"].iloc[0]
    top2 = cadenas["share_pct"].iloc[:2].sum()
    top3 = cadenas["share_pct"].iloc[:3].sum()
    top5 = cadenas["share_pct"].iloc[:5].sum()
    hhi = (cadenas["share_pct"] ** 2).sum()
    skus_80 = int((productos["share_acumulado"] <= 80).sum() + 1)
    top10_sku_share = productos["share_pct"].iloc[:10].sum()

    # --- Churn ------------------------------------------------------------
    churn = (
        clientes.groupby("estado")
        .agg(
            clientes=("cliente_cod", "size"),
            ventas=("ventas_total", "sum"),
            bruto_junio=("bruto_junio", "sum"),
            bruto_julio=("bruto_julio", "sum"),
        )
        .reindex(["Activo", "Nuevo", "Perdido", "Solo devoluciones"])
        .fillna(0)
    )

    # --- Comparativo semanal (efecto calendario) -------------------------
    semanal = (
        diario.groupby(pd.Grouper(key="fecha", freq="W-MON", label="left", closed="left"))
        .agg(ventas=("ventas_netas", "sum"), dias=("fecha", "nunique"))
        .reset_index()
    )
    semanal["promedio_dia"] = semanal["ventas"] / semanal["dias"]

    # --- Top oportunidades ------------------------------------------------
    activos = clientes[(clientes["estado"] == "Activo") & (clientes["ventas_total"] >= 20e6)]
    top_op = activos.sort_values("oportunidad_estimada", ascending=False).head(15)
    perdidos = clientes[clientes["estado"] == "Perdido"].sort_values("bruto_junio", ascending=False)
    nuevos = clientes[clientes["estado"] == "Nuevo"].sort_values("bruto_julio", ascending=False)

    # --- Hallazgos calculados --------------------------------------------
    def cadena(nombre: str) -> pd.Series:
        return cadenas[cadenas["nombre_comercial"].str.startswith(nombre)].iloc[0]

    c3 = cadena("CADENA DEMO 03")
    c5 = cadena("CADENA DEMO 05")
    c2 = cadena("CADENA DEMO 02")
    c1 = cadena("CADENA DEMO 01")
    resto_jun = kpi["moderno_junio"] - c3["ventas_junio"] - c5["ventas_junio"]
    resto_jul = kpi["moderno_julio"] - c3["ventas_julio"] - c5["ventas_julio"]
    resto_var = (resto_jul / resto_jun - 1) * 100

    masc_cats = ["PERROS", "GATOS", "ARENA SANITARIA GATOS"]
    masc = categorias[categorias["categoria"].isin(masc_cats)]
    masc_total = masc["ventas_total"].sum()
    masc_jun = masc["ventas_junio"].sum()
    masc_jul = masc["ventas_julio"].sum()
    masc_var = (masc_jul / masc_jun - 1) * 100
    humano_total = kpi["ventas_moderno"] - masc_total
    humano_var = (
        (kpi["moderno_julio"] - masc_jul) / (kpi["moderno_junio"] - masc_jun) - 1
    ) * 100

    lider = productos.sort_values("ventas_total", ascending=False).iloc[0]
    atun = categorias[categorias["categoria"] == "ATUNES"].iloc[0]
    atun_delta = atun["ventas_julio"] - atun["ventas_junio"]

    viernes = dias[dias["dia_semana"] == "Viernes"].iloc[0]
    martes = dias[dias["dia_semana"] == "Martes"].iloc[0]
    miercoles = dias[dias["dia_semana"] == "Miércoles"].iloc[0]
    viernes_c2 = viernes["ventas_total"] - viernes["ventas_ex_c2"]
    total_ex_c2 = kpi["ventas_moderno"] - c2["ventas_total"]

    dev_tasa = dev[dev["bruto"] > 10e6].sort_values("tasa_devolucion_pct", ascending=False)
    dev_abs = dev.sort_values("devoluciones")

    dormidos = clientes[clientes["estado"] == "Solo devoluciones"]
    dormidos_por_cadena = dormidos.groupby("nombre_comercial").size().sort_values(ascending=False)

    hallazgos = {
        "resto_sin_c3_c5": {
            "junio": num(resto_jun),
            "julio": num(resto_jul),
            "var_pct": num(resto_var),
        },
        "mascotas": {
            "ventas": num(masc_total),
            "share_pct": num(masc_total / kpi["ventas_moderno"] * 100),
            "var_pct": num(masc_var),
            "delta": num(masc_jul - masc_jun),
        },
        "alimento_humano": {
            "ventas": num(humano_total),
            "share_pct": num(humano_total / kpi["ventas_moderno"] * 100),
            "var_pct": num(humano_var),
        },
        "producto_lider": {
            "ventas": num(lider["ventas_total"]),
            "share_pct": num(lider["share_pct"]),
            "var_pct": num(lider["var_pct"]),
        },
        "atunes": {
            "ventas": num(atun["ventas_total"]),
            "var_pct": num(atun["var_pct"]),
            "delta": num(atun_delta),
        },
        "viernes": {
            "share_pct": num(viernes["share_pct"]),
            "promedio": num(viernes["promedio_no_festivo"]),
            "c2_ventas": num(viernes_c2),
            "c2_share_pct": num(viernes_c2 / viernes["ventas_total"] * 100),
            "ex_share_pct": num(viernes["ventas_ex_c2"] / total_ex_c2 * 100),
        },
        "martes_ex_share_pct": num(martes["ventas_ex_c2"] / total_ex_c2 * 100),
        "miercoles_ex_share_pct": num(miercoles["ventas_ex_c2"] / total_ex_c2 * 100),
        "devoluciones": {
            "mayor_absoluta_cadena": dev_abs.iloc[0]["nombre_comercial"],
            "mayor_absoluta_cop": num(dev_abs.iloc[0]["devoluciones"]),
            "mayor_tasa_cadena": dev_tasa.iloc[0]["nombre_comercial"],
            "mayor_tasa_pct": num(dev_tasa.iloc[0]["tasa_devolucion_pct"]),
            "c3_tasa_pct": num(
                dev[dev["nombre_comercial"].str.startswith("CADENA DEMO 03")].iloc[0]["tasa_devolucion_pct"]
            ),
        },
        "dormidos": {
            "clientes": int(len(dormidos)),
            "devoluciones": num(dormidos["devoluciones"].sum()),
            "por_cadena": {k: int(v) for k, v in dormidos_por_cadena.head(5).items()},
        },
        "crecimiento_absoluto": {
            "c2": num(c2["crecimiento_abs"]),
            "c1": num(c1["crecimiento_abs"]),
            "c3": num(c3["crecimiento_abs"]),
            "c5": num(c5["crecimiento_abs"]),
        },
    }

    # --- Resumen JSON -----------------------------------------------------
    resumen = {
        "periodo": {
            "desde": "2024-06-01",
            "hasta": "2024-07-31",
            "dias": int(kpi["dias"]),
        },
        "total_compania": {
            "ventas": num(kpi["ventas_total"]),
            "junio": num(kpi["ventas_junio"]),
            "julio": num(kpi["ventas_julio"]),
            "var_pct": num(kpi["var_total_pct"]),
            "clientes": num(kpi["clientes"]),
            "skus": num(kpi["skus"]),
        },
        "moderno": {
            "ventas": num(kpi["ventas_moderno"]),
            "junio": num(kpi["moderno_junio"]),
            "julio": num(kpi["moderno_julio"]),
            "var_pct": num(kpi["var_moderno_pct"]),
            "share_pct": num(kpi["share_moderno_pct"]),
            "clientes": num(kpi["clientes_moderno"]),
            "skus": num(kpi["skus_moderno"]),
            "venta_promedio_cliente_dia": num(kpi["venta_promedio_cliente_dia"]),
        },
        "concentracion": {
            "top1_pct": num(top1),
            "top2_pct": num(top2),
            "top3_pct": num(top3),
            "top5_pct": num(top5),
            "hhi": num(hhi),
            "skus_para_80_pct": skus_80,
            "top10_sku_share_pct": num(top10_sku_share),
        },
        "churn": {
            "activos": int(churn.loc["Activo", "clientes"]),
            "nuevos": int(churn.loc["Nuevo", "clientes"]),
            "perdidos": int(churn.loc["Perdido", "clientes"]),
            "solo_devoluciones": int(churn.loc["Solo devoluciones", "clientes"]),
            "con_facturacion": int(churn.loc["Activo", "clientes"] + churn.loc["Nuevo", "clientes"]),
            "ventas_perdidas": num(perdidos["bruto_junio"].sum()),
            "ventas_nuevas": num(nuevos["bruto_julio"].sum()),
            "devoluciones_inactivos": num(churn.loc["Solo devoluciones", "ventas"]),
        },
        "devoluciones": {
            "bruto": num(dev["bruto"].sum()),
            "devoluciones": num(dev["devoluciones"].sum()),
            "neto": num(dev["neto"].sum()),
            "tasa_pct": num(-dev["devoluciones"].sum() / dev["bruto"].sum() * 100),
            "mayor_devolucion_cadena": dev_abs.iloc[0]["nombre_comercial"] if len(dev_abs) else None,
            "mayor_devolucion_cop": num(dev_abs.iloc[0]["devoluciones"]) if len(dev_abs) else None,
            "peor_tasa_cadena": dev_tasa.iloc[0]["nombre_comercial"] if len(dev_tasa) else None,
            "peor_tasa_pct": num(dev_tasa.iloc[0]["tasa_devolucion_pct"]) if len(dev_tasa) else None,
        },
        "hallazgos": hallazgos,
        "cadenas": cadenas.to_dict(orient="records"),
        "top_oportunidades": top_op[
            ["cliente", "nombre_comercial", "ventas_total", "var_pct", "dias_activos", "skus",
             "recuperacion", "brecha_cobertura", "brecha_surtido", "oportunidad_estimada", "prioridad", "accion_sugerida"]
        ].to_dict(orient="records"),
        "perdidos": perdidos[["cliente", "nombre_comercial", "bruto_junio"]].head(10).to_dict(orient="records"),
        "nuevos": nuevos[["cliente", "nombre_comercial", "bruto_julio"]].head(10).to_dict(orient="records"),
        "top_skus": productos.head(10)[
            ["material_cod", "material", "categoria", "ventas_total", "var_pct", "share_pct", "clientes"]
        ].to_dict(orient="records"),
        "categorias": categorias[
            ["categoria", "ventas_total", "var_pct", "share_pct", "skus", "clientes"]
        ].to_dict(orient="records"),
        "dias": dias[
            ["dia_semana", "ventas_total", "promedio_no_festivo", "share_pct",
             "ventas_ex_c2", "promedio_ex_c2", "share_ex_c2_pct"]
        ].to_dict(orient="records"),
        "semanal": semanal[["fecha", "ventas", "dias", "promedio_dia"]].assign(
            fecha=semanal["fecha"].dt.strftime("%Y-%m-%d")
        ).to_dict(orient="records"),
    }

    # --- Exportación ------------------------------------------------------
    salidas = {
        "analisis_cadenas": cadenas,
        "analisis_clientes": clientes,
        "analisis_productos": productos,
        "analisis_categorias": categorias,
        "analisis_marcas": marcas,
        "analisis_dias": dias,
        "analisis_diario": diario,
        "analisis_devoluciones": dev,
    }
    for nombre, df in salidas.items():
        ruta = CURATED / f"{nombre}.csv"
        df.to_csv(ruta, index=False, encoding="utf-8-sig")
        log(f"  {nombre:<28} {len(df):>8,} filas -> {ruta.name}")

    with open(CURATED / "resumen.json", "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=2, default=num)

    # --- Impresión de hallazgos ------------------------------------------
    log("\n" + "-" * 78)
    log("HALLAZGOS PRINCIPALES")
    log("-" * 78)
    log(f"Compañía:            {kpi['ventas_total']:,.0f} COP | Var {kpi['var_total_pct']:.2f}%")
    log(f"Canal Moderno:       {kpi['ventas_moderno']:,.0f} COP | {kpi['share_moderno_pct']:.2f}% del total | Var {kpi['var_moderno_pct']:.2f}%")
    log(f"Concentración:       Top1 {top1:.1f}% | Top2 {top2:.1f}% | Top3 {top3:.1f}% | HHI {hhi:,.0f}")
    log(f"Pareto SKUs:         {skus_80} SKUs explican el 80% | Top10 = {top10_sku_share:.1f}%")
    log(f"Clientes:            {int(churn.loc['Activo','clientes'])} activos | {int(churn.loc['Nuevo','clientes'])} nuevos | {int(churn.loc['Perdido','clientes'])} perdidos")
    log(f"Devoluciones:        {dev['devoluciones'].sum():,.0f} COP ({-dev['devoluciones'].sum()/dev['bruto'].sum()*100:.2f}% del bruto)")

    log("\nTop 8 cadenas:")
    log(cadenas[["nombre_comercial", "ventas_total", "var_pct", "share_pct", "puntos", "skus", "cuadrante"]]
        .head(8).to_string(index=False, float_format=lambda x: f"{x:,.1f}"))

    log("\nTop 12 oportunidades (clientes activos):")
    log(top_op[["cliente", "nombre_comercial", "ventas_total", "var_pct", "oportunidad_estimada", "accion_sugerida"]]
        .head(12).to_string(index=False, float_format=lambda x: f"{x:,.0f}"))

    log("\nDías de la semana:")
    log(dias[["dia_semana", "ventas_total", "promedio_no_festivo", "share_pct",
              "ventas_ex_c2", "promedio_ex_c2"]]
        .to_string(index=False, float_format=lambda x: f"{x:,.0f}"))

    (LOGS / "analisis.txt").write_text("\n".join(LOG), encoding="utf-8")
    log("\nRESULTADO: ANÁLISIS OK")
    log("=" * 78)


if __name__ == "__main__":
    main()
