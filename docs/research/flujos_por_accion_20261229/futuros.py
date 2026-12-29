"""Reglas 22 a 26 de IDEAS.md en futuros, contra su control. Uso: futuros.py MATRICES CARPETA_ACCIONES EVENTOS.pkl -> CARPETA_ACCIONES/futuros.pkl.
Stop de seguridad a 1 rango medio. La 22 estima los dólares cortados con rendimiento por dólares operados el mes anterior, porque no hay cantidad de acciones gratis."""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. El número redondo (24) usa el precio crudo del contrato.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ), str(AQ.parent / "amplitud_gigantes_20261229"), str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
from edgelab.sdk import senales as Q
from edgelab.sdk.filtros import corrimiento


def lluvia(car, div, SES):
    """Percentil (año previo) de los dólares de dividendos cortados entre 14 y 28 días antes, por sesión."""
    d = div[div.fecha.dt.year >= 2003].copy(); d["mes"] = d.fecha.dt.to_period("M") - 1; P = []
    for f in sorted([*car.glob("d_*.npz"), *car.glob("x_*.npz")]):
        z = np.load(f); a = f.stem[2:]; P.append(pd.DataFrame(dict(mes=pd.Period(f"{a[:4]}-{a[4:]}"), tk=z["tk"], usd=np.nansum(z["X"][..., 3], 1), px=np.nanmedian(z["X"][..., 2], 1))))
    d = d.merge(pd.concat(P), on=["mes", "tk"]); d = d[(d.usd >= 1e8) & (d.px > 5)]; d["x"] = np.minimum(d.monto / d.px, .03) * d.usd; dia = d.groupby("fecha").x.sum().reindex(pd.date_range("2003-10-01", "2026-09-30")).fillna(0)
    s = dia.rolling(15).sum().shift(14); s = s[s.index.isin(pd.to_datetime(SES.astype(str)))]; return s.rolling(252, min_periods=200).rank(pct=True)


def main():
    d, car = Path(sys.argv[1]), Path(sys.argv[2]); D = {s: B.Mkt(s, d) for s in ("ES", "NQ", "YM", "RTY", "6E", "6B", "6J", "CL", "ZN", "ZB")}; SES = np.unique(pd.read_csv(AQ / "SESIONES.csv").sesion.to_numpy()); E = pd.read_pickle(sys.argv[3]); F = []
    def f(k, c, s, on, ent, sal, g):
        g = np.broadcast_to(np.asarray(np.nan_to_num(g), float), len(D[s].ses)); i = np.flatnonzero(np.asarray(on, bool) & (g != 0)); F.append(B.operar(D[s], i, ent, sal, g[i], 1.0, c).assign(regla=k))
    pl = lluvia(car, E["div"], SES); ordinal = pd.Series(range(len(SES)), SES); fs = pd.to_datetime(SES.astype(str)); q15 = {int(x) for a in pd.period_range("2003-10", "2026-09", freq="M") for x in SES[(fs >= a.start_time + pd.Timedelta(days=14))][:2]}
    fed = pd.read_csv(AQ / "FED.csv"); fed["f"] = fed.operationDate.str.replace("-", "").astype(int); an = (pd.to_datetime(fed.maturityRangeStart, errors="coerce") - pd.to_datetime(fed.operationDate)).dt.days / 365.25; L = fed[(fed.operationType == "Outright Coupon Purchase") & (an >= 7)].drop_duplicates("f", keep="last"); hm = L.closeTime.str.split(":").str; cie = pd.Series(hm[0].astype(int).to_numpy() * 60 + hm[1].astype(int).to_numpy(), L.f.to_numpy())
    print("compras largas de la Fed por año:", (L.f // 10000).value_counts().sort_index().to_dict(), "cierres:", cie.value_counts().to_dict(), "días con percentil:", int(pl.notna().sum()))
    with np.errstate(invalid="ignore"):
        for s in ("ES", "NQ", "YM", "RTY"):
            M = D[s]; x = pl.reindex(M.fecha).to_numpy(); f("22 LLUVIA_DE_DIVIDENDOS", 1, s, x >= .8, 571, 955, 1); f("22 LLUVIA_DE_DIVIDENDOS", 0, s, x <= .2, 571, 955, 1)
            f("23 QUINCENA", 1, s, np.isin(M.ses, list(q15)), 571, 955, 1); f("23 QUINCENA", 0, s, (M.fecha.day >= 8) & (M.fecha.day <= 12), 571, 955, 1)
        for s, paso in (("6E", .005), ("6B", .005), ("6J", .00005)):
            M = D[s]; k = corrimiento(Q.cargar_con_pasado(s))
            for c, a, b in ((1, 515, 600), (0, 605, 690)): p = M.p(a) + k; r = np.round(p / paso) * paso; z = (r - p) / M.u; f("24 CORTE_DE_LAS_DIEZ", c, s, (np.abs(z) >= .1) & (np.abs(z) <= .3), a, b, np.sign(z))
        M = D["CL"]; lon = np.array([(pd.Timestamp(x) + pd.Timedelta(hours=16)).tz_localize("Europe/London").tz_convert("America/New_York").hour * 60 for x in M.fecha])
        for h in np.unique(lon):
            for c, a in ((1, h), (0, h - 60)): on = lon == h; f("25a PLATTS_SIGUE", c, "CL", on, a + 10, a + 30, np.sign(M.p(a + 10) - M.p(a))); f("25b PLATTS_DEVUELVE", c, "CL", on, a + 30, a + 90, -np.sign(M.p(a + 30) - M.p(a)))
        mes = np.unique(L.f // 100)
        for s in ("ES", "NQ", "ZN", "ZB"):
            M = D[s]; ci = cie.reindex(M.ses).to_numpy(); si = np.isfinite(ci); no = ~si & np.isin(M.ses // 100, mes)
            if s in ("ES", "NQ"): f("26a COMPRAS_FED_INDICES", 1, s, si, 571, 955, 1); f("26a COMPRAS_FED_INDICES", 0, s, no, 571, 955, 1)
            else:
                for v in np.unique(ci[si]): f("26b COMPRAS_FED_BONOS", 1, s, ci == v, int(v) + 1, 900, -1)
                f("26b COMPRAS_FED_BONOS", 0, s, no, 661, 900, -1)
    T = pd.concat(F, ignore_index=True); T.to_pickle(car / "futuros.pkl"); print(T.groupby(["regla", "clase"]).agg(n=("sym", "size"), dias=("fecha", "nunique"), costo=("costo", "mean")).to_string())


if __name__ == "__main__": main()
