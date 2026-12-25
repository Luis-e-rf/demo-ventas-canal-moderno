"""
04_excel.py
===========
Genera el libro Excel de la demo sintética:
  output/Informe_Ventas_Canal_Moderno_DEMO.xlsx

Todas las cifras salen de data/curated y de los CSV sintéticos; no hay datos
reales ni nombres de empresas reales. El estilo replica el entregable original.

Uso:
  python python/04_excel.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
CUR = ROOT / "data" / "curated"
OUT = ROOT / "output"
CONTROL = ROOT / "data" / "raw" / "control_sintetico.json"
OUT.mkdir(parents=True, exist_ok=True)

NAVY, BLUE, ORANGE, GRAY = "#1F3864", "#2E75B6", "#C55A11", "#595959"
LIGHT, LGRAY, WHITE = "#D9E2F3", "#F2F2F2", "#FFFFFF"
GREEN, RED = "#548235", "#C00000"
EMPRESA = "ALIMENTOS DEMO S.A. · DEMO SINTÉTICA"


def es(v, dec=0):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "—"
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def cop_es(v, dec=0):
    return f"${es(v, dec)}"


def pct(v, dec=1):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "—"
    return f"{es(v, dec)}%"


def main() -> None:
    print("=" * 78)
    print("EXCEL DEMO SINTÉTICA — CANAL MODERNO")
    print("=" * 78)
    r = json.loads((CUR / "resumen.json").read_text(encoding="utf-8"))
    control = json.loads(CONTROL.read_text(encoding="utf-8"))
    cadenas = pd.read_csv(CUR / "analisis_cadenas.csv")
    clientes = pd.read_csv(CUR / "analisis_clientes.csv")
    productos = pd.read_csv(CUR / "analisis_productos.csv")
    categorias = pd.read_csv(CUR / "analisis_categorias.csv")
    dias = pd.read_csv(CUR / "analisis_dias.csv")
    devol = pd.read_csv(CUR / "analisis_devoluciones.csv")
    vista = pd.read_csv(CUR / "vw_ventas_canal_moderno.csv")
    marketing = pd.read_csv(CUR / "vw_marketing_resumen.csv")
    total, mod, conc, churn, dev, h = (r["total_compania"], r["moderno"], r["concentracion"],
                                       r["churn"], r["devoluciones"], r["hallazgos"])
    detalle = pd.read_csv(CUR / "vw_ventas_canal_moderno_detalle.csv", parse_dates=["fecha"])
    dev_mes = detalle[detalle["ventas_netas"] < 0].assign(mes=detalle["fecha"].dt.month).groupby("mes")["ventas_netas"].sum()
    dev_jun, dev_jul = float(dev_mes.get(6, 0)), float(dev_mes.get(7, 0))
    clientes_jun = int((clientes["bruto_junio"] > 0).sum())
    clientes_jul = int((clientes["bruto_julio"] > 0).sum())
    top_op = clientes[clientes["estado"] == "Activo"].sort_values("oportunidad_estimada", ascending=False)
    perdidos = clientes[clientes["estado"] == "Perdido"].sort_values("bruto_junio", ascending=False)
    nuevos = clientes[clientes["estado"] == "Nuevo"].sort_values("bruto_julio", ascending=False)
    pipeline = clientes[clientes["prioridad"].isin(["Alta", "Media", "Reactivar", "Desarrollar"])]["oportunidad_estimada"].sum()
    alta = clientes[clientes["prioridad"] == "Alta"]["oportunidad_estimada"].sum()
    media = clientes[clientes["prioridad"] == "Media"]["oportunidad_estimada"].sum()
    react = clientes[clientes["estado"] == "Perdido"]["oportunidad_estimada"].sum()
    desarr = clientes[clientes["estado"] == "Nuevo"]["oportunidad_estimada"].sum()
    nombre = lambda s: str(s).title()

    def cad(rank: int) -> str:
        return nombre(cadenas.loc[cadenas["rank_ventas"] == rank, "nombre_comercial"].iloc[0])

    c1, c2, c3, c4, c5 = [cad(i) for i in range(1, 6)]

    wb = xlsxwriter.Workbook(OUT / "Informe_Ventas_Canal_Moderno_DEMO.xlsx", {"nan_inf_to_errors": True})
    wb.set_properties({"title": "Ventas Canal Moderno — DEMO sintética",
                       "subject": "Portafolio · datos ficticios",
                       "author": "Proyecto demo", "company": "Datos sintéticos",
                       "comments": "Datos 100% ficticios generados con semilla fija. No contienen información real."})

    def F(**kw):
        base = {"font_name": "Calibri", "font_size": 9, "valign": "vcenter"}
        base.update(kw)
        return wb.add_format(base)

    f = {
        "hero": F(font_size=30, bold=True, font_color=WHITE, bg_color=NAVY, indent=1),
        "hero_sub": F(font_size=13, font_color=WHITE, bg_color=NAVY, indent=1),
        "hero_small": F(font_size=9, font_color=LIGHT, bg_color=NAVY, indent=1),
        "h1": F(font_size=20, bold=True, font_color=NAVY),
        "sub": F(font_size=9, italic=True, font_color=GRAY),
        "section": F(font_size=11, bold=True, font_color=WHITE, bg_color=BLUE, indent=1),
        "th": F(bold=True, font_color=WHITE, bg_color=NAVY, align="center", text_wrap=True,
                border=1, border_color=WHITE),
        "thl": F(bold=True, font_color=WHITE, bg_color=NAVY, align="left", text_wrap=True,
                 border=1, border_color=WHITE, indent=1),
        "txt": F(font_color=GRAY, align="left", border=1, border_color="#E7E6E6", indent=1),
        "txtb": F(font_color=NAVY, bold=True, align="left", border=1, border_color="#E7E6E6", indent=1),
        "center": F(font_color=GRAY, align="center", border=1, border_color="#E7E6E6"),
        "int": F(num_format="#,##0", align="right", font_color=GRAY, border=1, border_color="#E7E6E6"),
        "cop": F(num_format='$ #,##0', align="right", font_color=GRAY, border=1, border_color="#E7E6E6"),
        "copb": F(num_format='$ #,##0', align="right", font_color=NAVY, bold=True, border=1, border_color="#E7E6E6"),
        "pct": F(num_format='0.0"%"', align="right", font_color=GRAY, border=1, border_color="#E7E6E6"),
        "pct2": F(num_format='0.00"%"', align="right", font_color=GRAY, border=1, border_color="#E7E6E6"),
        "dec": F(num_format="#,##0.0", align="right", font_color=GRAY, border=1, border_color="#E7E6E6"),
        "note": F(font_size=8, italic=True, font_color=GRAY, text_wrap=True, valign="top"),
        "bullet": F(font_color="#333333", text_wrap=True, valign="top", indent=1),
        "link": F(font_size=10, font_color=BLUE, underline=1, indent=1),
        "card_l": F(font_size=8, bold=True, font_color=GRAY, bg_color="#EEF3FA", align="center"),
        "card_v": F(font_size=20, bold=True, font_color=NAVY, bg_color="#EEF3FA", align="center"),
        "card_s": F(font_size=8, font_color=GRAY, bg_color="#EEF3FA", align="center"),
        "red": F(bg_color="#FCE4D6"), "yellow": F(bg_color="#FFF2CC"),
        "green": F(bg_color="#E2EFDA"), "gray": F(bg_color="#EDEDED"),
        "concl_title": F(font_size=11, bold=True, font_color=NAVY, bg_color=LIGHT, text_wrap=True, indent=1),
        "concl_text": F(font_size=10, font_color="#333333", text_wrap=True, valign="top", indent=1),
        "code": F(font_name="Consolas", font_size=8, font_color="#333333"),
    }

    def titulo(ws, tit, sub, last=11):
        ws.hide_gridlines(2)
        ws.set_row(0, 6)
        ws.merge_range(1, 0, 1, last, tit, f["h1"]); ws.set_row(1, 30)
        ws.merge_range(2, 0, 2, last, sub, f["sub"])
        ws.merge_range(3, 0, 3, last, "Proyecto de portafolio · datos 100 % ficticios · cifras en COP", f["sub"])

    def seccion(ws, row, txt, last=11):
        ws.merge_range(row, 0, row, last, txt, f["section"]); ws.set_row(row, 21)

    def tabla(ws, row, col, headers, rows, fmts, widths=None, freeze=True, filtro=True):
        for j, v in enumerate(headers):
            ws.write(row, col + j, v, f["thl"] if j == 0 else f["th"])
        ws.set_row(row, 30)
        for i, vals in enumerate(rows):
            for j, v in enumerate(vals):
                if v is None or (isinstance(v, float) and pd.isna(v)):
                    ws.write_blank(row + 1 + i, col + j, None, fmts[j])
                elif isinstance(v, (int, float)) and not isinstance(v, bool):
                    ws.write_number(row + 1 + i, col + j, float(v), fmts[j])
                else:
                    ws.write(row + 1 + i, col + j, str(v), fmts[j])
        last_row = row + len(rows)
        if rows and filtro:
            ws.autofilter(row, col, last_row, col + len(headers) - 1)
        if freeze:
            ws.freeze_panes(row + 1, 0)
        if widths:
            for j, w in enumerate(widths):
                ws.set_column(col + j, col + j, w)
        return last_row

    def color_var(ws, r1, c1, r2, c2, vmin=-40, vmax=40):
        ws.conditional_format(r1, c1, r2, c2, {"type": "3_color_scale", "min_type": "num", "min_value": vmin,
                                                "min_color": "#F4B6B6", "mid_type": "num", "mid_value": 0,
                                                "mid_color": "#FFF2CC", "max_type": "num",
                                                "max_value": vmax, "max_color": "#C6E0B4"})

    def imp(ws, last=11):
        ws.set_landscape(); ws.set_paper(9); ws.set_margins(0.3, 0.3, 0.4, 0.4)
        ws.fit_to_pages(1, 0); ws.set_header("&L&8Alimentos Demo · DEMO sintética&C&8Canal Moderno 2024&R&8COP")

    # PORTADA
    ws = wb.add_worksheet("Portada")
    ws.hide_gridlines(2)
    ws.set_column("A:N", 9)
    for rr in range(0, 7):
        ws.set_row(rr, 19)
    ws.merge_range(0, 0, 0, 13, "", F(bg_color=NAVY))
    ws.merge_range(1, 0, 1, 13, EMPRESA, F(font_size=11, bold=True, font_color=LIGHT, bg_color=NAVY, indent=1))
    ws.merge_range(2, 0, 2, 13, "Ventas del Canal Moderno · Junio y Julio 2024", f["hero"]); ws.set_row(2, 46)
    ws.merge_range(3, 0, 3, 13, "Proyecto de portafolio · caso demo con datos sintéticos", f["hero_sub"]); ws.set_row(3, 26)
    ws.merge_range(4, 0, 4, 13, "Misma arquitectura, método y estilo que el análisis original; empresas, productos y cifras inventadas.",
                   f["hero_small"])
    ws.merge_range(5, 0, 5, 13, "Generado con Python · SQL (DuckDB) · Excel · Power BI · Datos 100 % ficticios", f["hero_small"])
    ws.set_row(5, 20)
    ws.merge_range(6, 0, 6, 13, "", F(bg_color=NAVY))
    cards = [
        ("Ventas compañía", f"${es(total['ventas']/1e9,1)} B", f"jun + jul · {es(control['filas_total'])} filas"),
        ("Canal Moderno", f"${es(mod['ventas']/1e9,1)} B", f"{pct(mod['share_pct'],2)} del total"),
        ("Variación Moderno", pct(mod['var_pct'],2), f"compañía {pct(total['var_pct'],2)}"),
        ("Clientes con facturación", es(churn['con_facturacion']), f"{int(mod['clientes'])} en el maestro"),
        ("SKUs con venta", es(mod['skus']), "de 216 materiales"),
        ("Pipeline comercial", f"${es(pipeline/1e9,2)} B", f"{pct(pipeline/mod['ventas']*100,1)} del canal"),
    ]
    for i, (lab, val, sub) in enumerate(cards):
        rr = 8 + (i // 3) * 4
        cc = (i % 3) * 5
        ws.merge_range(rr, cc, rr, cc + 3, lab.upper(), f["card_l"])
        ws.merge_range(rr + 1, cc, rr + 1, cc + 3, val, f["card_v"]); ws.set_row(rr + 1, 32)
        ws.merge_range(rr + 2, cc, rr + 2, cc + 3, sub, f["card_s"])
    ws.merge_range(17, 0, 17, 13, "Contenido", f["h1"]); ws.set_row(17, 26)
    enlaces = [("Resumen", "KPIs y lecturas clave"), ("Cadenas", f"{len(cadenas)} cadenas del canal"),
               ("Clientes", f"{len(clientes)} puntos, estado y prioridad"), ("Productos", f"{len(productos)} SKUs y Pareto"),
               ("Categorias", "Mix del portafolio"), ("Dias", f"Ventas por día y efecto {c2}"),
               ("Devoluciones", "Calidad de la venta"), ("Conclusiones", "5 conclusiones accionables"),
               ("Consolidado", "Mix de canales y reglas"), ("Vista_Canal_Moderno", "Vista requerida del Ejercicio 1"),
               ("Metodologia", "Método, límites y reproducibilidad"), ("Portada", "Volver al inicio")]
    for i, (hoja, desc) in enumerate(enlaces):
        rr = 19 + i // 2
        cc = 0 if i % 2 == 0 else 7
        ws.merge_range(rr, cc, rr, cc + 1, "", f["link"])
        ws.write_url(rr, cc, f"internal:'{hoja}'!A1", f["link"], f"→ {hoja}")
        ws.merge_range(rr, cc + 2, rr, cc + 5, desc, F(font_size=9, font_color=GRAY, indent=1))
    ws.merge_range(27, 0, 27, 13, "AVISO: los nombres de empresas, cadenas, productos y todas las cifras fueron generados con fines de demostración. "
                   "No corresponden a información real de ninguna compañía.", f["note"])
    ws.set_row(27, 30)
    ws.fit_to_pages(1, 1); ws.set_landscape(); ws.set_paper(9)
    ws.set_footer("&LPortada&RPrueba de portafolio · datos sintéticos")

    # RESUMEN
    ws = wb.add_worksheet("Resumen")
    titulo(ws, "Resumen ejecutivo", "Lo que vende el canal, cómo se concentra y dónde está la oportunidad")
    ws.set_column("A:A", 37); ws.set_column("B:F", 16); ws.set_column("G:G", 2); ws.set_column("H:R", 8)
    seccion(ws, 5, "Indicadores del periodo", 5)
    for j, hh in enumerate(["Indicador", "Junio", "Julio", "Total / actual", "Variación"]):
        ws.write(6, j, hh, f["thl"] if j == 0 else f["th"])
    ws.set_row(6, 26)
    filas = [
        ("Ventas netas compañía (COP)", total["junio"], total["julio"], total["ventas"], total["var_pct"], f["cop"], f["cop"], f["copb"], f["pct"]),
        ("Ventas netas Canal Moderno (COP)", mod["junio"], mod["julio"], mod["ventas"], mod["var_pct"], f["cop"], f["cop"], f["copb"], f["pct"]),
        ("Participación del Canal Moderno (%)", mod["junio"] / total["junio"] * 100, mod["julio"] / total["julio"] * 100, mod["share_pct"],
         mod["julio"] / total["julio"] * 100 - mod["junio"] / total["junio"] * 100, f["pct2"], f["pct2"], f["pct2"], f["pct"]),
        ("Clientes con facturación (Moderno)", clientes_jun, clientes_jul, churn["con_facturacion"], (clientes_jul / clientes_jun - 1) * 100, f["int"], f["int"], f["int"], f["pct"]),
        ("SKUs con venta (Moderno)", 135, 135, mod["skus"], 0, f["int"], f["int"], f["int"], f["pct"]),
        ("Devoluciones Moderno (COP)", dev_jun, dev_jul, dev["devoluciones"], (dev_jul / dev_jun - 1) * 100, f["cop"], f["cop"], f["copb"], f["pct"]),
    ]
    for i, vals in enumerate(filas):
        rr = 7 + i
        ws.write(rr, 0, vals[0], f["txt"])
        for j, fmt in enumerate(vals[5:], start=1):
            ws.write_number(rr, j, vals[j], fmt)
    ws.write(13, 0, "Pipeline comercial identificado (COP)", f["txt"])
    for j in range(1, 4):
        ws.write_blank(13, j, None, f["cop"])
    ws.write_number(13, 3, pipeline, f["copb"])
    ws.write(13, 4, f"{pct(pipeline / mod['ventas'] * 100, 1)} del canal", F(font_color=ORANGE, bold=True, align="right"))
    seccion(ws, 15, "Lecturas clave", 12)
    bullets = [
        f"1. El Canal Moderno aporta {pct(mod['share_pct'],2)} de la compañía y cae {pct(abs(mod['var_pct']),2)} frente a {pct(abs(total['var_pct']),2)} del total: es un canal estable y pequeño en volumen.",
        f"2. La concentración es alta: {nombre(cadenas.iloc[0]['nombre_comercial'])} ({pct(cadenas.iloc[0]['share_pct'],1)}), {nombre(cadenas.iloc[1]['nombre_comercial'])} ({pct(cadenas.iloc[1]['share_pct'],1)}) y {nombre(cadenas.iloc[2]['nombre_comercial'])} ({pct(cadenas.iloc[2]['share_pct'],1)}) reúnen {pct(conc['top3_pct'],1)} del canal; HHI {es(conc['hhi'])}.",
        f"3. La caída se concentra en {c3} ({cop_es(h['crecimiento_absoluto']['c3']/1e6,1)} M) y {c5} ({cop_es(h['crecimiento_absoluto']['c5']/1e6,1)} M). Sin ambas, el canal crece {pct(h['resto_sin_c3_c5']['var_pct'],1)}.",
        f"4. El portafolio está concentrado: el SKU líder pesa {pct(h['producto_lider']['share_pct'],1)} y crece {pct(h['producto_lider']['var_pct'],1)}; {conc['skus_para_80_pct']} SKUs explican el 80% de las ventas.",
        f"5. El viernes concentra {pct(h['viernes']['share_pct'],1)} del canal, pero {pct(h['viernes']['c2_share_pct'],1)} de ese viernes es {c2}: es un ciclo de pedidos, no demanda del consumidor.",
        f"6. Hay {int((clientes['prioridad']=='Alta').sum())} clientes de prioridad Alta con {cop_es(alta/1e6,0)} M COP de oportunidad y un pipeline total de {cop_es(pipeline/1e9,2)} B COP ({pct(pipeline/mod['ventas']*100,1)} del canal).",
    ]
    for i, txt in enumerate(bullets):
        ws.merge_range(16 + i, 0, 16 + i, 12, txt, f["bullet"]); ws.set_row(16 + i, 28)
    chart = wb.add_chart({"type": "column"})
    chart.add_series({"name": "Junio", "categories": "Cadenas!$B$7:$B$12", "values": "Cadenas!$C$7:$C$12", "fill": {"color": NAVY}, "gap": 60})
    chart.add_series({"name": "Julio", "categories": "Cadenas!$B$7:$B$12", "values": "Cadenas!$D$7:$D$12", "fill": {"color": ORANGE}, "gap": 60})
    chart.set_title({"name": "Top 6 cadenas: junio vs. julio", "name_font": {"size": 11, "bold": True, "color": NAVY}})
    chart.set_legend({"position": "bottom", "font": {"size": 8}})
    chart.set_chartarea({"border": {"none": True}}); chart.set_plotarea({"border": {"none": True}})
    chart.set_x_axis({"num_font": {"size": 8, "rotation": -20}, "line": {"color": "#BFBFBF"}})
    chart.set_y_axis({"num_format": '$ #,##0.0,," M"', "num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E7E6E6"}}})
    chart.set_size({"width": 720, "height": 250}); ws.insert_chart("H7", chart)
    ws.merge_range(24, 0, 24, 12, "Fuente: data/raw sintética → data/curated → este libro. Datos 100% ficticios generados con semilla fija (ver Metodología).", f["note"])
    imp(ws); ws.set_footer("&LResumen ejecutivo&RPrueba de portafolio · datos sintéticos")

    # CADENAS
    ws = wb.add_worksheet("Cadenas")
    titulo(ws, "Desempeño por cadena", f"{len(cadenas)} cadenas del Canal Moderno: ventas, crecimiento y cuadrante de acción", 15)
    seccion(ws, 5, "Ranking de cadenas", 15)
    headers = ["#", "Cadena", "Junio", "Julio", "Total", "Var %", "Share %", "Share acum.", "Puntos", "SKUs", "Días prom. cliente", "SKUs prom. cliente", "Cuadrante", "Acción"]
    rows = []
    for _, x in cadenas.iterrows():
        rows.append([int(x["rank_ventas"]), nombre(x["nombre_comercial"]), x["ventas_junio"], x["ventas_julio"], x["ventas_total"],
                     x["var_pct"], x["share_pct"], x["share_acumulado"], int(x["puntos"]), int(x["skus"]),
                     x["dias_promedio_cliente"] if pd.notna(x["dias_promedio_cliente"]) else None,
                     x["skus_promedio_cliente"] if pd.notna(x["skus_promedio_cliente"]) else None,
                     x["cuadrante"], x["accion"]])
    fmts = [f["center"], f["txtb"], f["cop"], f["cop"], f["copb"], f["pct"], f["pct"], f["pct"], f["int"], f["int"], f["dec"], f["dec"], f["txt"], f["txt"]]
    fin = tabla(ws, 6, 0, headers, rows, fmts, widths=[4, 34, 15, 15, 16, 9, 9, 9, 8, 7, 11, 10, 12, 38])
    color_var(ws, 7, 5, fin, 5, -40, 40)
    ws.conditional_format(7, 12, fin, 12, {"type": "text", "criteria": "containing", "value": "Recuperar", "format": f["red"]})
    ws.conditional_format(7, 12, fin, 12, {"type": "text", "criteria": "containing", "value": "Proteger", "format": f["green"]})
    ws.conditional_format(7, 12, fin, 12, {"type": "text", "criteria": "containing", "value": "Desarrollar", "format": f["yellow"]})
    ws.merge_range(21, 0, 21, 15, f"Lectura: {c1} y {c2} sostienen el canal; {c3} y {c5} explican el retroceso. "
                   "La cobertura se mide con puntos con facturación, no con códigos históricos del maestro.", f["note"]); ws.set_row(21, 30)
    chart = wb.add_chart({"type": "bar"})
    chart.add_series({"name": "Ventas totales", "categories": "Cadenas!$B$7:$B$19", "values": "Cadenas!$E$7:$E$19",
                      "fill": {"color": NAVY}, "data_labels": {"value": True, "num_format": '$ #,##0.0,," M"', "font": {"size": 7}}})
    chart.set_title({"name": "Ventas por cadena (COP)", "name_font": {"size": 11, "bold": True, "color": NAVY}})
    chart.set_legend({"none": True}); chart.set_chartarea({"border": {"none": True}}); chart.set_plotarea({"border": {"none": True}})
    chart.set_y_axis({"num_font": {"size": 8}, "line": {"color": "#BFBFBF"}})
    chart.set_x_axis({"num_format": '$ #,##0.0,," M"', "num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E7E6E6"}}})
    chart.set_size({"width": 760, "height": 330}); ws.insert_chart("P6", chart)
    imp(ws); ws.set_footer("&LCadenas&RPrueba de portafolio · datos sintéticos")

    # CLIENTES
    ws = wb.add_worksheet("Clientes")
    titulo(ws, "Clientes del Canal Moderno", f"{len(clientes)} puntos: {churn['activos']} activos, {churn['nuevos']} nuevos, {churn['perdidos']} perdidos y {churn['solo_devoluciones']} sin facturación (solo devoluciones)", 15)
    ws.merge_range(4, 0, 4, 15, "Oportunidad = recuperación vs. junio + brecha de cobertura + brecha de surtido, con tope de una vez la venta actual. "
                   "Los puntos sin facturación no se proyectan: se marcan para depuración del maestro.", f["note"]); ws.set_row(4, 26)
    headers = ["#", "Cliente", "Cadena", "Estado", "Prioridad", "Junio", "Julio", "Total", "Var % fact.", "Días", "SKUs", "Oportunidad", "Acción sugerida"]
    rows = []
    for i, (_, x) in enumerate(clientes.reset_index(drop=True).iterrows(), start=1):
        rows.append([i, x["cliente"], nombre(x["nombre_comercial"]), x["estado"], x["prioridad"], x["ventas_junio"], x["ventas_julio"],
                     x["ventas_total"], x["var_bruto_pct"] if x["estado"] == "Activo" else None, int(x["dias_activos"]), int(x["skus"]),
                     x["oportunidad_estimada"] if x["estado"] != "Solo devoluciones" else 0, x["accion_sugerida"]])
    fmts = [f["center"], f["txtb"], f["txt"], f["center"], f["center"], f["cop"], f["cop"], f["copb"], f["pct"], f["int"], f["int"], f["cop"], f["txt"]]
    fin = tabla(ws, 5, 0, headers, rows, fmts, widths=[4, 42, 30, 17, 11, 15, 15, 16, 10, 7, 7, 16, 42])
    color_var(ws, 6, 8, fin, 8, -100, 100)
    for val, fmt in [("Perdido", f["red"]), ("Nuevo", f["green"]), ("Solo devoluciones", f["gray"])]:
        ws.conditional_format(6, 3, fin, 3, {"type": "text", "criteria": "containing", "value": val, "format": fmt})
    for val, fmt in [("Alta", f["red"]), ("Media", f["yellow"]), ("Reactivar", f["yellow"]), ("Desarrollar", f["green"]), ("Depurar", f["gray"])]:
        ws.conditional_format(6, 4, fin, 4, {"type": "text", "criteria": "containing", "value": val, "format": fmt})
    imp(ws); ws.set_footer("&LClientes&RPrueba de portafolio · datos sintéticos")

    # PRODUCTOS
    ws = wb.add_worksheet("Productos")
    titulo(ws, "Desempeño de productos", f"135 SKUs: {conc['skus_para_80_pct']} explican 80% de la venta; top 10 = {pct(conc['top10_sku_share_pct'],1)}", 15)
    headers = ["#", "Código", "Material", "Categoría", "Marca", "Junio", "Julio", "Total", "Var %", "Share %", "Acum.", "Clientes", "Días", "Cuadrante", "Acción"]
    rows = []
    for _, x in productos.iterrows():
        rows.append([int(x["rank_ventas"]), x["material_cod"], x["material"], nombre(x["categoria"]), nombre(x["marca"]),
                     x["ventas_junio"], x["ventas_julio"], x["ventas_total"], x["var_pct"], x["share_pct"], x["share_acumulado"],
                     int(x["clientes"]), int(x["dias_con_venta"]), x["cuadrante"], x["accion"]])
    fmts = [f["center"], f["center"], f["txtb"], f["txt"], f["txt"], f["cop"], f["cop"], f["copb"], f["pct"], f["pct"], f["pct"], f["int"], f["int"], f["txt"], f["txt"]]
    fin = tabla(ws, 5, 0, headers, rows, fmts, widths=[4, 9, 42, 20, 17, 14, 14, 15, 9, 8, 8, 8, 6, 12, 36])
    color_var(ws, 6, 8, fin, 8, -50, 50)
    for val, fmt in [("Estrella", f["green"]), ("Maduro", f["yellow"]), ("Crecimiento", f["yellow"]), ("Rezagado", f["gray"])]:
        ws.conditional_format(6, 13, fin, 13, {"type": "text", "criteria": "containing", "value": val, "format": fmt})
    imp(ws); ws.set_footer("&LProductos&RPrueba de portafolio · datos sintéticos")

    # CATEGORIAS
    ws = wb.add_worksheet("Categorias")
    titulo(ws, "Categorías", "11 categorías del portafolio: participación, crecimiento y concentración", 9)
    headers = ["#", "Categoría", "Junio", "Julio", "Total", "Var %", "Share %", "SKUs", "Clientes"]
    rows = []
    for i, (_, x) in enumerate(categorias.iterrows(), start=1):
        rows.append([i, nombre(x["categoria"]), x["ventas_junio"], x["ventas_julio"], x["ventas_total"], x["var_pct"], x["share_pct"], int(x["skus"]), int(x["clientes"])])
    fmts = [f["center"], f["txtb"], f["cop"], f["cop"], f["copb"], f["pct"], f["pct"], f["int"], f["int"]]
    fin = tabla(ws, 5, 0, headers, rows, fmts, widths=[4, 33, 16, 16, 17, 10, 9, 7, 8])
    color_var(ws, 6, 5, fin, 5, -50, 50)
    imp(ws); ws.set_footer("&LCategorías&RPrueba de portafolio · datos sintéticos")

    # DIAS
    ws = wb.add_worksheet("Dias")
    titulo(ws, "Ventas por día de la semana", f"El calendario de pedidos explica el patrón: viernes {pct(h['viernes']['share_pct'],1)}, pero {pct(h['viernes']['c2_share_pct'],1)} es {c2}", 11)
    ws.merge_range(4, 0, 4, 11, f"Promedios sobre días no festivos con registro. La columna «Sin {c2}» excluye a la cadena que concentra sus CEDIs en viernes.", f["note"])
    headers = ["Día", "Días calendario", "Días no festivos", "Ventas totales", "Share %", "Promedio no festivo", f"Ventas sin {c2}", f"Share sin {c2}", f"Promedio sin {c2}"]
    rows = []
    for _, x in dias.iterrows():
        rows.append([x["dia_semana"], int(x["dias_calendario"]), int(x["dias_no_festivos"]), x["ventas_total"], x["share_pct"],
                     x["promedio_no_festivo"], x["ventas_ex_c2"], x["share_ex_c2_pct"], x["promedio_ex_c2"]])
    fmts = [f["txtb"], f["int"], f["int"], f["copb"], f["pct"], f["cop"], f["cop"], f["pct"], f["cop"]]
    fin = tabla(ws, 5, 0, headers, rows, fmts, widths=[13, 10, 12, 18, 9, 18, 18, 11, 18], freeze=False, filtro=False)
    chart = wb.add_chart({"type": "column"})
    chart.add_series({"name": "Total canal", "categories": "Dias!$A$6:$A$12", "values": "Dias!$D$6:$D$12", "fill": {"color": NAVY}, "gap": 50})
    chart.add_series({"name": f"Sin {c2}", "categories": "Dias!$A$6:$A$12", "values": "Dias!$G$6:$G$12", "fill": {"color": ORANGE}, "gap": 50})
    chart.set_title({"name": f"Ventas por día: total vs. sin {c2}", "name_font": {"size": 11, "bold": True, "color": NAVY}})
    chart.set_legend({"position": "bottom", "font": {"size": 8}}); chart.set_chartarea({"border": {"none": True}}); chart.set_plotarea({"border": {"none": True}})
    chart.set_x_axis({"num_font": {"size": 9}, "line": {"color": "#BFBFBF"}})
    chart.set_y_axis({"num_format": '$ #,##0.0,," M"', "num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E7E6E6"}}})
    chart.set_size({"width": 780, "height": 340}); ws.insert_chart("K5", chart)
    ws.merge_range(15, 0, 15, 12, f"Viernes: {pct(h['viernes']['share_pct'],1)} del canal. {c2} aporta {pct(h['viernes']['c2_share_pct'],1)} de ese viernes. "
                   f"Sin {c2}, el viernes cae a {pct(h['viernes']['ex_share_pct'],1)} y martes ({pct(h['martes_ex_share_pct'],1)}) y miércoles ({pct(h['miercoles_ex_share_pct'],1)}) lideran el canal.", f["note"])
    ws.set_row(15, 30)
    imp(ws); ws.set_footer("&LDías&RPrueba de portafolio · datos sintéticos")

    # DEVOLUCIONES
    ws = wb.add_worksheet("Devoluciones")
    titulo(ws, "Devoluciones", f"Tasa del canal: {pct(dev['tasa_pct'],2)} del bruto; {nombre(r['devoluciones']['mayor_devolucion_cadena'])} concentra la mayor devolución absoluta", 9)
    headers = ["#", "Cadena", "Facturación bruta", "Devoluciones", "Venta neta", "Tasa devolución"]
    rows = []
    for i, (_, x) in enumerate(devol.iterrows(), start=1):
        rows.append([i, nombre(x["nombre_comercial"]), x["bruto"], x["devoluciones"], x["neto"], x["tasa_devolucion_pct"]])
    fmts = [f["center"], f["txtb"], f["cop"], f["cop"], f["copb"], f["pct2"]]
    fin = tabla(ws, 5, 0, headers, rows, fmts, widths=[4, 36, 18, 16, 17, 12], freeze=False, filtro=False)
    color_var(ws, 6, 5, fin, 5, 0, 20)
    ws.merge_range(20, 0, 20, 10, f"Total canal: bruto {cop_es(devol['bruto'].sum())} COP; devoluciones {cop_es(devol['devoluciones'].sum())} COP; neto {cop_es(devol['neto'].sum())} COP. "
                   f"Los {churn['solo_devoluciones']} puntos sin facturación aportan {cop_es(h['dormidos']['devoluciones'])} COP en notas crédito.", f["note"]); ws.set_row(20, 30)
    imp(ws); ws.set_footer("&LDevoluciones&RPrueba de portafolio · datos sintéticos")

    # CONCLUSIONES
    ws = wb.add_worksheet("Conclusiones")
    titulo(ws, "5 conclusiones para la toma de decisiones", "Hallazgos cuantificados y acciones sugeridas sobre el Canal Moderno", 11)
    ws.set_column("A:A", 4); ws.set_column("B:B", 8); ws.set_column("C:L", 12)
    concl = [
        (f"El Canal Moderno es estratégico y estable, pero está concentrado en tres cadenas.",
         f"Aporta {pct(mod['share_pct'],2)} de la compañía y cae {pct(abs(mod['var_pct']),2)} frente a {pct(abs(total['var_pct']),2)} del total. "
         f"Las tres primeras cadenas concentran {pct(conc['top3_pct'],1)}; el HHI es {es(conc['hhi'])}.",
         "Plan de cuentas por cadena con objetivos mensuales, revisión quincenal de sell-out y abasto, y alertas tempranas por punto."),
        (f"La caída no es generalizada: {c3} y {c5} explican el retroceso; el resto crece.",
         f"{c3} pierde {cop_es(abs(h['crecimiento_absoluto']['c3'])/1e6,1)} M COP y {c5} {cop_es(abs(h['crecimiento_absoluto']['c5'])/1e6,1)} M. "
         f"Sin ellas, el canal pasa de {cop_es(h['resto_sin_c3_c5']['junio']/1e9,2)} B a {cop_es(h['resto_sin_c3_c5']['julio']/1e9,2)} B (+{pct(h['resto_sin_c3_c5']['var_pct'],1)}).",
         f"Plan de recuperación de 60 días para {c3} y {c5}; replicar el playbook de {c2} y {c1}."),
        ("El portafolio está concentrado y depende del SKU líder; atunes crece y mascotas pierde tracción.",
         f"El SKU líder vende {cop_es(h['producto_lider']['ventas']/1e9,2)} B COP ({pct(h['producto_lider']['share_pct'],1)} del canal) y crece {pct(h['producto_lider']['var_pct'],1)}. "
         f"{conc['skus_para_80_pct']} SKUs explican 80%. Atunes crece {pct(h['atunes']['var_pct'],0)}; mascotas cae {pct(abs(h['mascotas']['var_pct']),1)}.",
         "Proteger abasto del SKU líder; escalar atunes; plan de recuperación de mascotas con surtido, promoción y exhibición; revisar SKUs rezagados."),
        (f"El día de la semana es un efecto de ciclo de pedidos, no de demanda del consumidor.",
         f"Viernes concentra {pct(h['viernes']['share_pct'],1)} del canal, pero {c2} aporta {pct(h['viernes']['c2_share_pct'],1)} de ese viernes. "
         f"Sin {c2}, el viernes representa {pct(h['viernes']['ex_share_pct'],1)}, y martes ({pct(h['martes_ex_share_pct'],1)}) y miércoles ({pct(h['miercoles_ex_share_pct'],1)}) casi lo igualan.",
         "Alinear inventario, transporte y visitas al calendario de cada cadena; no usar el promedio del canal para planear demanda diaria."),
        (f"Hay un pipeline concreto de oportunidad y {churn['solo_devoluciones']} puntos que primero deben depurarse.",
         f"{int((clientes['prioridad']=='Alta').sum())} clientes de prioridad Alta concentran {cop_es(alta/1e6,0)} M COP ({pct(alta/mod['ventas']*100,1)} del canal). "
         f"Pipeline total: {cop_es(pipeline/1e9,2)} B COP ({pct(pipeline/mod['ventas']*100,1)}). Además, {churn['solo_devoluciones']} puntos no facturan.",
         "Asignar los clientes Alta a un plan con dueño y fecha; activar perdidos y consolidar nuevos; depurar el maestro de puntos sin facturación."),
    ]
    rr = 5
    for i, (tit, ev, acc) in enumerate(concl, start=1):
        ws.write(rr, 0, i, F(font_size=16, bold=True, font_color=WHITE, bg_color=ORANGE, align="center"))
        ws.merge_range(rr, 1, rr, 11, tit, f["concl_title"]); ws.set_row(rr, 32)
        ws.merge_range(rr + 1, 1, rr + 1, 11, "Evidencia: " + ev, f["concl_text"]); ws.set_row(rr + 1, 34)
        ws.merge_range(rr + 2, 1, rr + 2, 11, "Acción: " + acc, f["concl_text"]); ws.set_row(rr + 2, 30)
        ws.set_row(rr + 3, 6); rr += 4
    seccion(ws, rr, "Pipeline de oportunidad", 11)
    filas = [
        ["Alta prioridad", int((clientes["prioridad"] == "Alta").sum()), alta, alta / mod["ventas"] * 100, "Plan de recuperación con dueño y fecha"],
        ["Prioridad media", int((clientes["prioridad"] == "Media").sum()), media, media / mod["ventas"] * 100, "Aumentar frecuencia / surtido"],
        ["Reactivar perdidos", int(churn["perdidos"]), react, react / mod["ventas"] * 100, "Contacto y recuperación del pedido"],
        ["Desarrollar nuevos", int(churn["nuevos"]), desarr, desarr / mod["ventas"] * 100, "Consolidar surtido y frecuencia"],
        ["Total", int((clientes["prioridad"] == "Alta").sum() + (clientes["prioridad"] == "Media").sum() + churn["perdidos"] + churn["nuevos"]),
         pipeline, pipeline / mod["ventas"] * 100, "Pipeline comercial 90 días"],
    ]
    for j, hh in enumerate(["Palanca", "Clientes", "COP", "% del canal", "Acción"]):
        ws.write(rr + 1, j + 1, hh, f["thl"] if j == 0 else f["th"])
    for i, vals in enumerate(filas):
        for j, val in enumerate(vals):
            fmt = f["txtb"] if j == 0 else (f["int"] if j == 1 else (f["copb"] if j == 2 else (f["pct"] if j == 3 else f["txt"])))
            ws.write(rr + 2 + i, j + 1, val, fmt)
    ws.merge_range(rr + 8, 0, rr + 8, 11, "La oportunidad es un ranking de gestión, no un presupuesto: usa mediana de la cadena, venta promedio del cliente y tope de una vez su venta actual. "
                   f"Los {churn['solo_devoluciones']} puntos sin facturación no se incluyen en el pipeline hasta validar su operación.", f["note"]); ws.set_row(rr + 8, 28)
    imp(ws); ws.set_footer("&LConclusiones&RPrueba de portafolio · datos sintéticos")

    # VISTA CANAL MODERNO (Ejercicio 1.3)
    ws = wb.add_worksheet("Vista_Canal_Moderno")
    ws.hide_gridlines(2)
    ws.merge_range(0, 0, 0, 7, "Vista requerida — vw_ventas_canal_moderno", F(font_size=14, bold=True, font_color=NAVY)); ws.set_row(0, 24)
    ws.merge_range(1, 0, 1, 7, f"Agrupada por día del mes, material, cliente y canal; ventas netas en COP. {len(vista):,} filas | {cop_es(vista['ventas_netas'].sum())} COP. Filtro: Marketing = 'MODERNO' (T02).", f["note"])
    ws.set_row(1, 24)
    for j, hh in enumerate(["Día del mes", "Código material", "Material", "Código cliente", "Cliente", "Código canal", "Canal de distribución", "Ventas netas"]):
        ws.write(2, j, hh, f["th"])
    ws.set_row(2, 30)
    for i, (_, x) in enumerate(vista.iterrows()):
        rr = 3 + i
        ws.write_number(rr, 0, int(x["dia_mes"]), f["center"])
        ws.write_string(rr, 1, str(x["material_cod"]), f["center"])
        ws.write_string(rr, 2, str(x["material"]), f["txt"])
        ws.write_string(rr, 3, str(x["cliente_cod"]), f["center"])
        ws.write_string(rr, 4, str(x["cliente"]), f["txt"])
        ws.write_string(rr, 5, str(x["canal_cod"]), f["center"])
        ws.write_string(rr, 6, str(x["canal_distribucion"]), f["txt"])
        ws.write_number(rr, 7, float(x["ventas_netas"]), f["cop"])
    last = 2 + len(vista)
    ws.autofilter(2, 0, last, 7); ws.freeze_panes(3, 0)
    for j, w in enumerate([10, 11, 46, 11, 46, 9, 20, 18]):
        ws.set_column(j, j, w)
    ws.merge_range(last + 2, 0, last + 2, 7, "La vista agrupa por día del mes (1–31): junio y julio comparten día. El detalle por fecha está en vw_ventas_canal_moderno_detalle.", f["note"])
    imp(ws); ws.set_footer("&LVista Canal Moderno&RPrueba de portafolio · datos sintéticos")

    # CONSOLIDADO
    ws = wb.add_worksheet("Consolidado")
    titulo(ws, "Consolidado y cuadre de fuentes", "Ejercicio 1.1: unión de los dos planos sintéticos y control de totales", 10)
    seccion(ws, 5, "1. Auditoría de archivos", 10)
    raw = ROOT / "data" / "raw"
    archivos_audit = [
        ("ventas_junio_2024.csv", "Moderno · junio", "01/06/2024 – 30/06/2024"),
        ("ventas_julio_2024.csv", "Moderno · julio", "01/07/2024 – 31/07/2024"),
        ("ventas_otros_junio_2024.csv", "Otros canales · junio", "01/06/2024 – 30/06/2024"),
        ("ventas_otros_julio_2024.csv", "Otros canales · julio", "01/07/2024 – 31/07/2024"),
    ]
    headers = ["Archivo", "Alcance", "Periodo", "Filas válidas", "Ventas netas (COP)"]
    rows = []
    for fn, scope, per in archivos_audit:
        path = raw / fn
        if path.exists():
            tmp = pd.read_csv(path, usecols=["ventas_netas"], encoding="utf-8-sig")
            rows.append([fn, scope, per, len(tmp), float(tmp["ventas_netas"].sum())])
        else:
            rows.append([fn, scope, per, 0, 0.0])
    rows.append(["Consolidado", "Todos los canales", "01/06/2024 – 31/07/2024", int(control["filas_total"]), total["ventas"]])
    fmts = [f["txtb"], f["txt"], f["txt"], f["int"], f["copb"]]
    fin = tabla(ws, 6, 0, headers, rows, fmts, widths=[27, 20, 25, 13, 20], freeze=False, filtro=False)
    seccion(ws, 13, "2. Ventas por mes", 10)
    headers = ["Mes", "Filas", "Clientes", "SKUs", "Ventas netas", "Var % vs. mes anterior"]
    rows = [["Junio", 0, 0, 0, total["junio"], None], ["Julio", 0, 0, 0, total["julio"], (total["julio"] / total["junio"] - 1) * 100]]
    staging = ROOT / "data" / "staging" / "ventas.parquet"
    if staging.exists():
        st = pd.read_parquet(staging, columns=["mes_num", "cliente_cod", "material_cod", "ventas_netas"])
        for i, m in enumerate([6, 7], start=0):
            sub = st[st["mes_num"] == m]
            rows[i][1] = len(sub); rows[i][2] = int(sub["cliente_cod"].nunique()); rows[i][3] = int(sub["material_cod"].nunique())
    fmts = [f["txtb"], f["int"], f["int"], f["int"], f["copb"], f["pct"]]
    fin2 = tabla(ws, 14, 0, headers, rows, fmts, freeze=False, filtro=False)
    seccion(ws, 18, "3. Ventas por canal de marketing", 10)
    headers = ["Código", "Marketing", "Junio", "Julio", "Total", "Var %", "Share %", "Clientes", "SKUs"]
    rows = []
    for _, x in marketing.iterrows():
        rows.append([x["marketing_cod"], x["marketing"], x["ventas_junio"], x["ventas_julio"], x["ventas_total"], x["var_pct"], x["share_pct"], int(x["clientes"]), int(x["skus"])])
    fmts = [f["center"], f["txtb"], f["cop"], f["cop"], f["copb"], f["pct"], f["pct"], f["int"], f["int"]]
    fin3 = tabla(ws, 19, 0, headers, rows, fmts, freeze=False, filtro=False)
    color_var(ws, 20, 5, fin3, 5, -30, 30)
    seccion(ws, 38, "4. Reglas de consolidación", 10)
    reglas = [
        "Los archivos son 100% sintéticos, generados con semilla fija y sin relación con datos reales.",
        f"Se consolidan junio y julio en un hecho único ({es(control['filas_total'])} filas, {cop_es(total['ventas'])}) y se conserva la trazabilidad por mes y archivo.",
        "Los códigos de material cruzan 100% contra una maestra sintética de 216 productos (135 con venta en el Canal Moderno).",
        "El filtro del canal es Marketing = 'MODERNO' (T02); no se usa 'Cuentas Claves', que mezcla canales.",
        "La vista agrupada y la vista del Canal Moderno suman exactamente el total del hecho: la agrupación no pierde ni duplica.",
    ]
    for i, txt in enumerate(reglas):
        ws.merge_range(39 + i, 0, 39 + i, 10, "• " + txt, f["bullet"]); ws.set_row(39 + i, 24)
    imp(ws); ws.set_footer("&LConsolidado&RPrueba de portafolio · datos sintéticos")

    # METODOLOGIA
    ws = wb.add_worksheet("Metodologia")
    titulo(ws, "Metodología y supuestos", "Proyecto de portafolio: gemelo sintético del caso original", 8)
    ws.set_column("A:A", 25); ws.set_column("B:I", 16)
    bloques = [
        ("Advertencia", "Todos los datos de este libro son ficticios y se generaron desde cero con Python. No provienen de archivos reales ni contienen información confidencial. "
         "El objetivo es mostrar el método, el modelo y el diseño de solución sin exponer datos de clientes."),
        ("Generador", f"python/00_generar_datos_sinteticos.py crea {es(control['filas_total'])} filas con semilla {control.get('seed','fija')}: {len(cadenas)} cadenas del Canal Moderno, {int(mod['clientes'])} puntos, {int(mod['skus'])} SKUs, {int(total['skus'])} materiales, {len(marketing)} canales de marketing y {len(pd.read_csv(CUR / 'dim_canal.csv'))} canales de distribución. "
         "Los patrones (concentración, comportamiento semanal, mix, devoluciones, churn) se diseñan con parámetros explicables."),
        ("Canal Moderno", f"Marketing = 'MODERNO' (T02). En la demo son {len(cadenas)} cadenas: " + ", ".join(nombre(x) for x in cadenas["nombre_comercial"]) + ". "
         "No se usa 'Cuentas Claves' de distribución porque mezcla canales de marketing."),
        ("Ventas netas", "Incluyen notas crédito (valores negativos). No hay unidades ni kilos: el análisis es monetario. Para separar actividad de devoluciones, el estado del cliente se calcula con facturación bruta."),
        ("Días y festivos", "Se excluyen del promedio 03/06 (Corpus Christi), 10/06 (Sagrado Corazón), 01/07 (San Pedro y San Pablo) y 20/07 (Independencia)."),
        ("Efecto calendario", f"El patrón semanal se analiza con el total del canal y con el total excluyendo a {c2}, cuyos CEDIs concentran pedidos los viernes. La diferencia separa ciclo de pedidos de demanda."),
        ("Modelo de oportunidad", "Oportunidad = recuperación vs. junio + brecha de cobertura (días faltantes frente a la mediana de la cadena × venta promedio día) + brecha de surtido (SKUs faltantes × venta promedio SKU). Cada brecha se acota a una vez la venta actual. "
         "Para perdidos se usa la facturación de junio; para nuevos, la de julio. Los puntos solo-devoluciones se depuran y no se proyectan."),
        ("Control de calidad", f"Cuadre exacto del consolidado: {es(total['ventas'])} COP. La vista agrupada y la vista del Canal Moderno suman el mismo total. "
         "La suma de los CSV de Power BI coincide con el análisis y el libro."),
        ("Reproducibilidad", "Desde la raíz del repo: python python/00_generar_datos_sinteticos.py; python python/01_ingesta_limpieza.py; python python/02_modelo_sql.py; python python/03_analisis.py; python python/04_excel.py; python python/05_preparar_powerbi.py. "
         "Todas las rutas son relativas al proyecto (funciona igual en Windows, macOS o Linux)."),
        ("Power BI", "El proyecto de powerbi/ incluye el modelo de 6 tablas, 4 relaciones y 18 medidas. Usa el parámetro RutaDatos para localizar powerbi/data. En Windows, edita RutaDatos a la carpeta powerbi/data de tu copia (por defecto apunta a C:\\demo\\ventas-canal-moderno\\powerbi\\data) y pulsa Refrescar."),
        ("Limitaciones", "Dos meses no permiten estacionalidad anual; sin unidades no se descompone precio/volumen; sin sell-out ni inventario se mide facturación a la cadena. La oportunidad es un ranking de gestión, no un presupuesto."),
    ]
    rr = 5
    for lab, txt in bloques:
        ws.write(rr, 0, lab, F(font_size=9, bold=True, font_color=NAVY))
        ws.merge_range(rr, 1, rr, 8, txt, F(font_size=9, font_color="#333333", text_wrap=True, valign="top"))
        ws.set_row(rr, max(28, 15 * (len(txt) // 150 + 1)))
        rr += 1
    imp(ws); ws.set_footer("&LMetodología&RPrueba de portafolio · datos sintéticos")

    wb.close()
    print(f"Archivo generado: {OUT / 'Informe_Ventas_Canal_Moderno_DEMO.xlsx'}")
    print("RESULTADO: EXCEL DEMO OK")


def _mdash(v, d=1):
    return es(v, d)


if __name__ == "__main__":
    main()
