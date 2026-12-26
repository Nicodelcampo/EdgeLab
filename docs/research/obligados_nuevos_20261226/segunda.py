"""Segunda tanda de IDEAS.md. Uso: segunda.py MATRICES"""
# K68: ajusta — usa las matrices de base.py, sin escalones de contrato ni sesiones de empalme.
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import reglas as G
from reglas import B, m, H, HS, en, armar, pos_mes
FE = {k: {pd.Timestamp(str(x)) for x in v} for k, v in json.loads(Path(__file__).with_name("FECHAS.json").read_text()).items()}


def desmentido(M, x=0.1, y=0.1, sal="14:25", stop=0.5):
    a = M.ayer((M.p(1005) - M.p(989)) / M.u); o = (M.p(636) - M.p(629)) / M.u; w = M.fecha.dayofweek == 2; lun = np.array([(f - pd.Timedelta(days=2)) in HS for f in M.fecha]); q = w & lun & (np.abs(a) >= x) & (np.abs(o) >= y)
    return armar(M, q & (a * o < 0), q & (a * o > 0), np.sign(o), 637, m(sal), stop)
def bce(M, x=0.25, sal="15:55", ent=571): d = (M.p(ent - 1) - M.p(m("07:40"))) / M.u; v = en(M, FE["BCE"]); q = np.abs(d) >= x; return armar(M, v & q, ~v & q, np.sign(d), ent, m(sal), 0.5)
def japon(M, x=0.3, sal="11:00"): d = (M.p(90) - M.p(m("18:06"))) / M.u; v = en(M, FE["BOJ"]); q = np.abs(d) >= x; return armar(M, v & q, ~v & q, np.sign(d), 91, m(sal), 0.5)
def balance(M, x=0.1, ent="18:05", sal="10:00"):
    d = M.ayer((M.p(1015) - M.p(959)) / M.u); v = M.ayer(en(M, FE["BALANCES"]).astype(float)) == 1; q = np.abs(d) >= x; return armar(M, v & q, ~v & q, np.sign(d), m(ent), m(sal), 0.5)
def entrega(M, k=3):
    r = pos_mes(M); s = M.fecha.month % 12 + 1; L = (2, 4, 6, 8, 12) if M.sym == "GC" else (3, 5, 7, 9, 12); v = np.isin(s, L); return armar(M, v & (r <= k), ~v & (r <= k), -1, m("08:25"), m("13:25"), 0.5)


R2 = dict(API_DESMENTIDO=(desmentido, ("CL",)), BCE_SIGUE=(bce, ("6E", "6B")), JAPON_SIGUE=(japon, ("6J", "NKD")), BALANCE_GRANDE=(balance, ("NQ", "ES")), AVISO_ENTREGA=(entrega, B.METALES))
if __name__ == "__main__":
    D = Path(sys.argv[1]); MM = {s: B.Mkt(s, D) for s in {s for _, L in R2.values() for s in L}}; A = {n: pd.concat([f(MM[s]) for s in L]) for n, (f, L) in R2.items()}; pd.to_pickle(A, D.parent / "w/obligados2.pkl")
    F = [dict(regla=n, **B.medir(T[(T.fecha // 10000) % 2 == 0])) for n, T in A.items()]; print("AÑOS PARES"); print(B.tabla([{k: r.get(k) for k in ("regla", "n", "mes", "bruto", "t_b", "costo", "ctrl", "t_dif")} for r in F]))
    pasan = [r["regla"] for r in F if r["n"] >= 20 and r["bruto"] > r["costo"] and r["bruto"] > r["ctrl"]]; print("PASAN", pasan)
    print("TODO DESC"); print(B.tabla([dict(regla=n, **B.medir(T)) for n, T in A.items()]))
