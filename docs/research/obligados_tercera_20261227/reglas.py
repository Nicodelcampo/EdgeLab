"""Las diez reglas de IDEAS.md con el motor de fichas (`edgelab/sdk/fichas.py`), sólo DESC. Uso: reglas.py → TABLA.csv (y las operaciones en la carpeta que se pase).

K68: excluye — la sesión con cambio de contrato, la siguiente y las que siguen a un hueco no operan; las series largas suman retornos y ponen cero en el empalme."""
import datetime as dt
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

BAL = set(json.loads((DIR.parent / "obligados_nuevos_20261226/FECHAS.json").read_text(encoding="utf-8"))["BALANCES"]); IND = ("NQ", "ES", "YM", "RTY"); M0 = S.M0
ANIO_CHINO = (20060129, 20070218, 20080207, 20090126, 20100214, 20110203, 20120123, 20130210, 20140131, 20150219, 20160208, 20170128, 20180216, 20190205, 20200125, 20210212, 20220201, 20230122, 20240210, 20250129, 20260217)


def res(act, val, lado):
    v = np.asarray(val, bool) & np.isfinite(np.asarray(lado, float)) & (np.asarray(lado) != 0); return dict(activa=np.asarray(act, bool) & v, valida=v, lado=np.where(v, lado, 1.0).astype(float))


def cierre(M): return M.primera(M.O, 955, 5)
def antes(M, x): y = np.full(len(x), np.nan); y[1:] = np.asarray(x, float)[:-1]; return y                    # la sesión de antes en el archivo
def retorno(M):
    """Retorno de cierre a cierre; vacío al cruzar un cambio de contrato o un hueco."""
    c = cierre(M); r = np.log(c / antes(M, c)); r[~M.contigua | M.empalme] = np.nan; return r
def tras_balance(M): d = np.isin(M.ses, list(BAL)); return np.r_[False, d[:-1]] & M.contigua


def gigante_dia(M, x=0.2): m = (M.ultimo(570) - M.previo(cierre(M))) / S.ancho_sesion(M); return res(tras_balance(M), np.abs(m) >= x, np.sign(m))
def gigante_vispera(M): return res(np.isin(M.ses, list(BAL)), np.ones(len(M.ses), bool), np.ones(len(M.ses)))
def _cambio_vol(M, n=20):
    r = pd.Series(retorno(M)); s = r.rolling(n, min_periods=n - 3).std(); return M.previo((s / s.shift(1) - 1).to_numpy())
def vol_sale(M, x=0.1): c = _cambio_vol(M); return res(c <= -x, c < 0, np.ones(len(c)))
def vol_entra(M, x=0.1): c = _cambio_vol(M); return res(c >= x, c > 0, -np.ones(len(c)))
def cruce_lento(M, n=100):
    p = pd.Series(np.nan_to_num(retorno(M))).cumsum(); g = np.sign(p - p.rolling(n).mean()); return res(M.previo((g != g.shift(1)) & g.shift(1).notna()) == 1, np.isfinite(M.previo(g)), np.nan_to_num(M.previo(g)))
def _cinco(M, k=5):
    c = cierre(M); d = np.where(M.contigua & ~M.empalme, c - antes(M, c), np.nan); return M.previo(pd.Series(d).rolling(k, min_periods=k - 1).sum().to_numpy()) / S.ancho_sesion(M)
def hipotecas(M, x=2.0): d = _cinco(M); return res(np.abs(d) >= x, np.abs(d) > 0, np.sign(d))
def productor(M, x=2.0): d = _cinco(M); return res(d >= x, d > 0, -np.ones(len(d)))
def sin_china(M):
    t = [dt.datetime.strptime(str(s), "%Y%m%d").date() for s in M.ses]; F1 = {dt.datetime.strptime(str(a), "%Y%m%d").date() + dt.timedelta(days=k) for a in ANIO_CHINO for k in range(7)}
    return res([x in F1 or (x.month == 10 and x.day <= 7) for x in t], np.ones(len(t), bool), -np.ones(len(t)))
def repatria(M, k=5):
    b = S._posicion_en_el_mes(M)[1]; me = M.ses // 100 % 100; return res((b <= k) & np.isin(me, (3, 9)), b <= k, np.ones(len(b)))


R = {"GIGANTE_DIA": (gigante_dia, 570, ("NQ", "ES"), "09:31", "15:55", .5), "GIGANTE_VISPERA": (gigante_vispera, M0, ("NQ", "ES"), "18:05", "15:55", 1.), "VOL_SALE": (vol_sale, M0, IND, "09:31", "15:55", .5), "VOL_ENTRA": (vol_entra, M0, IND, "09:31", "15:55", .5),
     "CRUCE_LENTO": (cruce_lento, M0, ("NQ", "ES", "YM", "RTY", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J"), "18:05", "15:55", 1.), "COBERTURA_HIPOTECAS": (hipotecas, M0, ("ZN", "ZB"), "08:05", "14:55", .5),
     "COBERTURA_PRODUCTOR": (productor, M0, ("CL", "NG"), "09:05", "14:25", .5), "METAL_SIN_CHINA": (sin_china, M0, ("GC", "SI", "HG"), "18:05", "03:00", .5), "YEN_REPATRIA": (repatria, M0, ("6J",), "18:05", "02:00", .5)}


def ficha(k, **c):
    f, d, ms, a, b, s = R[k]; S.SENALES[k] = S.Senal(f, ms, d, "obligados_tercera_20261227"); return dict(id=k, senal=k, mercados=list(ms), ventana=[a, b], unidad="sesion20", stop_atr=s, costo="hora") | c


def _costo(sym):
    """Spread medido por hora donde existe; si no, el fijo."""
    try: F.costo_puntos(F.MICRO.get(sym, sym), "base", 600, 900); return "hora"
    except ValueError: return "fijo"


def _mercado(sym):
    M = S.cargar_con_pasado(sym, ("DESC",)); out = []
    for k in R:
        if sym in R[k][2]: out.append(F.operar(M, ficha(k, costo=_costo(sym))).assign(regla=k))
    return pd.concat(out)


def fila(o, k):
    """Todo en ATR por operación; t por día (promedio de los mercados que operan ese día)."""
    e, c = o[o.clase == "EVENTO"], o[o.clase == "NADA"]; w = lambda q, x: (q[x] * q.riesgo_u); t = lambda x: float(x.mean() / x.std(ddof=1) * len(x) ** .5) if len(x) > 2 else np.nan; y = e.fecha // 10000; b = w(e, "bruto"); d = b.groupby(e.fecha).mean(); n = w(e, "R"); dn = n.groupby(e.fecha).mean(); p = (y % 2 == 0)
    return dict(regla=k, ops=len(e), dias=e.fecha.nunique(), dias_mes=e.fecha.nunique() / max(1, (o.fecha // 100).nunique()), bruto=b.mean(), t_bruto=t(d), costo=w(e, "costo").mean(), neto=n.mean(), t_neto=t(dn), bruto_par=b[p].mean(), bruto_impar=b[~p].mean(), sobre_costo_par=b[p].mean() / w(e, "costo")[p].mean(), control=w(c, "bruto").mean(), control_par=w(c, "bruto")[c.fecha // 10000 % 2 == 0].mean(), neto_2020=n[y >= 2020].mean(), dias_2020=e.fecha[y >= 2020].nunique())


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: O = pd.concat(ex.map(_mercado, sorted({m for v in R.values() for m in v[2]})), ignore_index=True)
    O["riesgo_u"] = O.regla.map({k: v[5] for k, v in R.items()}); T = pd.DataFrame([fila(O[O.regla == k], k) for k in R])
    sys.path.insert(0, str(DIR.parent / "orb_ejecucion_cuenta_20261227")); import ticks_orb as TO
    o = TO.operaciones(); s = np.unique(S.cargar_con_pasado("NQ", ("DESC",)).ses); sig = {int(s[i + 1]) for i in np.flatnonzero(np.isin(s, list(BAL))) if i + 1 < len(s)}
    o = o.drop_duplicates(["fecha", "m_ent"]).assign(clase=lambda q: np.where(q.fecha.isin(sig), "EVENTO", "NADA"), riesgo_u=.4); o["regla"] = "GIGANTE_RUPTURA"; T = pd.concat([T, pd.DataFrame([fila(o, "GIGANTE_RUPTURA"), fila(o[o.fecha >= 20180101], "GIGANTE_RUPTURA desde 2018")])], ignore_index=True)
    T.round(4).to_csv(DIR / "TABLA.csv", index=False, lineterminator="\n"); print(T.round(3).to_string())
    if len(sys.argv) > 1: pd.concat([O, o]).drop(columns="stop").to_parquet(sys.argv[1])
