"""K68: excluye — `fichas.operar` deja afuera la sesión del empalme y la siguiente. Traslada cada regla de ORIGEN.json a los mercados pedidos y guarda, por celda, resumen y suma mensual neta.
Uso: corre.py SALIDA MERCADO [MERCADO ...]. RECORRIDO: no compara máximos ni mínimos, sólo llama al motor de fichas."""
import json, pickle, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import fichas as F, senales as S, traslado as T
AQUI = Path(__file__).parent


def celda(o, sorteos):
    """Resumen de una celda y placebo de calendario corrido con los mismos corrimientos para todas."""
    x = o[o.clase == "EVENTO"]; n = len(x)
    if n < 30: return dict(ops=n)
    R = x.R.to_numpy(float); r = lambda v: round(float(v), 5); d = dict(ops=n, bruto=r(x.bruto.mean()), costo=r(x.costo.mean()), neto=r(R.mean()), t=r(R.mean() / R.std(ddof=1) * n ** .5), t_bruto=r(x.bruto.mean() / x.bruto.std(ddof=1) * n ** .5), stops=r(x.stop.mean()), frec=r(n / o.fecha.nunique()), lado=r(x.lado.mean()))
    f = x.fecha.to_numpy(); ep = np.digitize(f, [20140101, 20200101]); d |= {f"e{k}": r(R[ep == k].mean()) if (ep == k).any() else np.nan for k in range(3)}; im = (f // 10000) % 2 == 1; d |= dict(imp=r(R[im].mean()) if im.any() else np.nan, par=r(R[~im].mean()) if (~im).any() else np.nan, n_imp=int(im.sum()))
    o = o.sort_values("fecha").drop_duplicates("fecha"); E = (o.clase == "EVENTO").to_numpy(); g, c, l = (o.lado * o.bruto).to_numpy(float), o.costo.to_numpy(float), o.lado.to_numpy(float)
    if E.mean() < .97 or len(set(l[E])) > 1: pl = [((g * np.roll(l, k) - c)[w]).mean() for k in sorteos % len(E) for w in [np.roll(E, k)]]; d["p_placebo"] = r((1 + (np.array(pl) >= R.mean()).sum()) / (len(pl) + 1))
    return d


def main():
    sale, syms = Path(sys.argv[1]), sys.argv[2:]; sale.mkdir(parents=True, exist_ok=True); L = json.loads((AQUI / "ORIGEN.json").read_text(encoding="utf-8")); fs = [{k: v for k, v in x.items() if k != "lote"} for x in L]; sorteos = np.random.default_rng(20261228).integers(40, 100000, 300)
    fr = sale / "frecuencias.json"
    if not fr.exists(): N = S.cargar_con_pasado("NQ", ("DESC",)); fr.write_text(json.dumps(T.frecuencias(N, fs))); print("frecuencias listas", flush=True)
    frec = json.loads(fr.read_text())
    for sym in syms:
        t0 = time.time(); M = S.cargar_con_pasado(sym, ("DESC",)); P = T.reloj_propio(M); filas, mes = [], {}
        for f, x in zip(fs, L):
            base = dict(id=f["id"], lote=x["lote"], sym=sym)
            try: g, reloj, notas = T.trasladar(f, sym, frec); o = F.operar(P if reloj == "propio" else M, g)
            except T.NoAplica as e: filas.append({**base, "estado": "NO_APLICA", "notas": str(e)}); continue
            except (FileNotFoundError, KeyError) as e: filas.append({**base, "estado": "SIN_DATO", "notas": repr(e)[:120]}); continue
            d = celda(o, sorteos); filas.append({**base, "estado": "TRASLADADA", "reloj": reloj, "notas": "; ".join(dict.fromkeys(notas)), **d})
            if "t" in d: q = o[o.clase == "EVENTO"]; mes[f["id"]] = q.R.groupby(q.fecha // 100).agg(["sum", "count"]); mes[f["id"], "dia"] = q.set_index("fecha")[["R", "bruto"]].astype(np.float32)
        pd.DataFrame(filas).to_csv(sale / f"{sym}.csv", index=False); pickle.dump(mes, open(sale / f"{sym}.pkl", "wb")); print(sym, len(filas), f"{time.time() - t0:.0f} s", flush=True)



if __name__ == "__main__": main()
