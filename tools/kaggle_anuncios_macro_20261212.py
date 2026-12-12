#!/usr/bin/env python3
"""Arma el script de Kaggle de ANUNCIOS-MACRO (pre-registro docs/research/anuncios_macro_20261212/PREREGISTRO.md).

    python tools/kaggle_anuncios_macro_20261212.py > /tmp/anun_kaggle.py

Lee sólo meses DESC de A5 de ES y RTY (canasta) y de ZN y ZB (dato de la pregunta 2), con el filtro y el lector del mapa de potencia
(script_kaggle_enviado.py). Los días de anuncio salen de edgelab/research/eventos_datos.py y van embebidos como fechas. Sin internet.
Imprime el resultado entre RES_INICIO y RES_FIN.
K68: excluye — descarta el retorno de toda sesión con empalme sospechoso que detecta `roll_nt8` (`sesiones_con_roll` del mapa de potencia, criterio de PR 205): ningún salto de roll entra en un retorno.
"""
import re, sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MAPA = ROOT / "docs/research/generador_ronda2_20261211/script_kaggle_enviado.py"
sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402
from edgelab.research.eventos_datos import EVENTOS  # noqa: E402

MERCADOS = ("ES", "RTY", "ZN", "ZB")
PRE = "docs/research/anuncios_macro_20261212/PREREGISTRO.md"
TIPOS = {"CPI": "CPI", "PPI": "PPI", "NFP_EMPLOYMENT_SITUATION": "EMPLEO"}
AMPLIO = ("ISM_MANUFACTURING_PMI", "ISM_SERVICES_PMI", "RETAIL_SALES", "PCE_PERSONAL_INCOME_OUTLAYS", "GDP_RELEASE", "GDP_ADVANCE",
          "GDP_SECOND", "GDP_THIRD")


def dias_evento() -> dict:
    """Fechas de Nueva York (AAAAMMDD) por tipo; FOMC = días de decisión."""
    ev = pd.DataFrame(EVENTOS, columns=["t", "e", "i"])
    d = pd.to_datetime(ev.t, unit="s", utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y%m%d").astype(int)
    out = {v: sorted(set(d[ev.e == k].tolist())) for k, v in TIPOS.items()}
    out["AMPLIO"] = sorted(set(d[ev.e.isin(AMPLIO)].tolist()))
    out["FOMC"] = sorted(set(d[ev.e == "FOMC_DECISION"].tolist()))
    return out


def comprimir(dias: dict) -> dict:
    """Fechas hasta 2025-12-31 (después no hay meses DESC) como días desde 2008-01-01 en base 36, 3 caracteres cada una: achica el
    texto que se envía a Kaggle. `expandir` en el script las vuelve a fechas."""
    import datetime as dt
    o = dt.date(2008, 1, 1); b36 = "0123456789abcdefghijklmnopqrstuvwxyz"
    def cod(f):
        n = (dt.date(f // 10000, f // 100 % 100, f % 100) - o).days
        return b36[n // 1296] + b36[n // 36 % 36] + b36[n % 36]
    return {k: "".join(cod(f) for f in v if 20080101 <= f <= 20251231) for k, v in dias.items()}


def huella(cod: dict) -> str:
    import hashlib
    return hashlib.md5("|".join(k + ":" + cod[k] for k in sorted(cod)).encode()).hexdigest()


CUERPO = r'''
import hashlib
assert hashlib.md5("|".join(k + ":" + DIAS_COD[k] for k in sorted(DIAS_COD)).encode()).hexdigest() == HUELLA, "fechas copiadas con error"
def expandir(x):
    o = dt.date(2008, 1, 1)
    return [int((o + dt.timedelta(days=int(x[i:i + 3], 36))).strftime("%Y%m%d")) for i in range(0, len(x), 3)]
DIAS = {k: expandir(v) for k, v in DIAS_COD.items()}
CANASTA = ("ES", "RTY")
BONOS = ("ZN", "ZB")
FOMC = set(DIAS["FOMC"])
TIPO = {t: set(DIAS[t]) - FOMC for t in ("CPI", "PPI", "EMPLEO")}
EVENTO = set().union(*TIPO.values())
AMPLIO = (set(DIAS["AMPLIO"]) | EVENTO) - FOMC

def boot_p(m, reps=10000, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m)
    b = rng.choice(m - m.mean(), size=(reps, n)).mean(1)
    return float((b >= m.mean()).mean())

def sharpe_ic90(m, reps=5000, bloque=3, semilla=SEMILLA):
    """Sharpe anual y su IC 90 % por bootstrap estacionario de meses (bloque medio 3), como pide LECTURA-A1."""
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m); sh = []
    for _ in range(reps):
        idx = []; i = rng.integers(n)
        while len(idx) < n:
            idx.append(i); i = rng.integers(n) if rng.random() < 1 / bloque else (i + 1) % n
        x = m[idx]; sh.append(x.mean() / x.std(ddof=1) * sqrt(12))
    return float(m.mean() / m.std(ddof=1) * sqrt(12)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]


def main():
    desc = sesiones_desc(); prev = siguiente_desc(desc)
    meses_desc = sorted(set(d // 100 for d in desc))
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True); base = os.path.dirname(arch[0])
    mk = {}
    for s in CANASTA + BONOS:
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        f = fecha_operativa(M.index); c = pd.Series(M["c"].to_numpy(), index=f).groupby(level=0).last()
        roll = sesiones_con_roll(M, s); del M
        r = {}; pa_ = {}
        for b, x in c.items():
            a = prev.get(b)
            if a is None or a not in c.index or b in roll or a in roll: continue
            r[b] = x / c[a] - 1.0; pa_[b] = a
        r = pd.Series(r).sort_index(); vol = r.rolling(20, min_periods=15).std().shift(1)
        ok = vol.notna()
        mk[s] = dict(r=r[ok], vol=vol[ok], z=(r / vol)[ok], precio=c.reindex(r.index)[ok], previa=pd.Series(pa_).reindex(r.index)[ok])
    def pos(s, dias, corrimiento=0):
        """1 en la sesión b si la sesión que está `corrimiento` sesiones válidas después de b (negativo: antes) es día de evento."""
        idx = list(mk[s]["z"].index); n = len(idx); p = np.zeros(n)
        for i, b in enumerate(idx):
            j = i + corrimiento
            if 0 <= j < n and idx[j] in dias: p[i] = 1.0
        return pd.Series(p, index=idx)
    def neto(s, p, esc="base"):
        d = mk[s]; t = COSTO_RT[s][esc] / 2.0
        cambio = p.diff().abs().fillna(p.abs())
        cont = pd.Series([d["previa"][b] == a for a, b in zip([None] + list(p.index[:-1]), p.index)], index=p.index)
        cambio = cambio.where(cont, p.abs() + p.shift(1).abs().fillna(0.0))
        return p * d["z"] - cambio * (t / d["precio"]) / d["vol"]
    def canasta(ys):
        return pd.concat([ys[s] for s in CANASTA], axis=1).mean(axis=1, skipna=True).dropna()
    def mensual(y):
        m = y.groupby((y.index // 100).astype(int)).sum()
        return m.reindex(meses_desc).fillna(0.0)          # un mes DESC sin evento vale 0
    def serie(dias, esc="base", corrimiento=0):
        return mensual(canasta({s: neto(s, pos(s, dias, corrimiento), esc) for s in CANASTA}))
    out = dict(mercados={s: dict(dias=int(len(mk[s]["r"])), primera=int(mk[s]["r"].index.min()), ultima=int(mk[s]["r"].index.max()))
                         for s in CANASTA + BONOS}, meses_desc=len(meses_desc))
    m = serie(EVENTO); sh, ic = sharpe_ic90(m.to_numpy()); P = {s: pos(s, EVENTO) for s in CANASTA + BONOS}
    p1 = dict(meses=int(len(m)), r_mes=float(m.mean()), sd_mes=float(m.std(ddof=1)), t=float(m.mean() / (m.std(ddof=1) / sqrt(len(m)))),
              p_boot=boot_p(m.to_numpy()), meses_pos=float((m > 0).mean()), r_mes_adverso=float(serie(EVENTO, "adverso").mean()),
              sharpe_anual=sh, ic90_sharpe=ic, mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * m.std(ddof=1) / sqrt(len(m))),
              eventos_por_mercado={s: int(P[s].sum()) for s in CANASTA}, eventos_mes=float(P["ES"].sum() / len(meses_desc)),
              bruto_por_evento={s: float((P[s] * mk[s]["z"])[P[s] != 0].mean()) for s in CANASTA},
              costo_por_evento_base={s: float((COSTO_RT[s]["base"] / mk[s]["precio"] / mk[s]["vol"]).median()) for s in CANASTA},
              por_mercado={s: float(mensual(neto(s, P[s])).mean()) for s in CANASTA})
    p1["pasa_p005"] = bool(p1["p_boot"] < 0.05 and p1["r_mes"] > 0)
    out["pregunta1"] = p1
    # Pregunta 2 (no mata)
    frac = {s: float(P[s].mean()) for s in CANASTA}
    larga = mensual(canasta({s: frac[s] * mk[s]["z"] for s in CANASTA}))
    rng = np.random.default_rng(SEMILLA); sims = []
    for _ in range(300):
        ys = {}
        for s in CANASTA:
            idx = mk[s]["z"].index; sin = np.array([b not in AMPLIO for b in idx]); pp = np.zeros(len(idx))
            for mes in sorted(set(idx // 100)):
                k = int(P[s][(idx // 100) == mes].sum())
                cand = np.where(((idx // 100) == mes) & sin)[0]
                if k and len(cand): pp[rng.choice(cand, size=min(k, len(cand)), replace=False)] = 1.0
            ys[s] = neto(s, pd.Series(pp, index=idx))
        sims.append(float(mensual(canasta(ys)).mean()))
    p2 = dict(largo_siempre_misma_fraccion_r_mes=float(larga.mean()), fraccion_dias=frac,
              dia_antes_r_mes=float(serie(EVENTO, corrimiento=1).mean()), dia_despues_r_mes=float(serie(EVENTO, corrimiento=-1).mean()),
              dias_al_azar_media=float(np.mean(sims)), dias_al_azar_p=float((np.array(sims) >= p1["r_mes"]).mean()),
              amplio_r_mes=float(serie(AMPLIO).mean()), amplio_eventos_mes=float(pos("ES", AMPLIO).sum() / len(meses_desc)),
              por_tipo={t: dict(r_mes=float(serie(TIPO[t]).mean()),
                                bruto_por_evento=float(np.mean([float((pos(s, TIPO[t]) * mk[s]["z"])[pos(s, TIPO[t]) != 0].mean()) for s in CANASTA])))
                        for t in TIPO},
              bonos_bruto_por_evento={s: float((P[s] * mk[s]["z"])[P[s] != 0].mean()) for s in BONOS},
              bonos_bruto_dias_sin_anuncio={s: float(mk[s]["z"][[b not in AMPLIO for b in mk[s]["z"].index]].mean()) for s in BONOS},
              bonos_costo_por_evento_base={s: float((COSTO_RT[s]["base"] / mk[s]["precio"] / mk[s]["vol"]).median()) for s in BONOS},
              acciones_bruto_dias_sin_anuncio={s: float(mk[s]["z"][[b not in AMPLIO for b in mk[s]["z"].index]].mean()) for s in CANASTA})
    out["pregunta2"] = p2
    print("RES_INICIO"); print(json.dumps(out, indent=1)); print("RES_FIN")

main()
'''


def main():
    src = MAPA.read_text(encoding="utf-8")
    head = src[:src.index("def z_diario")]
    head = re.sub(r"\A(#.*\n)+", "", head)
    cod = comprimir(dias_evento())
    with costos.estimados_permitidos(PRE):
        rt = {s: {"base": round(costos.friccion_rt_puntos(s), 8), "adverso": round(costos.friccion_rt_puntos(s, "adverso"), 8)} for s in MERCADOS}
    sys.stdout.write("# EdgeLab ANUNCIOS-MACRO (pre-registro docs/research/anuncios_macro_20261212/PREREGISTRO.md). Solo meses DESC.\n"
                     "# Generado por tools/kaggle_anuncios_macro_20261212.py; no editar a mano.\n"
                     + head + f"COSTO_RT = {rt!r}   # edgelab/costos.py, fricción ida y vuelta en puntos (ZN y ZB estimados, K33)\n"
                     + f"DIAS_COD = {cod!r}   # edgelab/research/eventos_datos.py, fechas de Nueva York codificadas\n"
                     + f"HUELLA = {huella(cod)!r}   # md5 de las fechas: si el texto pegado en Kaggle se copió mal, el script se detiene\n" + CUERPO)


if __name__ == "__main__":
    main()
