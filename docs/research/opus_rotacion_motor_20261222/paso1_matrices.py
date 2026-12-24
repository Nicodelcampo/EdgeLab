"""Paso 1: resultado de comprar y de vender cada sesión DESC, por mercado, ventana y stop (motor de fichas). Las señales macro se cruzan después.
Uso: turno.py 600 python paso1_matrices.py ES NQ ..."""
import gc, sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import fichas as F, senales as S
from edgelab.sdk.senales import MICRO
AQ = Path(__file__).parent; CACHE = AQ / "cache"; CACHE.mkdir(exist_ok=True)
VENT = {"NOCHE_DIA": ["18:30", "15:55"], "DIA": ["09:30", "15:55"], "MANANA": ["09:30", "12:00"], "TARDE": ["12:00", "15:55"], "NOCHE": ["18:30", "09:30"]}
# mitad del spread extra medido entre 18:30-20:00 y RTH (ticks): costo_1805_*; RTY y el resto, 1 tick supuesto
EXTRA = {"ES": 0.1, "NQ": 1.6, "YM": 0.8, "RTY": 1.0, "GC": 0.8}
def main(syms):
    for sym in syms:
        M = S.cargar(sym, ("DESC",)); assert set(M.bloque) == {"DESC"}; out = []
        for v, w in VENT.items():
            for st in (None, 1.5):
                if st and v not in ("NOCHE_DIA", "DIA"): continue
                for lado in (1, -1):
                    f = {"id": "x", "senal": "SIEMPRE", "parametros": {"lado": lado}, "mercados": [sym], "ventana": w, "stop_atr": st}
                    with costos.estimados_permitidos("exploración DESC"): d = F.operar(M, f)
                    ex = EXTRA.get(sym, 0.5) * costos.tick_size(MICRO.get(sym, sym)) if w[0] == "18:30" else 0.0
                    ex = ex / (d.unidad * (st or 1.0)); d["costo"] += ex; d["R"] -= ex
                    out.append(d[["fecha", "mercado", "lado", "bruto", "costo", "R", "mae"]].assign(ventana=v, stop=st or 0.0))
        T = pd.concat(out, ignore_index=True)
        q = S.ibs(M); T["ibs"] = T.fecha.map(dict(zip(M.ses, np.where(q["valida"], q["activa"].astype(float), np.nan))))
        c = M.S.c16 if "c16" in M.S else M.S.c
        pd.DataFrame(dict(fecha=M.ses, c=np.asarray(c, float), contigua=M.contigua, empalme=M.empalme)).to_parquet(CACHE / f"cierres_{sym}.parquet")
        T.to_parquet(CACHE / f"sesiones_{sym}.parquet"); print(sym, len(M.ses), T.groupby(["ventana", "stop", "lado"]).agg(b=("bruto", "mean"), c=("costo", "mean")).round(4).to_string(), flush=True)
        del M, T, out; gc.collect()
main(sys.argv[1:])
