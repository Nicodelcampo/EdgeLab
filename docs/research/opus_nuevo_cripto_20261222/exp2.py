from ruptura import *
R = []
def add(f, v, o, n=2, **e): R.append(dict(fam=f, v=v, **medir(o, n, extra=e)))
hab = lambda d: d < 5
fin = lambda d: d >= 5
B = dict(k=2.)
for s in ("BTCUSDT", "ETHUSDT"):
    for l in (1, -1): add("activo", f"{s} lado{l}", ruptura(X[s], s, 2., l), 1)
for k in (1.25, 1.75, 2.25, 2.5, 3.): add("k", f"k{k}", ambos(k=k))
for h in (0, 120, 240, 360, 480, 540, 570, 600, 660, 720, 840, 960, 1080, 1200, 1320):       # placebo de ancla: misma duración y regla
    for l in (1, -1): add("ancla", f"ancla {h//60:02d}:{h%60:02d} +7,5h lado{l}", ambos(ancla=h, hasta=(h + 450) % 1440, lado=l))
for nm, h in (("12:00", 720), ("16:00", 960), ("16:30", 990), ("19:00", 1140), ("00:00", 0), ("09:15 sig", 555)): add("salida", nm, ambos(hasta=h, ult=60))
for nm, d in (("habil", hab), ("finde", fin)):
    for l in (1, -1): add("dia", f"{nm} lado{l}", ambos(dias=d, lado=l))
for a in (1, 2, 4): add("atraso", f"{a*15} min", ambos(atraso=a))
for L in (7, 10, 20): add("memoria", f"{L} d", ambos(look=L))
for p in (15, 60): add("paso", f"{p}", ambos(paso=p))
for d in (30, 120, 180): add("desde", f"{d}", ambos(desde=d))
for st in (.5, 1., 1.5): add("stop", f"{st}", ambos(stop=st))
for u in (120, 180, 240): add("ultima", f"{u} min antes", ambos(ult=u))
d = guarda("EXP2.json", R); pd.set_option("display.width", 250, "display.max_rows", 400); print(len(d)); print(d.to_string())
