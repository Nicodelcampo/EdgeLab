"""Arma el kernel privado que extrae, de los ticks de diez mercados, las lecturas por minuto y las puntas reales. Junta los módulos del repo tal cual. Uso: armar_kernel.py <salida.py>
K68: delega en `edgelab.sdk.ticks`, que saca la sesión de roll y la siguiente."""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]; SYM = "NQ ES YM RTY GC 6E 6J 6B ZB MBT".split()
CAJA = dict(NQ=8, ES=2, YM=5, RTY=4, GC=5, MBT=2, ZB=1, **{"6E": 1, "6J": 1, "6B": 1}); BARRE = dict(NQ=3, ES=2, YM=3, RTY=3, GC=3, MBT=2, ZB=1, **{"6E": 1, "6J": 1, "6B": 1})
CUERPO = '''
import multiprocessing as mp, traceback
def precios(X):
    """Primera operación y puntas del minuto (lo que se paga al entrar), extremos y volumen."""
    t = X["t"]; b, a = pd.Series(X["b"]).ffill().to_numpy(), pd.Series(X["a"]).ffill().to_numpy(); t0 = pd.Timestamp(t[len(t) // 2], unit="ns", tz="UTC").tz_convert("America/New_York"); t0 = ((t0 + pd.Timedelta("6h")).normalize() - pd.Timedelta("6h")).value
    mi = np.clip((t - t0) // 60_000_000_000, 0, N - 1); i = np.searchsorted(mi, np.arange(N + 1)); h = i[1:] > i[:-1]; f, u = np.minimum(i[:-1], len(t) - 1), np.maximum(i[1:] - 1, 0); s = i[:-1][h]; q = lambda x: np.where(h, x, np.nan).astype(np.float32); H, L = np.full(N, np.nan), np.full(N, np.nan); H[h], L[h] = np.maximum.reduceat(X["p"], s), np.minimum.reduceat(X["p"], s)
    return np.stack([q(X["p"][f]), q(b[f]), q(a[f]), H.astype(np.float32), L.astype(np.float32), q(X["p"][u]), q(np.r_[0, np.cumsum(X["v"])][i[1:]] - np.r_[0, np.cumsum(X["v"])][i[:-1]])])
def uno(m):
    try:
        L, P, S, C, g = [], [], [], [], 10.
        for s, X, c in leer(m, carpeta=CARPETA):
            nom, F, sig = sesion(X, CAJA[m], max(g, 2), BARRE[m]); g = sig; L.append(F); P.append(precios(X)); S.append(s); C.append(c)
        np.savez_compressed(f"/kaggle/working/{m}.npz", ses=S, nombres=nom, X=np.stack(L)[:, :, INI:], P=np.stack(P)); return m, dict(sesiones=len(S), **pd.DataFrame(C).sum().astype(int).to_dict())
    except Exception: return m, traceback.format_exc()[-1500:]
if __name__ == "__main__":
    CARPETA = next(Path("/kaggle/input").rglob("NQ_ticks.parquet")).parent
    uno_ = uno("MBT"); print(uno_, flush=True)
    with mp.Pool(4) as p: r = dict(p.imap_unordered(uno, [m for m in SYM if m != "MBT"], 1))
    r["MBT"] = uno_[1]; Path("/kaggle/working/INFORME.json").write_text(json.dumps(r, indent=1, default=str)); print(json.dumps(r, indent=1, default=str))
'''


def sin(txt, *fuera): return "\n".join(x for x in txt.split("\n") if not any(x.startswith(f) for f in fuera))


if __name__ == "__main__":
    J = json.loads((R / "docs/data_catalog/RESOLVER.json").read_text()); J = {"instruments": {m: {"sessions": [{k: s[k] for k in ("date", "contract", "approved", "reason", "rows")} for s in J["instruments"][m]["sessions"]]} for m in SYM}}
    h = sin((R / "edgelab/holdout.py").read_text(), "from __future__"); t = sin((R / "edgelab/sdk/ticks.py").read_text(), "from __future__", "from edgelab", "RAIZ =").replace('resolver or json.loads((RAIZ / "docs/data_catalog/RESOLVER.json").read_text(encoding="utf-8"))', "resolver or RESOLVER").replace('(carpeta or RAIZ / "data" / "ticks_crudos")', "carpeta"); r = sin((R / "docs/research/mejoras_con_flujo_20261226/rasgos_tick.py").read_text().split('if __name__ == "__main__"')[0], "from edgelab", "CAJA =").replace("(cache=True)", "")
    assert "RAIZ" not in t
    Path(sys.argv[1]).write_text("from __future__ import annotations\nimport json\nfrom pathlib import Path\n" + h + f"\nRESOLVER = json.loads({json.dumps(json.dumps(J, separators=(',', ':')))})\n" + t + "\n" + r + f"\nSYM, CAJA, BARRE = {SYM!r}, {CAJA!r}, {BARRE!r}\n" + CUERPO)
