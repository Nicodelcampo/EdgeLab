"""Doble pico en oro y plata: lectura única de REP y HOLDOUT juntos, con la regla congelada en DESC.

Uso: python leer.py ensayo|simulacro|leer <matrices> <tmp con {sym}_limpia.npy>. `ensayo` sólo calcula DESC; `simulacro` recorre la lectura con meses DESC en lugar de los nuevos.
Una fila por día: promedio de los metales que operan. 1 R = 0,75 ATR. NADA: la misma noche movida, sin doble pico.
K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente."""
from __future__ import annotations
import hashlib, importlib.util, json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "oro_picos_versiones_20261227")]
S = importlib.util.spec_from_file_location("trabado_rep", DIR.parent / "trabado_amplitud_rep_20261227/leer.py"); T = importlib.util.module_from_spec(S); sys.modules["trabado_rep"] = T; S.loader.exec_module(T)
import versiones as V  # noqa: E402
import edgelab.holdout as HO  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

FAMILIA = "DOBLE_PICO_METALES"; CID = f"{FAMILIA}::rep_holdout_a5_20261227"; NUEVOS = ("REP", "HOLDOUT"); STOP = .75; bloque_de = HO.a5_bloque
PATAS = (("GC", "Asia"), ("GC", "18:00 a 03:00"), ("SI", "18:00 a 03:00")); RE, VI = "giro 15m k8", "de 6 a 15 sesiones"


def corte(x, desc, minimo=60):
    """Arriba de la mediana de las operaciones DESC anteriores de esa pata."""
    r = np.full(len(x), np.nan); a = []
    for i, v in enumerate(np.asarray(x, float)):
        if len(a) >= minimo and np.isfinite(v): r[i] = v > np.median(a)
        if desc[i] and np.isfinite(v): a.append(v)
    return r


def pata(a):
    s, nm, d = a; P = V.panel(s, d); f, e, g, _ = V.senal(P, nm); x = T.resolver((s, pd.DataFrame(dict(sym=s, dia=P.ses[f], g=g.astype(int), ent=e, mom=nm)), d, STOP)); f = np.searchsorted(P.ses, x.dia); k = P.cad[f]; x, f = x[k].reset_index(drop=True), f[k]
    R = V.puntajes(P, V.marcos(P), f, x.ent.to_numpy(float), x.pe.to_numpy(), x.g.to_numpy(np.int64)); x["bloque"] = [bloque_de(int(v)) for v in x.dia]; de = (x.bloque == "DESC").to_numpy(); w = V.LIM.index(.25); u, v = corte(R[RE][:, w], de), corte(R[VI][:, w], de); x["dos"] = np.where(np.isnan(u) | np.isnan(v), np.nan, (u == 1) & (v == 1)); return x


def operaciones(d, tmp, blo) -> pd.DataFrame:
    """Una por metal y día. En el oro manda Shanghái; si no da, la de las 03:00."""
    T.activar(blo, tmp)
    with Pool(3) as p: x = pd.concat(p.map(pata, [(s, n, d) for s, n in PATAS]), ignore_index=True)
    assert set(x.bloque) <= set(blo); x = x[x.dos.notna()]; si = x[x.dos == 1].drop_duplicates(["sym", "dia"]); no = x[(x.dos == 0)].drop_duplicates(["sym", "dia"]); no = no[~(no.sym + no.dia.astype(str)).isin(set(si.sym + si.dia.astype(str)))]
    return pd.concat([si.assign(clase="EVENTO"), no.assign(clase="NADA")]).rename(columns={"dia": "fecha"})[["fecha", "bloque", "clase", "sym", "mom", "g", "ent", "bruto", "costo", "R", "R_adv", "tarde", "stop"]].sort_values(["fecha", "clase", "sym"]).reset_index(drop=True)


def por_dia(o) -> pd.DataFrame:
    x = o[(o.clase == "EVENTO") | ~o.fecha.isin(o.fecha[o.clase == "EVENTO"])]; return x.groupby(["fecha", "bloque", "clase"], as_index=False)[["bruto", "costo", "R", "R_adv", "tarde", "stop"]].mean()


def corta(x) -> dict:
    s = x.R.to_numpy(); return dict(dias=len(x), bruto=round(float(x.bruto.mean()), 4), neto=round(float(s.mean()), 4), t=round(float(s.mean() / s.std(ddof=1) * len(s) ** .5), 2), tarde=round(float(x.tarde.mean()), 4), adverso=round(float(x.R_adv.mean()), 4), sin10=round(float(np.sort(s)[:-10].mean()), 4), caida=round(float((s.cumsum() - np.maximum.accumulate(s.cumsum())).min()), 1))


def resumen(o, nuevos=NUEVOS) -> dict:
    d = por_dia(o); d["bloque"] = np.where(d.bloque.isin(nuevos), "NUEVOS", d.bloque); x = RF.medir(d, "EVENTO", "NUEVOS"); x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= .05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"; e = por_dia(o); e = e[e.clase == "EVENTO"]; v = o[o.clase == "EVENTO"]; q = {}
    for n, b in (("NUEVOS", nuevos), ("DESC", ("DESC",)), *((k, (k,)) for k in nuevos)):
        z, y = e[e.bloque.isin(b)], v[v.bloque.isin(b)]; q[n] = z; q |= {f"{n}_oro": y[y.sym == "GC"], f"{n}_oro Shanghái": y[(y.sym == "GC") & (y.mom == "Asia")], f"{n}_plata": y[y.sym == "SI"], f"{n}_hasta2015": z[z.fecha < 20160101], f"{n}_desde2016": z[z.fecha >= 20160101], f"{n}_desde2020": z[z.fecha >= 20200101], f"{n}_comprar": y[y.g > 0], f"{n}_vender": y[y.g < 0]}
    return dict(NUEVOS=x, DESC=RF.medir(d, "EVENTO", "DESC"), cortes={k: corta(z) for k, z in q.items() if len(z) > 11})


def verificar_sellos() -> None:
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def main(modo, d, tmp):
    global bloque_de
    if modo == "ensayo":
        o = operaciones(d, tmp, ("DESC",)); o.to_parquet(Path(tmp) / "picos_desc.parquet"); e = por_dia(o); print(json.dumps(RF.medir(e, "EVENTO", "DESC"))); v = o[o.clase == "EVENTO"]; print({k: (len(z), round(float((z.R * STOP).mean()), 4)) for k, z in v.groupby(["sym", "mom"])}); m = RF.mensual(e[e.clase == "EVENTO"], np.unique(e.fecha // 100)); g = np.random.default_rng(1)
        n = sum(bloque_de(a * 10000 + k * 100 + 15) in NUEVOS for a in range(2010, 2027) for k in range(1, 13) if a * 100 + k <= 202609); print("meses DESC", len(m), "nuevos", n, "días esperados", round(len(e[e.clase == "EVENTO"]) / len(m) * n), "sd por día", e.R[e.clase == "EVENTO"].std())
        for c in (1, .5, .25, 0): w = [g.choice(m - m.mean() * (1 - c), n) for _ in range(400)]; print("efecto", c, "potencia", np.mean([RF.bootstrap_p_mensual(z, seed=i) <= .05 for i, z in enumerate(w)]), "total 10-50-90", np.percentile([z.sum() for z in w], [10, 50, 90]).round(1))
        return
    if modo == "simulacro":
        real = HO.a5_bloque; bloque_de = lambda v: ("DESC", "REP", "HOLDOUT")[int(v) // 100 % 3] if real(v) == "DESC" else "FUERA"; T.a5_bloque = bloque_de; o = operaciones(d, tmp, ("DESC", *NUEVOS)); R = resumen(o); print(json.dumps(R["NUEVOS"])); print(pd.DataFrame(R["cortes"]).T.to_string()); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.research import holdout_ventanas as HV
    verificar_sellos()
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name)
    HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); HO.exigir_sin_holdout_no_abierto([20100115], FAMILIA)
    o = operaciones(d, tmp, ("DESC", *NUEVOS)); HO.exigir_sin_holdout_no_abierto(o.fecha.unique(), FAMILIA); q = pd.read_csv(DIR / "OPS_DESC.csv.gz"); y = o[o.bloque == "DESC"].reset_index(drop=True); assert len(q) == len(y) and (q[["fecha", "sym", "ent", "g", "clase"]] == y[["fecha", "sym", "ent", "g", "clase"]]).all().all() and np.abs(q.R - y.R).max() < 1e-5, "DESC no reproduce lo congelado"
    R = resumen(o); R["lord"] = L.resolver(FAMILIA, DIR.name, [("DOBLE_PICO", R["NUEVOS"]["p"])]); o[o.bloque != "DESC"].round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in R.items() if k != "cortes"}, ensure_ascii=False, default=float)); print(pd.DataFrame(R["cortes"]).T.to_string())


if __name__ == "__main__": main(*sys.argv[1:])
