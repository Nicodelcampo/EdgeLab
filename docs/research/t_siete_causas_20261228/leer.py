"""T con siete causas o más de diez: ¿esos días rinden más que el resto? Lectura única y conjunta de REP y HOLDOUT desde 2018. Uso: leer.py ensayo CARPETA_LOCAL (sólo DESC) | leer.py chances CARPETA_LOCAL (sólo DESC) | leer.py leer CARPETA_LOCAL (una vez).

Unidad: la operación, en rangos medios de 20 días y neta. K68: excluye — la sesión de un empalme y la siguiente (`operaciones.limpiar`). Las operaciones quedan sólo en la carpeta local: el módulo es de un producto con licencia. Nada desde el 2026-10-01."""
from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "mejorar_todas_20261227"), str(DIR.parent / "combinaciones_intradia_20261227")]
from medir import NUEVAS, causas, nuevas  # noqa: E402
from operaciones import ny, velas  # noqa: E402
from puntaje import INDICES, SEG, condiciones, panel, reloj, t_dia  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import en_cuenta as E, regla_fija as RF, senales as S  # noqa: E402

FAMILIA, CID, NUEVOS = "T_SIETE_CAUSAS", "T_SIETE_CAUSAS::rep_holdout_a5_20261228", ("REP", "HOLDOUT")


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def operaciones(bl: tuple[str, ...], M: S.Mercado) -> pd.DataFrame:
    """Las operaciones del módulo en `bl`. El motor corre sobre toda la serie anterior al sellado; las de otros bloques se descartan sin mirarlas."""
    from edgelab.research.fundedsyncstack import build_multi_series, correr_modulo, load_m1_data
    m = velas("NQ", plan()["motor_desde"]); r = pd.DataFrame({"ts_ns": m.index.astype("datetime64[ns]").asi8, **{c: m[c].to_numpy() for c in ("open", "high", "low", "close", "volume")}})
    d = correr_modulo("T", build_multi_series(load_m1_data(r, tz_input="UTC", allow_sellado=False), tz_input="UTC", allow_sellado=False), perfil="il_fabrica").reset_index(drop=True); o = pd.DataFrame(dict(t_in=ny(d.entry_time_utc), t_out=ny(d.exit_time_utc), lado=d.side, precio=d.entry_price, bruto=d.pnl_pts, mae=np.nan))
    e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; bien = set(M.ses[M.pedidas() & ~e].tolist()); ses = lambda t: (t + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int); o["fecha"], o["sale"] = ses(o.t_in), ses(o.t_out); return o[o.fecha.isin(bien) & o.sale.isin(bien)].reset_index(drop=True)


def cargar(bl: tuple[str, ...]) -> pd.DataFrame:
    with ThreadPoolExecutor(2) as ex: MM = dict(zip(INDICES, ex.map(lambda s: S.cargar_con_pasado(s, bl), INDICES)))
    M = MM["NQ"]; assert M.ses.max() < 20261001; P = {s: panel(m) for s, m in MM.items()}; o = reloj(operaciones(bl, M), M); x = causas(condiciones(o, "NQ", MM, P), M, P["NQ"], nuevas(M, P["NQ"])); L = SEG + NUEVAS; z = x[L]
    x["puntaje"] = z.mean(axis=1).where(z.notna().sum(axis=1) >= len(L) - 3) * len(L); hoy = P["NQ"]["C"][:, 960 - S.M0 - 1]; hoy = hoy[np.isfinite(hoy) & M.pedidas()][-1]; x["costoR"] *= hoy / plan()["precio_hoy"]; c = E.contrato("NQ"); x["adverso"] = x.R - x.costoR * costos.friccion_rt_usd(c, "adverso") / costos.friccion_rt_usd(c, "base")
    x["neto"], x["alto"], x["bloque"] = x.R - x.costoR, x.puntaje >= plan()["corte"], x.fecha.map(a5_bloque); assert set(x.bloque) <= set(bl) and x.puntaje.notna().all(); return x[x.fecha >= plan()["desde"]]


def meses(x: pd.DataFrame) -> np.ndarray:
    """Por mes: suma y cantidad de las de siete o más, y suma y cantidad del resto."""
    m, i = np.unique(x.fecha // 100, return_inverse=True); h = x.alto.to_numpy(float); n = x.neto.to_numpy(float); b = lambda w: np.bincount(i, w, len(m)); return np.stack([b(n * h), b(h), b(n * (1 - h)), b(1 - h)], 1)


def probar(A: np.ndarray, veces: int, g: np.random.Generator) -> tuple[float, float, float, float]:
    s = A.sum(0); m = s[0] / max(s[1], 1), s[2] / max(s[3], 1); B = A[g.integers(0, len(A), (veces, len(A)))].sum(1); a, r = B[:, 0] / np.maximum(B[:, 1], 1), B[:, 2] / np.maximum(B[:, 3], 1); return m[0], m[0] - m[1], float(((a <= 0).sum() + 1) / (veces + 1)), float(((a - r <= 0).sum() + 1) / (veces + 1))


def dictamen(neto: float, dif: float, p: float, p_dif: float) -> str:
    P = plan()
    if neto <= 0 or dif <= 0: return "EN_CONTRA"
    return "A_FAVOR" if p <= P["p_neto"] and p_dif <= P["p_diferencia"] else "NO_CONCLUYE"


def medir(x: pd.DataFrame) -> dict[str, Any]:
    neto, dif, p, pd_ = probar(meses(x), 5000, np.random.default_rng(11)); a, b = x[x.alto], x[~x.alto]; r = lambda v: round(float(v), 4)
    y = dict(ops=len(a), neto=r(neto), t=r(t_dia(a.neto, a.fecha)), p=r(p), adverso=r(a.adverso.mean()), resto_ops=len(b), resto=r(b.neto.mean()), diferencia=r(dif), p_diferencia=r(pd_), todas=r(x.neto.mean()), mediana=r(a.neto.median()), sin_5_mejores=r(a.neto.sort_values()[:-5].mean()), t_un_tamano=r(por_dia(x, 1)), t_doble=r(por_dia(x, 2))); q = dictamen(neto, dif, p, pd_); y["lectura"] = "NO_CONCLUYE" if q == "A_FAVOR" and y["adverso"] <= 0 else q; return y


def por_dia(x: pd.DataFrame, k: float) -> float: d = (x.neto * np.where(x.alto, k, 1.0)).groupby(x.fecha).sum(); return d.mean() / d.std() * len(d) ** .5


def chances(x: pd.DataFrame) -> dict[str, Any]:
    """Con meses de DESC remuestreados al largo de la lectura: cada desenlace si el efecto es el medido, si es la mitad y si las causas no sirven."""
    A = meses(x); s = A.sum(0); dif = s[0] / s[1] - s[2] / s[3]; todas = (s[0] + s[2]) / (s[1] + s[3]); q = s[1] / (s[1] + s[3]); g = np.random.default_rng(5); F: dict[str, Any] = {}
    for n, e in (("medido", 1.0), ("mitad", .5), ("las_causas_no_sirven", 0.0)):
        B = A.copy(); B[:, 0] += B[:, 1] * (todas + (1 - q) * dif * e - s[0] / s[1]); B[:, 2] += B[:, 3] * (todas - q * dif * e - s[2] / s[3]); v = [dictamen(*probar(B[g.integers(0, len(B), plan()["meses"])], 400, g)) for _ in range(1500)]; F[n] = {k: round(v.count(k) / len(v), 2) for k in ("A_FAVOR", "NO_CONCLUYE", "EN_CONTRA")}
    return F


def main(modo: str, local: Path) -> None:
    if modo in ("ensayo", "chances"):
        x = cargar(("DESC",)); y = medir(x); print(json.dumps(y)); viejo = pd.read_pickle(local / "MEJORAR.pkl"); viejo = viejo[(viejo.regla == "T") & (viejo.fecha >= plan()["desde"])]; print("igual a la exploración:", len(viejo) == len(x) and bool(np.allclose(viejo.R, x.R) and np.allclose(viejo.costoR, x.costoR) and (viejo.puntaje.to_numpy() == x.puntaje.to_numpy()).all()))
        if modo == "chances": print(json.dumps(chances(x)))
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = plan(); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([a * 10000 + m * 100 + 15 for a in range(2018, 2027) for m in range(1, 13) if a * 100 + m <= 202609], FAMILIA)
    x = cargar(("DESC", *NUEVOS)); f = lambda b: medir(x[x.bloque.isin(b)]); d = f(("DESC",)); assert d["ops"] == P["desc"]["ops"] and abs(d["neto"] - P["desc"]["neto"]) < 2e-4, d; R: dict[str, Any] = dict(DESC=d, NUEVOS=f(NUEVOS), REP=f(("REP",)), HOLDOUT=f(("HOLDOUT",))); n = x[x.bloque.isin(NUEVOS)]
    R["por_anio"] = {str(a): dict(ops=int(v.alto.sum()), alto=round(float(v.neto[v.alto].mean()), 4), resto=round(float(v.neto[~v.alto].mean()), 4)) for a, v in n.groupby(n.fecha // 10000)}; R["lord"] = L.resolver(FAMILIA, DIR.name, [("DIFERENCIA_POR_OPERACION", R["NUEVOS"]["p_diferencia"])]); n.to_pickle(local / "T_LECTURA.pkl")
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 2 else "", Path(sys.argv[-1]))
