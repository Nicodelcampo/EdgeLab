"""Rehace las operaciones con otro archivo (velas de 5 minutos) y otra cuenta, día por día y sin matrices. K68: no aplica, perpetuos. Uso: verificar.py CARPETA_LOCAL [desc]"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent; sys.path.insert(0, str(D)); import leer as L  # noqa: E402


def main(local: Path, desc: bool) -> None:
    bl = ("DESC",) if desc else ("DESC", "EMBARGO", *L.NUEVOS); ve = ("DESC",) if desc else L.NUEVOS; X = L.bajar(local, bl, "5m"); F = []
    for s, x in X.items():
        x = x[x.index < "2026-10-01"]; x.index = x.index.tz_localize("UTC").tz_convert("America/New_York"); hist: dict[int, dict[str, float]] = {}
        for dia, g in x.groupby(x.index.date):
            b = L.a5_bloque(dia.year * 10000 + dia.month * 100 + dia.day); h = {t.hour * 60 + t.minute: (o, c) for t, o, c in zip(g.index, g.O, g.C)}
            if (desc and b != "DESC") or 570 not in h: hist = {} if desc else hist; continue
            ini = h[570][0]; mov = {m: h[m - 5][1] / ini - 1 for m in range(600, 1021, 30) if m - 5 in h}; ent = None
            for m in range(630, 961, 30):
                v = [hist[k][m] for k in sorted(hist)[-14:] if m in hist[k]]
                if b in ve and len(v) == 14 and mov[m] > 2 * sum(v) / 14: ent = m; break
            if ent is not None:
                sal = next((m for m in range(ent + 15, 1021, 15) if h[m - 5][1] < ini), 1020); cruza = (pd.Timestamp(dia, tz="America/New_York") + pd.Timedelta(minutes=ent)).tz_convert("UTC").hour < 16; r = h[sal][0] / h[ent][0] - 1
                u = [(pd.Timestamp(dia) + pd.Timedelta(minutes=q)).tz_localize("America/New_York").tz_convert("UTC") for q in (ent, sal)]; cortes = sum(u[0] < u[0].normalize() + pd.Timedelta(hours=c) <= u[1] for c in (16, 24)); assert cruza or cortes == 0 or u[1].hour == 0; F.append((s, str(dia), ent, sal, r, r - 12e-4 - cortes * 1e-4))
            hist[dia.toordinal()] = {m: abs(v) for m, v in mov.items()}
    V = pd.DataFrame(F, columns=["s", "dia", "ent", "sal", "bruto_v", "neto_v"]); x = pd.read_pickle(local / ("DESC.pkl" if desc else "LECTURA.pkl")); x = x[x.bloque.isin(ve)]; x = x.assign(dia=x.t.dt.strftime("%Y-%m-%d"), e=570 + 15 * x.de, j=570 + 15 * x.ds); J = x.merge(V, on=["s", "dia"], how="outer", indicator=True); b = J[J._merge == "both"]
    az = np.random.default_rng(21); m = V.groupby(V.dia.str[:7]).neto_v.sum().to_numpy(); p = (1 + sum(az.choice(m, len(m)).sum() <= 0 for _ in range(5000))) / 5001
    out = dict(ops=len(V), sobran=int((J._merge == "right_only").sum()), faltan=int((J._merge == "left_only").sum()), misma_hora=round(float(((b.ent == b.e) & (b.sal_y == b.j)).mean()), 4), mayor_diferencia_pb=round(float((b.neto - b.neto_v).abs().max() * 1e4), 3), neto_pb=round(float(V.neto_v.mean() * 1e4), 1), p=round(p, 4)); print(json.dumps(out, indent=1))
    if not desc: q = json.loads((D / "RESULTADO.json").read_text(encoding="utf-8"))["NUEVOS"]; out["igual_a_lo_leido"] = bool(q["ops"] == out["ops"] and abs(q["neto"] - out["neto_pb"]) < .2); print(out["igual_a_lo_leido"]); (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__": main(Path(sys.argv[1]), len(sys.argv) > 2)
