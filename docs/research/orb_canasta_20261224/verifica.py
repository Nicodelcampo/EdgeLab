"""La copia tiene que dar, en NQ DESC desde 2018, las mismas operaciones que la regla congelada."""
from motor import *
import importlib.util
sp = importlib.util.spec_from_file_location("regla", RAIZ / "docs/research/orb_contexto_nq_rep_20261223/regla.py"); R = importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
R.contexto.__defaults__ = (str(VIXP),); e = R.operaciones(("DESC",), str(D8 / "NQ_M1_nonadj_utc.parquet")); e = e[e.clase == "EVENTO"].reset_index(drop=True)
o = senales("NQ", desde=20180101); o = elegir(o, nctx(o) >= 2).reset_index(drop=True); print(len(e), len(o), "bruto", e.bruto.mean(), o.bruto.mean(), "dif máx", np.abs(e.bruto - o.bruto).max() if len(e) == len(o) else None, "R", e.R.mean(), (o.bruto - costo("NQ") / o.st).mean())
