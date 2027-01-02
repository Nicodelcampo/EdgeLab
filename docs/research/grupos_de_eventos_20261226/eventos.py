"""Una regla en todos los eventos y mercados, juzgada por grupo. Uso: eventos.py MATRICES"""
# K68: ajusta — usa las matrices de base.py, sin escalones de contrato ni sesiones de empalme.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).parent; sys.path[:0] = [str(AQ.parent / "obligados_nuevos_20261226")]
import segunda as S
from reglas import B, H, HS, VIXV, RAIZ, en
from edgelab.sdk.senales import minuto_en_zona
CL = dict(INDICES=B.INDICES, METALES=B.METALES, ENERGIA=B.ENERGIA, BONOS=B.BONOS, DIVISAS=B.DIVISAS); DE = {s: c for c, L in CL.items() for s in L}; MM = {}


def eventos():
    """{grupo: [(hora local, zona, fechas)]}. Los inventarios se corren un día si hubo feriado antes en la semana."""
    e = pd.read_csv(RAIZ / "config/noticias/calendario_usd_tier1.csv"); t = pd.to_datetime(e.ts_utc, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); f, h = t.dt.normalize(), t.dt.strftime("%H:%M"); NY = "America/New_York"
    def us(*k): q = e.evento.isin(k); return [(x, NY, set(f[q & (h == x)])) for x in sorted(set(h[q])) if (q & (h == x)).sum() >= 10 and x <= "11:00"]
    w = pd.Series(H, H); lun = np.array([(x - pd.Timedelta(days=x.dayofweek)) in HS for x in H]); d = H.dayofweek
    op = set(H[pd.read_parquet(RAIZ / "data/m1nt8/us_market_events_calendar_2006_2026.parquet").is_monthly_opex.to_numpy(bool)]); FE = S.FE
    return dict(BANCOS=[("13:45", "Europe/Berlin", FE["BCE"]), ("12:00", "Europe/London", FE["BOE"] - FE["BCE"]), ("12:00", "Asia/Tokyo", FE["BOJ"]), ("09:30", "Europe/Zurich", FE["SNB"]), ("14:30", "Australia/Sydney", FE["RBA"])],
                INFLACION=us("CPI", "PPI", "PCE_PERSONAL_INCOME_OUTLAYS"), EMPLEO=us("NFP_EMPLOYMENT_SITUATION", "INITIAL_JOBLESS_CLAIMS", "JOLTS"), ACTIVIDAD=us("RETAIL_SALES", "GDP_RELEASE", "GDP_ADVANCE", "GDP_SECOND", "GDP_THIRD", "ISM_MANUFACTURING_PMI", "ISM_SERVICES_PMI"),
                FED_HABLADA=us("FED_CHAIR_TESTIMONY", "FED_CHAIR_JACKSON_HOLE"), INV_PETROLEO=[("10:30", NY, set(H[(d == 2) & lun]))], INV_GAS=[("10:30", NY, set(H[(d == 3) & lun]))], VENCIMIENTOS=[("09:30", NY, VIXV | op)])


EVE = eventos()


def tarea(x):
    s, D = x; M = B.Mkt(s, D); F = np.asarray(M.F, float); i = np.arange(len(M.ses)); R = []
    for g, L in EVE.items():
        for hh, z, dias in L:
            try: T = minuto_en_zona(M, hh, z)
            except ValueError: continue
            v = en(M, dias)
            for E in (30, 60, 105):
                p = lambda a: F[i, np.clip(a - B.M0 - 1, 0, F.shape[1] - 1)]; a = T + E + 1; b = np.minimum(a + 384, 955); d = (p(a - 1) - p(T - 5)) / M.u; q = np.flatnonzero(np.isfinite(d) & (np.abs(d) >= 0.25) & (b - a >= 60))
                
                for k in (1, -1): X = B.operar(M, q, a[q], b[q], k * np.sign(d[q]), 0.5, v[q].astype(int)); R.append(X.assign(grupo=g, hora=hh + z[-6:], E=E, va=k))
    return pd.concat(R)


if __name__ == "__main__":
    D = Path(sys.argv[1])
    with Pool(4) as p: A = pd.concat(p.imap_unordered(tarea, [(s, D) for s in DE], chunksize=1), ignore_index=True)
    A["cl"] = A.sym.map(DE); A["y"] = A.fecha // 10000; A.to_pickle(D.parent / "w/eventos.pkl"); T = A[A.va == 1]; V = T[T.clase == 1].drop_duplicates(["sym", "fecha", "grupo", "E"]); C = T[T.clase == 0]
    r = V.groupby(["grupo", "cl", "E"]).apply(lambda x: pd.Series(dict(n=len(x), dias=x.fecha.nunique(), bruto=x.bruto.mean(), t=B.t_dia(x.bruto, x.fecha), costo=x.costo.mean()))).reset_index(); c = C.groupby(["grupo", "cl", "E"]).bruto.mean().rename("ctrl").reset_index(); r = r.merge(c, how="left")
    pd.set_option("display.width", 220); r["veces"] = r.bruto / r.costo; r.round(4).to_csv(AQ / "CELDAS.csv", index=False)
    print("celdas", len(r), "| bruto medio de todo", round(V.bruto.mean(), 4), "control", round(C.bruto.mean(), 4), "| costo", round(V.costo.mean(), 4)); print(r.pivot_table(index="grupo", columns="cl", values="bruto").round(3).to_string()); print(r.sort_values("t", key=abs, ascending=False).head(14).round(3).to_string(index=False))
