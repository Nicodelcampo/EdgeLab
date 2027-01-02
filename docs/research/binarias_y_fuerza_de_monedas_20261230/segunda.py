"""Segunda ronda de binarias: demora de un minuto, ticks desde 5 segundos y pago de Tokio. DESC. Uso: segunda.py controles | ticks SYM carpeta | tokio

K68: excluye — `ticks.leer` saca la sesión del cambio de contrato y la siguiente.
RECORRIDO: no aplica — sólo compara precios medios."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from medir import ACA, PIDE, acierto, cargar

from edgelab.sdk import senales as Q
from edgelab.sdk import ticks as TK
from edgelab.sdk.tanda import exigir_subido

PLAZOS = (5, 10, 15, 30, 60, 300)
VENTANAS = (5, 30, 300)
SENALES = [f"contra {w}s{x}" for w in VENTANAS for x in ("", " grande")] + [f"con el empuje {w}s{x}" for w in (5, 30) for x in ("", " grande")]


def controles():
    mon = ["EUR", "GBP", "AUD", "CHF"]; P, _, t, dia, si = cargar(mon); hora = t.hour.to_numpy(); calma = ~np.isin(hora, (16, 17, 18, 19)); q = []; n = len(P); z = np.arange(n)
    def fu(h, d): r = np.full(P.shape, np.nan); r[:n - h - d] = P[h + d:] - P[d:n - h]; return np.where(np.roll(si, -h - d)[:, None], r, np.nan)
    U = dict(todas=np.ones(n, bool), sin_16_a_19=calma, las_9=hora == 9, las_17=hora == 17)
    for w in (1, 5, 15):
        a = np.full(P.shape, np.nan); a[w:] = P[w:] - P[:-w]; g = np.abs(a) > 2.5 * pd.DataFrame(np.abs(a)).rolling(1440, min_periods=700).mean().shift(1).to_numpy()
        for h in (1, 5, 15):
            for d in (0, 1):
                f = fu(h, d); s = -np.sign(a) * np.sign(f)
                for nom, u in U.items():
                    ok = np.isfinite(s) & (a != 0) & g & (si & u & (z % h == 0))[:, None]; i, j = np.nonzero(ok); q.append(dict(que="vuelta tras movimiento grande", mira=w, plazo=h, tarde=d, horas=nom, **acierto(s[i, j], dia[i])))
    P0 = np.c_[P, np.where(np.isfinite(P).all(1), 0., np.nan)]; k = np.flatnonzero((t.minute == 0) & si); k = k[(k > 240) & (k + 70 < n)]
    for w in (60, 240):
        r = P0[k] - P0[k - w]; r = r - r.mean(1, keepdims=True); ok = np.isfinite(r).all(1); i, x, y = k[ok], r[ok].argmax(1), r[ok].argmin(1)
        for h in (5, 15, 60):
            for d in (0, 1):
                f = -((P0[i + d + h, x] - P0[i + d, x]) - (P0[i + d + h, y] - P0[i + d, y]))
                for nom, u in U.items(): v = np.isfinite(f) & si[i + h + d] & u[i]; q.append(dict(que="contra la moneda fuerte", mira=w, plazo=h, tarde=d, horas=nom, **acierto(np.sign(f[v]), dia[i[v]])))
    T = pd.DataFrame(q); T.to_csv(ACA / "controles.csv", index=False); X = T.set_index(["que", "mira", "plazo", "horas", "tarde"]).acierto.unstack(["horas", "tarde"]); print(X.round(3).to_string()); print(T[(T.tarde == 1) & (T.horas == "sin_16_a_19")].to_string(index=False))


def ticks(sym, carpeta):
    ses, B = [], []
    for s, X, _ in TK.leer(sym, carpeta=Path(carpeta)):
        t = X["t"] // 1_000_000_000; t0 = int(t[0]); n = int(t[-1]) - t0 + 1; m = (X["b"] + X["a"]) / 2; k = np.searchsorted(t, np.arange(t0, t0 + n), "right") - 1; me = m[k]; me[(np.arange(t0, t0 + n) - t[k]) > 60] = np.nan          # cotización del último tick, si no pasó un minuto
        neto = np.cumsum(np.bincount(t - t0, weights=np.sign(X["g"].astype(int)) * X["v"], minlength=n)); ny = pd.DatetimeIndex(np.arange(t0, t0 + n).astype("datetime64[s]")).tz_localize("UTC").tz_convert("America/New_York"); hora = ny.hour.to_numpy(); e = np.arange(3600, n - 302, 5); e = e[~np.isin(hora[e], (16, 17, 18))]
        S = []
        for signo, base, ws in ((-1, me, VENTANAS), (1, neto, (5, 30))):
            for w in ws: a = np.full(n, np.nan); a[w:] = base[w:] - base[:-w]; no = pd.Series(np.abs(a)).rolling(3600, min_periods=900).mean().shift(1).to_numpy(); d = signo * np.sign(a); S += [d[e], np.where(np.abs(a[e]) > 2.5 * no[e], d[e], 0)]
        C = np.zeros((len(S), len(PLAZOS), 2, 24, 3), int)
        for i, d in enumerate(S):
            for j, h in enumerate(PLAZOS):
                for r in (0, 1): f = d * np.sign(me[e + r + h] - me[e + r]); v = np.isfinite(f) & np.isfinite(d) & (d != 0); np.add.at(C, (i, j, r, hora[e[v]], (f[v] + 1).astype(int)), 1)
        ses.append(s); B.append(C)
    np.savez_compressed(Path(carpeta) / f"{sym}_cuentas.npz", ses=np.array(ses), C=np.stack(B)); print(sym, len(ses), "sesiones", ses[0], ses[-1])


def _res(x):
    """Acierto sin empates, empates y t contra 52,63 % por sesión; `x` = [sesión, (perdió, empató, ganó)]."""
    n = x[:, 0] + x[:, 2]; N = n.sum(); a = x[:, 2].sum() / N if N else np.nan; r = x[:, 2] - a * n; return a, x[:, 1].sum() / max(x.sum(), 1), (a - PIDE) * N / np.sqrt((r ** 2).sum()) if N else np.nan, int(x.sum())


def junta(carpeta):
    q, H = [], []
    for sym in ("GC", "6E", "6B", "6J"):
        Z = np.load(Path(carpeta) / f"{sym}_cuentas.npz"); C, mes = Z["C"], Z["ses"] // 100 % 100
        for i, s in enumerate(SENALES):
            for j, h in enumerate(PLAZOS):
                for nom, x in (("todas", C[:, i, j].sum(2)), ("las 9", C[:, i, j, :, 9])):
                    a, b = _res(x[:, 0]), _res(x[:, 1]); q.append(dict(mercado=sym, senal=s, plazo=h, horas=nom, n=a[3], empates=a[1], acierto=a[0], t=a[2], un_segundo_tarde=b[0], t_tarde=b[2], gana_si_devuelven=(b[0] * 1.9 - 1) * (1 - b[1]), gana_si_no=b[0] * (1 - b[1]) * 1.9 - 1))
                for u in range(24):
                    x = C[:, i, j, 1, u]; p, im = _res(x[mes % 2 == 0]), _res(x[mes % 2 == 1])
                    if min(p[3], im[3]) >= 300: H.append(dict(mercado=sym, senal=s, plazo=h, hora=u, par=p[0], impar=im[0], t_par=p[2], t_impar=im[2], n=p[3] + im[3], empates=(p[1] + im[1]) / 2))
    T, H = pd.DataFrame(q).round(4), pd.DataFrame(H).round(4); T.to_csv(ACA / "ticks.csv", index=False); H.to_csv(ACA / "ticks_por_hora.csv", index=False)
    print(T[T.horas == "todas"].pivot_table(index=["senal", "plazo"], columns="mercado", values=["un_segundo_tarde", "empates", "gana_si_no"]).round(3).to_string()); print(T.sort_values("un_segundo_tarde", ascending=False).head(12).to_string(index=False)); R = {}
    for e, l in (("par", "impar"), ("impar", "par")): V = H[H["t_" + e] > 2]; w = H.nlargest(20, "t_" + e); R[f"elige {e}"] = dict(celdas=len(H), pasan_al_elegir=len(V), de_esas_pasan_despues=int((V[l] > PIDE).sum()), de_esas_con_t2_despues=int((V["t_" + l] > 2).sum()), veinte_mejores_al_elegir=round(float(w[e].mean()), 4), veinte_mejores_despues=round(float(w[l].mean()), 4)); print(w.head(8).to_string(index=False))
    print(json.dumps(R, indent=1)); (ACA / "ticks.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8")


def tokio():
    M = Q.cargar("6J"); a = pd.to_datetime(M.ses.astype(str)); ny = (a + pd.Timedelta(hours=9, minutes=55)).tz_localize("Asia/Tokyo").tz_convert("America/New_York"); m = (ny.hour * 60 + ny.minute).to_numpy(); m = np.where(m >= 1080, m - 1440, m) - Q.M0; paga = Q.pago_japon(M, bancos=True)["activa"]; i = np.arange(len(M.ses)); q = []
    for nom, v in (("2007-2017", M.ses < 20180101), ("desde 2018", M.ses >= 20180101)):
        for h in (1, 2, 5, 15, 60):
            for d in (0, 1):
                r = M.C[i, m + d + h - 1] - M.O[i, m + d]
                for cual, u in (("pago", paga), ("los demás", ~paga)): k = v & u & np.isfinite(r); q.append(dict(anios=nom, plazo=h, tarde=d, dias=cual, **acierto(np.sign(r[k]), M.ses[k])))
    T = pd.DataFrame(q); T.to_csv(ACA / "tokio.csv", index=False); print(T.pivot_table(index=["anios", "tarde", "plazo"], columns="dias", values=["n", "acierto", "t", "empates"]).to_string())
    P, _, t, dia, si = cargar(["JPY"]); p = P[:, 0]; tk = t.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").tz_convert("Asia/Tokyo"); q = []          # dólar-yen al contado, con más decimales que el futuro
    for hh, mm in ((9, 55), (9, 25), (10, 25), (11, 55)):
        k = np.flatnonzero((tk.hour == hh) & (tk.minute == mm) & si)
        for d in (0, 1, 2): q += [dict(hora_tokio=f"{hh:02d}:{mm:02d}", tarde=d, plazo=h, **acierto(np.sign(r[np.isfinite(r)]), dia[k[np.isfinite(r)]])) for h in (1, 2, 5, 15, 60) for r in [p[k + d + h] - p[k + d]]]
    S = pd.DataFrame(q); S.to_csv(ACA / "tokio_contado.csv", index=False); print(S.pivot_table(index=["hora_tokio", "tarde"], columns="plazo", values=["acierto", "t"]).to_string(), S.n.max(), S.empates.max())


if __name__ == "__main__":
    exigir_subido(ACA); {"controles": controles, "ticks": ticks, "junta": junta, "tokio": tokio}[sys.argv[1]](*sys.argv[2:])
