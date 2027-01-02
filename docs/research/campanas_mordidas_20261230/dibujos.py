"""K68: delega en `edgelab.sdk.ticks` por medio de extraer.py. Dibuja campanas con mordida del examen, elegidas al azar y no por lo que hizo el precio después. Uso: dibujos.py CARPETA_PV SALIDA.html [semilla]. Lleva perfiles de datos privados: no va al repo."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("examen", AQ / "examen.py"); X = module_from_spec(_s); sys.modules["examen"] = X; _s.loader.exec_module(X)
from edgelab import costos  # noqa: E402
C = X.C


def main(D, salida, semilla):
    T = pd.read_pickle(D / "MORDIDAS.pkl"); _, F = X.cargar(D); M = C.abrir(AQ / "MODELO.npz"); t = T[(T.ses > X.APRENDE_HASTA) & T.mordida]; t = t.sort_values("falta").groupby(["sym", "ses"]).tail(1); t = t.sample(frac=1, random_state=semilla).groupby("sym").head(2).head(12); G = C.buscar(M, F[t.index]); h = []
    for k, r in enumerate(t.itertuples()):
        f, g = F[r.Index], G["llena"][k]; g = g * f[np.r_[0:r.da, r.db:C.N]].sum() / g[np.r_[0:r.da, r.db:C.N]].sum(); mx = max(f.max(), g.max()); tk = costos.tick_size(r.sym); W, H, m = 250, 288, 6; pr = lambda i: (r.a + (r.b - r.a) * i / C.N) * tk; dec = max(0, min(6, int(np.ceil(-np.log10(tk))) if tk < 1 else 0)); b = "".join(f'<rect x="0" y="{H - (i + 1) * m + .5}" width="{f[i] / mx * W:.1f}" height="{m - 1}" class="{"mor" if r.da <= i < r.db else "vol"}"/>' for i in range(C.N)); l = " ".join(f"{g[i] / mx * W:.1f},{H - (i + .5) * m:.1f}" for i in range(C.N))
        h.append(f'<figure><figcaption><b>{r.sym}</b> {str(r.ses)[6:]}/{str(r.ses)[4:6]}/{str(r.ses)[:4]}, últimos {r.n} min<br><span>falta {r.hondo:.0%} entre {pr(r.da):,.{dec}f} y {pr(r.db):,.{dec}f}</span></figcaption><svg width="{W}" height="{H}">{b}<polyline points="{l}" class="esp"/></svg></figure>')
    salida.write_text("<!doctype html><meta charset=utf-8><style>body{font:14px system-ui;background:#fcfcfb;color:#0b0b0b;margin:20px;width:1120px}main{display:grid;grid-template-columns:repeat(4,1fr);gap:22px}figure{margin:0}figcaption{margin-bottom:6px}span,p{color:#52514e}.vol{fill:#2a78d6}.mor{fill:#eb6834}.esp{fill:none;stroke:#0b0b0b;stroke-width:2}h1{font-size:20px;margin:0}i{display:inline-block;width:12px;height:12px;margin:0 5px 0 14px}</style><h1>Campanas muy buenas con una mordida</h1><p><i style='background:#2a78d6;margin-left:0'></i>volumen real por precio<i style='background:#eb6834'></i>la mordida<i style='background:#0b0b0b;height:2px;vertical-align:middle'></i>lo que el resto de la campana pide. Doce al azar, de febrero a julio de 2026.</p><main>" + "".join(h) + "</main>", encoding="utf-8")


if __name__ == "__main__": main(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
