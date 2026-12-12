#!/usr/bin/env python3
"""Arma el script de Kaggle de CARRY-FUTUROS (pre-registro docs/research/carry_futuros_20261212/PREREGISTRO.md).

    python tools/kaggle_carry_futuros_20261212.py > /tmp/carry_kaggle.py

Lee sólo meses DESC de A5 de los 14 futuros (filtro y lector del mapa de potencia, script_kaggle_enviado.py). La señal es el signo del
último salto de roll (carry de la curva); el retorno excluye las sesiones con roll y la que les sigue. Sin internet.
Imprime el resultado entre RES_INICIO y RES_FIN.
K68: excluye — descarta el retorno de toda sesión con empalme sospechoso que detecta `roll_nt8` y el de la sesión siguiente; el salto del empalme se usa sólo como señal, nunca entra en un retorno.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPA = ROOT / "docs/research/generador_ronda2_20261211/script_kaggle_enviado.py"
sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402

MERCADOS = ("ES", "NQ", "YM", "RTY", "EMD", "6E", "6B", "ZN", "ZB", "GC", "SI", "HG", "CL", "NG")
PRE = "docs/research/carry_futuros_20261212/PREREGISTRO.md"

CUERPO = r'''
CANASTA = {"Equity_US": ["ES", "NQ", "YM", "RTY", "EMD"], "FX": ["6E", "6B"], "Rates": ["ZN", "ZB"], "Metals": ["GC", "SI", "HG"],
           "Energy": ["CL", "NG"]}
VIGENCIA = {**{s: 140 for s in ("ES", "NQ", "YM", "RTY", "EMD", "6E", "6B", "ZN", "ZB")}, "GC": 105, "SI": 105, "HG": 105, "CL": 50, "NG": 50}

def ymd(f): return dt.date(f // 10000, f // 100 % 100, f % 100)

def rolls(M, s):
    """Un roll por mes y mercado (detectar_rolls de roll_nt8, con la pausa < 96 h): {fecha operativa: carry = -salto / cierre previo}."""
    meses, (d0, d1) = R.CALENDARIO[s]
    r = R.reaperturas(M); r = r[r["horas"] < 96]
    med = float(np.median(np.abs(r.loc[r["tipo"] == "larga", "salto"]))) if (r["tipo"] == "larga").any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    cp = M["c"].to_numpy(); out = {}
    for _, g in v.groupby([v.index.year, v.index.month]):
        a = g[g["tipo"] == "anomala"]
        if not len(a):
            a = g[(g["tipo"] == "larga") & (g["salto"].abs() >= R.K_MEDIANA * (med or 1e-12))]
        if not len(a): continue
        j = a["salto"].abs().idxmax(); i = int(a.loc[j, "i"])
        f = int(fecha_operativa(pd.DatetimeIndex([j]))[0]); out[f] = -float(a.loc[j, "salto"]) / float(cp[i - 1])
    return out

def boot_p(m, reps=10000, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m)
    b = rng.choice(m - m.mean(), size=(reps, n)).mean(1)
    return float((b >= m.mean()).mean())

def sharpe_ic90(m, reps=5000, bloque=3, semilla=SEMILLA):
    """Sharpe anual y su IC 90 % por bootstrap estacionario de meses (bloque medio 3), como pide LECTURA-A1."""
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m); sh = []
    for _ in range(reps):
        idx = []; i = rng.integers(n)
        while len(idx) < n:
            idx.append(i); i = rng.integers(n) if rng.random() < 1 / bloque else (i + 1) % n
        x = m[idx]; sh.append(x.mean() / x.std(ddof=1) * sqrt(12))
    return float(m.mean() / m.std(ddof=1) * sqrt(12)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]

def main():
    desc = sesiones_desc(); prev = siguiente_desc(desc)
    meses_desc = sorted(set(d // 100 for d in desc))
    primera = {m: min(d for d in desc if d // 100 == m) for m in meses_desc}
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True); base = os.path.dirname(arch[0])
    mk = {}; RL = {}
    for s in MERCADOS:
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        f = fecha_operativa(M.index); c = pd.Series(M["c"].to_numpy(), index=f).groupby(level=0).last()
        roll = sesiones_con_roll(M, s); RL[s] = rolls(M, s); del M
        r = {}; pa_ = {}
        for b, x in c.items():
            a = prev.get(b)
            if a is None or a not in c.index or b in roll or a in roll: continue
            r[b] = x / c[a] - 1.0; pa_[b] = a
        r = pd.Series(r).sort_index(); vol = r.rolling(20, min_periods=15).std().shift(1); ok = vol.notna()
        mk[s] = dict(r=r[ok], vol=vol[ok], z=(r / vol)[ok].clip(-8, 8), precio=c.reindex(r.index)[ok], previa=pd.Series(pa_).reindex(r.index)[ok])
        print(s, len(mk[s]["z"]), "dias,", len(RL[s]), "rolls", flush=True)
    def senal_mes(s, signos=None):
        """{mes DESC: (signo, fecha del roll)} con el último roll anterior a la primera sesión DESC del mes y dentro de su vigencia."""
        fr = np.array(sorted(RL[s])); out = {}
        for m in meses_desc:
            p0 = primera[m]; k = int(np.searchsorted(fr, p0, side="left")) - 1
            if k < 0: out[m] = (0.0, None); continue
            f = int(fr[k])
            if (ymd(p0) - ymd(f)).days > VIGENCIA[s]: out[m] = (0.0, None); continue
            v = float(np.sign(RL[s][f]))
            if signos is not None: v *= signos.get((s, f), 1.0)
            out[m] = (v, f)
        return out
    def pos(s, sm):
        idx = mk[s]["z"].index; return pd.Series([sm[b // 100][0] if b // 100 in sm else 0.0 for b in idx], index=idx, dtype=float)
    def neto(s, p, esc="base"):
        d = mk[s]; t = COSTO_RT[s][esc] / 2.0
        cambio = p.diff().abs().fillna(p.abs())
        cont = pd.Series([d["previa"][b] == a for a, b in zip([None] + list(p.index[:-1]), p.index)], index=p.index)
        cambio = cambio.where(cont, p.abs() + p.shift(1).abs().fillna(0.0))
        return p * d["z"] - cambio * (t / d["precio"]) / d["vol"]
    def canasta(ys):
        cl = []
        for ms in CANASTA.values():
            x = pd.concat([ys[s] for s in ms], axis=1); cl.append(x.where(x != 0).mean(axis=1, skipna=True))
        return pd.concat(cl, axis=1).mean(axis=1, skipna=True).fillna(0.0)
    def mensual(y):
        return y.groupby((y.index // 100).astype(int)).sum().reindex(meses_desc).fillna(0.0)
    SM = {s: senal_mes(s) for s in MERCADOS}; P = {s: pos(s, SM[s]) for s in MERCADOS}
    def serie(PP, esc="base"): return mensual(canasta({s: neto(s, PP[s], esc) for s in MERCADOS}))
    m = serie(P); sh, ic = sharpe_ic90(m.to_numpy())
    cambios = {s: float((P[s].diff().abs() > 0).sum() / len(meses_desc)) for s in MERCADOS}
    out = dict(mercados={s: dict(dias=int(len(mk[s]["z"])), rolls=int(len(RL[s])), primera=int(mk[s]["z"].index.min()), ultima=int(mk[s]["z"].index.max()),
                                 meses_con_senal=float(np.mean([SM[s][mm][0] != 0 for mm in meses_desc])),
                                 fraccion_largo=float(np.mean([SM[s][mm][0] > 0 for mm in meses_desc if SM[s][mm][0] != 0] or [float("nan")])),
                                 carry_mediano=float(np.median(list(RL[s].values()))) if RL[s] else None) for s in MERCADOS},
               meses_desc=len(meses_desc))
    p1 = dict(meses=int(len(m)), r_mes=float(m.mean()), sd_mes=float(m.std(ddof=1)), t=float(m.mean() / (m.std(ddof=1) / sqrt(len(m)))),
              p_boot=boot_p(m.to_numpy()), meses_pos=float((m > 0).mean()), r_mes_adverso=float(serie(P, "adverso").mean()),
              sharpe_anual=sh, ic90_sharpe=ic, mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * m.std(ddof=1) / sqrt(len(m))),
              meses_sin_posicion=int((m == 0).sum()), cambios_mes_por_mercado=cambios,
              por_mercado={s: float(mensual(neto(s, P[s])).mean()) for s in MERCADOS},
              por_clase={k: float(mensual(canasta({s: (neto(s, P[s]) if s in v else 0.0 * P[s]) for s in MERCADOS})).mean()) for k, v in CANASTA.items()},
              bruto_mes_por_mercado=float(np.mean([mensual(P[s] * mk[s]["z"]).mean() for s in MERCADOS])),
              costo_mes_por_mercado=float(np.mean([(mensual(P[s] * mk[s]["z"]) - mensual(neto(s, P[s]))).mean() for s in MERCADOS])))
    p1["pasa_p005"] = bool(p1["p_boot"] < 0.05 and p1["r_mes"] > 0)
    out["pregunta1"] = p1
    # Pregunta 2 (no mata)
    larga = {s: (P[s] != 0).astype(float) for s in MERCADOS}
    rng = np.random.default_rng(SEMILLA); sims = []
    for _ in range(300):
        sg = {(s, f): float(rng.choice([-1.0, 1.0])) for s in MERCADOS for f in RL[s]}
        sims.append(float(serie({s: pos(s, senal_mes(s, sg)) for s in MERCADOS}).mean()))
    tend = {}
    for s in MERCADOS:
        z = mk[s]["z"]; acum = z.rolling(250, min_periods=200).sum().shift(1); idx = z.index; v = np.zeros(len(idx))
        for mm in meses_desc:
            sel = (idx // 100) == mm
            if not sel.any() or P[s][sel].iloc[0] == 0: continue
            a = acum[sel].iloc[0]; v[sel] = 0.0 if not np.isfinite(a) else float(np.sign(a))
        tend[s] = pd.Series(v, index=idx)
    mt = serie(tend)
    acuerdo = float(np.mean([((tend[s] == P[s]) & (P[s] != 0)).sum() / max(1, ((tend[s] != 0) & (P[s] != 0)).sum()) for s in MERCADOS]))
    dosis = {}
    for s in MERCADOS:
        dosis[s] = P[s].copy()
    meses_por_roll = {s: 12.0 / len(R.CALENDARIO[s][0]) for s in MERCADOS}
    for mm in meses_desc:
        anual = {s: abs(RL[s][SM[s][mm][1]]) * 12.0 / meses_por_roll[s] for s in MERCADOS if SM[s][mm][1] is not None}
        if not anual: continue
        med = float(np.median(list(anual.values())))
        for s in MERCADOS:
            if s in anual and anual[s] <= med: dosis[s][(dosis[s].index // 100) == mm] = 0.0
    p2 = dict(largo_siempre_r_mes=float(serie(larga).mean()),
              signo_azar_media=float(np.mean(sims)), signo_azar_p=float((np.array(sims) >= p1["r_mes"]).mean()),
              tendencia_12m_r_mes=float(mt.mean()), corr_mensual_con_tendencia=float(np.corrcoef(m, mt)[0, 1]), acuerdo_con_tendencia=acuerdo,
              dosis_carry_alto_r_mes=float(serie(dosis).mean()))
    out["pregunta2"] = p2
    print("RES_INICIO"); print(json.dumps(out, indent=1)); print("RES_FIN")

main()
'''


def main():
    src = MAPA.read_text(encoding="utf-8")
    head = src[:src.index("def z_diario")]
    head = re.sub(r"\A(#.*\n)+", "", head)
    with costos.estimados_permitidos(PRE):
        rt = {s: {"base": round(costos.friccion_rt_puntos(s), 8), "adverso": round(costos.friccion_rt_puntos(s, "adverso"), 8)} for s in MERCADOS}
    sys.stdout.write("# EdgeLab CARRY-FUTUROS (pre-registro docs/research/carry_futuros_20261212/PREREGISTRO.md). Solo meses DESC.\n"
                     "# Generado por tools/kaggle_carry_futuros_20261212.py; no editar a mano.\n"
                     + head + f"MERCADOS = {MERCADOS!r}\n"
                     + f"COSTO_RT = {rt!r}   # edgelab/costos.py, fricción ida y vuelta en puntos (spreads estimados, K33)\n" + CUERPO)


if __name__ == "__main__":
    main()
