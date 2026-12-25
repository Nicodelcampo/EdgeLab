"""Un mercado de futuros por corrida: las mismas fichas con el código viejo (commit 7445aed13) y con el corregido, más datos chicos por sesión.
Uso: python mercados.py <carpeta temporal> <mercado>   (la carpeta tiene viejo/senales.py y viejo/fichas.py)"""
import base64, gzip, json, re, sys, types
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; RAIZ = A.parents[2]; sys.path[:0] = [str(RAIZ), str(RAIZ / "tools"), str(A.parent / "opus_fed_macro_20261222")]
from edgelab import holdout  # noqa: E402
from edgelab.sdk import fichas as FN, senales as SN  # noqa: E402
import senales_macro as SM  # noqa: E402

TMP = Path(sys.argv[1]); I4 = ("ES", "NQ", "YM", "RTY")
desc = lambda f: holdout.a5_bloque(int(f)) == "DESC"  # noqa: E731


def viejo(nombre, cambios=()):
    m = types.ModuleType("viejo_" + nombre); m.__file__ = str(RAIZ / f"edgelab/sdk/{nombre}.py"); sys.modules[m.__name__] = m
    s = (TMP / "viejo" / f"{nombre}.py").read_text()
    for a, b in cambios: s = s.replace(a, b)
    exec(compile(s, m.__file__, "exec"), m.__dict__); return m


SV = viejo("senales"); FV = viejo("fichas", [("edgelab.sdk.senales", "viejo_senales")])
SV.SENALES["OP_SIGUIENTE"] = SV.Senal(SM.siguiente, SV.FUTUROS_16, SV.M0, "opus_fed_macro")


def opciones():
    """Series diarias de opciones de SPY y QQQ que quedaron embebidas en s2i_neon_fed_opciones. Se descarta al cargar todo día que no sea DESC."""
    s = (A.parent / "s2i_neon_fed_opciones/kaggle_kernel/s2i_neon_fed_opciones_kernel.py").read_text()
    m = re.search(r'PAYLOAD_B64\s*=\s*\(?\s*((?:["\'][A-Za-z0-9+/=]+["\']\s*)+)', s); d = json.loads(gzip.decompress(base64.b64decode("".join(re.findall(r"[A-Za-z0-9+/=]{8,}", m.group(1))))))
    k = np.array([desc(f) for f in d["dates"]]); f = np.array(d["dates"])[k]
    return pd.DataFrame({c: pd.array(d["cols"][c], dtype="Float64").to_numpy(float, na_value=np.nan)[k] for c in ("skew25", "pcr_30", "qqq_prima")}, index=pd.to_datetime(f.astype(str)))


def registrar(S, X):
    def spy(M, col, desde=.8): x = S._de_la_vispera(M, X[col]); q = S._rango_previo(x, 252); return S._r(q >= desde, np.isfinite(x) & np.isfinite(q))
    def qqq(M, desde=.8): x = S._de_la_vispera(M, X.qqq_prima.dropna().rolling(252, min_periods=126).rank(pct=True)); return S._r(x > desde, np.isfinite(x))
    S.SENALES["R_SPY"] = S.Senal(spy, S.INDICES, S.M0, "remedir"); S.SENALES["R_QQQ"] = S.Senal(qqq, S.INDICES, S.M0, "remedir")


def fichas():
    i, g = list(I4), ["GC", "SI", "HG", "6E", "6B"]; f = lambda id, s, a, b, st, m=i, **p: dict(id=id, senal=s, ventana=[a, b], stop_atr=st, mercados=m, parametros=p)  # noqa: E731
    return [f("PRIMA_QQQ", "R_QQQ", "18:05", "16:35", None), f("PRIMA_QQQ_S15", "R_QQQ", "18:05", "16:35", 1.5), f("PRIMA_VXN", "PRIMA_IV", "18:05", "16:35", None, indice_iv="vxn_close"),
            f("SKEW25", "R_SPY", "18:30", "16:35", 1.5, col="skew25"), f("PCR30", "R_SPY", "18:30", "16:35", 1.5, col="pcr_30"),
            f("MINUTAS", "CALENDARIO_FLUJO", "09:30", "13:55", 1.0, tipo="fomc_minutes", lado=1), f("TESTIMONIO", "CALENDARIO_FLUJO", "18:30", "16:35", 1.5, tipo="fed_testimony", lado=1),
            f("PRE_FOMC", "PRE_FOMC", "18:30", "13:55", 1.5), f("NOCHE_FOMC", "OP_SIGUIENTE", "18:30", "08:20", 1.0, g, grupos=["FOMC"]), f("POSCIERRE", "POSCIERRE", "18:30", "09:25", None),
            f("TEMP_RTY", "TEMPORADA_NKD", "18:05", "16:35", 1.5, ["RTY"])]


def main(sym):
    X = opciones(); registrar(SN, X); registrar(SV, X); M = SN.cargar(sym, ("DESC",)); assert all(desc(f) for f in M.ses) and M.ses.max() < 20261001
    salto = (M.S.c - M.S.c_crudo).to_numpy(float); L = []
    for v, F in (("viejo", FV), ("nuevo", FN)):
        for f in fichas():
            if sym in f["mercados"]: L.append(F.operar(M, f).assign(ficha=f["id"], version=v))
    if L:
        D = pd.concat(L, ignore_index=True); D["precio"] = pd.Series(M.S.c16.to_numpy(float), M.ses).reindex(D.fecha).to_numpy(); D.to_pickle(TMP / f"ops_{sym}.pkl")
    h, l = M.rango(570, 956); hd, ld = M.rango(-360, 1000)
    T = pd.DataFrame(dict(ses=M.ses, contigua=M.contigua, empalme=M.empalme, off=salto, ap=M.primera(M.O, -355, 15), o930=M.primera(M.O, 570, 5), c1555=M.primera(M.O, 955, 5), c16=M.S.c16.to_numpy(float), h=h, l=l, hi=hd, lo=ld, c=M.S.c.to_numpy(float), hs=M.S.h.to_numpy(float), ls=M.S.l.to_numpy(float)))
    T.to_pickle(TMP / f"ses_{sym}.pkl")
    if sym == "GC":      # panel de 5 minutos con el formato de opus_nuevo_flujos_20261222/panel.py, con las dos unidades
        n = len(M.ses); Y = {k: getattr(M, k).reshape(n, 276, 5) for k in "OHL"}; ok = np.isfinite(Y["O"]); hay = ok.any(2); a, b = np.indices(hay.shape); o = np.where(hay, Y["O"][a, b, ok.argmax(2)], np.nan)
        hi = np.where(hay, np.where(ok, Y["H"], -np.inf).max(2), np.nan); lo = np.where(hay, np.where(ok, Y["L"], np.inf).min(2), np.nan); r = np.where(hd > ld, hd - ld, np.nan)
        limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
        for v, u in (("viejo", pd.Series(r).rolling(20, min_periods=10).mean().shift(1).to_numpy()), ("nuevo", SN.media_previa(r, M.contigua))):
            (TMP / f"panel_{v}").mkdir(exist_ok=True); np.savez_compressed(TMP / f"panel_{v}/GC.npz", ses=M.ses, limpia=limpia, contigua=M.contigua, u=u, o=o, h=hi, l=lo)
    print(sym, len(M.ses), "tramos", int((~M.contigua).sum()), {f"{a}/{b}": len(g) for (a, b), g in pd.concat(L).query("clase=='EVENTO'").groupby(["ficha", "version"])} if L else "")


if __name__ == "__main__": main(sys.argv[2])
