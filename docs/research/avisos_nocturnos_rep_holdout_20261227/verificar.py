"""Rehace la lectura de ES sin el motor de fichas: precios, stops, rango medio y conteo de avisos desde las velas de un minuto; fechas de señal contra las listas ya publicadas. Del repo sale sólo qué sesiones existen y cuáles siguen a un hueco. Uso: verificar.py (después de leer).

K68: excluye — las operaciones vienen ya sin la sesión del empalme ni la siguiente a un hueco."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402
if not (DIR / "RESULTADO.json").exists(): raise SystemExit("todavía no se leyó")
R = json.loads((DIR / "RESULTADO.json").read_text(encoding="utf-8")); A = pd.read_csv(DIR / "OPS_LECTURA.csv.gz"); A = A[A.mercado == "ES"].reset_index(drop=True); FI = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8")); out = {}
m = pd.read_parquet(ROOT / "data/m1nt8/ES_M1_nonadj_utc.parquet", columns=["open", "high", "low", "close"]); m = m[m.index < "2026-09-30 21:00"]; t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6)
m = m.assign(f=t.strftime("%Y%m%d").astype(int).to_numpy(), mi=np.asarray(t.hour * 60 + t.minute) - 360);
cont = sesiones_y_velas_nt8("ES", ("DESC", "REP", "HOLDOUT", "EMBARGO"))[0].contigua


def medio(a: int, b: int) -> dict[int, float]:
    """Rango medio de las 20 sesiones previas entre dos minutos, sin cruzar huecos; con menos de 10, vacío."""
    w = m[(m.mi >= a) & (m.mi < b)].groupby("f").agg(h=("high", "max"), l=("low", "min")).reindex(cont.index); r = (w.h - w.l).where(w.h > w.l).tolist(); o, ini = {}, 0
    for i, (d, c) in enumerate(cont.items()):
        if not c: ini = i
        z = [v for v in r[max(ini, i - 20):i] if v == v]; o[int(d)] = sum(z) / len(z) if len(z) >= 10 else np.nan
    return o


anchos, rueda = medio(-360, 1019), medio(570, 956)
G = {k: v for k, v in m[m.f.isin(A.fecha)].groupby("f")}; n = A.groupby("fecha").regla.nunique(); cor = lambda s: int(s[:2]) * 60 + int(s[3:]) - (1440 if int(s[:2]) >= 18 else 0); f, sin = [], 0
for x in A.itertuples():
    v = G[x.fecha]; e, s = (cor(h) for h in FI[x.regla]["ventana"]); a = v[(v.mi >= e) & (v.mi <= e + 15)]
    if a.empty: sin += 1; continue
    a = a.iloc[0]; b = v[(v.mi >= s) & (v.mi <= s + 15)]; sale = b.iloc[0].open if len(b) else v[v.mi < s].iloc[-1].close; k = FI[x.regla]["stop_atr"]; st = False
    if k:
        niv = a.open - k * rueda[x.fecha]; z = v[(v.mi >= a.mi) & (v.mi < s) & (v.low <= niv)]
        if len(z): st = True; sale = min(niv, z.iloc[0].open) if z.iloc[0].mi > a.mi else niv
    f.append(dict(fecha=x.fecha, regla=x.regla, mio=(sale - a.open) / anchos[x.fecha], motor=x.bruto, stop=st, k_mio=n[x.fecha], k_motor=x.avisos))
f = pd.DataFrame(f); q = (f.mio - f.motor).abs(); out |= dict(operaciones=len(A), sin_vela=sin, comparadas=len(f), dentro_de_0005=int((q <= .005).sum()), con_stop=int(f.stop.sum()), mayor_diferencia=round(float(q.max()), 4), bruto_a_mano=round(f.mio.mean(), 4), bruto_motor=round(f.motor.mean(), 4), avisos_iguales=bool((f.k_mio == f.k_motor).all()))
g = f.groupby("fecha").agg(x=("mio", "mean"), k=("k_mio", "first")); out["bruto_por_noche_a_mano"] = dict(dos=round(g.x[g.k > 1].mean(), 4), una=round(g.x[g.k == 1].mean(), 4))
c = pd.read_csv(DIR.parent / "canasta_total_rep_holdout_20261226/DIAS_LECTURA.csv.gz"); p = pd.read_csv(DIR.parent / "panico_rep_holdout_20261226/OPS_LECTURA.csv.gz"); p = p[(p.mercado == "ES") & (p.clase == "EVENTO")]; P = {k: set(v.fecha) for k, v in c.groupby("pata")} | {"PANICO": set(p.fecha)}; out["fechas_publicadas"] = {k: dict(leidas=len(v), en_lista=int(v.fecha.isin(P[k]).sum())) for k, v in A.groupby("regla") if k in P}
N = A.groupby("fecha").agg(neto=("neto", "mean"), k=("regla", "nunique")); d, w = N.neto[N.k > 1].mean(), N.neto[N.k == 1].mean(); out |= dict(dos=round(d, 4), una=round(w, 4), diferencia=round(d - w, 4), igual_a_lo_leido=bool(abs(d - R["NUEVOS"]["dos"]) < 2e-4 and abs(w - R["NUEVOS"]["una"]) < 2e-4), neto_por_operacion=round(A.neto.mean(), 4))
print(json.dumps(out, ensure_ascii=False, indent=1)); (DIR / "VERIFICACION.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
