#!/usr/bin/env python3
"""Arma el script de Kaggle de COT-LIQUIDEZ (pre-registro docs/research/cot_liquidez_20261211/PREREGISTRO.md).

    python tools/kaggle_cot_liquidez_20261211.py > /tmp/cot_kaggle.py

Lee sólo meses DESC de A5 de los 14 futuros (filtro y lector del mapa de potencia, script_kaggle_enviado.py). El informe COT Legacy
(futures only) se baja de cftc.gov dentro del notebook; sólo se usan informes cuya fecha «as of» es una sesión DESC.
Imprime el resultado entre RES_INICIO y RES_FIN.
K68: excluye — descarta el retorno de toda sesión con empalme sospechoso que detecta `roll_nt8` (`sesiones_con_roll` del mapa de potencia, criterio de PR 205): ningún salto de roll entra en un retorno.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPA = ROOT / "docs/research/generador_ronda2_20261211/script_kaggle_enviado.py"
sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402

MERCADOS = ("ES", "NQ", "YM", "RTY", "EMD", "6E", "6B", "ZN", "ZB", "GC", "SI", "HG", "CL", "NG")
PRE = "docs/research/cot_liquidez_20261211/PREREGISTRO.md"

CUERPO = r'''
import csv, hashlib, io, zipfile, urllib.request
COD = {"ES": ["13874A"], "NQ": ["209742"], "YM": ["124603"], "RTY": ["23977A", "239742"], "EMD": ["33874A"], "6E": ["099741"],
       "6B": ["096742"], "ZN": ["043602"], "ZB": ["020601"], "GC": ["088691"], "SI": ["084691"], "HG": ["085692"], "CL": ["067651"],
       "NG": ["023651"]}
RTY_ICE = (20080901, 20170901)   # Russell 2000 mini: ICE (23977A) en este tramo de fechas «as of», CME (239742) fuera de él
CIERRE_GOBIERNO = [(20130924, 20131112), (20181218, 20190305)]   # informes publicados con atraso: se excluyen
CANASTAS = {"V1": {"Metals": ["GC", "SI", "HG"], "Energy": ["CL", "NG"]},
            "V2": {"Equity_US": ["ES", "NQ", "YM", "RTY", "EMD"], "FX": ["6E", "6B"], "Rates": ["ZN", "ZB"]}}

def bajar_cot():
    filas = []
    for y in range(2006, 2027):
        b = urllib.request.urlopen(urllib.request.Request(f"https://www.cftc.gov/files/dea/history/deacot{y}.zip",
                                                          headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
        z = zipfile.ZipFile(io.BytesIO(b)); r = csv.reader(io.StringIO(z.read(z.namelist()[0]).decode("latin-1"))); h = next(r)
        iD = h.index("As of Date in Form YYYY-MM-DD"); iC = h.index("CFTC Contract Market Code")
        iL = h.index("Noncommercial Positions-Long (All)"); iS = h.index("Noncommercial Positions-Short (All)"); iO = h.index("Open Interest (All)")
        for x in r:
            filas.append((x[iC].strip(), int(x[iD].replace("-", "")), float(x[iL]), float(x[iS]), float(x[iO])))
    return filas

def senales(filas, desc):
    """Por mercado: {fecha as-of: (delta neto especulador / OI, fecha as-of previa)} sólo con los dos informes en sesiones DESC."""
    out = {}
    for s, cods in COD.items():
        rows = {}
        for c, d, l, sh, oi in filas:
            if c not in cods: continue
            if s == "RTY" and ((c == "23977A") != (RTY_ICE[0] <= d < RTY_ICE[1])): continue
            if any(a <= d <= b for a, b in CIERRE_GOBIERNO) or d not in desc: continue
            rows[d] = (l - sh, oi)
        ks = sorted(rows); sig = {}
        for a, b in zip(ks[:-1], ks[1:]):
            gap = (dt.date(b // 10000, b // 100 % 100, b % 100) - dt.date(a // 10000, a // 100 % 100, a % 100)).days
            if 6 <= gap <= 8 and rows[b][1] > 0:
                sig[b] = ((rows[b][0] - rows[a][0]) / rows[b][1], a)
        out[s] = sig
    return out

def ymd(f): return dt.date(f // 10000, f // 100 % 100, f % 100)

def activo(dias, fechas_asof, retraso=0):
    """Para cada día d (retorno del cierre previo al cierre de d): informe con as-of t tal que t + 6 + 7*retraso <= sesión previa a d,
    el más reciente, y no más viejo que 13 días (si no, sin posición)."""
    fa = np.array(sorted(fechas_asof)); res = []
    od = np.array([ymd(int(x)).toordinal() for x in fa], dtype=np.int64)
    for d, p in dias:
        lim = ymd(int(p)).toordinal() - (6 + 7 * retraso)
        k = int(np.searchsorted(od, lim, side="right")) - 1
        if k < 0 or lim - od[k] > 13 - 6: res.append(None)
        else: res.append(int(fa[k]))
    return res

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

def bh(ps, q=0.10):
    o = np.argsort(ps); k = len(ps); ok = np.zeros(k, bool); mx = -1
    for i, j in enumerate(o):
        if ps[j] <= q * (i + 1) / k: mx = i
    if mx >= 0: ok[o[:mx + 1]] = True
    return ok.tolist()

def main():
    desc = sesiones_desc(); prev = siguiente_desc(desc)
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True)
    base = os.path.dirname(arch[0])
    filas = bajar_cot(); sig = senales(filas, desc); del filas
    mk = {}
    for s in COD:
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        f = fecha_operativa(M.index); c = pd.Series(M["c"].to_numpy(), index=f).groupby(level=0).last()
        roll = sesiones_con_roll(M, s); r = {}; pa_ = {}
        for b, v in c.items():
            a = prev.get(b)
            if a is None or a not in c.index or b in roll: continue
            r[b] = v / c[a] - 1.0; pa_[b] = a
        r = pd.Series(r).sort_index(); vol = r.rolling(20, min_periods=15).std().shift(1); ok = vol.notna()
        r, vol = r[ok], vol[ok]; mk[s] = dict(r=r, vol=vol, precio=c.reindex(r.index), previa=pd.Series(pa_).reindex(r.index))
        del M
    def pos_mercado(s, modo="cot", retraso=0, signos=None):
        d = mk[s]; dias = list(zip(d["r"].index, d["previa"].to_numpy())); act = activo(dias, sig[s].keys(), retraso); p = []
        z = (d["r"] / d["vol"])
        for (dd, pp), t in zip(dias, act):
            if t is None: p.append(0.0); continue
            if modo == "cot": v = -np.sign(sig[s][t][0])
            else:                                       # reversión pura: -signo del retorno entre los dos as-of del mismo informe
                a = sig[s][t][1]; w = z[(z.index > a) & (z.index <= t)]; v = -np.sign(w.sum()) if len(w) else 0.0
            if signos is not None: v = v * signos.get((s, t), 1.0)
            p.append(float(v))
        return pd.Series(p, index=d["r"].index), pd.Series(act, index=d["r"].index)
    RT = COSTO_RT
    def neto(s, p, esc="base"):
        d = mk[s]; t = RT[s][esc] / 2.0
        cambio = p.diff().abs().fillna(p.abs())
        return p * d["r"] / d["vol"] - cambio * (t / d["precio"]) / d["vol"]
    def canasta(nom, ys):
        cl = []
        for k, ms in CANASTAS[nom].items():
            cl.append(pd.concat([ys[s] for s in ms], axis=1).mean(axis=1, skipna=True))
        return pd.concat(cl, axis=1).mean(axis=1, skipna=True).dropna()
    def mensual(y): return y.groupby((y.index // 100).astype(int)).sum()
    out = dict(mercados={s: dict(dias=int(len(mk[s]["r"])), informes=int(len(sig[s])), primera=int(mk[s]["r"].index.min()), ultima=int(mk[s]["r"].index.max())) for s in COD})
    P = {s: pos_mercado(s) for s in COD}
    p1 = {}; series = {}
    for nom in ("V1", "V2"):
        ms = [s for v in CANASTAS[nom].values() for s in v]
        ys = {s: neto(s, P[s][0]) for s in ms}; ya = {s: neto(s, P[s][0], "adverso") for s in ms}
        y = canasta(nom, ys); m = mensual(y); series[nom] = (ys, m)
        sh, ic = sharpe_ic90(m.to_numpy())
        reb = {s: int(pd.Series(P[s][1]).dropna().nunique()) for s in ms}
        p1[nom] = dict(meses=int(len(m)), r_mes=float(m.mean()), sd_mes=float(m.std(ddof=1)), t=float(m.mean() / (m.std(ddof=1) / sqrt(len(m)))),
                       p_boot=boot_p(m.to_numpy()), meses_pos=float((m > 0).mean()), r_mes_adverso=float(mensual(canasta(nom, ya)).mean()),
                       sharpe_anual=sh, ic90_sharpe=ic, mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * m.std(ddof=1) / sqrt(len(m))),
                       por_mercado={s: float(mensual(ys[s].dropna()).mean()) for s in ms},
                       por_clase={k: float(mensual(pd.concat([ys[s] for s in v], axis=1).mean(axis=1).dropna()).mean()) for k, v in CANASTAS[nom].items()},
                       cambios_mes_por_mercado={s: float((P[s][0].diff().abs() > 0).sum() / max(1, len(mensual(ys[s].dropna())))) for s in ms},
                       fraccion_dias_con_pos={s: float((P[s][0] != 0).mean()) for s in ms},
                       rebalanceos_mes=float(np.mean([reb[s] / max(1, len(mensual(ys[s].dropna()))) for s in ms])))
    for nom, g in zip(("V1", "V2"), bh([p1["V1"]["p_boot"], p1["V2"]["p_boot"]])): p1[nom]["pasa_bh_q010"] = bool(g)
    out["pregunta1"] = p1
    p2 = {}
    for nom in ("V1", "V2"):
        ms = [s for v in CANASTAS[nom].values() for s in v]; real = p1[nom]["r_mes"]
        mom = {}
        for k in (4, 8):
            mom[str(k)] = float(mensual(canasta(nom, {s: neto(s, pos_mercado(s, retraso=k)[0]) for s in ms})).mean())
        rng = np.random.default_rng(SEMILLA); sims = []
        for _ in range(300):
            sg = {(s, t): float(rng.choice([-1.0, 1.0])) for s in ms for t in sig[s]}
            yy = {}
            for s in ms:
                p, act = P[s]; mult = np.array([sg.get((s, t), 1.0) if t is not None else 0.0 for t in act])
                yy[s] = neto(s, p * pd.Series(mult, index=p.index))
            sims.append(float(mensual(canasta(nom, yy)).mean()))
        larga = {}
        for s in ms:
            fr = float((P[s][0] != 0).mean()); larga[s] = fr * mk[s]["r"] / mk[s]["vol"]
        rev = {s: pos_mercado(s, modo="reversion")[0] for s in ms}
        acuerdo = float(np.mean([((rev[s] == P[s][0]) & (P[s][0] != 0)).sum() / max(1, (P[s][0] != 0).sum()) for s in ms]))
        p2[nom] = dict(momento_retrasado_semanas=mom, direccion_azar_media=float(np.mean(sims)), direccion_azar_p=float((np.array(sims) >= real).mean()),
                       largo_siempre_misma_fraccion_r_mes=float(mensual(canasta(nom, larga)).mean()),
                       reversion_pura_r_mes=float(mensual(canasta(nom, {s: neto(s, rev[s]) for s in ms})).mean()),
                       acuerdo_con_reversion=acuerdo)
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
    sys.stdout.write("# EdgeLab COT-LIQUIDEZ (pre-registro docs/research/cot_liquidez_20261211/PREREGISTRO.md). Solo meses DESC.\n"
                     "# Generado por tools/kaggle_cot_liquidez_20261211.py; no editar a mano.\n"
                     + head + f"COSTO_RT = {rt!r}   # edgelab/costos.py, fricción ida y vuelta en puntos (spreads estimados, K33)\n" + CUERPO)


if __name__ == "__main__":
    main()
