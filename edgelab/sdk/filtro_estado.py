"""Pasa el filtro INDICE_DEBIL por todas las estrategias de índices del repo y dice a cuáles les sirve. `python -m edgelab filtro-indice`. Sólo DESC.

El tipo (sigue el movimiento o no) sale de una mitad de los años y la mejora se mide en la otra; todo se compara contra el mismo filtro corrido en el tiempo."""
# K68: ajusta — el estado usa precio sin saltos de contrato; las operaciones vienen de motores que ya excluyen empalmes.
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk import fichas as F
from edgelab.sdk import senales as Q
from edgelab.sdk.stats import bh_fdr

ROOT = Path(__file__).resolve().parents[2]
CORTES = {"no fuerte": 2 / 3, "débil": 1 / 3}


@dataclass
class Tabla:
    """Resultado por sesión de cada estrategia, en R: `N` neto y `B` bruto [estrategia × sesión], vacío si no operó."""
    N: np.ndarray; B: np.ndarray; id: pd.DataFrame; ses: np.ndarray


def _estado(sym: str) -> tuple[str, pd.DataFrame]:
    """Puesto del índice la víspera y cuánto siguió el día (tendencia de 09:30 a 15:55 más autocorrelación de 15 minutos)."""
    M = Q.cargar_con_pasado(sym); h, l = M.rango(570, 955); r = np.diff(np.column_stack([M.ultimo(570 + 15 * i) for i in range(26)]), axis=1)
    with np.errstate(all="ignore"): a = np.abs(M.ultimo(955) - M.primera(M.O, 570, 5)) / (h - l); b = (r[:, 1:] * r[:, :-1]).sum(1) / (r ** 2).sum(1)
    d = pd.DataFrame(dict(precio=Q.puesto_indice(M), gamma=Q.puesto_indice(M, "gamma"), a=a, b=b), index=M.ses)[M.pedidas()]; z = lambda x: (x - x.mean()) / x.std(); d["sigue"] = (z(d.a) + z(d.b)) / 2; return sym, d[["precio", "gamma", "sigue"]]


def _archivo(x: tuple[str, tuple[str, ...], str]):
    from edgelab.sinapsis import memoria as ME
    p, fuera, m = x; b, n = ME.leer(p, fuera, m), ME.leer(p, fuera, m, ME.en_neto); k = lambda q: tuple(q.values()); N = {k(q): s for q, s in n}; return [(q["campana"], q["regla"], q["mercado"], N[k(q)], s) for q, s in b if q["mercado"] in Q.INDICES and k(q) in N]


def _guardadas(raiz: Path, procesos: int) -> list:
    from edgelab.sinapsis import memoria as ME
    cf = json.loads((raiz / "config/sinapsis.json").read_text(encoding="utf-8")); fs = [p for p in ME.archivos(raiz) if p.name != "OPS_DESC.csv.gz"]          # las fichas se vuelven a medir aparte
    with ProcessPoolExecutor(procesos) as ex: R = list(ex.map(_archivo, [(str(p), tuple(cf["reglas_afuera"]), cf["mercado_de"].get(p.relative_to(raiz / "docs/research").parts[0], "")) for p in sorted(fs, key=lambda p: -p.stat().st_size)]))
    return [("guardada", *y) for r in R for y in r]


def _mercado(x: tuple[str, list[dict]]) -> tuple[list, list[str]]:
    """Todas las fichas en un mercado. Una señal cuyo dato no está en esta máquina se saltea y se avisa."""
    sym, L = x; M = Q.cargar_con_pasado(sym); out, faltan = [], []
    for f in L:
        if sym not in f["mercados"]: continue
        try: d = F.operar(M, {**f, "mercados": [sym]})
        except FileNotFoundError: faltan.append(f["senal"]); continue
        s = d[d.clase == "EVENTO"].groupby("fecha")[["R", "bruto"]].sum(); out.append((f["id"], sym, s.R, s.bruto))
    return out, faltan


def fichas_medidas(raiz: Path) -> tuple[list[dict], dict[str, str]]:
    """Todas las fichas intradía de índices de los lotes, sin repetir; familia = lote y señal."""
    L, fam, vistas = [], {}, set()
    for p in sorted((raiz / "docs/research").glob("*/FICHAS.json")):
        try: X = F.expandir(json.loads(p.read_text(encoding="utf-8")))
        except (AttributeError, KeyError, ValueError): continue
        for f in X:
            x = F.completar(f); m = [s for s in x["mercados"] if s in Q.INDICES]
            if not m or x["salida_dias"] or x["filtro"]: continue
            if (h := F.huella({**f, "mercados": m})) in vistas: continue
            vistas.add(h); i = f"{p.parent.name}/{f['id']}"; L.append({**f, "id": i, "mercados": m}); fam[i] = f"{p.parent.name}/{x['senal']}"
    return L, fam


def juntar(raiz: Path | None = None, procesos: int = 4) -> Tabla:
    from edgelab.sdk.estrategias import catalogo
    raiz = raiz or ROOT
    C = {k: e for k, e in catalogo().items() if not e["ficha"]["salida_dias"] and (e["ficha"]["filtro"] or {}).get("senal") != "INDICE_DEBIL" and set(e["ficha"]["mercados"]) & set(Q.INDICES)}; filas = _guardadas(raiz, procesos); L, fam = fichas_medidas(raiz); L = [{**e["ficha"], "id": k} for k, e in C.items()] + L
    with ProcessPoolExecutor(procesos) as ex: R = list(ex.map(_mercado, [(m, L) for m in Q.INDICES]))
    if faltan := {k for _, q in R for k in q}: print("sin su dato en esta máquina, no se midieron:", ", ".join(sorted(faltan)))
    for r, _ in R:
        for k, m, n, b in r: d = int(C[k].get("desde", 0)) if k in C else 0; filas.append(("armada" if k in C else "ficha", fam.get(k, k), k, m, n[n.index >= d], b[b.index >= d]))
    return tabla(filas)


def tabla(filas: list, minimo: int = 100) -> Tabla:
    filas = [f for f in filas if len(f[4]) >= minimo]; ses = np.unique(np.concatenate([f[4].index.to_numpy() for f in filas])); ses = ses[[a5_bloque(int(s)) == "DESC" for s in ses]]; N, B = (np.full((len(filas), len(ses)), np.nan) for _ in "NB")
    for i, f in enumerate(filas):
        for X, s in ((N, f[4]), (B, f[5])): s = s[np.isin(s.index, ses)]; X[i, np.searchsorted(ses, s.index)] = s.to_numpy(float)
    N[~np.isfinite(B)] = np.nan; Z = np.nan_to_num(N - np.nanmean(N, 1, keepdims=True)); Z /= np.sqrt((Z ** 2).sum(1, keepdims=True)) + 1e-12; R = Z @ Z.T; orden = np.lexsort((-np.isfinite(N).sum(1), [f[0] != "armada" for f in filas])); vivo: list[int] = []
    for i in orden:          # la misma operación con otro nombre cuenta una vez; manda la versión armada
        if np.isfinite(N[i]).sum() >= minimo and not (R[i, vivo] > .98).any(): vivo.append(int(i))
    v = sorted(vivo); return Tabla(N[v], B[v], pd.DataFrame([f[:4] for f in filas], columns=["origen", "familia", "regla", "mercado"]).iloc[v].reset_index(drop=True), ses)


def _corr(B: np.ndarray, s: np.ndarray, q: np.ndarray, minimo: int = 60) -> np.ndarray:
    W = np.isfinite(B) & np.isfinite(s) & q; n = np.maximum(W.sum(1, keepdims=True), 1); b, x = np.where(W, B, 0.), np.where(W, s, 0.); b, x = np.where(W, b - b.sum(1, keepdims=True) / n, 0.), np.where(W, x - x.sum(1, keepdims=True) / n, 0.)
    return np.where(W.sum(1) >= minimo, (b * x).sum(1) / np.sqrt((b ** 2).sum(1) * (x ** 2).sum(1) + 1e-12), np.nan)


def cruzar(T: Tabla, E: dict[str, pd.DataFrame], umbral: float = .10) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    """(tipo de todo el período, días que valen para medir cada estrategia, estado por fuente). Un día vale si la OTRA paridad de años dijo que la estrategia sigue el movimiento."""
    k = lambda c: np.stack([E[m][c].reindex(T.ses).to_numpy(float) for m in T.id.mercado]); s = k("sigue"); par = T.ses // 10000 % 2 == 0; a, b = _corr(T.B, s, par), _corr(T.B, s, ~par)
    vale = np.where(par, (b > umbral)[:, None], (a > umbral)[:, None]) & np.isfinite(T.N); return _corr(T.B, s, par | ~par), vale, {c: k(c) for c in ("precio", "gamma")}


def _media(N: np.ndarray, W: np.ndarray, minimo: int = 30) -> np.ndarray: n = W.sum(1); return np.where(n >= minimo, np.where(W, N, 0.).sum(1) / np.maximum(n, 1), np.nan)


def aplicar(T: Tabla, vale: np.ndarray, X: np.ndarray, corte: float, corridas: int = 200) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Por estrategia, por familia y cuántas se rescatan; cada número contra el filtro corrido entre 126 sesiones y el final."""
    V = vale & np.isfinite(X); G = [0, *np.unique(np.linspace(126, len(T.ses) - 126, corridas).astype(int))]; sd = np.nanstd(np.where(vale, T.N, np.nan), 1); D, C = [], []
    for g in G: Z = np.roll(X, g, 1); W = V & np.isfinite(Z); C.append(_media(T.N, W & (Z <= corte))); D.append(C[-1] - _media(T.N, W & (Z > corte)))
    C, D = np.array(C), np.array(D); todas = _media(T.N, V); ok = np.isfinite(D[0]) & np.isfinite(todas); p = lambda M: (1 + (M[1:] >= M[0]).sum(0)) / len(M)
    t = T.id.assign(dias=V.sum(1), queda=(V & (X <= corte)).sum(1) / np.maximum(V.sum(1), 1), bruto=_media(T.B, V), neto=todas, neto_con=C[0], neto_afuera=C[0] - D[0], mejora=D[0], p=p(D))[ok]; fam = T.id.familia.to_numpy(); f = []
    for k in np.unique(fam[ok]): q = ok & (fam == k); z = np.nanmean(D[:, q] / sd[q], 1); f.append(dict(familia=k, estrategias=int(q.sum()), neto=todas[q].mean(), neto_con=C[0, q].mean(), neto_afuera=(C[0] - D[0])[q].mean(), mejora_desvios=z[0], p=(1 + (z[1:] >= z[0]).sum()) / len(z), pagan=int((todas[q] > 0).sum()), pagan_con=int((C[0, q] > 0).sum())))
    f = pd.DataFrame(f); f["pasa"] = bh_fdr(f.p.to_numpy(), .05)[0]; res = (todas[ok] <= 0) & (C[:, ok] > 0); pag = C[:, ok] > 0; w = 1 / pd.Series(fam[ok]).map(pd.Series(fam[ok]).value_counts()).to_numpy(); zz = np.nanmean([[np.nanmean(D[i, ok & (fam == k)] / sd[ok & (fam == k)]) for k in f.familia] for i in range(len(G))], 1)
    r = dict(estrategias=int(ok.sum()), familias=len(f), no_pagaban=int((todas[ok] <= 0).sum()), rescatadas=int(res[0].sum()), rescatadas_azar=float(np.median(res[1:].sum(1))), p_rescate=float((1 + (res[1:].sum(1) >= res[0].sum()).sum()) / len(G)), pagan=float((todas[ok] > 0).mean()), pagan_con=float(pag[0].mean()), pagan_azar=float(np.median(pag[1:].mean(1))), neto_familias=float((todas[ok] * w).sum() / w.sum()), neto_con_familias=float((C[0, ok] * w).sum() / w.sum()), mejora_familias=float(zz[0]), p_familias=float((1 + (zz[1:] >= zz[0]).sum()) / len(zz)))
    return t.sort_values("neto_con", ascending=False), f.sort_values("p"), r


def caida(x: np.ndarray) -> float: c = np.cumsum(np.nan_to_num(x)); return float((np.maximum.accumulate(np.r_[0., c])[1:] - c).max())


def ganadoras(T: Tabla, E: dict[str, pd.DataFrame], fuente: str, corte: float, corridas: int = 200) -> pd.DataFrame:
    """Cada estrategia armada, sus mercados juntos (1 R por mercado y día): con y sin filtro, contra filtros corridos."""
    out = []; tipo, _, S = cruzar(T, E)
    for k in T.id.familia[T.id.origen == "armada"].unique():
        q = ((T.id.origen == "armada") & (T.id.familia == k)).to_numpy(); N, X = T.N[q], S[fuente][q]; d = np.isfinite(N).any(0); a, b = np.flatnonzero(d)[[0, -1]]; N, X = N[:, a:b + 1], X[:, a:b + 1]; N = np.where(np.isfinite(X), N, np.nan); meses = N.shape[1] / 21
        def m(W): y = np.where(W, np.nan_to_num(N), 0.).sum(0); n = (W & np.isfinite(N)).sum(); c = caida(y); return n / meses, y.sum() / max(n, 1), y.sum() / meses, c, y.sum() / meses / max(c, 1e-9), y.mean() / y.std() * 252 ** .5
        z0 = m(np.isfinite(X)); Z = np.array([m(np.roll(X, g, 1) <= corte) for g in [0, *np.unique(np.linspace(126, N.shape[1] - 126, corridas).astype(int))]]) if N.shape[1] > 400 else np.array([m(X <= corte)]); p = lambda j: (1 + (Z[1:, j] >= Z[0, j]).sum()) / len(Z)
        out.append(dict(estrategia=k, tipo=tipo[q].mean(), **{f"{n}{s}": v for s, z in (("", z0), ("_con", Z[0])) for n, v in zip(("dias_mes", "neto", "R_mes", "caida", "R_mes_sobre_caida", "sharpe"), z)}, p_neto=p(1), p_sobre_caida=p(4), p_sharpe=p(5)))
    return pd.DataFrame(out).sort_values("tipo", ascending=False)


def par(T: Tabla, E: dict[str, pd.DataFrame], fuente: str, corte: float, ids: tuple[str, ...] = ("ORB_NQ", "RUPTURA_PREVIA"), desde: int = 20200101) -> dict:
    """Varias armadas juntas, desde que existen todas: R por mes, caída y su cociente, con y sin filtro."""
    q = ((T.id.origen == "armada") & T.id.familia.isin(ids)).to_numpy(); a = T.ses >= desde; X = cruzar(T, E)[2][fuente][q][:, a]; N = np.where(np.isfinite(X), T.N[q][:, a], np.nan); meses = N.shape[1] / 21

    def m(W): y = np.where(W, np.nan_to_num(N), 0.).sum(0); r, c = y.sum() / meses, caida(y); return (W & np.isfinite(N)).sum() / meses, r, c, r / max(c, 1e-9)
    z, Z = m(np.isfinite(X)), np.array([m(np.roll(X, g, 1) <= corte) for g in [0, *range(126, N.shape[1] - 126, 5)]]); n = ("dias_mes", "R_mes", "caida", "R_mes_sobre_caida")
    return dict(estrategia="+".join(ids), **dict(zip(n, z)), **{f"{k}_con": v for k, v in zip(n, Z[0])}, azar=float(np.median(Z[1:, 3])), p=float((1 + (Z[1:, 3] >= Z[0, 3]).sum()) / len(Z)))


def estados(procesos: int = 4) -> dict[str, pd.DataFrame]:
    with ProcessPoolExecutor(procesos) as ex: return dict(ex.map(_estado, Q.INDICES))


def correr(destino: Path, procesos: int = 4, T: Tabla | None = None) -> str:
    """Todo junto: deja ESTRATEGIAS.csv, FAMILIAS.csv, GANADORAS.csv y PAR.csv en `destino` y devuelve el resumen."""
    E = estados(procesos); T = T or juntar(procesos=procesos); _, vale, S = cruzar(T, E); R, A, Fm, Gn, J = [], [], [], [], []; destino.mkdir(parents=True, exist_ok=True)
    for fu in S:
        for n, c in CORTES.items(): t, f, r = aplicar(T, vale, S[fu], c); e = dict(fuente=fu, filtro=n); R.append({**e, **r}); A.append(t.assign(**e)); Fm.append(f.assign(**e)); Gn.append(ganadoras(T, E, fu, c).assign(**e)); J.append({**e, **par(T, E, fu, c)})
    for n, L in (("ESTRATEGIAS", A), ("FAMILIAS", Fm), ("GANADORAS", Gn), ("PAR", [pd.DataFrame(J)])): pd.concat(L).to_csv(destino / f"{n}.csv", index=False, float_format="%.4f")
    return f"{len(T.id)} estrategias distintas de índices: {T.id.origen.value_counts().to_dict()}\n" + pd.DataFrame(R).set_index(["fuente", "filtro"]).T.to_string(float_format=lambda v: f"{v:.3f}") + "\n" + pd.DataFrame(J).to_string(index=False, float_format=lambda v: f"{v:.3f}")
