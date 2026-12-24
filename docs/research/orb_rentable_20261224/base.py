import hashlib, sys
sys.dont_write_bytecode = True
from motor import *
h = hashlib.sha256()
with open(R.DATOS, "rb") as f:
    for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
print("sha datos", h.hexdigest()[:16], "sha regla", hashlib.sha256(open(R.__file__, "rb").read()).hexdigest()[:16])
o = R.operaciones(("DESC",)); e = o[o.clase == "EVENTO"].reset_index(drop=True)
n = e.R.groupby(e.fecha//100).sum()
print("regla.py:", len(e), "bruto", round(e.bruto.mean(), 4), "neto", round(e.R.mean(), 4), "adv", round(e.R_adv.mean(), 4), "mes", round(n.mean(), 4), "sh", round(n.mean()/n.std()*12**.5, 2), "meses", len(n))
m = correr(cargar()); 
print("motor:", len(m), "max dif bruto", float(np.abs(m.bruto.values-e.bruto.values).max()) if len(m) == len(e) else "n distinto", "fechas iguales", list(m.fecha) == list(e.fecha))
