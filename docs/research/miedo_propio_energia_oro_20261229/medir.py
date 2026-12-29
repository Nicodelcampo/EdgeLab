"""K68: ajusta — matrices de base.py; entra y sale en la misma rueda. ¿Petróleo y oro siguen el día cuando OVX o GVZ están altos? Uso: medir.py MATRICES CARPETA_CBOE -> CSV. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
PUNTO = dict(CL=100., GC=10., SI=1000., NG=1000.)                          # USD por punto del micro (SI: SIL; NG: QG no es micro, sólo se informa en rangos)
# idea: mercado, índice, desde, mira, entra, sale, tamaño mínimo, lado, miedo alto
REGLAS = {"1 ULTIMA_HORA CL": ("CL", "OVX", 540, 810, 812, 868, 0., 1, True), "2 ULTIMA_HORA GC": ("GC", "GVZ", 500, 750, 752, 808, 0., 1, True), "3 TODO_EL_DIA CL": ("CL", "OVX", 540, 600, 602, 868, .25, 1, True),
          "4 TODO_EL_DIA GC": ("GC", "GVZ", 500, 560, 562, 808, .25, 1, True), "5 CALMA CL": ("CL", "OVX", 540, 810, 812, 868, 0., -1, False), "6 CALMA GC": ("GC", "GVZ", 500, 750, 752, 808, 0., -1, False),
          "réplica 1 NG": ("NG", "OVX", 540, 810, 812, 868, 0., 1, True), "réplica 2 SI": ("SI", "GVZ", 500, 745, 747, 803, 0., 1, True)}


def miedo(ses, cual, car):
    """Posición (0 a 1) del último cierre publicado ANTES de cada sesión dentro de su propia historia previa; vacío sin 250 datos o con más de 5 días de atraso."""
    v = pd.read_parquet(car / f"{cual}_daily.parquet"); f = pd.to_datetime(v["date"] if "date" in v else v.index); x = pd.Series(v["close"].to_numpy(float), pd.DatetimeIndex(f)).dropna().sort_index(); x = x[x.index < "2026-10-01"]
    r = x.expanding(250).rank(pct=True).to_numpy(); k = x.index.strftime("%Y%m%d").astype(int).to_numpy(); j = np.searchsorted(k, ses, "left") - 1; jj = np.maximum(j, 0)
    d = (pd.to_datetime(ses.astype(str)) - x.index[jj]).days.to_numpy(); return np.where((j >= 0) & (d <= 5), r[jj], np.nan)


def correr(M, car, r):
    """Una fila por operación; clase 1 con el miedo pedido, 0 con el opuesto."""
    _, ind, a, b, ent, sal, mn, lado, alto = r; w = miedo(M.ses, ind, car); mv = (M.p(b) - np.asarray(M.O[:, a - B.M0], float)) / M.u; hi, lo = w >= .6, w <= .4
    i = np.flatnonzero(M.ok & (hi | lo) & np.isfinite(mv) & (np.abs(mv) > mn)); x = B.operar(M, i, ent, sal, lado * np.sign(mv[i]), .5, (hi if alto else lo)[i])
    f = pd.Series(np.arange(len(M.ses)), M.ses).reindex(x.fecha).to_numpy(int); return x.assign(neto=x.bruto - x.costo, tam=np.abs(mv[f]), y=x.fecha // 10000)


def separa(x, az, n=4000):
    """p de una cola: el miedo no importa, a igual año y tercio de tamaño."""
    g = (x.y * 10 + x.groupby("y").tam.transform(lambda s: np.minimum((s.rank(method="first") - 1) * 3 // len(s), 2))).to_numpy(int); c, r = x.clase.to_numpy() == 1, x.neto.to_numpy(); o = np.argsort(g, kind="stable"); c, r, g = c[o], r[o], g[o]
    obs = r[c].mean(); return (1 + sum(r[c[np.lexsort((az.random(len(r)), g))]].mean() >= obs for _ in range(n))) / (n + 1)


def main():
    dir_, car = Path(sys.argv[1]), Path(sys.argv[2]); az = np.random.default_rng(29); F, L = [], {}
    for k, r in REGLAS.items():
        M = B.Mkt(r[0], dir_); x = correr(M, car, r); e = x[x.clase == 1]; L[k] = e; q = PUNTO[r[0]]; z = e[e.y >= 2020]; m = B.medir(x)
        F.append(dict(idea=k, n=len(e), por_mes=len(e) / len(np.unique(M.ses[M.ok & (M.ses > 20100901)] // 100)), bruto=m["bruto"], t_bruto=m["t_b"], costo=m["costo"], neto=m["neto"], t_neto=m["t_n"], control_bruto=m["ctrl"], p_miedo=separa(x, az) if len(e) > 50 and (x.clase == 0).sum() > 50 else np.nan,
                      neto_antes_2020=e.neto[e.y < 2020].mean(), neto_2020_22=z.neto[z.y <= 2022].mean(), neto_2023_26=z.neto[z.y >= 2023].mean(), n_2020=len(z), usd_bruto_2020=(z.bruto * z.u).mean() * q, usd_neto_2020=(z.neto * z.u).mean() * q))
    seis = [L[k].bruto.to_numpy() for k in REGLAS if not k.startswith("r")]; t = lambda v: v.mean() / v.std(ddof=1) * len(v) ** .5
    tope = np.quantile([max(t(v * az.choice([-1., 1.], len(v))) for v in seis) for _ in range(4000)], .95); T = pd.DataFrame(F); T["tope_azar_t"] = tope
    T.round(4).to_csv(AQ / "TABLA.csv", index=False); print(T.round(3).T.to_string()); pd.to_pickle(L, dir_ / "miedo_propio.pkl")
    # nada de futuro: cambiar todo precio desde la hora de entrada no cambia la señal
    M = B.Mkt("CL", dir_); a = correr(M, car, REGLAS["1 ULTIMA_HORA CL"]); s = M.F.copy() if isinstance(M.F, np.ndarray) else np.array(M.F); s[:, 812 - B.M0:] *= 1.5; M.F = s; b = correr(M, car, REGLAS["1 ULTIMA_HORA CL"]); print("señales distintas al alterar desde 13:32:", int((a.lado.to_numpy() != b.lado.to_numpy()).sum()), "de", len(a))


if __name__ == "__main__": main()
