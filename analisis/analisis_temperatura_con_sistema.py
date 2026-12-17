"""Análisis de las dos semanas de medición con piso radiante encendido.

Fuente única: proyecto_octave/datos/HORARIOS_DATOS_CONSISTEMA_2_semanas.xlsx
(hojas "PISO RADIENTE 1°SEMANA " y "PISO RADIENTE 2°SEMANA ").

Qué calcula:
  1. Temperatura del piso en tres puntos (centro, extremo, puerta) y sus
     diferencias pareadas (prueba t pareada e IC 95 %).
  2. Diferencia entre la temperatura operativa interior y la exterior.
  3. Un modelo de regresión por cada toma (semana) y otro conjunto:
       Top = b0 + b1*Tw + b2*Te + zona + horario
     con errores estándar robustos a autocorrelación (Newey-West, 3 rezagos),
     porque los registros están cada 5 minutos.
  4. Proporción de lecturas con Top >= 18 °C (mínimo OMS) por horario.

Uso:  python3 analisis/analisis_temperatura_con_sistema.py
Salida: analisis/resultados_temperatura_con_sistema.json y .txt,
        figuras/temp_puntos_piso.png, figuras/temp_horario.png
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
XLSX = RAIZ / "proyecto_octave/datos/HORARIOS_DATOS_CONSISTEMA_2_semanas.xlsx"

# Columnas de cada hoja (fila 6 del Excel en adelante)
COLS = {
    "PISO RADIENTE 1°SEMANA ": dict(fecha=0, horario=2, hora=3, zona=4, caldera=5, salida=6, entrada=7,
                                     ta=8, tr=9, top=10, centro=14, extremo=15, puerta=16, te=19),
    "PISO RADIENTE 2°SEMANA ": dict(fecha=0, horario=2, hora=3, zona=4, caldera=5, salida=6, entrada=7,
                                     ta=8, tr=9, top=10, centro=12, extremo=13, puerta=14, te=17),
}


def leer():
    partes = []
    for k, (hoja, c) in enumerate(COLS.items(), start=1):
        crudo = pd.read_excel(XLSX, sheet_name=hoja, header=None, skiprows=6)
        d = pd.DataFrame({n: crudo[i] for n, i in c.items()})
        d = d[d["zona"].isin(["P1", "P2", "P3"])].copy()
        for n in ["caldera", "salida", "entrada", "ta", "tr", "top", "centro", "extremo", "puerta", "te"]:
            d[n] = pd.to_numeric(d[n], errors="coerce")
        d["horario"] = d["horario"].str.strip().str.lower().map({"mañana": "Mañana", "tarde": "Tarde", "noche": "Noche"})
        d["semana"] = k
        partes.append(d)
    return pd.concat(partes, ignore_index=True)


def pareada(a, b):
    m = a.notna() & b.notna()
    dif = (a - b)[m]
    t, p = stats.ttest_rel(a[m], b[m])
    ic = stats.t.interval(0.95, len(dif) - 1, loc=dif.mean(), scale=stats.sem(dif))
    return dict(n=int(m.sum()), media_dif=round(float(dif.mean()), 2), ic95=[round(float(ic[0]), 2), round(float(ic[1]), 2)],
                t=round(float(t), 2), p=float(f"{p:.3g}"))


def modelo(d):
    datos = d.dropna(subset=["top", "entrada", "te"])
    m = smf.ols("top ~ entrada + te + C(zona) + C(horario, Treatment('Mañana'))", data=datos)
    r = m.fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    coef = {}
    for nombre, b in r.params.items():
        coef[nombre] = dict(b=round(float(b), 3), ee=round(float(r.bse[nombre]), 3), p=float(f"{r.pvalues[nombre]:.3g}"))
    # Efecto de subir una desviación estándar cada variable continua (°C de Top)
    efecto_1de = {v: round(float(r.params[v] * datos[v].std()), 2) for v in ["entrada", "te"]}
    return dict(n=int(r.nobs), r2=round(r.rsquared, 3), r2_aj=round(r.rsquared_adj, 3),
                rmse=round(float(np.sqrt(r.mse_resid)), 2), coef=coef, efecto_1de=efecto_1de,
                de={v: round(float(datos[v].std()), 2) for v in ["entrada", "te", "top"]})


def main():
    d = leer()
    res = {"fuente": str(XLSX.relative_to(RAIZ)), "n_registros": int(len(d))}

    # 1. Puntos del piso
    piso = {}
    for s, g in [("semana_1", d[d.semana == 1]), ("semana_2", d[d.semana == 2]), ("total", d)]:
        piso[s] = dict(
            medias={p: round(float(g[p].mean()), 2) for p in ["centro", "extremo", "puerta"]},
            centro_menos_puerta=pareada(g["centro"], g["puerta"]),
            extremo_menos_puerta=pareada(g["extremo"], g["puerta"]),
            centro_menos_extremo=pareada(g["centro"], g["extremo"]),
        )
    piso["por_horario"] = {h: {p: round(float(g[p].mean()), 2) for p in ["centro", "extremo", "puerta"]}
                           for h, g in d.groupby("horario")}
    res["piso"] = piso

    # 2. Interior frente a exterior
    res["interior_menos_exterior"] = {
        "total": pareada(d["top"], d["te"]),
        **{h: pareada(g["top"], g["te"]) for h, g in d.groupby("horario")},
    }

    # 3. Modelos por toma y conjunto
    res["modelo_semana_1"] = modelo(d[d.semana == 1])
    res["modelo_semana_2"] = modelo(d[d.semana == 2])
    res["modelo_conjunto"] = modelo(d)

    # 4. Confort
    res["pct_top_18"] = {"total": round(float(100 * (d["top"] >= 18).mean()), 1),
                         **{h: round(float(100 * (g["top"] >= 18).mean()), 1) for h, g in d.groupby("horario")}}
    res["medias_horario"] = {h: {"top": round(float(g["top"].mean()), 2), "te": round(float(g["te"].mean()), 2),
                                 "entrada": round(float(g["entrada"].mean()), 2)} for h, g in d.groupby("horario")}
    res["medias_zona"] = {z: round(float(g["top"].mean()), 2) for z, g in d.groupby("zona")}
    res["fechas"] = [str(d["fecha"].min().date()), str(d["fecha"].max().date())]

    out = RAIZ / "analisis/resultados_temperatura_con_sistema.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2))

    # Tabla de texto legible
    lineas = [f"Fuente: {res['fuente']}  (n = {res['n_registros']})", ""]
    lineas.append("Temperatura del piso (°C), medias")
    for s in ["semana_1", "semana_2", "total"]:
        lineas.append(f"  {s:9s} " + "  ".join(f"{k} {v:5.2f}" for k, v in piso[s]["medias"].items()))
    for k in ["centro_menos_puerta", "extremo_menos_puerta", "centro_menos_extremo"]:
        lineas.append(f"  {k}: {piso['total'][k]}")
    lineas += ["", "Top interior − Top exterior (°C)"]
    for k, v in res["interior_menos_exterior"].items():
        lineas.append(f"  {k:7s} {v}")
    for nombre in ["modelo_semana_1", "modelo_semana_2", "modelo_conjunto"]:
        m = res[nombre]
        lineas += ["", f"{nombre}: n = {m['n']}, R² = {m['r2']}, R² aj = {m['r2_aj']}, RMSE = {m['rmse']} °C, efecto de +1 DE: {m['efecto_1de']}"]
        for c, v in m["coef"].items():
            lineas.append(f"  {c:45s} b = {v['b']:8.3f}  EE = {v['ee']:6.3f}  p = {v['p']}")
    lineas += ["", f"% de lecturas con Top >= 18 °C: {res['pct_top_18']}",
               f"Medias por horario: {res['medias_horario']}"]
    (RAIZ / "analisis/resultados_temperatura_con_sistema.txt").write_text("\n".join(lineas) + "\n")
    print("\n".join(lineas))

    # Figuras
    plt.rcParams.update({"font.size": 13})
    fig, ax = plt.subplots(figsize=(8, 4.8))
    orden = ["Mañana", "Tarde", "Noche"]
    x = np.arange(3); w = 0.26
    for i, (p, col) in enumerate([("centro", "#A93226"), ("extremo", "#F2A65A"), ("puerta", "#1F4E79")]):
        ax.bar(x + (i - 1) * w, [piso["por_horario"][h][p] for h in orden], w, label=p.capitalize(), color=col)
    ax.set_xticks(x, orden); ax.set_ylabel("Temperatura del piso (°C)")
    ax.legend(frameon=False); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(RAIZ / "figuras/temp_puntos_piso.png", dpi=160)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(x - 0.2, [res["medias_horario"][h]["top"] for h in orden], 0.4, label="Interior (Top)", color="#A93226")
    ax.bar(x + 0.2, [res["medias_horario"][h]["te"] for h in orden], 0.4, label="Exterior (Top)", color="#1F4E79")
    ax.axhline(18, color="#333", ls="--", lw=1); ax.text(2.45, 18.3, "18 °C (OMS)", ha="right", fontsize=11)
    ax.set_xticks(x, orden); ax.set_ylabel("Temperatura operativa (°C)")
    ax.legend(frameon=False, loc="upper left"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(RAIZ / "figuras/temp_horario.png", dpi=160)


if __name__ == "__main__":
    main()
