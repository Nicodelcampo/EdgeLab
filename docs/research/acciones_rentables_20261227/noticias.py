"""Seguir o ir contra el salto según lo que la empresa presentó. Uso: noticias.py <tmp> <presentado.parquet>. Sólo DESC. Se elige en 57 meses y se mira en los otros 106."""
# K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "balances_intradia_20261227"), str(AQ.parents[2])]
import lados as Z
M = Z.M; GR = ("balance", "oferta", "fusión", "otra 8-K", "nada")


def grupos(tmp, f, x, dias):
    """Grupo de cada acción y día con lo aceptado desde las 09:30 de la rueda previa hasta las 09:30 de hoy; «sin dato» si la empresa no está en la lista."""
    s = pd.read_parquet(f); e = pd.read_parquet(f"{tmp}/f/earn.parquet"); ck = e.drop_duplicates("ticker").set_index("ticker").cik.astype(int); a = pd.to_datetime(s.acceptanceDateTime, utc=True)
    if HORA == "utc": a = a.dt.tz_convert("America/New_York")
    a = a.dt.tz_localize(None); fm, it = s.form.astype(str), s["items"].fillna(""); g = np.select([(fm.str.startswith("8-K")) & it.str.contains("2.02", regex=False), fm.isin(["424B1", "424B4", "424B5"]), fm.str.startswith(("SC TO", "425")) | (fm.str.startswith("8-K") & it.str.contains(r"1\.01|2\.01")), fm.str.startswith("8-K")], [0, 1, 2, 3], 9); h = a.dt.strftime("%Y%m%d").astype(int).to_numpy(); mi = (a.dt.hour * 60 + a.dt.minute).to_numpy(); k = np.searchsorted(dias, h + (mi >= 570)); v = (k < len(dias)) & (g < 9)
    q = pd.DataFrame(dict(cik=s.cik[v].to_numpy(), dia=dias[k[v]], g=g[v], h=a[v].dt.normalize().to_numpy())); q = q[(pd.to_datetime(q.dia.astype(str)) - q.h).dt.days <= 4]; q = q.groupby(["cik", "dia"]).g.min(); c = x.tk.map(ck); con = c.isin(set(s.cik)); r = q.reindex(pd.MultiIndex.from_arrays([c.fillna(-1).astype(int), x.dia])).to_numpy(); return np.where(con, np.where(np.isfinite(r), r, 4), -1).astype(int)


def hora(tmp, f):
    """La SEC marca la hora como UTC; se compara con los balances ya fechados en hora de Nueva York."""
    s = pd.read_parquet(f); s = s[s["items"].fillna("").str.contains("2.02", regex=False)]; e = pd.read_parquet(f"{tmp}/f/earn.parquet"); b = set(zip(e.cik.astype(int), pd.to_datetime(e.accepted_et).dt.strftime("%Y%m%d%H%M"))); a = pd.to_datetime(s.acceptanceDateTime, utc=True); r = {n: np.mean([z in b for z in zip(s.cik, t.dt.strftime("%Y%m%d%H%M"))]) for n, t in (("ny", a), ("utc", a.dt.tz_convert("America/New_York")))}; print("coincide la hora:", {k: round(float(v), 3) for k, v in r.items()}); return max(r, key=r.get)


if __name__ == "__main__":
    tmp, f = sys.argv[1:3]; pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200); HORA = hora(tmp, f); S = []
    for cual in ("eleccion", "reserva", "tercero"):
        G = Z.abrir(tmp, cual); x = G["x"]; g = grupos(tmp, f, x, G["dias"]); R = Z.reglas(G); V = {}
        for h in ("09:35", "10:00", "11:30"): s, j = R[f"sigue el salto {h}"]; V[f"sigue el salto {h}"] = (s, j); V[f"contra el salto {h}"] = (-s, j)
        s, j = R["sigue lo hecho 09:35"]; V["sigue la vela 09:35"] = (s, j); V["contra la vela 09:35"] = (-s, j)
        for n, (s, j) in V.items():
            T, T1 = (M.simular(G, ent=Z.entrada(G, s, j, ta))[0] for ta in (0, 1)); k = np.isfinite(T.r).to_numpy() & (T.r.abs() < 5000).to_numpy(); S.append(pd.DataFrame(dict(regla=n, et=cual == "eleccion", g=g[k], dia=x.dia[k], lado=T.lado[k], arriba=(x.salto > 0)[k], grande=(x.salto.abs() > 1)[k], r=T.r[k], n=(T.r - x.costo)[k], n1=(T1.r - x.costo)[k])))
    A = pd.concat(S, ignore_index=True); A["gr"] = np.array(GR + ("sin dato",), object)[A.g]; L = []

    def fila(z, **k):
        d = z.groupby("dia")[["r", "n", "n1"]].mean(); y = {**k, "ops": len(z), "dias": len(d)}
        for n, q in (("elegir", z.et), ("otros", ~z.et)): w = z[q].groupby("dia")[["n", "n1"]].mean(); y |= {n: w.n.mean(), f"t_{n}": M.t(w.n)}
        return y | dict(bruto=d.r.mean(), neto=d.n.mean(), t=M.t(d.n), tarde=d.n1.mean(), desde17=d.n[d.index > 20170101].mean(), sin10=np.sort(d.n)[:-10].mean())
    print(A[A.regla == "sigue el salto 09:35"].groupby("gr").size().to_dict()); L = pd.DataFrame([fila(z, grupo=a, regla=b) for (a, b), z in A.groupby(["gr", "regla"])]); L.round(2).to_csv(AQ / "NOTICIAS.csv", index=False); print(L.sort_values(["grupo", "t_elegir"], ascending=[True, False]).round(1).to_string(index=False)); C = []
    for (a, b), z in A[A.gr.isin(["oferta", "nada", "otra 8-K", "fusión"])].groupby(["gr", "regla"]):
        for n, q in (("salto arriba", z.arriba), ("salto abajo", ~z.arriba), ("salto > 1 ATR", z.grande), ("arriba > 1 ATR", z.grande & z.arriba), ("abajo > 1 ATR", z.grande & ~z.arriba)):
            if z[q].dia.nunique() > 80: C.append(fila(z[q], grupo=a, regla=b, corte=n))
    C = pd.DataFrame(C); C.round(2).to_csv(AQ / "NOTICIAS_CORTES.csv", index=False); print(len(C), "cortes; los 14 mejores al elegir"); print(C.sort_values("t_elegir", ascending=False).head(14).round(1).to_string(index=False))
