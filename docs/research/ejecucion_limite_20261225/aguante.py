"""Cuántas ganadoras llenadas se pueden perder antes de que el límite deje de ganarle a la base, y cuánto aporta el límite aparte del contrato. Desde 2019 y en todo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from medir import *

F = []
for p in ("metales 0,3", "ORB NQ", "V NQ+ES"):
    V, W = PISTAS[p](), PISTAS[p](tk=2)
    for corte, k in (("todo", V[0].ses > 0), ("2019+", V[0].ses >= 20190101)):
        for i, b in ((1, 0), (5, 4)) if not p.startswith("metales") else ((1, 0),):
            n, nb, n2 = neto(V[i])[k], neto(V[b])[k], neto(W[i])[k]; d = V[i][k]; g = n[n > 0].sum(); azar = []
            for s in range(200):
                r = np.random.default_rng(s); q = r.random(len(n)) < .1; azar.append(np.where(q & (n > 0), 0, n).mean() - nb.mean())
            F.append(dict(pista=p, corte=corte, variante=i, contra=b, llenado=round(d.lleno.mean(), 3), llenado_2ticks=round(W[i][k].lleno.mean(), 3), mejora=round((n - nb).mean(), 4), t=round(tg(d, n - nb), 2), mejora_2ticks=round((n2 - nb).mean(), 4), t2=round(tg(d, n2 - nb), 2), ganadoras_que_se_pueden_perder=round((n.sum() - nb.sum()) / g, 4), mejora_si_pierde_10pc=round(np.mean(azar), 4)))
F = pd.DataFrame(F); F.to_csv(AQUI / "AGUANTE.csv", index=False); print(F.to_string(index=False))
