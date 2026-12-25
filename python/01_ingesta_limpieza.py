"""
01_ingesta_limpieza.py
======================
Lee los planos sintéticos de junio y julio, valida contra el control del
generador, enriquece con la maestra de materiales y crea el hecho analítico.

Salidas:
  data/staging/ventas.parquet
  data/curated/dim_material.csv
  logs/validacion.txt

Uso (desde cualquier carpeta; las rutas son relativas al proyecto):
  python python/01_ingesta_limpieza.py
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
STAGING = ROOT / "data" / "staging"
CURATED = ROOT / "data" / "curated"
LOGS = ROOT / "logs"
for d in (STAGING, CURATED, LOGS):
    d.mkdir(parents=True, exist_ok=True)

ARCHIVOS = [
    "ventas_junio_2024.csv",
    "ventas_julio_2024.csv",
    "ventas_otros_junio_2024.csv",
    "ventas_otros_julio_2024.csv",
]
DIAS_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
FESTIVOS = {
    date(2024, 6, 3): "Corpus Christi",
    date(2024, 6, 10): "Sagrado Corazón",
    date(2024, 7, 1): "San Pedro y San Pablo",
    date(2024, 7, 20): "Independencia de Colombia",
}
LOG: list[str] = []


def log(msg: str = "") -> None:
    print(msg)
    LOG.append(msg)


def limpiar_texto(s: pd.Series) -> pd.Series:
    return s.astype("string").str.replace(r"\s+", " ", regex=True).str.strip().replace({"": pd.NA})


def main() -> None:
    log("=" * 78)
    log("INGESTA Y VALIDACIÓN — DEMO SINTÉTICA CANAL MODERNO")
    log("=" * 78)

    control = json.loads((RAW / "control_sintetico.json").read_text(encoding="utf-8"))
    partes = []
    for archivo in ARCHIVOS:
        ruta = RAW / archivo
        df = pd.read_csv(ruta, dtype=str, encoding="utf-8-sig")
        df["archivo_origen"] = archivo
        partes.append(df)
        log(f"  {archivo:<34} {len(df):>8,} filas | {pd.to_numeric(df['ventas_netas']).sum():>18,.2f} COP")
    df = pd.concat(partes, ignore_index=True)

    for c in df.columns:
        if c != "ventas_netas":
            df[c] = limpiar_texto(df[c])
    df["ventas_netas"] = pd.to_numeric(df["ventas_netas"], errors="raise")
    df["fecha"] = pd.to_datetime(df["dia"], format="%d.%m.%Y", errors="raise")
    df["mes"] = pd.to_datetime(df["mes"])
    log(f"\nCONSOLIDADO: {len(df):,} filas | {df['ventas_netas'].sum():,.2f} COP")

    # Maestra
    m = pd.read_csv(RAW / "maestra_materiales.csv", dtype=str, encoding="utf-8-sig")
    for c in m.columns:
        m[c] = limpiar_texto(m[c])
    m["peso"] = pd.to_numeric(m["Peso"], errors="coerce")
    m["mililitros"] = pd.to_numeric(m["Mililitros"], errors="coerce")
    dim = (
        m.groupby("ID Producto", as_index=False)
        .agg(
            producto_maestro=("Nombre del Producto", "first"),
            categoria=("Categoría", "first"),
            jerarquia_producto=("Jerarquía de producto", "first"),
            marca_cod=("Marca", "first"),
            marca=("Denominación Marca", "first"),
            negocio=("Negocio", "first"),
            unidad_medida=("Unidad de medida", "first"),
            peso=("peso", "max"),
            mililitros=("mililitros", "max"),
        )
        .rename(columns={"ID Producto": "material_cod"})
        .sort_values("material_cod")
        .reset_index(drop=True)
    )
    dim.to_csv(CURATED / "dim_material.csv", index=False, encoding="utf-8-sig")

    df = df.merge(dim, on="material_cod", how="left", validate="many_to_one")
    cobertura = df["categoria"].notna().mean() * 100
    assert cobertura == 100.0, f"Cobertura de maestra incompleta: {cobertura:.2f}%"
    log(f"Maestra de materiales: {len(dim)} SKUs | cobertura de filas: {cobertura:.2f}%")

    df["anio"] = df["fecha"].dt.year
    df["mes_num"] = df["fecha"].dt.month
    df["mes_nombre"] = df["mes_num"].map({6: "Junio", 7: "Julio"})
    df["dia_mes"] = df["fecha"].dt.day
    df["dia_semana_num"] = df["fecha"].dt.day_of_week + 1
    df["dia_semana"] = df["fecha"].dt.day_of_week.map(lambda i: DIAS_ES[i])
    df["semana_iso"] = df["fecha"].dt.isocalendar().week.astype(int)
    df["festivo"] = df["fecha"].dt.date.map(lambda d: d in FESTIVOS)
    df["festivo_nombre"] = df["fecha"].dt.date.map(lambda d: FESTIVOS.get(d))

    # Controles
    log("\nCONTROLES")
    log(f"  Filas duplicadas exactas:      {df.duplicated().sum():,}")
    log(f"  Nulos en fecha / ventas:       {df['fecha'].isna().sum():,} / {df['ventas_netas'].isna().sum():,}")
    log(f"  Ventas negativas (devol.):     {(df['ventas_netas'] < 0).sum():,}")
    log(f"  Rango de fechas:               {df['fecha'].min():%d/%m/%Y} a {df['fecha'].max():%d/%m/%Y}")
    log(f"  Días distintos:                {df['fecha'].nunique()}")
    log(f"  Clientes distintos:            {df['cliente_cod'].nunique():,}")
    log(f"  Materiales distintos:          {df['material_cod'].nunique():,}")
    log(f"  Cadenas modernas:              {df.loc[df['marketing'] == 'MODERNO', 'nombre_comercial'].nunique()}")
    mod = df[df["marketing"] == "MODERNO"]
    log(f"  Canal Moderno:                 {len(mod):,} filas | {mod['ventas_netas'].sum():,.2f} COP")

    assert len(df) == control["filas_total"], "Filas totales no coinciden con el control"
    assert abs(df["ventas_netas"].sum() - control["ventas_total"]) < 0.05, "Total no coincide"
    assert len(mod) == control["filas_moderno"], "Filas Moderno no coinciden"
    assert abs(mod["ventas_netas"].sum() - control["moderno"]["moderno_neto"]) < 0.05
    assert df["material_cod"].nunique() == control["skus"] == 216
    assert df.loc[df["marketing"] == "MODERNO", "material_cod"].nunique() == 135
    assert mod["cliente_cod"].nunique() == 286
    assert mod["nombre_comercial"].nunique() == 11

    df = df.sort_values(["fecha", "cliente_cod", "material_cod"]).reset_index(drop=True)
    df.to_parquet(STAGING / "ventas.parquet", index=False)
    log(f"\nGuardado: data/staging/ventas.parquet ({len(df):,} filas)")
    log("RESULTADO: INGESTA OK")
    log("=" * 78)
    (LOGS / "validacion.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # pragma: no cover
        log(f"\nERROR: {exc}")
        (LOGS / "validacion.txt").write_text("\n".join(LOG), encoding="utf-8")
        sys.exit(1)
