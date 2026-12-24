import contextlib, io, json
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()): import tanda5 as T5
from edgelab.sdk.stats import bh_fdr
A = pd.concat([pd.read_csv(T5.T.AQ / f"TANDA{k}.csv").assign(t=k) for k in range(1, 8)], ignore_index=True); n = A.nom.fillna(""); art = n.str.contains("CRUCE|9D30_LS|^9D_LS|9D30_\\.1") | A.sen.fillna("").str.startswith(("AP_9D", "AP_NORM", "AP_INV")); art &= ~n.str.startswith("D1")
V = A[~art].copy(); s = T5.s; j = T5.z("6J", "S", T5.B); t = 1.0972 * (137 / 12) ** .5; from math import erfc; p = .5 * erfc(t / 2 ** .5); P = V.p.where(V.p > 0, p).tolist(); q = bh_fdr(P, .1)[1]; i = V.index.get_loc(V[(V.t == 7) & (V.nom == "BASE") & (V.v == "S") & (V.era == "todo") & V.can.eq("6J")].index[0]); i2 = V.index.get_loc(V[(V.nom == "ALGUNA") & (V.can == "REF4") & (V.era == "todo")].index[0])
o = dict(variantes_total=len(A), con_dato_viciado=int(art.sum()), validas=len(V), p_6J=p, q_6J=float(q[i]), bonferroni_6J=min(1, p * len(V)), q_REF4=float(q[i2]), ops_por_mes_sin_huecos_de_bloque={"6J": float((j > 0).sum() / j.notna().sum() * 21), "REF4": float((s > 0).sum() / s.notna().sum() * 21)}, sesiones_validas=int(j.notna().sum()))
(T5.T.AQ / "RESULTADOS.json").write_text(json.dumps(dict(estado="EXPLORACION", bloque="DESC", cierre=o, candidata_6J=json.load(open(T5.T.AQ / "CANDIDATA_6J.json")), canasta_REF4=json.load(open(T5.T.AQ / "CANDIDATA.json"))), indent=1) + "\n", encoding="utf-8"); print(o)
