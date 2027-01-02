"""«Salto o vela» en acciones con balance recién presentado: lectura única de REP y HOLDOUT juntos con la regla congelada en DESC.

Uso: leer.py ensayo <desc> | simulacro <desc> | bajar <carpeta> <parte> <partes> | leer <desc> <rep> <holdout>. `bajar` no calcula resultados; `simulacro` recorre la lectura con meses DESC en lugar de los nuevos.
Una fila por día: promedio de sus operaciones, en % (1 R = 1 %). `R_adv` entra un minuto tarde. NADA: la misma regla en acciones sin balance.
K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; BAL = DIR.parent / "balances_intradia_20261227"; sys.path[:0] = [str(ROOT), str(BAL)]
import lados as Z  # noqa: E402
import edgelab.holdout as HO  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

M = Z.M; BA = M.BA; FAMILIA = "ACCIONES_CON_BALANCE"; CID = "SALTO_O_VELA::rep_holdout_a5_20261227"; NUEVOS = ("REP", "HOLDOUT"); DESDE = 20040901; COL = ["bruto", "costo", "R", "R_adv", "stop", "exceso"]
GRANDE = json.loads((BAL / "CONGELADO.json").read_text())["grande"]


def meses(b): return [(a, m) for a in range(2004, 2027) for m, c in sorted(HO.a5_meses(a).items()) if c == b and 200409 <= a * 100 + m <= 202603]


def sellos() -> None:
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def abierta() -> None:
    sellos()
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")


def bajar(tmp: Path, parte: int, partes: int) -> None:
    """Un mes previo de historia y el mes HOLDOUT, como se hizo con REP. Los previos sólo dan niveles, ATR y medias."""
    abierta(); viejo = BA.dias; BA.dias = lambda a, m: [(k, s, o, HO.a5_bloque(s) == "HOLDOUT") for k, s, o, _ in viejo(a, m)]; etf = {c[1] for lin in (tmp / "nasdaqtraded.txt").read_text().splitlines()[1:] if len(c := lin.split("|")) > 8 and (c[5] == "Y" or c[7] == "Y")}; est = None; ant = None; L = meses("HOLDOUT")
    for a, m in L[len(L) * parte // partes:len(L) * (parte + 1) // partes]:
        if (tmp / f"p_{a}{m:02d}.npz").exists(): est = None; continue
        p = (a - 1, 12) if m == 1 else (a, m - 1)
        if est is None or ant != p: est = dict(h={}, n=0); BA.mes(*p, tmp, est, etf, False, parte)
        BA.mes(a, m, tmp, est, etf, True, parte); ant = (a, m)
    (tmp / f"mes{parte}.parquet").unlink(missing_ok=True)


def rueda() -> np.ndarray:
    """Todas las sesiones de Nueva York, estén o no en los datos bajados."""
    from edgelab.metasimu.primas_v4 import feriados_nyse
    b = pd.bdate_range("2004-01-01", "2026-03-31"); d = set(b[~b.isin(feriados_nyse())].strftime("%Y%m%d").astype(int)); return np.array(sorted((d | {20041231, 20101231, 20211231}) - {20040611, 20070102, 20121029, 20121030, 20181205, 20250109}))


def recien(x, fund):
    """1 si presentó entre las 09:30 de la sesión previa real y las 09:30 de hoy; 0 si no; -1 si la empresa no está en la lista. Y si presentó esta mañana."""
    e = pd.read_parquet(Path(fund) / "f/earn.parquet"); a = pd.to_datetime(e.accepted_et); h = a.dt.strftime("%Y%m%d").astype(int).to_numpy(); mi = (a.dt.hour * 60 + a.dt.minute).to_numpy(); C = rueda(); k = np.searchsorted(C, h + (mi >= 570)); v = k < len(C); dia = C[np.minimum(k, len(C) - 1)]; B = set(zip(e.ticker[v], dia[v])); H = set(zip(e.ticker[v & (dia == h)], dia[v & (dia == h)])); con = set(e.ticker); z = list(zip(x.tk, x.dia)); return np.array([1 if q in B else 0 if q[0] in con else -1 for q in z]), np.array([q in H for q in z])


def preparar(G, fund):
    """Lo mismo que `lados.abrir`, para una carpeta cualquiera."""
    x = G["x"]; q = ((x.pos <= 40) & (x.dia >= DESDE)).to_numpy(); G["x"] = x[q].reset_index(drop=True); [G.__setitem__(k, G[k][q]) for k in ("p", "v", "pic")]; x = G["x"]; _, x["cap"], _ = Z.K.W.fundamentales(fund, x); x["bal"], x["hoy"] = recien(x, fund); x["salto"] = (x.base / x.ay - 1) / x.atr; tp = np.nan_to_num(G["p"][:, 1:4].mean(1), nan=1.); v = G["v"] + 1e-9; G["vw"] = (tp * v).cumsum(1) / v.cumsum(1); return G


def filas(G, bloque=HO.a5_bloque) -> pd.DataFrame:
    """Una fila por operación: sigue el salto de más de 2,3 ATR; si no, la primera vela de los que presentaron ayer. Si apuntan al revés, no opera."""
    x = G["x"]; R = Z.reglas(G); ayer = ~x.hoy.to_numpy(); (s, j), (u, _) = R["sigue el salto 09:35"], R["sigue lo hecho 09:35"]; T = []
    for ta in (0, 1):
        A, B = Z.entrada(G, np.where(np.abs(x.salto) > GRANDE, s, 0), j, ta), Z.entrada(G, np.where(ayer, u, 0), j, ta); en = np.where(np.isfinite(A), A, B); en[np.isfinite(A[:, 0]) & np.isfinite(B[:, 0]) & (A[:, 0] != B[:, 0])] = np.nan; T.append(M.simular(G, ent=en)[0])
    t, t1 = T; k = np.isfinite(t.r).to_numpy() & x.bal.isin([0, 1]).to_numpy() & ((x.bal == 1) | (t.r.abs() < 5000)).to_numpy(); c = x.costo / 100
    return pd.DataFrame(dict(fecha=x.dia, bloque=[bloque(int(d)) for d in x.dia], clase=np.where(x.bal == 1, "EVENTO", "NADA"), tk=x.tk, lado=t.lado, por=np.where(np.abs(x.salto) > GRANDE, "salto", "vela"), bruto=t.r / 100, costo=c, R=t.r / 100 - c, R_adv=(t1.r / 100 - c).fillna(0.), stop=(t.sale < 389).astype(float), exceso=(t.r - t.mk) / 100 - c))[k].reset_index(drop=True)


def por_dia(d) -> pd.DataFrame: return d.groupby(["fecha", "bloque", "clase"], as_index=False)[COL].mean()


def corta(z) -> dict:
    v = z.groupby("fecha")[COL].mean(); t = lambda y: round(float(y.mean() / y.std() * len(y) ** .5), 2); s = v.R.cumsum(); return dict(ops=len(z), dias=len(v), bruto=round(float(v.bruto.mean()), 4), neto=round(float(v.R.mean()), 4), t=t(v.R), tarde=round(float(v.R_adv.mean()), 4), exceso=round(float(v.exceso.mean()), 4), costo15=round(float(v.bruto.mean() - .15), 4), sin10=round(float(np.sort(v.R)[:-10].mean()), 4), caida=round(float((s - s.cummax()).min()), 1), peor=round(float(v.R.min()), 2))


def resumen(d, nuevos=NUEVOS) -> dict:
    o = por_dia(d); o["bloque"] = np.where(o.bloque.isin(nuevos), "NUEVOS", o.bloque); x = RF.medir(o, "EVENTO", "NUEVOS"); x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= .05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"; e = d[d.clase == "EVENTO"]; q = {}
    for n, b in (("NUEVOS", nuevos), ("DESC", ("DESC",)), *((k, (k,)) for k in nuevos)):
        z = e[e.bloque.isin(b)]; q |= {n: z, f"{n}_hasta201006": z[z.fecha < 20100701], f"{n}_de2010a2016": z[(z.fecha >= 20100701) & (z.fecha < 20170101)], f"{n}_desde2017": z[z.fecha >= 20170101], f"{n}_desde2020": z[z.fecha >= 20200101], f"{n}_comprar": z[z.lado > 0], f"{n}_vender": z[z.lado < 0], f"{n}_salto": z[z.por == "salto"], f"{n}_vela": z[z.por == "vela"]}
    return dict(NUEVOS=x, DESC=RF.medir(o, "EVENTO", "DESC"), cortes={k: corta(z) for k, z in q.items() if z.fecha.nunique() > 20})


def desc(tmp) -> pd.DataFrame: return pd.concat([filas(preparar(Z.K.abrir(tmp, c), tmp)) for c in ("eleccion", "reserva", "tercero")], ignore_index=True).sort_values(["fecha", "clase", "tk"]).reset_index(drop=True)


def main(modo, *r) -> None:
    if modo == "bajar": return bajar(Path(r[0]), int(r[1]), int(r[2]))
    if modo == "ensayo":
        d = desc(r[0]); d.round(6).to_csv(DIR / "OPS_DESC.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}); o = por_dia(d); print(json.dumps(RF.medir(o, "EVENTO", "DESC"))); e = o[o.clase == "EVENTO"]; m = RF.mensual(e, np.unique(o.fecha // 100)); g = np.random.default_rng(1); n = sum(len(meses(b)) for b in NUEVOS); print("meses DESC", len(m), "nuevos", n, "días esperados", round(len(e) / len(m) * n), "neto por día", e.R.mean(), "sd", e.R.std())
        for c in (1, .5, .25, 0): w = [g.choice(m - m.mean() * (1 - c), n) for _ in range(400)]; print("efecto", c, "potencia", np.mean([RF.bootstrap_p_mensual(z, seed=i) <= .05 for i, z in enumerate(w)]), "total 10-50-90", np.percentile([z.sum() for z in w], [10, 50, 90]).round(1))
        return
    if modo == "simulacro":
        d = desc(r[0]); d["bloque"] = [("DESC", "REP", "HOLDOUT")[int(f) // 100 % 3] for f in d.fecha]; R = resumen(d); print(json.dumps(R["NUEVOS"])); print(pd.DataFrame(R["cortes"]).T.to_string()); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.research import holdout_ventanas as HV
    abierta(); tmp, rep, ho = map(Path, r)
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    for c, b in ((rep, "REP"), (ho, "HOLDOUT")):
        if {f.stem[2:] for f in c.glob("p_*.npz")} != {f"{a}{m:02d}" for a, m in meses(b)}: raise SystemExit(f"faltan meses de {b}")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name)
    HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); HO.exigir_sin_holdout_no_abierto([20040915], FAMILIA)
    y = desc(tmp); q = pd.read_csv(DIR / "OPS_DESC.csv.gz"); assert len(q) == len(y) and (q[["fecha", "tk", "lado", "clase"]].to_numpy() == y[["fecha", "tk", "lado", "clase"]].to_numpy()).all() and np.abs(q.R - y.R).max() < 1e-5, "DESC no reproduce lo congelado"
    N = [filas(preparar(M.cargar(c, None, [f"{a}{m:02d}" for a, m in meses(b)]), tmp)) for c, b in ((rep, "REP"), (ho, "HOLDOUT"))]; n = pd.concat(N, ignore_index=True).sort_values(["fecha", "clase", "tk"]); assert set(n.bloque) == set(NUEVOS); HO.exigir_sin_holdout_no_abierto(n.fecha.unique(), FAMILIA)
    R = resumen(pd.concat([y, n], ignore_index=True)); R["lord"] = L.resolver(FAMILIA, DIR.name, [("SALTO_O_VELA", R["NUEVOS"]["p"])]); n.round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in R.items() if k != "cortes"}, ensure_ascii=False, default=float)); print(pd.DataFrame(R["cortes"]).T.to_string())


if __name__ == "__main__": main(*sys.argv[1:])
