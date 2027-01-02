"""Picos, historia, nodo de volumen, VWAP y volumen como filtro de las reglas que ya muestran ventaja. Uso: ganadoras.py <matrices> <salida.csv>. Sólo DESC."""
# K68: ajusta — matrices con el salto de contrato quitado; las operaciones salen de `docs/estrategias/`.
import sys
from pathlib import Path
import numpy as np, pandas as pd
import eventos as V
N, B, M0 = V.N, V.B, V.M0; ROOT = Path(__file__).resolve().parents[3]
FAM = {"rupturas": ("ORB_NQ", "RUPTURA_PREVIA"), "compras de miedo o caída, de día": ("DEVUELVE", "DEVUELVE_CON_MIEDO", "REVERSION_DE_DIA"), "compras de noche": ("PANICO", "IBS_SESION", "IBS_CON_MIEDO", "SKEW25", "PCR30", "PRIMA_QQQ", "NOCHE_ARRIBA", "NOCHE_ARRIBA_CON_MIEDO"), "metales y energía": ("METALES_02", "METALES_03", "ORO_MADRUGADA", "ENERGIA_AL_REVES", "SIGUE_FED")}
t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 15 else np.nan
P = {}


def panel(s, d):
    if s not in P:
        M = B.Mkt(s, d); p = N.Panel(s, M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok & np.isfinite(M.u), M.cont, None); v = np.where(np.isfinite(p.C), p.V, 0.); tp = np.nan_to_num((p.H + p.L + p.C) / 3); a, b, c = v.cumsum(1), (v * tp).cumsum(1), (v * tp * tp).cumsum(1)
        with np.errstate(all="ignore"): p.vw = b / a; p.sd = np.sqrt(np.maximum(c / a - p.vw ** 2, 0))
        p.v = v; p.cv = a; p.cm = pd.DataFrame(a).rolling(20, min_periods=10).mean().shift(1).to_numpy(); P[s] = p
    return P[s]


def rasgos(T, s, d):
    p = panel(s, d); fi = np.searchsorted(p.ses, T.sesion); h = pd.to_datetime(T.entra_ny); m = (h.dt.hour * 60 + h.dt.minute).to_numpy(); m = np.where(m >= 1080, m - 1440, m) - M0; q = (fi < len(p.ses)) & (p.ses[np.minimum(fi, len(p.ses) - 1)] == T.sesion) & (m > 0) & (m < 1380); T, fi, m = T[q].copy(), fi[q], m[q]; q = p.ok[fi] & p.cad[fi]; T, fi, m = T[q].copy(), fi[q], m[q]
    g = np.where(T.lado == "COMPRA", 1, -1); pe = p.F[fi, m - 1]; pe = np.where(np.isfinite(pe), pe, p.O[fi, m])
    for k, l in ((4, .25), (4, .5), (8, .25), (8, .5)): z = N.picos(p.h15, p.l15, p.u, p.cad, fi, m.astype(float), pe, g, k, l); T[f"picos hacia el stop k{k} {l}"] = z[:, 0]; T[f"picos por delante k{k} {l}"] = z[:, 5]
    T["historia hacia el stop"] = z[:, 3]; T["historia por delante"] = z[:, 8]; T["nodo de volumen"] = [V.perfil(p.C, p.v, p.u, a, b) for a, b in zip(fi, pe)]
    with np.errstate(all="ignore"): T["distancia al VWAP a favor"] = np.where(m > 30, g * (pe - p.vw[fi, m - 1]) / p.sd[fi, m - 1], np.nan); T["volumen del día hasta entrar"] = np.where(m > 30, p.cv[fi, m - 1] / p.cm[fi, m - 1], np.nan)
    return T


if __name__ == "__main__":
    d = Path(sys.argv[1]); L = []; rng = np.random.default_rng(2)
    for fa, es in FAM.items():
        for e in es:
            T = pd.read_csv(ROOT / f"docs/estrategias/{e}.csv.gz"); T = pd.concat([rasgos(x, s, d) for s, x in T.groupby("mercado")], ignore_index=True); r = T.R_bruto; R = [c for c in T if c.startswith(("picos", "historia", "nodo", "distancia", "volumen"))]; y = T.sesion // 10000 % 2 == 1; di = lambda q: r[q].groupby(T.sesion[q]).mean()
            for c in R:
                v = T[c]; ok = v.notna()
                if ok.sum() < 60: continue
                k = (v + rng.random(len(v)) * 1e-9)[ok].groupby(T.mercado[ok]).rank(pct=True).reindex(T.index); a, b = k > .5, k <= .5; x, w = di(a), di(b); se = (x.var() / len(x) + w.var() / len(w)) ** .5; f = lambda q: di(a & q).mean() - di(b & q).mean()
                L.append(dict(familia=fa, regla=e, rasgo=c, ops=int(ok.sum()), alto=x.mean(), bajo=w.mean(), dif=x.mean() - w.mean(), t=(x.mean() - w.mean()) / se, impar=f(y), par=f(~y), t33=" / ".join(f"{di((k > lo) & (k <= hi)).mean():+.2f}" for lo, hi in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1)))))
    L = pd.DataFrame(L); L.round(3).to_csv(sys.argv[2], index=False); pd.set_option("display.width", 220); pd.set_option("display.max_rows", 300); print("comparaciones", len(L), "| esperadas con |t|>2 por azar:", round(.05 * len(L)), "| halladas:", (L.t.abs() > 2).sum()); print(L[(L.t.abs() > 1.7) & (np.sign(L.impar) == np.sign(L.par))].sort_values("t", key=abs, ascending=False).round(2).to_string(index=False)); print("\nt medio por familia y rasgo"); print(L.pivot_table(index="rasgo", columns="familia", values="t").round(1).to_string())
