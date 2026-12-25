"""
00_generar_datos_sinteticos.py
==============================
Genera un gemelo sintético del caso de ventas del Canal Moderno (junio-julio 2024).

IMPORTANTE
----------
Este generador NO lee, copia ni transforma los datos originales. Crea desde cero
un negocio ficticio ("Alimentos Demo S.A.") con cadenas, clientes, productos,
marcas y cifras inventadas. Los patrones (concentración, estacionalidad semanal,
mix de categorías, devoluciones, churn) se diseñan con parámetros reproducibles.

Salidas:
  data/raw/ventas_junio_2024.csv
  data/raw/ventas_julio_2024.csv
  data/raw/maestra_materiales.csv
  data/raw/control_sintetico.json

Uso:
  python python/00_generar_datos_sinteticos.py
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

SEED = 20240601
rng = np.random.default_rng(SEED)

PERIODO_INI = pd.Timestamp("2024-06-01")
PERIODO_FIN = pd.Timestamp("2024-07-31")
MESES = [6, 7]
MES_NOMBRE = {6: "Junio", 7: "Julio"}

FESTIVOS = {
    date(2024, 6, 3): "Corpus Christi",
    date(2024, 6, 10): "Sagrado Corazón",
    date(2024, 7, 1): "San Pedro y San Pablo",
    date(2024, 7, 20): "Independencia de Colombia",
}

# Pesos por día de la semana: lunes ... domingo.
# Cada cadena tiene su propio calendario de pedidos (no es demanda de consumidor).
CADENAS = [
    dict(
        key="c01", nombre="CADENA DEMO 01", share=29.4, growth=0.032,
        activos=12, nuevos=1, perdidos=1, dormidos=6, median_days=12,
        weekdays=np.array([0.06, 0.27, 0.20, 0.11, 0.34, 0.015, 0.005]),
        returns=0.0040, depth=0.42, skus=(40, 85), prefix="PUNTO DEMO 01",
        heroes=[("PUNTO DEMO 01 PRADERA", "active", 0.18, -0.19, 10, 38),
                ("PUNTO DEMO 01 NORTE", "active", 0.16, 0.07, 15, 75)],
    ),
    dict(
        key="c02", nombre="CADENA DEMO 02", share=25.8, growth=0.068,
        activos=4, nuevos=0, perdidos=1, dormidos=2, median_days=10,
        weekdays=np.array([0.006, 0.002, 0.035, 0.020, 0.860, 0.070, 0.007]),
        returns=0.0045, depth=0.45, skus=(42, 72), prefix="PUNTO DEMO 02",
        heroes=[("PUNTO DEMO 02 CENTRO", "active", 0.42, 0.18, 10, 68),
                ("PUNTO DEMO 02 ONCE", "active", 0.22, -0.05, 11, 48),
                ("PUNTO DEMO 02 MAR", "active", 0.20, 0.16, 10, 56),
                ("PUNTO DEMO 02 BAHIA", "active", 0.16, 0.12, 10, 46)],
    ),
    dict(
        key="c03", nombre="CADENA DEMO 03", share=18.2, growth=-0.215,
        activos=49, nuevos=5, perdidos=7, dormidos=47, median_days=11,
        weekdays=np.array([0.10, 0.22, 0.17, 0.18, 0.16, 0.14, 0.03]),
        returns=0.032, depth=0.25, skus=(11, 62), prefix="PUNTO DEMO 03",
        heroes=[("PLATAFORMA DEMO 03", "active", 0.54, -0.31, 22, 88)],
    ),
    dict(
        key="c04", nombre="CADENA DEMO 04", share=9.1, growth=0.110,
        activos=14, nuevos=1, perdidos=1, dormidos=2, median_days=8,
        weekdays=np.array([0.09, 0.23, 0.19, 0.17, 0.19, 0.12, 0.01]),
        returns=0.0035, depth=0.35, skus=(28, 60), prefix="PUNTO DEMO 04",
        heroes=[("CENTRO DEMO 04", "active", 0.24, 0.22, 15, 68)],
    ),
    dict(
        key="c05", nombre="CADENA DEMO 05", share=6.4, growth=-0.235,
        activos=1, nuevos=0, perdidos=1, dormidos=2, median_days=16,
        weekdays=np.array([0.05, 0.28, 0.18, 0.17, 0.21, 0.10, 0.01]),
        returns=0.0015, depth=0.40, skus=(45, 60), prefix="PUNTO DEMO 05",
        heroes=[("CENTRO DEMO 05", "active", 0.85, -0.19, 17, 50)],
    ),
    dict(
        key="c06", nombre="CADENA DEMO 06", share=4.9, growth=0.030,
        activos=20, nuevos=1, perdidos=1, dormidos=2, median_days=8,
        weekdays=np.array([0.02, 0.24, 0.20, 0.15, 0.25, 0.13, 0.01]),
        returns=0.031, depth=0.30, skus=(14, 42), prefix="PUNTO DEMO 06",
        heroes=[],
    ),
    dict(
        key="c07", nombre="CADENA DEMO 07", share=2.2, growth=0.125,
        activos=2, nuevos=0, perdidos=0, dormidos=70, median_days=7,
        weekdays=np.array([0.10, 0.16, 0.16, 0.16, 0.15, 0.15, 0.12]),
        returns=0.042, depth=0.50, skus=(7, 22), prefix="PUNTO DEMO 07",
        heroes=[("PUNTO DEMO 07 PRINCIPAL", "active", 0.62, 0.22, 9, 16),
                ("PUNTO DEMO 07 NORTE", "active", 0.38, 0.20, 7, 12)],
    ),
    dict(
        key="c08", nombre="CADENA DEMO 08", share=1.5, growth=0.075,
        activos=2, nuevos=0, perdidos=0, dormidos=0, median_days=8,
        weekdays=np.array([0.25, 0.25, 0.15, 0.10, 0.15, 0.09, 0.01]),
        returns=0.008, depth=0.40, skus=(12, 16), prefix="PUNTO DEMO 08",
        heroes=[],
    ),
    dict(
        key="c09", nombre="CADENA DEMO 09", share=1.2, growth=-0.070,
        activos=10, nuevos=1, perdidos=1, dormidos=6, median_days=8,
        weekdays=np.array([0.10, 0.20, 0.20, 0.20, 0.10, 0.15, 0.05]),
        returns=0.065, depth=0.30, skus=(14, 40), prefix="PUNTO DEMO 09",
        heroes=[],
    ),
    dict(
        key="c10", nombre="CADENA DEMO 10", share=0.8, growth=0.350,
        activos=1, nuevos=0, perdidos=0, dormidos=2, median_days=7,
        weekdays=np.array([0.40, 0.30, 0.10, 0.10, 0.09, 0.005, 0.005]),
        returns=0.10, depth=0.40, skus=(18, 18), prefix="PUNTO DEMO 10",
        heroes=[("PUNTO DEMO 10 UNICO", "active", 1.0, 0.350, 7, 18)],
    ),
    dict(
        key="c11", nombre="CADENA DEMO 11", share=0.5, growth=-0.040,
        activos=5, nuevos=1, perdidos=0, dormidos=4, median_days=7,
        weekdays=np.array([0.18, 0.20, 0.16, 0.15, 0.16, 0.10, 0.05]),
        returns=0.080, depth=0.45, skus=(10, 20), prefix="PUNTO DEMO 11",
        heroes=[],
    ),
]
for c in CADENAS:
    c["weekdays"] = c["weekdays"] / c["weekdays"].sum()

MARCAS = [f"MARCA DEMO {i:02d}" for i in range(1, 29)]

CATEGORIAS = [
    dict(nombre="HARINA DE MAIZ", share=22.0, n=16, growth=0.082, negocio="ALIMENTO HUMANO",
         bases=["HARINA DE MAIZ BLANCA", "HARINA DE MAIZ AMARILLA", "HARINA DE MAIZ PRECOCIDA", "MEZCLA PARA AREPA"],
         sizes=["1000 G", "500 G", "2500 G", "5000 G"], unidad="PAQ", peso=1.0),
    dict(nombre="AVENAS", share=21.0, n=27, growth=-0.018, negocio="ALIMENTO HUMANO",
         bases=["AVENA EN HOJUELAS", "AVENA INSTANTANEA", "AVENA CON AZUCAR", "AVENA INTEGRAL"],
         sizes=["1100 G", "1200 G", "400 G", "2500 G", "500 G"], unidad="PAQ", peso=1.0),
    dict(nombre="PERROS", share=15.6, n=33, growth=-0.155, negocio="ALIMENTO MASCOTAS",
         bases=["ALIMENTO PERRO ADULTO", "ALIMENTO PERRO CACHORRO", "ALIMENTO PERRO RAZA PEQUENA",
                "ALIMENTO PERRO SENIOR", "ALIMENTO PERRO CARNE", "ALIMENTO PERRO CEREALES"],
         sizes=["1100 G", "2500 G", "4000 G", "8000 G", "20000 G"], unidad="PAQ", peso=2.0),
    dict(nombre="OTROS DESAYUNOS", share=12.4, n=9, growth=-0.074, negocio="ALIMENTO HUMANO",
         bases=["PANQUEQUE TRADICIONAL", "PANQUEQUE SIN HUEVO", "JARABE DE PANELA", "PANQUEQUE CON AVENA"],
         sizes=["600 G", "355 ML", "500 G"], unidad="PAQ", peso=0.6),
    dict(nombre="GATOS", share=12.8, n=19, growth=-0.061, negocio="ALIMENTO MASCOTAS",
         bases=["ALIMENTO GATO ADULTO", "ALIMENTO GATICO", "ALIMENTO GATO CARNE", "ALIMENTO GATO PESCADO"],
         sizes=["1100 G", "1000 G", "2500 G", "4000 G"], unidad="PAQ", peso=1.2),
    dict(nombre="MEZCLAS", share=4.2, n=2, growth=0.030, negocio="ALIMENTO HUMANO",
         bases=["MEZCLA DULCE PARA PANQUEQUE", "MEZCLA INTEGRAL PARA PANQUEQUE"],
         sizes=["850 G", "1000 G"], unidad="PAQ", peso=0.85),
    dict(nombre="ATUNES", share=3.4, n=5, growth=3.10, negocio="ALIMENTO HUMANO",
         bases=["ATUN EN AGUA", "ATUN EN ACEITE", "ATUN CON VERDURAS", "ATUN BAJO EN SODIO"],
         sizes=["170 G", "140 G", "200 G"], unidad="UN", peso=0.17),
    dict(nombre="ARENA SANITARIA GATOS", share=2.4, n=3, growth=0.340, negocio="ALIMENTO MASCOTAS",
         bases=["ARENA SANITARIA AGRUMOS", "ARENA SANITARIA PERFUMADA", "ARENA SANITARIA NATURAL"],
         sizes=["4 KG", "2 KG", "8 KG"], unidad="PAQ", peso=4.0),
    dict(nombre="MODIFICADORES LACTEOS AVENAS", share=2.2, n=7, growth=0.012, negocio="ALIMENTO HUMANO",
         bases=["AVENA CON LECHE", "AVENA CON PANELA", "BEBIDA DE AVENA", "AVENA LIGHT"],
         sizes=["250 ML", "1000 ML", "200 G"], unidad="UN", peso=0.25),
    dict(nombre="CEREALES LISTOS", share=2.1, n=10, growth=-0.280, negocio="ALIMENTO HUMANO",
         bases=["CEREAL DE MAIZ", "CEREAL DE TRIGO", "CEREAL CON MIEL", "CEREAL INTEGRAL", "CEREAL DE AVENA"],
         sizes=["300 G", "500 G", "750 G"], unidad="PAQ", peso=0.4),
    dict(nombre="CEREALES INFANTILES", share=1.0, n=4, growth=0.025, negocio="ALIMENTO HUMANO",
         bases=["CEREAL INFANTIL AVENA", "CEREAL INFANTIL TRIGO", "CEREAL INFANTIL MAIZ"],
         sizes=["200 G", "400 G"], unidad="PAQ", peso=0.2),
]


def _make_product_name(base: str, size: str, used: set[str]) -> str:
    name = f"{base} {size}".strip()
    if name not in used:
        used.add(name)
        return name
    i = 2
    while f"{name} REF {i:02d}" in used:
        i += 1
    name = f"{name} REF {i:02d}"
    used.add(name)
    return name


def construir_catalogo() -> pd.DataFrame:
    """135 SKUs modernos + 81 SKUs exclusivos de otros canales = 216 materiales."""
    filas = []
    usados: set[str] = set()
    for cat in CATEGORIAS:
        for i in range(cat["n"]):
            base = cat["bases"][i % len(cat["bases"])]
            size = cat["sizes"][(i // len(cat["bases"])) % len(cat["sizes"])]
            nombre = _make_product_name(base, size, usados)
            filas.append(dict(
                material=nombre, categoria=cat["nombre"], negocio=cat["negocio"],
                unidad=cat["unidad"], peso=cat["peso"], moderno=True,
            ))
    # 81 SKUs adicionales, solo para canales no modernos (para que la compañía tenga 216).
    extra_specs = [("HARINA DE MAIZ", 10), ("AVENAS", 14), ("PERROS", 17), ("OTROS DESAYUNOS", 8),
                   ("GATOS", 10), ("MEZCLAS", 2), ("ATUNES", 2), ("ARENA SANITARIA GATOS", 2),
                   ("MODIFICADORES LACTEOS AVENAS", 6), ("CEREALES LISTOS", 7),
                   ("CEREALES INFANTILES", 3)]
    cat_by_name = {c["nombre"]: c for c in CATEGORIAS}
    for nombre_cat, n in extra_specs:
        cat = cat_by_name[nombre_cat]
        for i in range(n):
            base = cat["bases"][i % len(cat["bases"])]
            size = cat["sizes"][(i + 1) % len(cat["sizes"])]
            nombre = _make_product_name(f"{base} LINEA EXTRA", size, usados)
            filas.append(dict(
                material=nombre, categoria=cat["nombre"], negocio=cat["negocio"],
                unidad=cat["unidad"], peso=cat["peso"], moderno=False,
            ))
    df = pd.DataFrame(filas)
    df["material_cod"] = [f"SKU{i:04d}" for i in range(1, len(df) + 1)]
    df["marca"] = [MARCAS[i % len(MARCAS)] for i in range(len(df))]
    df["marca_cod"] = [f"M{i % len(MARCAS) + 1:03d}" for i in range(len(df))]
    df["jerarquia_producto"] = df["categoria"]
    df["mililitros"] = 0
    df["producto_maestro"] = df["material"]
    return df


def construir_pesos_productos(catalogo: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Devuelve pesos mensuales (jun, jul) para los 135 SKUs modernos y pesos empresa."""
    modernos = catalogo[catalogo["moderno"]].copy()
    n = len(modernos)
    assert n == 135, n
    shares = np.array([c["share"] for c in CATEGORIAS], float)
    shares = shares / shares.sum()
    growth = np.array([c["growth"] for c in CATEGORIAS], float)
    # Compartir de periodo -> compartir de junio/julio consistente con el crecimiento.
    jun = shares / (2 + growth)
    jul = jun * (1 + growth)
    jun /= jun.sum()
    jul /= jul.sum()

    within = {}
    for cat in CATEGORIAS:
        k = cat["n"]
        if cat["nombre"] == "HARINA DE MAIZ":
            top = 0.660
            resto = np.arange(1, k) ** -0.85
            resto = resto / resto.sum() * (1 - top)
            w = np.concatenate([[top], resto])
        else:
            w = np.arange(1, k + 1) ** -1.10
            w = w / w.sum()
        within[cat["nombre"]] = w

    wj, wl, idx_jun, idx_jul = [], [], [], []
    pos = 0
    for ci, cat in enumerate(CATEGORIAS):
        for j in range(cat["n"]):
            idx_jun.append(pos)
            wj.append(jun[ci] * within[cat["nombre"]][j])
            wl.append(jul[ci] * within[cat["nombre"]][j])
            pos += 1
    s_jun = pd.Series(wj, index=modernos.index, dtype=float)
    s_jul = pd.Series(wl, index=modernos.index, dtype=float)
    s_jun = s_jun / s_jun.sum()
    s_jul = s_jul / s_jul.sum()

    # Pesos de empresa (todos los canales): los SKUs modernos conservan la mayor parte
    # del mix y los 81 SKUs extra cubren el resto para que todos tengan venta.
    extra = catalogo[~catalogo["moderno"]]
    w_company = pd.Series(0.0, index=catalogo.index, dtype=float)
    w_company.loc[modernos.index] = s_jun * 0.85
    extra_w = np.arange(1, len(extra) + 1)[::-1] ** -0.9
    extra_w = extra_w / extra_w.sum() * 0.15
    w_company.loc[extra.index] = extra_w
    w_company = w_company / w_company.sum()
    return s_jun, s_jul, w_company


def make_clients(catalogo: pd.DataFrame, w_modern: pd.Series) -> list[dict]:
    clientes: list[dict] = []
    codigo = 5_000_001
    for ci, cad in enumerate(CADENAS):
        cad["idx"] = ci
        # Construir la lista de puntos por estado.
        puntos = []
        for estado, n, pref in [
            ("active", cad["activos"], cad["prefix"]),
            ("new", cad["nuevos"], cad["prefix"] + " N"),
            ("lost", cad["perdidos"], cad["prefix"] + " L"),
            ("dormant", cad["dormidos"], "PUNTO INACTIVO " + cad["key"].upper()),
        ]:
            for k in range(n):
                puntos.append(dict(estado=estado, nombre=f"{pref} {k + 1:03d}"))
        # Nombres especiales (héroes) para que el tablero cuente una historia legible.
        heroes = list(cad.get("heroes", []))
        for nombre, estado, weight, growth, days, skus in heroes:
            target = None
            for j, p in enumerate(puntos):
                if p["estado"] == estado and p["nombre"].startswith(cad["prefix"]):
                    target = j
                    break
            if target is not None:
                puntos[target]["nombre"] = nombre

        no_dormidos = [p for p in puntos if p["estado"] != "dormant"]
        # Pesos tipo Pareto para los clientes sin nombre héroe.
        pareto = (rng.pareto(1.6, len(no_dormidos)) + 1.0)
        pareto = pareto / pareto.sum()

        for j, p in enumerate(puntos):
            nombre = p["nombre"]
            estado = p["estado"]
            hero = next((h for h in heroes if h[0] == nombre), None)
            if hero:
                _, estado_h, weight, growth, days, skus = hero
                p["estado"] = estado_h
                p["weight"] = weight
                p["growth"] = growth
                p["days_total"] = days
                p["n_assort"] = skus
            elif estado == "dormant":
                p["weight"] = 0.0
                p["growth"] = 0.0
                p["days_total"] = 1
                p["n_assort"] = 5
            else:
                p["weight"] = float(pareto[len([x for x in puntos[:j] if x["estado"] != "dormant"])])
                if estado in ("new", "lost"):
                    # Los clientes nuevos/perdidos representan una porción pequeña
                    # del negocio; evita que una cuenta perdida domine el total.
                    p["weight"] *= 0.05
                p["growth"] = float(cad["growth"] + rng.normal(0, 0.05))
                med = cad["median_days"]
                p["days_total"] = int(np.clip(round(med * rng.lognormal(0, 0.16)), 4, 20))
                p["n_assort"] = int(rng.integers(cad["skus"][0], cad["skus"][1] + 1))

            cod = str(codigo)
            codigo += 1
            zona_i = int(rng.integers(0, 5))
            p.update(
                cliente_cod=cod,
                cliente=nombre,
                nombre_comercial=cad["nombre"],
                chain_idx=ci,
                key=cad["key"],
                oficina_ventas=f"OF{zona_i + 1:02d}",
                zona_cod=f"Z{zona_i + 1:02d}",
                zona_ventas=["ZONA NORTE", "ZONA CENTRO", "ZONA SUR", "ZONA OCCIDENTE", "ZONA ORIENTE"][zona_i],
            )
            if cad["key"] in {"sol", "aurora", "andina", "central"} or nombre == "PLATAFORMA ZONA 1":
                p["canal_distribucion"] = "Cuentas Claves"
                p["canal_cod"] = "26"
            else:
                p["canal_distribucion"] = "Preventa"
                p["canal_cod"] = "10"
            # Surtido inicial: muestra ponderada sin reemplazo.
            p["assortment"] = rng.choice(
                w_modern.index.to_numpy(), size=int(min(p["n_assort"], len(w_modern))),
                replace=False, p=w_modern.to_numpy(),
            )
            clientes.append(p)
    # Cobertura de los 135 SKUs: aseguramos que cada SKU aparezca en algún cliente activo.
    activos = [c for c in clientes if c["estado"] in ("active", "new", "lost")]
    for i, sku_idx in enumerate(w_modern.index.to_numpy()):
        c = activos[i % len(activos)]
        c.setdefault("forced_skus", [])
        if sku_idx not in c["assortment"]:
            if len(c["assortment"]) < 135:
                c["assortment"] = np.append(c["assortment"], sku_idx)
        c["forced_skus"].append(int(sku_idx))
    return clientes


def peso_dia_semana(dias: pd.DatetimeIndex, w: np.ndarray) -> np.ndarray:
    v = np.array([w[d.weekday()] for d in dias], dtype=float)
    v = np.where(v <= 0, 1e-6, v)
    return v / v.sum()


def elegir_dias(dias: pd.DatetimeIndex, n: int, w: np.ndarray, rng_local) -> list[pd.Timestamp]:
    n = int(min(max(n, 0), len(dias)))
    if n == 0:
        return []
    probs = peso_dia_semana(dias, w)
    idx = rng_local.choice(len(dias), size=n, replace=False, p=probs)
    return sorted([dias[i] for i in idx])


def construir_moderno(catalogo: pd.DataFrame, w_jun: pd.Series, w_jul: pd.Series,
                      clientes: list[dict]) -> tuple[list[dict], dict]:
    modernos = catalogo[catalogo["moderno"]]
    total_moderno = 13_600_000_000.0
    shares = np.array([c["share"] for c in CADENAS], float)
    shares = shares / shares.sum()
    growth = np.array([c["growth"] for c in CADENAS], float)
    jun_chain = total_moderno * shares / (2 + growth)
    jul_chain = jun_chain * (1 + growth)
    # Neto objetivo por cadena/mes. El crecimiento de la cadena se cumple por diseño.
    target_net = {(ci, m): (float(jun_chain[ci]) if m == 6 else float(jul_chain[ci]))
                  for ci in range(len(CADENAS)) for m in MESES}

    meses = {m: pd.date_range(
        f"2024-{m:02d}-01", f"2024-{m:02d}-{pd.Timestamp(2024, m, 1).days_in_month}",
        freq="D") for m in MESES}
    rows: list[dict] = []

    def base_row(c: dict, fecha: pd.Timestamp, mat_idx: int, valor: float) -> dict:
        cad = CADENAS[c["chain_idx"]]
        prod = modernos.loc[mat_idx]
        return dict(
            mes=f"{fecha.year:04d}-{fecha.month:02d}-01",
            dia=fecha.strftime("%d.%m.%Y"),
            oficina_ventas=c["oficina_ventas"], canal_cod=c["canal_cod"],
            canal_distribucion=c["canal_distribucion"], marketing_cod="T02", marketing="MODERNO",
            zona_cod=c["zona_cod"], zona_ventas=c["zona_ventas"],
            cliente_cod=c["cliente_cod"], cliente=c["cliente"], nombre_comercial=cad["nombre"],
            material_cod=prod["material_cod"], material=prod["material"], ventas_netas=valor,
        )

    # --- Filas de devolución de clientes dormidos (solo notas crédito) ------
    dormant_rows_by_chain_month: dict[tuple[int, int], list[dict]] = {}
    for c in clientes:
        if c["estado"] != "dormant":
            continue
        m = int(rng.choice(MESES))
        fecha = pd.Timestamp(rng.choice(meses[m]))
        cad = CADENAS[c["chain_idx"]]
        mat_idx = int(rng.choice(w_jun.index.to_numpy(), p=w_jun.to_numpy()))
        valor = -round(float(rng.uniform(5_000, 55_000)), 2)
        row = base_row(c, fecha, mat_idx, valor)
        rows.append(row)
        dormant_rows_by_chain_month.setdefault((c["chain_idx"], m), []).append(row)

    # --- Filas positivas por cliente/mes -----------------------------------
    pos_rows_by_chain_month: dict[tuple[int, int], list[dict]] = {}
    for c in clientes:
        if c["estado"] == "dormant":
            continue
        ci = c["chain_idx"]
        cad = CADENAS[ci]
        w_months = {6: w_jun, 7: w_jul}
        # Días por mes según estado y crecimiento del cliente.
        has_jun = c["estado"] in ("active", "lost")
        has_jul = c["estado"] in ("active", "new")
        if c["estado"] == "active":
            n_jun = int(np.clip(round(c["days_total"] * (0.5 - 0.35 * c["growth"])), 1, c["days_total"] - 1))
            n_jul = c["days_total"] - n_jun
        elif c["estado"] == "lost":
            n_jun, n_jul = c["days_total"], 0
        else:
            n_jun, n_jul = 0, c["days_total"]
        n_month = {6: n_jun if has_jun else 0, 7: n_jul if has_jul else 0}

        # Peso de cada cliente dentro de su cadena/mes (normalizado más abajo).
        for m in MESES:
            if n_month[m] == 0:
                continue
            cad = CADENAS[ci]
            w_months = {6: w_jun, 7: w_jul}
            p = w_months[m].to_numpy() / w_months[m].sum()
            # Asignación objetivo de facturación bruta por cliente/mes.
            # La cuota del cliente se calcula sobre los elegibles de su cadena.
            # (Se completa abajo, cuando ya están todas las cuotas de la cadena.)
        c["_n_month"] = n_month

    # Cuotas de facturación bruta por cadena-mes y cliente.
    cuota = {}
    for ci in range(len(CADENAS)):
        cad = CADENAS[ci]
        for m in MESES:
            elig = [c for c in clientes if c["chain_idx"] == ci and c["estado"] != "dormant"
                    and c["_n_month"][m] > 0]
            if not elig:
                continue
            weights = np.array([c["weight"] * (1 + c["growth"] if m == 7 else 1.0) for c in elig], float)
            weights = weights / weights.sum()
            gross_chain = target_net[(ci, m)] / (1 - cad["returns"])
            for c, w in zip(elig, weights):
                cuota[(c["cliente_cod"], m)] = (float(gross_chain * w), gross_chain)

    for c in clientes:
        if c["estado"] == "dormant":
            continue
        ci = c["chain_idx"]
        cad = CADENAS[ci]
        for m in MESES:
            n_days = c["_n_month"][m]
            if n_days == 0:
                continue
            wm = w_jun if m == 6 else w_jul
            p_sku = wm.to_numpy() / wm.sum()
            fechas = elegir_dias(meses[m], n_days, cad["weekdays"], rng)
            grupo = []
            for fecha in fechas:
                n_assort = len(c["assortment"])
                k = int(np.clip(round(n_assort * cad["depth"] + rng.normal(0, 1)), 2, n_assort))
                probs = p_sku[c["assortment"]]
                probs = probs / probs.sum()
                sel = rng.choice(c["assortment"], size=k, replace=False, p=probs)
                sel = list(sel)
                if fecha == fechas[0] and c.get("forced_skus"):
                    for forced_sku in c["forced_skus"]:
                        if forced_sku not in sel:
                            sel[-1] = int(forced_sku)
                for mat_idx in sel:
                    # Exposicion intermedia del peso del SKU: conserva el mix de
                    # categorias y evita que el SKU lider concentre demasiado.
                    raw = float((p_sku[mat_idx] ** 0.5) * rng.lognormal(0, 0.45))
                    grupo.append((fecha, int(mat_idx), raw))
            total_raw = sum(x[2] for x in grupo)
            target_gross = cuota[(c["cliente_cod"], m)][0]
            for fecha, mat_idx, raw in grupo:
                row = base_row(c, fecha, mat_idx, round(raw / total_raw * target_gross, 2))
                rows.append(row)
                pos_rows_by_chain_month.setdefault((ci, m), []).append(row)

    # --- Devoluciones de clientes con facturación ---------------------------
    for ci, cad in enumerate(CADENAS):
        for m in MESES:
            pool = pos_rows_by_chain_month.get((ci, m), [])
            target = target_net[(ci, m)]
            if not pool:
                continue
            gross = sum(r["ventas_netas"] for r in pool)
            dorm = dormant_rows_by_chain_month.get((ci, m), [])
            dorm_mag = -sum(r["ventas_netas"] for r in dorm)
            active_returns_mag = gross - target - dorm_mag
            if active_returns_mag <= 0.005:
                continue
            n_neg = max(1, int(len(pool) * min(0.06, max(0.008, cad["returns"] * 1.4))))
            n_neg = min(n_neg, len(pool))
            idx = rng.choice(len(pool), size=n_neg, replace=False)
            base = np.array([pool[i]["ventas_netas"] for i in idx], float) * rng.lognormal(0, 0.5, n_neg)
            base = base / base.sum()
            amounts = -np.round(active_returns_mag * base, 2)
            amounts[-1] = round(-active_returns_mag - amounts[:-1].sum(), 2)
            for i, amount in zip(idx, amounts):
                r = dict(pool[int(i)])
                r["ventas_netas"] = float(amount)
                rows.append(r)

    # Cálculo real de control
    df_tmp = pd.DataFrame(rows)
    df_tmp["mes_num"] = pd.to_datetime(df_tmp["mes"]).dt.month
    control = {
        "moderno_neto": float(df_tmp["ventas_netas"].sum()),
        "moderno_junio": float(df_tmp.loc[df_tmp["mes_num"] == 6, "ventas_netas"].sum()),
        "moderno_julio": float(df_tmp.loc[df_tmp["mes_num"] == 7, "ventas_netas"].sum()),
        "moderno_filas": int(len(df_tmp)),
        "moderno_objetivo": float(total_moderno),
        "neto_por_cadena": {
            cad["nombre"]: float(df_tmp.loc[df_tmp["nombre_comercial"] == cad["nombre"], "ventas_netas"].sum())
            for cad in CADENAS
        },
    }
    return rows, control


MARKETING_OTROS = [
    ("T01", "MAYORISTAS", 12.0),
    ("T03", "TIENDAS DE DESCUENTO", 13.0),
    ("T04", "CANAL TRADICIONAL", 18.0),
    ("T05", "INDUSTRIALES", 1.2),
    ("T06", "CADENAS REGIONALES", 6.0),
    ("T07", "INTERMEDIOS", 0.5),
    ("T08", "TRANSFORMADORES", 0.08),
    ("T10", "AGROPUNTOS", 3.2),
    ("T11", "PET SHOPS", 1.9),
    ("T12", "VETERINARIAS", 0.4),
    ("T14", "MAYORISTA ESPECIALIZADO", 5.2),
    ("T15", "DISTRIBUIDOR ESPECIALIZADO", 4.5),
    ("T16", "SUPERMERCADOS INDEPENDIENTES", 17.0),
    ("T17", "AUTOSERVICIOS", 8.0),
    ("T18", "DISTRIBUCION MULTIPROYECTO", 1.5),
]


def construir_otros(catalogo: pd.DataFrame, w_company: pd.Series, moderno_jun: float,
                    moderno_jul: float, control_moderno: dict) -> list[dict]:
    """Genera los demás canales para que la compañía tenga escala y un mix creíble."""
    # Participación del canal moderno: ~9,7% del total, similar en ambos meses.
    company_jun = moderno_jun / 0.1050
    company_jul = moderno_jul / 0.1095
    non_jun = company_jun - moderno_jun
    non_jul = company_jul - moderno_jul
    total_shares = sum(x[2] for x in MARKETING_OTROS)
    n_clientes_total = 2200
    counts = []
    for _, _, sh in MARKETING_OTROS:
        counts.append(max(12, int(round(n_clientes_total * sh / total_shares))))
    # Ajuste para que la suma sea exactamente la deseada.
    while sum(counts) < n_clientes_total:
        counts[int(np.argmax(counts))] += 1
    while sum(counts) > n_clientes_total:
        i = int(np.argmax(counts))
        counts[i] -= 1
    rows: list[dict] = []
    meses = {m: pd.date_range(
        f"2024-{m:02d}-01", f"2024-{m:02d}-{pd.Timestamp(2024, m, 1).days_in_month}", freq="D")
        for m in MESES}
    # Garantizar que los 81 SKUs extra aparezcan al menos una vez.
    extra_indices = list(catalogo.index[~catalogo["moderno"]])
    extra_ptr = 0
    codigo = 6_000_001
    for ch_i, (mk_cod, mk_nombre, sh) in enumerate(MARKETING_OTROS):
        n_cli = counts[ch_i]
        for j in range(n_cli):
            cod = str(codigo)
            codigo += 1
            canal = rng.choice(["Preventa", "Cuentas Claves", "Televenta"], p=[0.85, 0.13, 0.02])
            canal_cod = {"Preventa": "10", "Cuentas Claves": "26", "Televenta": "20"}[canal]
            zi = int(rng.integers(0, 5))
            cli = dict(
                cliente_cod=cod, cliente=f"CLIENTE {mk_cod} {j + 1:04d}", nombre_comercial=mk_nombre,
                oficina_ventas=f"OF{zi + 1:02d}", zona_cod=f"Z{zi + 1:02d}",
                zona_ventas=["ZONA NORTE", "ZONA CENTRO", "ZONA SUR", "ZONA OCCIDENTE", "ZONA ORIENTE"][zi],
                canal_cod=canal_cod, canal_distribucion=canal, marketing_cod=mk_cod, marketing=mk_nombre,
            )
            # Surtido del cliente (3 a 8 referencias; añade una extra para cubrir el catálogo).
            size = int(rng.integers(3, 9))
            probs = w_company.to_numpy()
            probs = probs / probs.sum()
            assortment = list(rng.choice(w_company.index.to_numpy(), size=size, replace=False, p=probs))
            forced_extra = None
            if extra_ptr < len(extra_indices):
                forced_extra = extra_indices[extra_ptr]
                extra_ptr += 1
                if forced_extra not in assortment:
                    assortment[-1] = forced_extra
            for m in MESES:
                n_days = int(rng.integers(2, 6))
                fechas = elegir_dias(meses[m], n_days, np.ones(7) / 7, rng)
                for d_i, fecha in enumerate(fechas):
                    k = int(rng.integers(2, min(5, len(assortment)) + 1))
                    sel = list(rng.choice(assortment, size=min(k, len(assortment)), replace=False))
                    if m == 6 and d_i == 0 and forced_extra is not None:
                        if forced_extra not in sel:
                            sel[-1] = forced_extra
                    for mat_idx in sel:
                        prod = catalogo.loc[mat_idx]
                        raw = float(rng.lognormal(0, 0.7))
                        rows.append(dict(
                            mes=f"{fecha.year:04d}-{fecha.month:02d}-01",
                            dia=fecha.strftime("%d.%m.%Y"),
                            oficina_ventas=cli["oficina_ventas"], canal_cod=cli["canal_cod"],
                            canal_distribucion=cli["canal_distribucion"], marketing_cod=mk_cod,
                            marketing=mk_nombre, zona_cod=cli["zona_cod"], zona_ventas=cli["zona_ventas"],
                            cliente_cod=cli["cliente_cod"], cliente=cli["cliente"],
                            nombre_comercial=cli["nombre_comercial"], material_cod=prod["material_cod"],
                            material=prod["material"], ventas_netas=raw,
                            _mk=mk_cod, _m=m, _raw=raw,
                        ))
    df = pd.DataFrame(rows)
    # Escalar cada canal-mes al total objetivo.
    for ch_i, (mk_cod, mk_nombre, sh) in enumerate(MARKETING_OTROS):
        for m in MESES:
            mask = (df["_mk"] == mk_cod) & (df["_m"] == m)
            if not mask.any():
                continue
            target = non_jun * sh / total_shares if m == 6 else non_jul * sh / total_shares
            total_raw = df.loc[mask, "_raw"].sum()
            if total_raw <= 0:
                continue
            df.loc[mask, "ventas_netas"] = (df.loc[mask, "_raw"] / total_raw * target).round(2)
    df["ventas_netas"] = df["ventas_netas"].round(2)
    out_cols = ["mes", "dia", "oficina_ventas", "canal_cod", "canal_distribucion", "marketing_cod",
                "marketing", "zona_cod", "zona_ventas", "cliente_cod", "cliente", "nombre_comercial",
                "material_cod", "material", "ventas_netas"]
    return df[out_cols].to_dict("records")


def main() -> None:
    print("=" * 78)
    print("GENERACIÓN DE DATOS SINTÉTICOS — CANAL MODERNO (DEMO)")
    print("=" * 78)
    catalogo = construir_catalogo()
    w_jun, w_jul, w_company = construir_pesos_productos(catalogo)
    clientes = make_clients(catalogo, w_jun)
    assert len(clientes) == 286, len(clientes)

    rows_mod, control_mod = construir_moderno(catalogo, w_jun, w_jul, clientes)
    rows_other = construir_otros(catalogo, w_company, control_mod["moderno_junio"],
                                 control_mod["moderno_julio"], control_mod)
    print(f"Moderno: {len(rows_mod):,} filas | {control_mod['moderno_neto']:,.2f} COP")
    print(f"Otros canales: {len(rows_other):,} filas")
    print(f"Total: {len(rows_mod) + len(rows_other):,} filas")

    df_mod = pd.DataFrame(rows_mod)
    df_mod["fecha"] = pd.to_datetime(df_mod["dia"], format="%d.%m.%Y")
    df_mod["_m"] = df_mod["fecha"].dt.month
    for m in MESES:
        out = df_mod[df_mod["_m"] == m].drop(columns=["_m"]).copy()
        out.to_csv(RAW / f"ventas_{'junio' if m == 6 else 'julio'}_2024.csv",
                   index=False, encoding="utf-8-sig")
    df_other = pd.DataFrame(rows_other)
    df_other["fecha"] = pd.to_datetime(df_other["dia"], format="%d.%m.%Y")
    df_other["_m"] = df_other["fecha"].dt.month
    for m in MESES:
        out = df_other[df_other["_m"] == m].drop(columns=["_m"]).copy()
        out.to_csv(RAW / f"ventas_otros_{'junio' if m == 6 else 'julio'}_2024.csv",
                   index=False, encoding="utf-8-sig")

    # Maestra de materiales
    maestra = pd.DataFrame({
        "ID Producto": catalogo["material_cod"],
        "Nombre del Producto": catalogo["material"],
        "Categoría": catalogo["categoria"],
        "Jerarquía de producto": catalogo["jerarquia_producto"],
        "Marca": catalogo["marca_cod"],
        "Denominación Marca": catalogo["marca"],
        "Negocio": catalogo["negocio"],
        "Unidad de medida": catalogo["unidad"],
        "Peso": catalogo["peso"],
        "Mililitros": catalogo["mililitros"],
    })
    maestra.to_csv(RAW / "maestra_materiales.csv", index=False, encoding="utf-8-sig")

    # Control global (calculado, no solo objetivo)
    all_rows = pd.DataFrame(rows_mod + rows_other)
    all_rows["fecha"] = pd.to_datetime(all_rows["dia"], format="%d.%m.%Y")
    all_rows["mes_num"] = all_rows["fecha"].dt.month
    control = {
        "descripcion": "Datos 100% sintéticos generados con semilla fija. No derivan de datos reales.",
        "seed": SEED,
        "periodo": {"desde": "2024-06-01", "hasta": "2024-07-31", "dias": 61},
        "filas_total": int(len(all_rows)),
        "filas_moderno": int((all_rows["marketing"] == "MODERNO").sum()),
        "filas_otros": int((all_rows["marketing"] != "MODERNO").sum()),
        "ventas_total": float(all_rows["ventas_netas"].sum()),
        "ventas_junio": float(all_rows.loc[all_rows["mes_num"] == 6, "ventas_netas"].sum()),
        "ventas_julio": float(all_rows.loc[all_rows["mes_num"] == 7, "ventas_netas"].sum()),
        "clientes": int(all_rows["cliente_cod"].nunique()),
        "clientes_moderno": int(all_rows.loc[all_rows["marketing"] == "MODERNO", "cliente_cod"].nunique()),
        "skus": int(all_rows["material_cod"].nunique()),
        "skus_moderno": int(all_rows.loc[all_rows["marketing"] == "MODERNO", "material_cod"].nunique()),
        "moderno": control_mod,
    }
    (RAW / "control_sintetico.json").write_text(json.dumps(control, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Total: {control['filas_total']:,} filas | {control['ventas_total']:,.2f} COP")
    print(f"Moderno: {control['filas_moderno']:,} filas | {control['moderno']['moderno_neto']:,.2f} COP")
    print(f"Archivos en {RAW}")
    print("RESULTADO: DATOS SINTÉTICOS OK")
    print("=" * 78)


if __name__ == "__main__":
    main()
