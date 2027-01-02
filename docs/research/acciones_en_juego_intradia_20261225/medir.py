"""Familias 2 a 8 (corte transversal) sobre los resúmenes de extraer.py. Uso: python -I medir.py <tmp> eleccion [salida.csv]

Cada variante arma por día una canasta de hasta K acciones con lo conocido en el minuto t y entra en la apertura de t+1.
`bruto` = promedio diario por operación; `exceso` = menos la media del universo del día en la misma ventana y lado (placebo al azar exacto).
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extraer import ELECCION, RESERVA, TARDE_T, U, meses  # noqa: E402

COL = ["base", "ay", "gap", "atr", "dv14", "rv5", "rv15", "rv30", "rv60", "rvpre", "ret_ay", "s1", "s2", "dv", "n", "ret_ay_ses"]


def archivos(tmp, cual):
    bl = {"eleccion": ELECCION, "reserva": RESERVA}[cual]
    return [p for a, b in bl for y, m in meses(a, b) if (p := Path(tmp) / f"r_{y}{m:02d}.npz").exists()]


def cargar(tmp, cual, minuto=False):
    X, G, H, D, T, IP, PP, n0 = [], [], [], [], [], [], [], 0
    for p in archivos(tmp, cual):
        z = np.load(p)
        X.append(z["x"]); G.append(z["g"]); H.append(z["hh"]); D.append(z["dia"]); T.append(z["tk"].astype("U12"))
        if minuto: IP.append(z["ip"] + n0); PP.append(z["p"])
        n0 += len(z["dia"])
    d = {c: v for c, v in zip(COL, np.concatenate(X).astype(np.float64).T)}
    d["g"] = np.concatenate(G); d["hh"] = np.concatenate(H).astype(np.float32) * U; d["dia"] = np.concatenate(D); d["tk"] = np.concatenate(T)
    d["_indice"] = np.isin(d["tk"], ["SPY", "QQQ", "IWM"]) | np.array([bool(re.match(r"Z[A-Z]ZZT|Z[A-Z]ZZ[.]|ZTEST|ZZZ", k)) for k in d["tk"]])  # y símbolos de prueba
    o = np.argsort(d["dia"], kind="stable")
    if minuto: d["ip"], d["p"] = np.concatenate(IP), np.concatenate(PP)
    else: d = {k: v[o] for k, v in d.items()}
    return d


class Datos:
    def __init__(self, d):
        self.d = d; self.uni = ~d["_indice"]
        self.dias, self.j = np.unique(d["dia"], return_inverse=True); self.nd = len(self.dias); self.cache = {}

    def px(self, t, tarde=0):
        """precio relativo a la apertura del día: tarde=0 grilla (t múltiplo de 5), 1 o 2 = minutos después de t."""
        k = (t, tarde)
        if k not in self.cache:
            if tarde: c = 79 + 12 * (tarde - 1) + int(np.flatnonzero(TARDE_T == t)[0])
            else: c = 78 if t >= 390 else t // 5
            g = self.d["g"][:, c]
            self.cache[k] = np.where(g == -32768, np.nan, 1 + g * np.float32(U)).astype(np.float32)
        return self.cache[k]

    def ret(self, t, s, tarde=1):
        if tarde and t not in TARDE_T: a = self.px(t + 5)
        else: a = self.px(t, tarde)
        return self.px(s) / a - 1

    def top(self, score, mask, K):
        """bool con las K de mayor score de cada día dentro de mask."""
        q = np.flatnonzero(mask & self.uni & np.isfinite(score))
        o = q[np.lexsort((-score[q], self.j[q]))]; jj = self.j[o]
        ini = np.searchsorted(jj, jj, side="left"); sel = np.zeros(len(score), bool)
        sel[o[np.arange(len(o)) - ini < K]] = True
        return sel

    def serie(self, sel, r, lado):
        """promedio por día de la canasta, exceso contra el universo y cuántas."""
        v = np.isfinite(r) & self.uni; lado = np.broadcast_to(np.asarray(lado, float), r.shape)
        nu = np.bincount(self.j[v], minlength=self.nd); mu = np.bincount(self.j[v], r[v], self.nd) / np.maximum(nu, 1)
        s = sel & v; n = np.bincount(self.j[s], minlength=self.nd)
        b = np.bincount(self.j[s], (r * lado)[s], self.nd); e = np.bincount(self.j[s], ((r - mu[self.j]) * lado)[s], self.nd)
        ok = n > 0
        return self.dias[ok], b[ok] / n[ok], e[ok] / n[ok], n[ok]


def t(x): return float(np.mean(x) / np.std(x, ddof=1) * np.sqrt(len(x))) if len(x) > 5 else np.nan


def spread(cov):
    """spread ida y vuelta de Roll en pb, con la autocovarianza media recortada al 2 % de cada punta."""
    z = np.sort(cov[np.isfinite(cov)]); k = len(z) // 50
    return 2e4 * np.sqrt(max(-z[k:len(z) - k].mean(), 0)) if len(z) > 50 else np.nan


def fila(nom, D, sel, r, lado):
    dia, b, e, n = D.serie(sel, r, lado)
    if len(dia) < 30: return None
    v = dia < 20170101
    s = sel & np.isfinite(r)
    with np.errstate(all="ignore"):
        esp = [spread(D.d[c][s]) for c in ("s1", "s2")]
    top = np.sort(e)[::-1][10:]
    return dict(var=nom, dias=len(dia), n_dia=round(n.mean(), 1), bruto=1e4 * b.mean(), t_b=t(b), exceso=1e4 * e.mean(), t_e=t(e),
                ex_10_16=1e4 * e[v].mean(), ex_17_25=1e4 * e[~v].mean(), br_10_16=1e4 * b[v].mean(), br_17_25=1e4 * b[~v].mean(),
                ex_sin10=1e4 * top.mean(), esp_ap=esp[0], esp_resto=esp[1])


def familias(D, K=20, tarde=1):
    d = D.d; F = []; atr = d["atr"]; ga = d["gap"] / atr; si = np.ones(len(atr), bool)

    def add(nom, sel, r, lado):
        f = fila(nom, D, sel, r, lado)
        if f: F.append(f)
    # 2 salto nocturno: «seguir»; en contra es el signo opuesto
    for up in (1, -1):
        for te in (0, 5, 30):
            fil = {0: {"todas": si, "pre>=3": d["rvpre"] >= 3, "pre<1": d["rvpre"] < 1},
                   5: {"todas": si, "rv>=3": d["rv5"] >= 3, "rv<1": d["rv5"] < 1}, 30: {"todas": si, "rv>=3": d["rv30"] >= 3, "rv<1": d["rv30"] < 1}}[te]
            for nf, m in fil.items():
                sel = D.top(ga * up, m & (ga * up > 0.5), K)
                for ts in (150, 390): add(f"F2 seguir_salto {'alza' if up > 0 else 'baja'} t{te} {nf} s{ts}", sel, D.ret(te, ts, tarde), up)
    # 3 primera hora extrema: «revertir»
    m1 = D.px(60) - 1
    for up in (1, -1):
        for nf, m in {"todas": si, "rv<1": d["rv60"] < 1, "rv>=2": d["rv60"] >= 2}.items():
            sel = D.top(m1 / atr * up, m, K)
            for ts in (150, 390): add(f"F3 revertir_1h {'alza' if up > 0 else 'baja'} {nf} s{ts}", sel, D.ret(60, ts, tarde), -up)
    # 4 misma media hora: largo decil alto, corto decil bajo (K grande)
    for h in range(13):
        r = D.ret(30 * h, 30 * h + 30, tarde)
        for ns, c in (("ayer", h), ("14d", 13 + h)):
            s = d["hh"][:, c].astype(float); a, b = D.top(s, si, 80), D.top(-s, si, 80)
            add(f"F4 media_hora {h:02d} {ns}", a | b, r, np.where(a, 1.0, -1.0))
    # 5 último tramo: «revertir» lo del día
    for te in (330, 360, 375):
        for nr, ref in (("desde_ayer", d["gap"]), ("desde_apertura", 0 * d["gap"])):
            m0 = (1 + ref) * D.px(te) - 1
            for up in (1, -1):
                for nf, m in {"todas": si, "rv<1": d["rv60"] < 1, "rv>=2": d["rv60"] >= 2}.items():
                    add(f"F5 revertir_final {nr} {'alza' if up > 0 else 'baja'} t{te} {nf}", D.top(m0 / atr * up, m, K), D.ret(te, 390, tarde), -up)
    # 6 en juego: seguir la dirección desde la apertura
    for te in (15, 30, 60, 90, 150, 210):
        rv = d["rv15"] if te == 15 else d["rv30"] if te == 30 else d["rv60"]; m0 = D.px(te) - 1
        for mn in (0.0, 0.5):
            sel = D.top(rv, (rv >= 2) & (np.abs(m0) / atr > mn), K)
            for ns, q in (("ambos", si), ("largo", m0 > 0), ("corto", m0 < 0)):
                add(f"F6 en_juego_seguir t{te} mov>{mn} {ns}", sel & q, D.ret(te, 390, tarde), np.sign(m0))
    # 7 salto alcista con atención previa: «vender»
    for te in (0, 5, 15):
        for g0 in (0.0, 1.0):
            sel = D.top(d["rvpre"], (d["rvpre"] >= 3) & (ga > g0), K)
            for ts in (60, 150, 390): add(f"F7 vender_atencion t{te} salto>{g0} s{ts}", sel, D.ret(te, ts, tarde), -1)
    # 8 día siguiente: «seguir» el extremo de ayer
    for up in (1, -1):
        sel = D.top(d["ret_ay"] / atr * up, si, K)
        for te in (0, 30):
            for ts in (60, 390): add(f"F8 seguir_ayer {'alza' if up > 0 else 'baja'} t{te} s{ts}", sel, D.ret(te, ts, tarde), up)
    return pd.DataFrame(F)


if __name__ == "__main__":
    D = Datos(cargar(sys.argv[1], sys.argv[2]))
    print("filas", len(D.d["dia"]), "días", D.nd, D.dias[0], D.dias[-1], "por día", round(len(D.d["dia"]) / D.nd))
    T = familias(D).round(2)
    if len(sys.argv) > 3: T.to_csv(sys.argv[3], index=False)
    print("variantes", len(T))
    print(T[T.t_e.abs() > 2.5].sort_values("t_e", key=abs, ascending=False).head(45).to_string(index=False))
