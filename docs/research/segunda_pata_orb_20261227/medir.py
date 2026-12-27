"""Cada regla del catálogo que cierra en el día, sumada con un contrato chico a la cuenta Lucid Flex 50K con un micro de ORB_NQ. Uso: medir.py → PATAS.csv, CUENTA.csv, DIAS.csv.gz (lo usa `verificar.py`; no se versiona).
No abre REP ni HOLDOUT: días DESC desde 2020; de los otros tramos sólo se usan las medias por pata ya publicadas en `canasta_total_rep_holdout_20261226/RESULTADO.md`.

K68: excluye — `edgelab.sdk.fichas` no opera la sesión del cambio de contrato ni la siguiente."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "orb_ejecucion_cuenta_20261227"), str(DIR.parent / "canon_props_intradia_20261225")]
import cuenta as CU  # noqa: E402
import rotacion as RT  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import estrategias as E, fichas as F, senales as S  # noqa: E402

PLAN = RT.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2); N, H, BL, DESDE = 4000, 252, 10, 20200101
UNO = {"RUPTURA_PREVIA": "NQ", "TERCER_VIERNES": "NQ", "METALES_02": "GC", "METALES_03": "GC", "SIGUE_FED": "GC", "ORO_MADRUGADA": "GC", "ENERGIA_AL_REVES": "CL", "BCE_SIGUE": "6E"}; CHICO = {"ES": "MES", "NQ": "MNQ", "GC": "MGC", "CL": "MCL", "6E": "6E"}
FUERA = ("ORB_NQ", "YEN_PAGO")


def publicado() -> pd.DataFrame:
    """Neto por pata en DESC y en REP y HOLDOUT juntos, tal como se publicó."""
    f = []
    for l in (DIR.parent / "canasta_total_rep_holdout_20261226/RESULTADO.md").read_text(encoding="utf-8").split("## Por pata")[1].split("## Correl")[0].splitlines():
        c = [x.strip().replace("−", "-").replace(",", ".") for x in l.split("|")[1:-1]]
        if len(c) == 8 and re.fullmatch(r"[A-Z0-9_]+", c[0]): f.append((c[0], float(c[2]), float(c[4])))
    return pd.DataFrame(f, columns=["id", "desc", "fuera"]).set_index("id").assign(conserva=lambda d: d.fuera / d.desc)


def patas(dias: np.ndarray) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    C = {k: e for k, e in E.catalogo().items() if k not in FUERA and not e["ficha"].get("salida_dias")}; ms = sorted({m for e in C.values() for m in e["ficha"]["mercados"]}); pub = publicado(); med = pub.drop("ORB_NQ").conserva.median(); R = {k: [] for k in C}
    for m in ms:
        M = S.cargar_con_pasado(m, ("DESC",))
        for k, e in C.items():
            if m not in e["ficha"]["mercados"]: continue
            f = dict(e["ficha"]); f["contrato"] = {"CL": "MCL", "SI": "SIL", "HG": "MHG"}; o = F.operar(M, f, detalle=True); o = o[(o.clase == "EVENTO") & (o.fecha >= e.get("desde", 0))]; R[k].append(o.assign(id=k))
        del M
    P, T = {}, []
    for k, L in R.items():
        o = pd.concat(L); assert all(a5_bloque(int(x)) == "DESC" for x in o.fecha.unique()); m = UNO.get(k, "ES"); q = o[(o.mercado == m) & (o.fecha >= DESDE)].copy(); ref = o[o.mercado == m].sort_values("fecha").p_ent.iloc[-1]; pt = costos.tick_value_usd(CHICO[m]) / costos.tick_size(CHICO[m])
        q["usd"] = q.riesgo_pts / q.p_ent * ref * pt; q["p"] = q.R * q.usd; q["lo"] = np.minimum(-(q.mae + q.costo) * q.usd, np.minimum(q.p, 0)); d = q.groupby("fecha").agg(p=("p", "sum"), lo=("lo", "sum"), n=("p", "size"), usd=("usd", "mean")).reindex(dias)
        con = float(pub.conserva.get(k, np.nan)); r = float(o.R.mean()); u = float(q.usd.mean()); P[k] = d; T.append(dict(id=k, contrato=CHICO[m], leida=np.isfinite(con), ops=len(q), ops_mes=len(q) / len(dias) * 21, neto_R=r, neto_R_2020=q.R.mean(), conserva=con if np.isfinite(con) else med, riesgo_usd=u, usd_op_desc=r * u, usd_op=r * u * (con if np.isfinite(con) else med), peor_dia=d.p.min(), peor_momento=d.lo.min()))
    return P, pd.DataFrame(T).set_index("id")


def correr(p, lo, J, micros=1):
    """Una cuenta; p y lo ya vienen con todos los contratos sumados."""
    R = RT.rotar(J, np.stack([p, p]) * micros, np.stack([np.minimum(np.minimum(lo, p), 0)] * 2) * micros, np.stack([PLAN]), np.zeros(1, np.int64), np.ones(1), np.ones(1), 500.0, 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0); return R


def main() -> None:
    d, _ = CU.dias(); d = d[d.index >= DESDE]; dias = d.index.to_numpy(); op = d.R.notna().to_numpy(); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); P, T = patas(dias)
    X = pd.DataFrame({k: v.p for k, v in P.items()}, index=dias).assign(ORB_NQ=np.where(op, base, np.nan)); X.to_csv(DIR / "DIAS.csv.gz", compression={"method": "gzip", "mtime": 0}); Z = X.fillna(0.0); mal = Z.ORB_NQ <= Z.ORB_NQ[op].quantile(.2)
    T["corr_orb"] = Z.corr().ORB_NQ; T["dias_juntas"] = (X.notna().T & op).T.sum(); T["usd_en_los_dias_malos_de_orb"] = Z[mal].mean()
    g = np.random.default_rng(5); n = len(dias); J = ((g.integers(0, n, (N, H // BL + 1))[:, :, None] + np.arange(BL)) % n).reshape(N, -1)[:, :H]; out = []
    for niv in (.092, .137, .021):
        c0 = np.where(op, base[op].mean() * (1 - niv / media) + 2.0 * d.ops, 0.0); p0 = base - c0; l0 = (d.lo * d.usd).to_numpy() - c0; b = correr(p0, l0, J)
        def fila(pata, nivel, R, usd):
            x, y = R[:, 1], b[:, 1]; e = (x - y); out.append(dict(orb=niv, pata=pata, nivel=nivel, usd_op=usd, neto12=x.mean(), mediana12=np.median(x), pierde=(x < 0).mean(), cobra=(R[:, 7] >= 0).mean(), quemadas=R[:, 4].mean(), suma=e.mean(), error=e.std() / N ** .5, baja_perder=(y < 0).mean() - (x < 0).mean()))
        fila("sola", "", b, np.nan); fila("ORB con 2 micros", "", correr(p0, l0, J, 2), np.nan)
        for k, v in P.items():
            q = v.p.notna().to_numpy(); m = v.p[q].mean(); k1 = v.n[q].mean()
            for nom, fr in (("DESC", 1 / T.conserva[k]), ("conservado", 1.0), ("mitad", .5 if T.usd_op[k] > 0 else 1.5), ("cero", 0.0)):
                t = T.usd_op_desc[k] if nom == "DESC" else T.usd_op[k] * fr; s = np.where(q, t * k1 - m, 0.0); fila(k, nom, correr(p0 + v.p.fillna(0.0).to_numpy() + s, np.minimum(l0, 0) + v.lo.fillna(0.0).to_numpy() + s, J), t)
    T.round(4).to_csv(DIR / "PATAS.csv", lineterminator="\n"); C = pd.DataFrame(out); C.round(3).to_csv(DIR / "CUENTA.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 250); print(T.round(3).to_string())
    for niv in (.092, .137, .021): print(niv); print(C[C.orb == niv].drop(columns="orb").round(2).sort_values("suma").to_string() if niv == .092 else C[(C.orb == niv) & C.nivel.isin(["", "conservado"])].round(2).sort_values("suma").to_string())


if __name__ == "__main__": main()
