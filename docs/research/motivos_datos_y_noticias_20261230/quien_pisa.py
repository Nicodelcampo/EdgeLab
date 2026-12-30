"""¿Qué estrategias entran o salen con el libro fino por una noticia, y cuáles están abiertas cuando sale un dato? Sólo horas, sin ganancias. ¿Qué tipo de motivo conservó afuera? Uso: quien_pisa.py

K68: excluye — listas ya armadas."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import noticias
from edgelab.sdk import noticias_en_regla as NE
from edgelab.sdk.senales import MICRO

ACA = Path(__file__).resolve().parent; RAIZ = ACA.parents[2]
PAGAN_POR_AGUANTAR = ("opciones", "fed")          # cobran por quedarse con un riesgo que otro quiere sacarse de encima


def main():
    q = []; N = noticias.cargar(); N = N[N.impacto == "tier1"].ts_utc.dt.tz_convert("America/New_York").dt.tz_localize(None).drop_duplicates().sort_values().to_numpy("datetime64[m]").astype(np.int64)
    for k in json.loads((RAIZ / "docs/estrategias/AUDITORIA.json").read_text(encoding="utf-8")):
        p = RAIZ / f"docs/estrategias/{k}.csv.gz"; d = pd.read_csv(p) if p.exists() else pd.DataFrame()
        if not {"entra_ny", "sale_ny"} <= set(d): continue
        d = d[d.sesion >= 20180101]; H = [pd.to_datetime(d[c]).to_numpy("datetime64[m]").astype(np.int64) for c in ("entra_ny", "sale_ny")]; fino, ex = np.zeros(len(d), bool), np.zeros(len(d))
        for t in H:
            for m in range(-NE.ANTES, NE.DESPUES + 1): hay = np.isin(t - m, N); fino |= hay; ex += [NE.recargo_usd(MICRO.get(s, s), m) or 0. if h else 0. for s, h in zip(d.mercado, hay)]
        ab = np.searchsorted(N, H[1] + NE.REGLA, "right") > np.searchsorted(N, H[0] - NE.REGLA, "left"); q.append(dict(regla=k, ops=len(d), libro_fino=round(float(fino.mean()), 3), abierta_en_dato=round(float(ab.mean()), 3), recargo_usd=round(float(ex.mean()), 2)))
    T = pd.DataFrame(q).sort_values("libro_fino", ascending=False); print(T.to_string(index=False))
    C = pd.DataFrame(json.loads((RAIZ / "config/conservacion.json").read_text(encoding="utf-8"))["lecturas"]); g = C.familia.isin(PAGAN_POR_AGUANTAR); f = lambda k: C.fuera[k].sum() / C.desc[k].sum(); az = np.random.default_rng(7); dif = f(g) - f(~g); nul = []
    for _ in range(20000): z = pd.Series(az.permutation(g.to_numpy())); nul.append(f(z) - f(~z))
    R = dict(cobran_por_riesgo=dict(n=int(g.sum()), queda=round(f(g), 2), a_favor=int((C.fuera[g] > .02).sum())), el_resto=dict(n=int((~g).sum()), queda=round(f(~g), 2), a_favor=int((C.fuera[~g] > .02).sum())), p_azar=round(float(np.mean(np.array(nul) >= dif)), 3)); print(R)
    (ACA / "quien_pisa.json").write_text(json.dumps(dict(estrategias=T.to_dict("records"), tipos=R), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__": main()
