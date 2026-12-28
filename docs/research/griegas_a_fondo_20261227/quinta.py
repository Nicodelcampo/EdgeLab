"""K68: excluye — sesiones con empalme, y la siguiente cuando la regla usa la víspera. Tercera ronda de IDEAS.md: vías salteadas. Uso: quinta.py CARPETA"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from reglas import AQUI, INDICES, armar, cadenas, costo, eventos, flujos, grande, mercados, t_dia
from segunda import puesto
from puntaje import rellenar
from edgelab.sdk import senales as S


def resumen(T, por="regla"):
    F = []
    for k in T[por].unique():
        for e, d in (("todo", 0), ("2018+", 20180101), ("2022+", 20220101)):
            x = T[(T[por] == k) & (T.fecha >= d)]; y = x.dropna(subset=["si"]); z = x.dropna(subset=["no"])
            if len(y) > 20: F.append(dict(regla=k, desde=e, ops=len(y), dias_mes=y.fecha.nunique() / max((x.fecha // 100).nunique(), 1), bruto=y.si.mean(), costo=y.costo.mean(), neto=(y.si - y.costo).mean(), t=t_dia(y.si - y.costo, y.fecha), t_bruto=t_dia(y.si, y.fecha), sin_condicion=z.no.mean() if len(z) else np.nan, compra=y.si[y.lado > 0].mean(), venta=y.si[y.lado < 0].mean(), **{m: g.si.mean() for m, g in y.groupby("mercado")}))
    return pd.DataFrame(F)


def ordenes(MM, Z):
    L = []
    for s in ("YM", "RTY", "ES", "NQ"):
        M = MM[s]; a, C, u, pc, pos, ok = armar(s, M, Z[s]); f = flujos(Z[s], pos, {t: u(t) / pc - 1 for t in (600, 630, 840, 900, 930)}); v = puesto(np.where(ok, f["vence", "diez"], np.nan)); c = costo(s, M, a, u); d = pd.read_parquet(Path("data/flujo_60s") / f"{s}__60s.parquet", columns=["bucket_utc_ns", "signed_volume", "volume"]); t = pd.to_datetime(d.bucket_utc_ns, utc=True).dt.tz_convert("America/New_York"); d["m"] = t.dt.hour * 60 + t.dt.minute; d["fecha"] = t.dt.year * 10000 + t.dt.month * 100 + t.dt.day; d = d[d.m.between(560, 929) & d.fecha.isin(M.ses[ok & M.pedidas()])]; d["fin"] = (d.m // 10 + 1) * 10
        g = d.groupby(["fecha", "fin"])[["signed_volume", "volume"]].sum().reset_index(); g["des"] = g.signed_volume / g.volume; g = g[g.fin.between(600, 920)]; i = pd.Series(np.arange(len(M.ses)), index=M.ses).reindex(g.fecha).to_numpy().astype(int); p = lambda m: C[i, m - S.M0 - 1]; g["si"] = -np.sign(g.des) * (p(g.fin.to_numpy() + 30) - p(g.fin.to_numpy())) / a[i]; g["v"], g["costo"], g["mercado"], g["lado"], g["no"] = v[i], c[i], s, -np.sign(g.des), np.nan; m = g.des.abs().rolling(33 * 20, min_periods=33 * 5).quantile(.8).shift(1); g = g[g.des.abs() > m]; L.append(g)          # umbral de los 20 días previos
    g = pd.concat(L); g["regla"] = np.where(g.v > .5, "N4 vence mucho", "N4 vence poco"); return g.dropna(subset=["v"])


def fed():
    F = []; x0 = dict(GC="oro", ZN="bono 10", ZB="bono 30"); x0["6E"] = "euro"
    for s in x0: M = S.cargar_con_pasado(s, ("DESC",)); a = S.ancho_sesion(M); C = rellenar(M.C); u = lambda b: C[:, b - S.M0 - 1]; q = eventos(M.ses, ["FOMC_DECISION"], 840) & M.pedidas() & ~M.empalme; F.append(dict(mercado=x0[s], reuniones=int(q.sum()), **{f"{h // 60}:{h % 60:02d}": np.nanmean(((u(955) - u(h)) / a)[q]) for h in (845, 870, 885, 900, 915)}, t_1445=t_dia(pd.Series(((u(955) - u(885)) / a)[q]), pd.Series(M.ses[q]))))
    return pd.DataFrame(F)


def main():
    D = Path(sys.argv[1]); MM = mercados(); Z = cadenas(D); T = []; H = {}
    for s, M in MM.items():
        a, C, u, pc, pos, ok = armar(s, M, Z[s]); r = {t: u(t) / pc - 1 for t in (600, 630, 840, 900, 930)}; f = flujos(Z[s], pos, r); c = costo(s, M, a, u); q = ok & M.pedidas(); mov = lambda x, y: (u(y) - u(x)) / a; R = {}
        e = pd.read_csv(AQUI.parent / "cadenas_causales_20261227" / "SERIES.csv.gz", parse_dates=["fecha"], index_col=0)[f"tamano_{s}"]; g1 = -f["gA", 930] * r[930] * 100 + np.nan_to_num(S._de_la_vispera(M, e)) * r[930] + f["A", 930, "todo"]; g1 = np.where(ok, g1, np.nan); gr = grande(g1); ay, ag = M.previo(g1), M.previo(gr.astype(float)) == 1
        for n, x, y in (("N1 noche", -355, 570), ("N1 sesión", -355, 955), ("N1 día", 571, 955)): R[n] = (-np.sign(ay), ag, x, y)
        no = f["otros"][:, 8]; nu = f["otros"][:, 7]; R["N2"] = (np.sign(no), grande(no), -355, 570); R["N3"] = (np.sign(nu), grande(nu - pd.Series(nu).rolling(60).median().shift(1).to_numpy()), 575, 955)
        d = pd.to_datetime(pd.Series(M.ses.astype(str))); lun = d - pd.to_timedelta(d.dt.weekday, "D"); v3 = lun + pd.Timedelta(days=4); op = v3.dt.day.between(15, 21).to_numpy(); v3 = v3 - pd.Timedelta(days=7); po = v3.dt.day.between(15, 21).to_numpy(); uno = np.ones(len(a)); R["N6 vencimiento"] = (uno, op, -355, 955); R["N6 siguiente"] = (-uno, po, -355, 955)
        fe = eventos(M.ses, ["FOMC_DECISION"], 840) & q
        for x in (845, 855, 870, 885, 900, 915, 930): R[f"R1 {x // 60}:{x % 60:02d}"] = (-uno, fe, x, 955)
        for k, (l, w, x, y) in R.items(): z = l * mov(x, y); T.append(pd.DataFrame(dict(regla=k, mercado=s, fecha=M.ses, lado=l, si=np.where(q & w & (l != 0), z, np.nan), no=np.where(q & ~w & (l != 0), z, np.nan), costo=c)))
    pd.set_option("display.width", 260, "display.max_columns", 30); F = resumen(pd.concat(T + [ordenes(MM, Z)])); F.round(4).to_csv(AQUI / "TERCERA_RONDA.csv", index=False); print(F.round(3).to_string()); X = fed(); X.round(4).to_csv(AQUI / "FED_OTROS.csv", index=False); print(X.round(3).to_string())


if __name__ == "__main__": main()
