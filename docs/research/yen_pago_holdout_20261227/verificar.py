"""Rehace YEN_PAGO vela por vela, sin el motor de fichas. Uso: verificar.py REP (ya leído) | verificar.py HOLDOUT (sólo después de la lectura; no elige nada).

K68: excluye — sesión con cambio de contrato, la siguiente y las que siguen a un hueco: ese calendario y el rango medio salen del repo."""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; REPD = DIR.parent / "yen_pago_rep_20261226"; sys.path.insert(0, str(ROOT))
from edgelab.sdk import calendario_japon as J, fichas as F, senales as S  # noqa: E402
from edgelab.sdk.datos import leer_m1nt8, raiz_datos  # noqa: E402

BLOQUE, TOL = sys.argv[1], F.completar(json.loads((REPD / "FICHAS.json").read_text(encoding="utf-8"))["fichas"][0])["tolerancia"]; NY, TK = ZoneInfo("America/New_York"), ZoneInfo("Asia/Tokyo")


def main():
    if BLOQUE == "HOLDOUT" and not (DIR / "RESULTADO.json").exists(): raise SystemExit("HOLDOUT todavía no se leyó")
    M = S.cargar_con_pasado("6J", (BLOQUE,)); x = M.pedidas() & M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; U = dict(zip(M.ses[x].tolist(), M.S.atr.to_numpy(float)[x])); V = leer_m1nt8(raiz_datos() / "m1nt8/6J_M1_nonadj_utc.parquet").sort_index(); V = V[V.index < pd.Timestamp("2026-10-01", tz=V.index.tz)]
    sal, costo = {}, None; ix = V.index if V.index.tz is not None else V.index.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT"); V = V.set_axis(ix); V = V[V.index.notna()]
    for d in sorted(set(J.dias_de_pago(2006, 2026)) & set(U)):
        if not np.isfinite(U[d]): continue
        f = dt.datetime.strptime(str(d), "%Y%m%d"); a = pd.Timestamp(f.replace(hour=9, minute=55), tz=TK).tz_convert(NY); b = pd.Timestamp(f.replace(hour=2), tz=NY); w = V[(V.index >= a) & (V.index < b)]; z = V[(V.index >= b) & (V.index <= b + pd.Timedelta(minutes=TOL))]
        if not len(w) or not len(z) or w.index[0] > a + pd.Timedelta(minutes=TOL): continue
        e = float(w.o.iloc[0]); stop = e - .5 * U[d]; px = float(z.o.iloc[0])
        for o, l in zip(w.o, w.l):
            if l <= stop + 1e-12: px = min(stop, o); break
        sal[d] = (px - e) / (.5 * U[d])
    if BLOQUE == "DESC": o = F.operar(M, json.loads((REPD / "FICHAS.json").read_text(encoding="utf-8"))["fichas"][0])
    else: o = pd.read_csv(REPD / "OPS.csv.gz" if BLOQUE == "REP" else DIR / "OPS_LECTURA.csv.gz"); o = o[o.bloque == BLOQUE]
    r = o[o.clase == "EVENTO"].assign(fecha=lambda q: q.fecha.astype(int)).set_index("fecha").bruto; k = sorted(set(r.index) & set(sal)); z = np.abs(np.array([sal[i] - r[i] for i in k]))
    R = dict(bloque=BLOQUE, regla=len(r), rehechas=len(sal), comunes=len(k), iguales_a_un_centesimo=int((z < .01).sum()), mayor_diferencia=round(float(z.max()), 4), bruto_regla=round(float(r.mean()), 4), bruto_rehecho=round(float(np.mean([sal[i] for i in k])), 4), solo_regla=sorted(set(r.index) - set(sal)), solo_rehechas=sorted(set(sal) - set(r.index)), distintas=[int(k[i]) for i in np.flatnonzero(z >= .01)])
    p = DIR / "VERIFICACION.json"; T = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}; T[BLOQUE] = R; p.write_text(json.dumps(T, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False))


if __name__ == "__main__": main()
