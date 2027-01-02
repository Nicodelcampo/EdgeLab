"""Mercados de «¿dirá tal palabra?»: pruebas para romper la venta del SÍ. Uso: python dichos.py <carpeta de juntar.py> <series.json> <salida.json>. K68: sin futuros."""
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

P = Path(sys.argv[1]); SER = {s["ticker"]: (s.get("category") or "?", s.get("fee_type") or "?", s.get("title")) for s in json.load(open(sys.argv[2]))["series"]}; c = duckdb.connect(); c.execute("set TimeZone='UTC'")
m = c.execute(f"select row_number() over (order by ticker) id, ticker, ev, serie, r='yes' si, epoch(cierre::timestamptz)::bigint cierre, epoch(abre::timestamptz)::bigint abre from '{P}/contratos.parquet'").df(); viejo = {s[2:]: v for s, v in SER.items() if s.startswith("KX")}
inf = {s: SER.get(s) or viejo.get(s) or ("?", "quadratic", "") for s in m.serie.unique()}; m["cat"] = m.serie.map(lambda s: inf[s][0]); M = m[m.cat == "Mentions"].set_index("id"); c.register("ids", pd.DataFrame({"id": M.index})); print("contratos", len(M), "eventos", M.ev.nunique(), "salió SÍ", round(M.si.mean(), 3), "con comisión del que espera", sum("maker" in inf[s][1] for s in M.serie.unique()))
t = c.execute(f"select id, seg, precio::int p, n, compra from '{P}/ops-*.parquet' join ids using (id) order by id, seg").df(); S = {}


def res(x, peso=None):
    if len(x) < 10: return {"n": len(x)}
    e = x.groupby("ev").g.agg(["sum", "size"]); c_ = x.g.mean(); se = 1e-9 + np.sqrt(((e["sum"] - c_ * e["size"]) ** 2).sum()) / len(x); k = e["sum"].sort_values(ascending=False); return {"n": len(x), "eventos": len(e), "centavos": round(float(c_), 2), "t por evento": round(float(c_ / se), 1), "eventos a favor": round(float((e["sum"] > 0).mean()), 2), "pago medio": round(float(x.pago.mean()), 1), "% sobre lo puesto": round(float(c_ / (100 - x.pago).mean() * 100), 1), "sin los 10 mejores eventos": round(float(x[~x.ev.isin(k.index[:10])].g.mean()), 2) if len(e) > 20 else None}


def primeras(W=3600, k=1, dura=True):
    """La primera orden que se llena en cada contrato: oferta de SÍ k centavos sobre el último precio de ventanas anteriores (hasta 24 h)."""
    b = t.seg // W; g = t.assign(b=b).groupby(["id", "b"]); z = pd.DataFrame({"ult": g.p.last(), "alto": t[t.compra].assign(b=b).groupby(["id", "b"]).p.max()}).reset_index(); z["ant"] = z.groupby("id").ult.shift(); z["bant"] = z.groupby("id").b.shift(); z = z[z.ant.notna() & (z.b - z.bant <= 86400 // W)]; q = z.ant + k
    z = z.assign(pago=q)[(z.alto > q if dura else z.alto >= q) & q.between(1, 99)].sort_values(["id", "b"]).groupby("id").first().join(M, how="inner"); z["g"] = z.pago - 100 * z.si; z["mes"] = pd.to_datetime(z.b * W, unit="s").dt.strftime("%Y-%m"); z["faltan_h"] = (z.cierre - z.b * W) / 3600; return z


x = primeras(); a = x[x.pago > 15]; S["1+2 una venta por contrato, dura, 16 a 99"] = res(a); S["todas las de 1 a 99"] = res(x); S["blanda, 16 a 99"] = res((y := primeras(dura=False))[y.pago > 15]); S["ventana de 6 horas"] = res((y := primeras(21600))[y.pago > 15]); S["tres centavos arriba"] = res((y := primeras(k=3))[y.pago > 15])
def clase(s):
    n = (s + " " + str(inf[s][2])).upper(); return "deportes (retirados)" if any(k in n for k in ("NFL", "NBA", "MLB", "NHL", "FOOTBALL", "SNF", "TNF", "MNF", "UFC", "NCAA", "ESPN", "SPORT", "SUPER BOWL", "BASEBALL", "WNBA", "SBMENTION")) else "Trump (frenados)" if "TRUMP" in n or "DJT" in n else "empresas" if "EARNING" in n else "otros"


a = a.assign(clase=a.serie.map(clase)); queda = a[a.clase.isin(["empresas", "otros"])]; S["LO QUE QUEDA HOY: sin Trump ni deportes"] = res(queda)
for n, y in a.groupby("clase"): S[f"clase {n}"] = res(y)
S["lo que queda, por mes"] = {n: [res(y).get("centavos"), len(y), y.ev.nunique()] for n, y in queda.groupby("mes")}; S["lo que queda, por serie"] = {n: [round(float(y.g.mean()), 1), len(y), y.ev.nunique()] for n, y in queda.groupby("serie")}
for lo, hi in ((1, 15), (16, 35), (36, 65), (66, 85), (86, 99)): S[f"pago {lo} a {hi}"] = res(x[x.pago.between(lo, hi)])
for s, y in a.groupby("serie"): S[f"serie {s}: {str(inf[s][2])[:45]}"] = res(y)
for s, y in a.groupby("mes"): S[f"mes {s}"] = res(y)
# cruzando la punta: comprar NO al precio de la última compra de NO ajena, pagando comisión; un intento por contrato, a las N horas de la primera operación
for h in (1, 6, 24):
    z = t[~t.compra].merge(t.groupby("id").seg.min().rename("ini").reset_index(), on="id"); z = z[z.seg >= z.ini + h * 3600].groupby("id").first().join(M, how="inner"); z["pago"] = z.p; z = z[z.pago.between(16, 99)]; z["g"] = z.pago - 100 * z.si - 7 * z.pago * (100 - z.pago) / 1e4; S[f"cruzando, primera compra de NO tras {h} h, con comisión"] = res(z); z["g"] -= 2; S[f"  y dos centavos peor ({h} h)"] = res(z); z["g"] += 2; S[f"  lo que queda hoy ({h} h)"] = res(z[z.serie.map(clase).isin(["empresas", "otros"])])
v = t[t.compra].merge(a[["pago", "b"]], left_on="id", right_index=True); v = v[(v.seg // 3600 == v.b) & (v.p > v.pago)].groupby("id").n.sum(); S["contratos que pasaron sobre mi precio en esa hora"] = {"mediana": float(v.median()), "cuarto de abajo": float(v.quantile(.25)), "promedio": round(float(v.mean()))}; S["horas hasta el cierre, mediana"] = round(float(a.faltan_h.median()), 1)
for n, r in S.items(): print(n, r)
Path(sys.argv[3]).write_text(json.dumps(S, indent=1, ensure_ascii=False, default=float))
