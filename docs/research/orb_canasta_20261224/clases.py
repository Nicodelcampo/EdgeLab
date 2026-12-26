"""(3) La misma ruptura con reloj y contexto propios de cada clase. Contexto 2 de 3: ayer de ida y vuelta en su propia sesión, calma propia (GVZ en oro; rango de ayer sin salto en el resto) y noche a favor.
DAX: CFD de Dukascopy en hora de Berlín; sin costo canónico, se usa 1,5 puntos ida y vuelta (el declarado en ideas_baratas_t1.py), sólo orientativo: manda el bruto."""
from motor import *
cal = pd.read_csv(RAIZ / "config/noticias/calendario_usd_tier1.csv"); t = pd.to_datetime(cal.ts_utc, format="%Y-%m-%dT%H:%MZ").dt.tz_localize("UTC").dt.tz_convert(NY); cal["f"] = t.dt.strftime("%Y%m%d").astype(int); cal["hm"] = t.dt.strftime("%H:%M")
G830 = set(cal.f[(cal.hm == "08:30") & cal.evento.str.contains("CPI|NFP|PPI|RETAIL|GDP|PCE")]); G2 = set(cal.f[(cal.hm == "08:30") & cal.evento.str.contains("CPI|NFP")])
mk = set(pd.DatetimeIndex(pd.read_parquet(D8 / "us_market_events_calendar_2006_2026.parquet").index).strftime("%Y%m%d").astype(int)); ds = lambda f, k: int((pd.Timestamp(str(f)) + pd.Timedelta(days=k)).strftime("%Y%m%d")); wd = lambda f: pd.Timestamp(str(f)).weekday()
eia = lambda f: wd(f) == 2 and ds(f, -2) in mk
C = [("CL 09:00", "CL", 900, 1225, (3, 12), NY, "propia"), ("CL 10:30", "CL", 990, 1225, (1, 3), NY, "propia"), ("CL 10:30 largo", "CL", 990, 1225, (3, 12), NY, "propia"), ("GC 08:20", "GC", 860, 1165, (3, 12), NY, "gvz"),
     ("ZN 08:20", "ZN", 860, 1255, (3, 12), NY, "propia"), ("ZN 08:30", "ZN", 870, 1255, (3, 12), NY, "propia"), ("ZB 08:20", "ZB", 860, 1255, (3, 12), NY, "propia"), ("ZB 08:30", "ZB", 870, 1255, (3, 12), NY, "propia"),
     ("DAX 09:00 a 16:55", "DAX", 900, 1375, (3, 12), "Europe/Berlin", "propia"), ("DAX 09:00 a 15:25", "DAX", 900, 1285, (3, 12), "Europe/Berlin", "propia")]
T, G, OP = [], np.random.default_rng(3), {}; ant = (None, None)
for nom, sym, ap, fin, ns, zona, calma in C:
    if ant[0] != sym: ant = (sym, sesiones(sym, zona))
    o = senales(sym, ap, fin, ns, zona, calma, datos=ant[1]); k = 1.5 if sym == "DAX" else costo(sym); o["R"] = o.bruto - k / o.st; o["ctx"] = nctx(o); OP[nom] = o; f = o.fecha
    casos = {"todos": o.ctx >= 0, "2 de 3": o.ctx >= 2, "0 o 1": o.ctx < 2}
    if "10:30" in nom: w = f.map(eia); casos = {"mié EIA": w, "mié EIA 2 de 3": w & (o.ctx >= 2), "mié EIA noche a favor": w & (o.s * o.noche > .1), "otros días": f.map(wd) != 2, "otros días 2 de 3": (f.map(wd) != 2) & (o.ctx >= 2)}
    if sym in ("GC", "ZN", "ZB"): w = f.isin(G830); casos.update({"dato 08:30": w, "dato 08:30 y 2 de 3": w & (o.ctx >= 2), "CPI o NFP": f.isin(G2), "sin dato": ~w})
    for c, m in casos.items():
        for era, a, b in (("todo", 200801, 202609), ("2018+", 201801, 202609), ("2008-17", 200801, 201712)):
            q = m & (f // 100 >= a) & (f // 100 <= b); e = elegir(o, q)
            if len(e) < 40: continue
            r = resumen(e, max(a, int(o.fecha.min() // 100)), hasta=b); dd = e.groupby("fecha").bruto.sum(); T.append(dict(caso=nom, filtro=c, era=era, costo=round((e.bruto - e.R).mean(), 3), t_bruto=round(dd.mean() / dd.std() * len(dd) ** .5, 2), **r))
T = pd.DataFrame(T); pd.set_option("display.width", 250); print(T.drop(columns=["dias_mes", "sin3", "par", "impar"]).to_string(index=False)); T.to_csv("clases.csv", index=False); pd.to_pickle(OP, TMP / "clases.pkl")
