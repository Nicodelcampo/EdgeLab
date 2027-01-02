"""Tendencia de varios días en rebanadas de sesión. Uso: medir.py → CELDAS.csv, MERCADOS.csv, AZAR.json. Sólo DESC.

K68: excluye — sin sesiones de empalme como resultado, y el retorno del día de empalme no entra en la tendencia."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parents[2]))
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402

CHICO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC", "SI": "SIL", "HG": "MHG", "CL": "MCL"}; GRUPO = {"indices": ("ES", "NQ", "YM", "RTY"), "metales": ("GC", "SI", "HG"), "petroleo": ("CL",)}
VENT = {"18:05→16:35": (-355, 995), "09:31→15:55": (571, 955), "18:05→09:25": (-355, 565)}


def senales(M) -> dict[str, np.ndarray]:
    c = M.S.c16.to_numpy(float); r = np.log(c / M.previo(c)); r[M.empalme] = np.nan; r = pd.Series(r); x = r.fillna(0.0); P = x.cumsum(); v = r.rolling(60, min_periods=40).std(); T = {n: P - P.shift(n) for n in (20, 60, 250)}; sg = {n: np.sign(t) for n, t in T.items()}
    tres = sg[20].where((sg[20] == sg[60]) & (sg[60] == sg[250]), 0.0).where(T[250].notna()); z = T[60] / (v * 60 ** .5); hi, lo = (P >= P.rolling(20).max()).rolling(10).max(), (P <= P.rolling(20).min()).rolling(10).max(); u = np.sign(r)
    F = {"tres de acuerdo": tres, "20": sg[20], "60": sg[60], "250": sg[250], "60 fuerte": sg[60].where(z.abs() > 1, 0.0).where(z.notna()), "tres y ayer en contra": tres.where(u == -tres, 0.0), "tres y ayer a favor": tres.where(u == tres, 0.0), "canal 20": hi - lo}
    return {k: M.previo(s.to_numpy(float)) for k, s in F.items()}


def mercado(s):
    M = S.cargar_con_pasado(s, ("DESC",)); at = np.asarray(S.ancho_sesion(M), float); ok = M.pedidas() & ~M.empalme & M.contigua & np.isfinite(at); assert all(a5_bloque(int(d)) == "DESC" for d in M.ses[ok]); o = {}; px = M.S.c16.to_numpy(float); hoy = px[np.isfinite(px)][-1]; f = costos.friccion_rt_puntos(CHICO[s], "base")
    for k, (a, b) in VENT.items(): o["r", k] = np.where(ok, (M.primera(M.O, b, 9) - M.primera(M.O, a, 9)) / at, np.nan)
    D = pd.DataFrame(o | {("s", k): np.where(ok, v, np.nan) for k, v in senales(M).items()}, index=M.ses); D["c", "hoy"] = f / hoy * M.previo(px) / at; D["c", "puntos"] = f / at; return D[ok]


def t(x): x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 40 else np.nan


def main() -> None:
    X = {s: mercado(s) for s in CHICO}; dias = np.array(sorted(set().union(*(d.index for d in X.values())))); X = {s: d.reindex(dias) for s, d in X.items()}; f, g = [], []; ks = list(next(iter(X.values()))["s"].columns); y = dias // 10000; col = {}
    for v in VENT:
        R = np.stack([X[s]["r", v].to_numpy() for s in CHICO], 1); C = np.stack([X[s]["c", "hoy"].to_numpy() for s in CHICO], 1); Cp = np.stack([X[s]["c", "puntos"].to_numpy() for s in CHICO], 1)
        for k in ks:
            L = np.stack([X[s]["s", k].to_numpy() for s in CHICO], 1); L = np.where(np.isfinite(R), L, np.nan); B = L * R; on = np.nan_to_num(np.abs(L)); med = np.nanmean(L, 0); drift = np.nanmean(R, 0); E = B - on * C - np.nan_to_num(np.nanmean(np.where(on > 0, L, np.nan), 0)) * on * drift
            for gr, ms in {"los ocho": tuple(CHICO), **GRUPO}.items():
                i = [list(CHICO).index(m) for m in ms]; w = on[:, i]; q = w.sum(1) > 0; j = lambda A: np.where(q, np.nansum(np.where(w > 0, A[:, i], 0), 1) / np.maximum(w.sum(1), 1), np.nan); b, n, e, np_ = j(B), j(B - on * C), j(E), j(B - on * Cp)
                f.append(dict(grupo=gr, ventana=v, senal=k, dias=int(q.sum()), dias_mes=q.mean() * 21, bruto=np.nanmean(b), neto=np.nanmean(n), t=t(n), exceso=np.nanmean(e), t_exceso=t(e), neto_costo_puntos=np.nanmean(np_), par=np.nanmean(n[y % 2 == 0]), impar=np.nanmean(n[y % 2 == 1]), antes_2016=np.nanmean(n[y < 2016]), desde_2016=np.nanmean(n[y >= 2016]), desde_2020=np.nanmean(n[y >= 2020])))
                if gr == "los ocho": col[v, k] = (L, R, C)
            for a, s in enumerate(CHICO):
                q = on[:, a] > 0; n = (B - on * C)[q, a]; g.append(dict(mercado=s, ventana=v, senal=k, ops=int(q.sum()), bruto=np.nanmean(B[q, a]), neto=np.nanmean(n), t=t(n), siempre_comprado=drift[a], compra=float((L[q, a] > 0).mean()), desde_2020=np.nanmean((B - on * C)[q & (y >= 2020), a])))
    T = pd.DataFrame(f); T.round(4).to_csv(DIR / "CELDAS.csv", index=False, lineterminator="\n"); pd.DataFrame(g).round(4).to_csv(DIR / "MERCADOS.csv", index=False, lineterminator="\n"); G = np.random.default_rng(9); m = []
    for _ in range(300):
        h = int(G.integers(60, len(dias) - 60)); z = []
        for L, R, C in col.values():
            l = np.roll(L, h, 0); l = np.where(np.isfinite(R), l, np.nan); on = np.nan_to_num(np.abs(l)); q = on.sum(1) > 0; z.append(t(np.nansum(l * R - on * C, 1)[q] / on.sum(1)[q]))
        m.append(z)
    m = np.array(m); A = T[T.grupo == "los ocho"]; J = dict(celdas=len(T), mejor_t=float(A.t.max()), p_mejor=float((m.max(1) >= A.t.max()).mean()), liston_95=float(np.quantile(m.max(1), .95)), p_principal=float((m[:, 0] >= A.t.iloc[0]).mean())); (DIR / "AZAR.json").write_text(json.dumps(J, indent=1) + "\n"); print(J); pd.set_option("display.width", 250); print(A.drop(columns="grupo").round(3).to_string()); print(T[T.grupo != "los ocho"].sort_values("t").tail(12).round(3).to_string()); print(pd.DataFrame(g).query("senal=='tres de acuerdo' and ventana=='18:05→16:35'").round(3).to_string())


if __name__ == "__main__": main()
