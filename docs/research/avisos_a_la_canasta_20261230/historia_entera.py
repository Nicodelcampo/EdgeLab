"""El domingo con toda la historia (2008 en adelante) y sin 2020: control agregado después de ver el resultado, no decide.

K68: excluye — operaciones del motor de fichas y de docs/estrategias."""
import numpy as np
import pandas as pd
from medir import FICHAS, canasta

from edgelab.sdk import aporte as A
from edgelab.sdk import fichas as F
from edgelab.sdk import senales as S
from edgelab.sdk.causa import por_operacion

o = F.avisos(F.operaciones([f for f in FICHAS if f["id"] == "DOMINGO"], procesos=2))["DOMINGO"]; M = S.cargar_con_pasado("ES")
for nombre, d, ini in (("desde 2008", o, 200801), ("desde 2011", o[o.fecha >= 20110101], 201101), ("desde 2011 sin 2020", o[(o.fecha >= 20110101) & (o.fecha // 10000 != 2020)], 201101)):
    m = [k for k in A.meses_desc(ini, 202609) if "sin 2020" not in nombre or k // 100 != 2020]; n = d.bruto - d.costo; r = pd.Series(np.nan_to_num(S.retorno16(M.S)), index=M.ses.astype(int) // 100).groupby(level=0).sum().reindex(m).fillna(0.0)
    s = A.suma_a_canasta(canasta(m), (n.groupby(d.fecha // 100).sum() / 4).reindex(m).fillna(0.0), r, .01); print(nombre, len(d), d.fecha.nunique(), "neto/t", [round(x, 3) for x in por_operacion(n.to_numpy(), d.fecha.to_numpy())], {k: s[k] for k in ("t_propio", "canasta_antes", "canasta_despues", "mejora_por_tercio", "veredicto")})
print((o.bruto - o.costo).groupby(o.fecha // 10000).agg(["size", "mean"]).round(2).T.to_string()); d = (o.bruto - o.costo).groupby(o.fecha).mean(); print(d.sort_values().tail(6).round(2).to_dict())
