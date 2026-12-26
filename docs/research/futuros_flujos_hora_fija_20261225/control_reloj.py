"""Control de husos de histdata: hora (tal como viene la etiqueta) del mayor salto de 1 min entre 08:00 y 10:30, por año y estación; los datos de EE. UU. salen 08:30 NY."""
import sys
import numpy as np, pandas as pd
from pathlib import Path
N3 = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/n3")
for par in sys.argv[1:]:
    out = []
    for f in sorted((N3 / "hd").glob(f"{par}_*.parquet")):
        d = pd.read_parquet(f); loc = pd.to_datetime(d.t.to_numpy("i8") * 60 - 5 * 3600, unit="s"); r = np.abs(np.diff(np.log(d.o.to_numpy("f8")), append=np.nan)); r = np.minimum(r, 2e-3)
        k = loc.hour * 60 + loc.minute; fila = [f.stem[-4:]]
        for M in ((12, 1, 2), (4, 5, 6, 7, 8, 9)):
            s = pd.Series(r)[(loc.month.isin(M)) & (k >= 420) & (k < 600)]; g = s.groupby(k[s.index]).mean()
            fila.append("-" if not len(g) else f"{int(g.idxmax()) // 60:02d}:{int(g.idxmax()) % 60:02d}")
        out.append(" ".join(fila))
    print(par, "| año invierno verano |", " | ".join(out))
