"""¿Se puede mejorar YEN_PAGO sin sobreajustar? Pocas ideas con motivo, sólo DESC, en 6J. K68: excluye — motor de fichas."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT), str(Path(__file__).parent)]
from edgelab.sdk import calendario_japon as J  # noqa: E402
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

FICHA = dict(id="YEN", senal="PAGO_JAPON", mercados=["6J"], ventana=["09:55", "02:00"], zona="Asia/Tokyo", unidad="tr20", costo="hora")
OUT = []


def med(n, r, f):
    r = pd.Series(np.asarray(r, float)); f = np.asarray(f); a = f // 10000; t = lambda q: r[q].mean() / r[q].std() * q.sum() ** .5 if q.sum() > 5 else np.nan
    OUT.append(dict(corte=n, n=len(r), neto=r.mean(), t=t(np.ones(len(r), bool)), pares=r[a % 2 == 0].mean(), t_pares=t(a % 2 == 0), impares=r[a % 2 == 1].mean(), t_impares=t(a % 2 == 1), hasta2019=r[a < 2020].mean(), desde2020=r[a >= 2020].mean(), total=r.sum()))


def main():
    M = S.cargar_con_pasado("6J"); D = F.operar(M, FICHA, detalle=True); P = J.dias_de_pago(2006, 2026); D["jp"] = D.fecha.map(P).fillna(""); D["habil"] = [J.habil(pd.Timestamp(str(x)).date()) for x in D.fecha]
    i = pd.Series(np.arange(len(M.ses)), M.ses).reindex(D.fecha).to_numpy(); u = D.unidad.to_numpy(); m = D.m_ent.to_numpy()
    def px(k): return np.array([_ult(M, a, b) for a, b in zip(i, m - k)])
    p0 = D.p_ent.to_numpy(); D["sube"] = (px(115) - px(0)) / u            # dólar arriba (yen abajo) de 08:00 a 09:55 de Tokio
    D["sube_noche"] = (M.primera(M.O, S.M0, 30)[i] - px(0)) / u; c = M.S.c.to_numpy(float); D["sube20"] = (np.r_[np.full(21, np.nan), c[:-21]] - np.r_[np.nan, c[:-1]])[i] / u
    at = M.S.atr.to_numpy(float) / M.S.c_crudo.to_numpy(float); D["vol"] = pd.Series(at).rolling(250, min_periods=120).rank(pct=True).to_numpy()[i]
    E = D[D.clase == "EVENTO"]; med("base", E.R, E.fecha)
    N = D[D.jp != ""]; med("CALENDARIO JAPONÉS", N.R, N.fecha); med("  25", N.R[N.jp == "dia"], N.fecha[N.jp == "dia"]); med("  último hábil", N.R[N.jp == "ultimo"], N.fecha[N.jp == "ultimo"])
    s = E[E.jp == ""]; med("  días que saca", s.R, s.fecha); s = N[N.clase != "EVENTO"]; med("  días que agrega", s.R, s.fecha); s = E[~E.habil]; med("  (feriado en Japón)", s.R, s.fecha); print("saca", E.fecha[E.jp == ""].tolist(), "\nagrega", N.fecha[N.clase != "EVENTO"].tolist())
    for nom, B in (("base", E), ("japonés", N)):
        for v in ("sube", "sube_noche", "sube20"):
            for t, q in ((">0", B[v] > 0), ("<=0", B[v] <= 0)): med(f"{nom}: {v} {t}", B.R[q], B.fecha[q])
        for t, q in (("alta", B.vol > .5), ("baja", B.vol <= .5)): med(f"{nom}: volatilidad {t}", B.R[q], B.fecha[q])
    # control del empujón: los días sin pago con el dólar arriba antes del fix
    Z = D[(D.jp == "") & (D.clase == "NADA") & D.habil]; med("control: sin pago, sube > 0", Z.R[Z["sube"] > 0], Z.fecha[Z["sube"] > 0]); med("control: sin pago, sube <= 0", Z.R[Z["sube"] <= 0], Z.fecha[Z["sube"] <= 0])
    for st in (.35, .5, .75, 1.0):
        x = F.operar(M, {**FICHA, "stop_atr": st}); x = x[x.fecha.isin(N.fecha)]; med(f"japonés: stop {st} (en rangos)", x.R * st, x.fecha)
    for h in ("00:00", "01:00", "03:00"): x = F.operar(M, {**FICHA, "ventana": ["09:55", h]}); x = x[x.fecha.isin(N.fecha)]; med(f"japonés: sale {h}", x.R, x.fecha)
    for h in ("09:30", "09:45", "10:00", "10:15"): x = F.operar(M, {**FICHA, "ventana": [h, "02:00"]}); x = x[x.fecha.isin(N.fecha)]; med(f"japonés: entra {h}", x.R, x.fecha)
    # vecinos del 25 en calendario japonés
    dias = sorted(x for x in D.fecha if J.habil(pd.Timestamp(str(x)).date())); pos = {x: k for k, x in enumerate(dias)}
    for d in (5, 10, 15, 20): q = {int(J.anterior_habil(pd.Timestamp(a, me, d).date()).strftime("%Y%m%d")) for a in range(2006, 2027) for me in range(1, 13)}; x = D[D.fecha.isin(q) & ~D.fecha.isin(P)]; med(f"otros días de pago: {d}", x.R, x.fecha)
    R = pd.DataFrame(OUT); print(R.round(3).to_string(index=False)); R.round(4).to_csv(Path(__file__).parent / "TABLA.csv", index=False)


def _ult(M, a, b):
    w = M.C[a, max(M.col(b) - 30, 0):M.col(b)]; w = w[np.isfinite(w)]; return w[-1] if len(w) else np.nan


if __name__ == "__main__": main()
