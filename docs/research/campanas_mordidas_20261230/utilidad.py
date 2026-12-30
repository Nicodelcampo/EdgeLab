"""K68: delega en `edgelab.sdk.ticks` por medio de extraer.py: una sesión, un contrato. ¿Sirve la mordida? U1 vuelve, U2 cruza, U3 en plata, contra el espejo y contra campanas iguales sin mordida. Uso: utilidad.py CARPETA_PV [dibujos]. Sólo DESC, meses que el modelo no vio.
RECORRIDO: máximos y mínimos de precios operados por minuto; objetivo y stop en el mismo minuto cuentan como stop, y se entra al minuto siguiente."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numba, numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import campanas as C
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("examen", AQ / "examen.py"); X = module_from_spec(_s); sys.modules["examen"] = X; _s.loader.exec_module(X)
MICRO = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K", GC="MGC", MBT="MBT", ZB="ZB", **{"6E": "6E", "6J": "6J", "6B": "6B"}); INDICES = ("NQ", "ES", "YM", "RTY"); FIN = 1375                  # 16:55


def velas(D, s):
    """Por sesión, primero, máximo, mínimo y último precio de cada minuto; los minutos sin operaciones repiten el último."""
    d = np.load(D / f"{s}_pv.npz"); c, cc = np.r_[0, np.cumsum(d["n"])], np.r_[0, np.cumsum(d["nc"])]; O = {}
    for k, x in enumerate(d["ses"]):
        mi, p = d["mi"][c[k]:c[k + 1]], d["p"][c[k]:c[k + 1]].astype(float); H, L, U = np.full(1440, np.nan), np.full(1440, np.nan), np.full(1440, np.nan); np.fmax.at(H, mi, p); np.fmin.at(L, mi, p); U[d["cm"][cc[k]:cc[k + 1]]] = d["cp"][cc[k]:cc[k + 1]]; U = pd.Series(U).ffill().to_numpy(); O[int(x)] = np.where(np.isnan(H), U, H), np.where(np.isnan(L), U, L), U
    return O


def toca(V, t, nivel, desde, horas):
    H, L, _ = V; f = min(t + horas, FIN); q = (H[t:f] >= nivel) if nivel > desde else (L[t:f] <= nivel); return int(np.argmax(q)) if q.any() else -1


def cruce(V, t, a, b, desde):
    """Desde el primer toque del borde cercano: minutos hasta salir y si salió por el otro lado (1), por donde entró (0) o no salió en 120 (vacío)."""
    cerca, lejos = (a, b) if desde < a else (b, a); k = toca(V, t, cerca, desde, FIN)
    if k < 0: return np.nan, np.nan
    H, L, _ = V; t0 = t + k; s = 1 if lejos > cerca else -1; w = abs(b - a) / 2
    for i in range(t0 + 1, min(t0 + 120, FIN)):                        # el minuto del toque no cuenta: su mínimo o máximo puede ser anterior
        if (L[i] <= cerca - w) if s > 0 else (H[i] >= cerca + w): return i - t0, 0.
        if (H[i] >= lejos) if s > 0 else (L[i] <= lejos): return i - t0, 1.
    return np.nan, np.nan


def plata(V, t, lado, obj, stop, fin=FIN):
    """Entra al último precio del minuto t−1; sale en objetivo, stop o al final. Ticks brutos."""
    H, L, U = V; e = U[t - 1]
    for i in range(t, fin):
        if (L[i] <= stop) if lado > 0 else (H[i] >= stop): return lado * (stop - e)
        if (H[i] >= obj) if lado > 0 else (L[i] <= obj): return lado * (obj - e)
    return lado * (U[fin - 1] - e)


def caso(V, t, a, b, cost):
    """Todo lo que se mide de un pedazo [a, b] conocido en el minuto t con el precio afuera."""
    p = V[2][t - 1]; cen = (a + b) / 2; d = abs(cen - p); lado = 1 if cen > p else -1; k = toca(V, t, cen, p, FIN); r = dict(d=d, **{f"toca_{h}": float(0 <= k < h) for h in (60, 240)}, toca_fin=float(k >= 0)); e = toca(V, t, 2 * p - cen, p, FIN); r |= {f"espejo_{h}": float(0 <= e < h) for h in (60, 240)}; r["espejo_fin"] = float(e >= 0)
    r["min_cruce"], r["cruza"] = cruce(V, t, a, b, p); r["ir"] = plata(V, t, lado, cen, p - lado * d); r["ir_neto"] = r["ir"] - cost; k = toca(V, t, a if p < a else b, p, FIN); w = b - a
    if k >= 0 and t + k + 1 < FIN: bo = V[2][t + k]; r["entra"] = plata(V, t + k + 1, lado, (b if lado > 0 else a), bo - lado * w / 2); r["entra_neto"] = r["entra"] - cost
    return r


def main(D):
    az = np.random.default_rng(30); T = pd.read_pickle(D / "MORDIDAS.pkl"); M = C.abrir(AQ / "MODELO.npz"); T = T[(T.ses > X.APRENDE_HASTA) & (T.t < 1320)]; an = (T.b - T.a) / C.N; T["za"], T["zb"] = T.a + an * T.da, T.a + an * T.db; T["buena"] = T.mordida | ((T.calidad <= M.nota) & (T.falta < 2.5) & (T.limpia <= .15)); L = []
    for s in X.SYM:
        V = velas(D, s); cost = costos.friccion_rt_ticks(MICRO[s]); t = T[T.sym.eq(s) & T.buena].copy(); t["p"] = [V[x][2][y - 1] for x, y in zip(t.ses, t.t)]; t["pos"] = (t.p - t.a) / (t.b - t.a); m = t[t.mordida & ~t.p.between(t.za, t.zb)].sort_values(["ses", "t", "falta"], ascending=[True, True, False]); sanas = t[~t.mordida]; ya = {}
        for r in m.itertuples():
            if any(min(r.zb, y) - max(r.za, x) > .5 * min(r.zb - r.za, y - x) for x, y in ya.get(r.ses, [])): continue                                                        # la misma mordida, ya contada
            ya.setdefault(r.ses, []).append((r.za, r.zb)); L.append(dict(sym=s, ses=r.ses, t=r.t, n=r.n, tipo=1, ancho=r.b - r.a, id=len(L)) | caso(V[r.ses], r.t, r.za, r.zb, cost)); base = len(L) - 1
            q = sanas[(sanas.n == r.n) & ((sanas.pos - r.pos).abs() <= .08) & ((sanas.t - r.t).abs() <= 180) & (sanas.ses != r.ses) & (((sanas.b - sanas.a) / (r.b - r.a)).between(.8, 1.25))]
            for z in q.sample(min(5, len(q)), random_state=int(az.integers(1 << 30))).itertuples():
                u = (z.b - z.a) / C.N; a, b = z.a + u * r.da, z.a + u * r.db
                if a <= z.p <= b: continue
                L.append(dict(sym=s, ses=z.ses, t=z.t, n=z.n, tipo=0, ancho=z.b - z.a, id=base) | caso(V[z.ses], z.t, a, b, cost))
    Q = pd.DataFrame(L); Q["dia"] = Q.ses; Q.to_pickle(D / "UTIL.pkl"); F = []; med = ("toca_60", "toca_240", "toca_fin", "min_cruce", "cruza", "ir", "ir_neto", "entra", "entra_neto")
    for c in ("ir", "ir_neto", "entra", "entra_neto"): Q[c] = Q[c] / Q.ancho                                                                                                            # en anchos de campana, para juntar mercados
    ctl = Q[Q.tipo == 0].groupby("id")[list(med)].mean(); S = Q[Q.tipo == 1].set_index("id"); R = S.join(ctl, rsuffix="_c"); tt = lambda x, dia: (lambda g: g.sum() / np.sqrt((g ** 2).sum()) if len(g) else np.nan)((x - 0).groupby(dia).sum())
    for nom, q in [("todas", R.n > 0)] + [(f"ventana {n}", R.n == n) for n in X.LARGO] + [("índices", R.sym.isin(INDICES)), ("resto", ~R.sym.isin(INDICES))]:
        z = R[q]; f = dict(grupo=nom, casos=len(z), dias=z.ses.nunique(), dist=(z.d / z.ancho).mean())
        for h in ("60", "240", "fin"): x = (z[f"toca_{h}"] - z[f"espejo_{h}"]); f |= {f"toca_{h}": z[f"toca_{h}"].mean(), f"espejo_{h}": z[f"espejo_{h}"].mean(), f"t_espejo_{h}": tt(x, z.ses)}
        for c in med: x = (z[c] - z[f"{c}_c"]).dropna(); f |= {f"{c}": z[c].mean(), f"{c}_sana": z.loc[x.index, f"{c}_c"].mean(), f"t_{c}": tt(x, z.ses[x.index])}
        f |= {"t_solo_ir_neto": tt(z.ir_neto, z.ses), "t_solo_entra_neto": tt(z.entra_neto.dropna(), z.ses[z.entra_neto.notna()])}; F.append(f)
    G = pd.DataFrame(F).round(3); G.to_csv(AQ / "UTILIDAD.csv", index=False); print(G.set_index("grupo").T.to_string())


if __name__ == "__main__": main(Path(sys.argv[1]))
