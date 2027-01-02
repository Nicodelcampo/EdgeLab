"""K68: excluye — operaciones sin la sesión de un empalme ni la siguiente. Canasta intradía de NQ con un micro por regla, y T original contra T con dos tamaños, en una Lucid Flex 50K. Sólo DESC. Uso: patas_trz.py CARPETA_LOCAL"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
from edgelab import costos  # noqa: E402
from edgelab.sdk import en_cuenta as E, estrategias as X, fichas as F, senales as S  # noqa: E402

LICENCIA, PROPIAS, HOY, DESDE = ("SOM", "FRANKLIN", "T", "R", "Z", "V"), ("ORB_NQ", "RUPTURA_PREVIA"), 28402.75, 20200101
PATAS = (*LICENCIA, *PROPIAS); FIN = 955          # todo plano a las 15:55 como mucho para lo que dormiría abierto


def de_fichas(M: S.Mercado) -> dict[str, pd.DataFrame]:
    """ORB_NQ y RUPTURA_PREVIA salen de sus fichas publicadas, sin tocarlas."""
    C = X.catalogo(); Y = {}
    for k in PROPIAS: o = F.operar(M, C[k]["ficha"], detalle=True); o = o[o.clase == "EVENTO"]; Y[k] = pd.DataFrame(dict(fecha=o.fecha, m=o.m_ent, sale=o.m_sal, lado=o.lado, precio=o.p_ent, bruto=o.bruto * o.riesgo_pts, veces=o.disparos if "disparos" in o else 1)).reset_index(drop=True)
    return Y


def de_modulos(D: dict[str, pd.DataFrame], alto: set[int]) -> dict[str, pd.DataFrame]:
    """Las operaciones guardadas en local. Los módulos marcan entrada y salida con el final de la vela: un minuto menos. «TX» es el segundo micro de T."""
    Y = {}
    for k in LICENCIA:
        o = D[k]; r = 1 if k in "TRZV" else 0; m, y = (t.dt.hour * 60 + t.dt.minute - r for t in (o.t_in, o.t_out)); Y[k] = pd.DataFrame(dict(fecha=o.fecha, m=m, sale=np.where(o.fecha == o.sale, y, -1), lado=o.lado, precio=o.precio, bruto=o.bruto, veces=1)).reset_index(drop=True)
    Y["TX"] = Y["T"][Y["T"].fecha.isin(alto)].reset_index(drop=True); return Y


def caminos(M: S.Mercado, Y: dict[str, pd.DataFrame], fechas: np.ndarray) -> dict[str, dict[str, np.ndarray]]:
    """Por regla: dólares de un micro al precio de hoy por día (bruto y costo) y, minuto a minuto de 09:30 a 16:00, lo peor que valía la posición (sin costo)."""
    fila = pd.Series(np.arange(len(M.ses)), M.ses); a, b = 570 - S.M0, 961 - S.M0; H, L, C = (np.asarray(v[:, a:b], float) for v in (M.H, M.L, M.C)); cierre = pd.DataFrame(C).ffill(axis=1).to_numpy(); c0 = float(costos.friccion_rt_usd("MNQ", "base")); d = pd.Series(np.arange(len(fechas)), fechas); G = {}
    for k, o in Y.items():
        o = o[o.fecha.isin(d.index)]; bruto, costo, n = np.zeros(len(d)), np.zeros(len(d)), np.zeros(len(d)); P, abre = np.zeros((len(d), b - a)), np.zeros((len(d), b - a))
        for f, m, y, l, p, g, v in zip(o.fecha, o.m, o.sale, o.lado, o.precio, o.bruto, o.veces):
            i, j = fila[f], d[f]; m0 = int(m) - 570; y0 = min((int(y) if y >= 0 else FIN) - 570, b - a - 1); p = p if np.isfinite(p) else M.primera(M.O, int(m), 5)[i]
            if y < 0: y0 = max(y0, m0 + 1); g = l * (cierre[i, y0 - 1] - p)          # la que dormiría abierta se cierra 15:55
            u = 2.0 * HOY / p; t = l * ((L if l > 0 else H)[i, m0:y0] - p); P[j, m0:y0] += np.minimum(np.where(np.isfinite(t), t, 0.0), 0.0) * u + 0.0; P[j, y0:] += g * u; abre[j, m0:] += 1; bruto[j] += g * u; costo[j] += c0 * v; n[j] += 1
        G[k] = dict(bruto=bruto, costo=costo, peor=P, abre=abre > 0, hay=n > 0)
    return G


def junta(G: dict[str, dict[str, np.ndarray]], ks: tuple[str, ...], queda: float, filas: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Dólares netos por día y peor momento del día de las reglas `ks` juntas, si a cada una le queda la parte `queda` de su bruto."""
    s = slice(None) if filas is None else filas; p, w = 0.0, 0.0
    for k in ks: g = G[k]; h = g["hay"][s]; q = np.where(h, max(g["bruto"][s][h].mean(), 0.0) * (1 - queda), 0.0) + g["costo"][s]; p = p + g["bruto"][s] - q; w = w + g["peor"][s] - q[:, None] * g["abre"][s]
    return p, np.minimum(w.min(1), 0.0)


def nombre(ks: tuple[str, ...]) -> str: return "+".join(k for k in ks if k != "TX").replace("RUPTURA_PREVIA", "RUPTURA").replace("ORB_NQ", "ORB") + (" (T con causas)" if "TX" in ks else "")


def todas() -> list[tuple[str, ...]]:
    c = [k for n in range(1, len(PATAS) + 1) for k in itertools.combinations(PATAS, n)]; return c + [(*k, "TX") for k in c if "T" in k]


def grilla(G: dict[str, Any], queda: float, filas: np.ndarray | None = None) -> pd.DataFrame:
    return pd.DataFrame([dict(patas=ks, n=len([k for k in ks if k != "TX"]), **E.cuenta(*junta(G, ks, queda, filas))) for ks in todas()])


def elegir(T: pd.DataFrame) -> tuple[str, ...]: return T[T.pierde <= T.pierde.min() + .05].sort_values("neto").patas.iloc[-1]


def resumen(G: dict[str, Any], ks: tuple[str, ...]) -> dict[str, Any]:
    p, w = junta(G, ks, 1.0); g = np.random.default_rng(7); n = len(p); h = p != 0; i = ((g.integers(0, n, (4000, 7))[:, :, None] + np.arange(9)) % n).reshape(4000, -1); q, _ = junta(G, ks, .5); r = dict(patas=nombre(ks), dias_mes=h.mean() * 21, usd_mes=p.mean() * 21, t=p.mean() / p.std() * n ** .5, sharpe=p.mean() / p.std() * 252 ** .5, caida=float((np.maximum.accumulate(np.r_[0, p.cumsum()]) - np.r_[0, p.cumsum()]).max()), peor_dia=p.min(), trimestre_gana=(p[i].sum(1) > 0).mean(), trimestre_gana_mitad=(q[i].sum(1) > 0).mean())
    for e in (1.0, .5): c = E.cuenta(*junta(G, ks, e)); r |= {f"neto_{e:g}": c["neto"], f"pierde_{e:g}": c["pierde"]}
    return r


def main(local: Path) -> None:
    M = S.cargar_con_pasado("NQ", ("DESC",)); v = pd.read_pickle(local / "MEJORAR.pkl"); alto = set(v[(v.regla == "T") & (v.puntaje >= 7)].fecha); Y = {**de_modulos({k: pd.read_pickle(local / f"{k}_NQ.pkl") for k in LICENCIA}, alto), **de_fichas(M)}
    e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; f = M.ses[M.pedidas() & ~e & (M.ses >= DESDE)]; G = caminos(M, Y, f); print("días", len(f)); yy = f // 10000
    for k in ("T", "SOM", "ORB_NQ", "V"): x = v[(v.regla == k) & (v.fecha >= DESDE)].groupby("fecha")[["bruto", "mae"]].sum().reindex(f).fillna(0); print(k, "bruto viejo/nuevo", round(x.bruto.sum()), round(G[k]["bruto"].sum()), "peor viejo/nuevo", round(-x.mae.mean(), 1), round(G[k]["peor"].min(1).mean(), 1))
    A = grilla(G, .5); m = elegir(A); print("elegida:", nombre(m), "de", len(A)); print(A.assign(patas=A.patas.map(nombre)).sort_values("neto").tail(15).round(3).to_string())
    B = {"elegida": m, "ocho": PATAS, "ocho con causas": (*PATAS, "TX"), "T": ("T",), "T con causas": ("T", "TX"), "T+ORB": ("T", "ORB_NQ"), "T+ORB con causas": ("T", "ORB_NQ", "TX"), **{k: (k,) for k in PATAS if k != "T"}}
    R = pd.DataFrame([dict(cual=n, **resumen(G, ks)) for n, ks in B.items()]); print(R.round(2).to_string()); R.round(4).to_csv(AQUI / "CANASTAS.csv", index=False)
    for a, b in ((0, 1), (1, 0)):
        u, w = (np.flatnonzero(yy % 2 == z) for z in (a, b)); k = elegir(grilla(G, .5, u)); z = grilla(G, .5, w).set_index("patas"); print("elige", ["pares", "impares"][a], nombre(k), "→ afuera", z.loc[[k]].round(2).values.tolist(), "ocho", z.loc[[PATAS]].round(2).values.tolist(), "T+ORB", z.loc[[("T", "ORB_NQ")]].round(2).values.tolist(), "puesto", int((z.neto > z.neto[[k]].iloc[0]).sum()) + 1)
    N = pd.DataFrame({k: junta(G, (k,), 1.0)[0] for k in PATAS}); print(N.corr().round(2).to_string()); (AQUI / "ELEGIDA.json").write_text(json.dumps(dict(patas=m), indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__": main(Path(sys.argv[1]))
