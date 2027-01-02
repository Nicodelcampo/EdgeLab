"""K68: rupturas con `senales.cargar_con_pasado`; lo demás sale de la tabla de `medir.py`. Busca todos los factores solos, de a dos y de a tres (tercio alto o bajo), elige en una mitad de los años y mide en la otra;
el azar corre los resultados en el tiempo y se queda con el mejor de toda la búsqueda. Uso: trios.py R.pkl"""
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E, fichas as F, senales as S
from medir import INDICES, puesto
AQUI = __file__.rsplit("/", 1)[0]; DESDE = int(sys.argv[2]) if len(sys.argv) > 2 else 20180101; VECES, MIN = 200, 40 if DESDE >= 20180101 else 80

def ruptura(s):
    M = S.cargar_con_pasado(s, ("DESC",)); f = F.completar(dict(id="r", senal="_SIEMPRE", ventana=["09:30", "15:55"], unidad="sesion20", mercados=[s], stop_atr=.4, parametros=dict(lado=1), entrada=dict(disparador="ruptura_rango", disparos=2, parametros=dict(rangos=[15, 60]))))
    o = E.en_dolares(M, f, F.operar(M, f)); o = o[o.clase == "EVENTO"]; v = pd.Series((M.V[:, M.col(570):M.col(585)]).sum(1), M.ses); return s, o.set_index("fecha")[["lado", "bruto", "usd", "costo_usd"]]

def preparar(R, U):
    cal = R["NQ"][0].index; cal = cal[cal >= DESDE]; Y, K, G = {}, [], []
    for s in INDICES:
        t, f = R[s][0].reindex(cal), R[s][1]; vix = f.drop(columns=["tamano", "hoy"]); q = np.column_stack([puesto(vix[c]) for c in vix]); q = pd.DataFrame(q, f.index).reindex(cal).to_numpy(); K.append(np.hstack([q > 2 / 3, q < 1 / 3])); G.append(np.arange(len(cal)))
        u = U[s]; b = (u.bruto - u.costo_usd / u.usd).groupby(level=0).sum().reindex(cal).to_numpy()
        for nom, y in (("dia", (t.dia_c_bruto / t.dia_c_costo_usd.where(t.dia_c_costo_usd > 0) * 0 + t.dia_c_bruto - t.dia_v_bruto) / 2), ("tarde", t.tarde_c_bruto), ("ruptura", pd.Series(b, cal))): Y.setdefault(nom, []).append(np.asarray(y, float))
    n = list(vix.columns); return cal.to_numpy(), {k: np.column_stack(v) for k, v in Y.items()}, np.stack(K, 2), [c + "+" for c in n] + [c + "-" for c in n], len(n)

def casillas(K, y, sel, X):
    """Suma y cuenta por casilla con los cuatro índices juntos; `X` son los pares (o los solos) ya multiplicados."""
    v = np.isfinite(y) & sel[:, None]; w = np.where(v, y, 0.0)
    k = K.transpose(0, 2, 1).reshape(-1, K.shape[1]); s = X.T @ (k * w.reshape(-1, 1)); n = X.T @ (k * v.reshape(-1, 1).astype(np.float32)); return s, n

def main():
    R = pd.read_pickle(sys.argv[1])
    with ProcessPoolExecutor(4) as ex: U = dict(ex.map(ruptura, INDICES))
    pd.to_pickle(U, "/dev/shm/flu/U.pkl"); cal, Y, K, nom, nf = preparar(R, U); K = K.astype(np.float32); k = K.transpose(0, 2, 1).reshape(-1, K.shape[1]); m = K.shape[1]; g = np.random.default_rng(3)
    par = [(a, b) for a, b in combinations(range(m), 2) if a % nf != b % nf]; X1, X2 = np.ones((len(k), 1), np.float32), np.column_stack([k[:, a] * k[:, b] for a, b in par]).astype(np.float32); anio = cal // 10000
    mk3 = np.array([[c % nf not in (a % nf, b % nf) and c > b for c in range(m)] for a, b in par]); mk2 = np.array([[b % nf != a % nf and b > a for b in range(m)] for a in range(m)]); F_ = []
    for quien, y in Y.items():
        firma = quien == "ruptura"
        for orden, X, mk in ((1, X1, np.ones((1, m), bool)), (2, k, mk2), (3, X2, mk3)):
            def corre(z):
                A = [casillas(K, z, anio % 2 == i, X) for i in (0, 1)]; z0 = z - np.nanmean(z); sd = np.nanstd(z); t = [np.where(mk & (n >= MIN * (1 + (orden < 3))), s / np.sqrt(np.maximum(n, 1)) / sd, np.nan) for s, n in A]; ok = np.isfinite(t[0]) & np.isfinite(t[1])
                c = np.corrcoef(t[0][ok], t[1][ok])[0, 1]; tot = (t[0] + t[1])[ok] / 2 ** .5; best = np.nanmax(tot if firma else np.abs(tot)); fuera = []
                for i in (0, 1):                                           # las 20 mejores de una mitad, medidas en la otra (promedio por operación, con el signo elegido)
                    e = np.where(ok, t[i] if firma else np.abs(t[i]), -9).ravel(); j = np.argsort(-e)[:20]; s, n = A[1 - i]; sg = np.ones(20) if firma else np.sign(t[i].ravel()[j]); fuera.append(np.nanmean(sg * s.ravel()[j] / np.maximum(n.ravel()[j], 1)))
                return ok.sum(), c, best, float(np.mean(fuera)), t, ok
            r = corre(y); N = [corre(np.roll(y, int(d), 0))[:4] for d in g.integers(30, len(cal) - 30, VECES)]; N = np.array(N, float); p = lambda j: (1 + (N[:, j] >= r[j]).sum()) / (VECES + 1)
            F_.append(dict(resultado=quien, factores=orden, casillas=int(r[0]), corr_mitades=r[1], p_corr=p(1), mejor_t=r[2], p_mejor=p(2), las20_fuera=r[3], azar_20=N[:, 3].mean(), p_20=p(3)))
            tt = np.where(r[5], (r[4][0] + r[4][1]) / 2 ** .5, 0.); j = np.argsort(-(tt if firma else np.abs(tt)).ravel())[:6]
            for q in j:
                a, b = np.unravel_index(q, tt.shape); et = [[]] if orden == 1 else ([[x] for x in range(m)] if orden == 2 else [list(z) for z in par]); print(quien, orden, " · ".join(nom[x] for x in et[a] + [b]), f"t {tt[a, b]:+.2f} mitades {r[4][0][a, b]:+.2f} {r[4][1][a, b]:+.2f}")
    D = pd.DataFrame(F_).round(4); D.to_csv(AQUI + f"/TRIOS_{DESDE // 10000}.csv", index=False); print(D.to_string())
if __name__ == "__main__": main()
