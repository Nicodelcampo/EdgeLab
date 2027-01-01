"""¿Sirve en una cuenta prop, hoy? Lo que le faltaba a la exploración: cada regla se medía en R y contra su placebo, con el costo que tenía sobre el rango de su época.
Acá cada operación pasa a dólares de un contrato chico al precio de hoy, con el costo de hoy, y la regla corre en la cuenta de referencia (Lucid Flex 50K, un
contrato por mercado, 12 meses, bolsillo de 500 USD) suponiendo que le queda la parte del bruto que conservó su familia fuera de los datos que la eligieron (`config/conservacion.json`).

- `exigencia`: antes de medir, cuánto tiene que ganar una regla según cuántos días opera y cuánto se mueve. Si pide más de lo que logró la mejor regla del repo, no se corre.
- `juzgar`: después de medir, sola y sumada a un micro de ORB_NQ: SOLA, ACOMPAÑA o NO.
Sólo DESC. No confirma nada: ordena qué vale la pena seguir."""
# K68: excluye — sólo lee operaciones ya armadas por las fichas, que no operan la sesión del empalme ni la siguiente.
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.propfirm import rotacion as RT
from edgelab.research.por_contenido import recordar

ROOT = Path(__file__).resolve().parents[2]
CHICO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC", "SI": "SIL", "HG": "MHG", "CL": "MCL"}          # los demás, el contrato entero: no hay chico con costo leído
CAMINOS, DIAS, TRAMO = 2000, 252, 10
ORB_NETO_R = 0.092                  # neto por día operado de ORB_NQ en 2025-2026, todos los tramos (`orb_ejecucion_cuenta_20261227`); en DESC daba 0,160
SOLA_USD, AL_LADO_USD, TOPE = 400.0, 250.0, 10     # desvío por día al que se lleva la regla con contratos enteros: sola, y sumada a ORB_NQ (cada contrato chico es indivisible: si uno ya se mueve más, se opera uno)
PIERDE = 0.50                       # ORB_NQ con la mitad de su bruto pierde el 49 % de los años: se le pide lo mismo a cualquier otra
T_MINIMO = 2.0                      # una regla rara y movida mejora la cuenta aunque no gane nada (la cuenta corta la pérdida y paga la suerte): sin este piso pasaban reglas con t 0,7
TECHO = 2.0                         # Sharpe en DESC de la mejor regla intradía que después aguantó (ORB_NQ, 1,85 bruto)
REFERENCIA = ROOT / "docs" / "estrategias" / "ORB_NQ_DIAS.csv"


@lru_cache(maxsize=1)
def conservacion() -> dict[str, float]:
    """Parte de lo ganado en DESC que quedó afuera, por familia: cada una pesa por sus lecturas y se arrima al promedio de todas (`prior` lecturas imaginarias). «otra» es el promedio de las que tenían un motivo; «sin_motivo», lo medido en reglas armadas sin él."""
    import json
    c = json.loads((ROOT / "config" / "conservacion.json").read_text(encoding="utf-8")); d = pd.DataFrame(c["lecturas"]); g = d.groupby("familia")[["desc", "fuera"]].sum(); n = d.groupby("familia").size(); todo = d.fuera.sum() / d.desc.sum(); k = float(c["prior"])
    return {"sin_motivo": float(c["sin_motivo"]["queda"]), "otra": float(todo), **{f: float((n[f] * g.fuera[f] / g.desc[f] + k * todo) / (n[f] + k)) for f in g.index}}


def familia(f: dict[str, Any]) -> str:
    """La familia de razón de una ficha, por su señal o las que junta; si junta varias, la que menos conservó. Fuera de esas familias hace falta el campo `motivo` (quién está obligado a operar): sin él se descuenta como lo que es, una combinación sin razón. Seguir una ruptura cuenta como ruptura sólo si la elige el disparador de dos lados."""
    import json
    s = json.loads((ROOT / "config" / "conservacion.json").read_text(encoding="utf-8"))["senales"]; de = {x: k for k, v in s.items() for x in v}
    ns = [f["senal"]] if f["senal"] != "COMBINADA" else [x if isinstance(x, str) else x["senal"] for x in f["parametros"]["de"]]; fs = [de[x] for x in ns if x in de]
    if not fs and (f.get("entrada") or {}).get("disparador") == "ruptura_rango": return "rupturas"
    return min(fs, key=conservacion().get) if fs else "otra" if str(f.get("motivo") or "").strip() else "sin_motivo"


def contrato(sym: str) -> str: return CHICO.get(sym, sym)


def en_dolares(M: Any, f: dict[str, Any], o: pd.DataFrame) -> pd.DataFrame:
    """Agrega `usd` (lo que vale 1 R en un contrato chico, con el rango de aquel día llevado al precio de hoy) y `costo_usd` (lo que cuesta hoy la operación entera)."""
    if f.get("salida_dias") or not len(o): return o
    precio = pd.Series(M.ultimo(960), index=M.ses); precio = precio.where(precio > 0); hoy = float(precio[M.pedidas()].dropna().iloc[-1]); c = contrato(M.sym); p = precio.reindex(o.fecha).to_numpy(float)
    riesgo = o.unidad.to_numpy(float) * (p if f.get("unidad") == "sd120" else 1.0) * (o.riesgo_atr.to_numpy(float) if "riesgo_atr" in o else float(f.get("stop_atr") or 1.0))
    try: costo = float(costos.friccion_rt_usd(c, "base"))
    except (ValueError, KeyError): return o
    return o.assign(usd=riesgo / p * hoy * costos.tick_value_usd(c) / costos.tick_size(c), costo_usd=costo * (o.disparos.to_numpy(float) if "disparos" in o else 1.0))


def por_dia(o: pd.DataFrame) -> pd.DataFrame:
    """Una fila por día con todos los mercados juntos, un contrato en cada uno: bruto y costo en dólares, y el peor momento sin costo (suma de los peores, que es lo más duro)."""
    e = o[(o.clase == "EVENTO") & o.usd.notna()]; b = e.bruto * e.usd; peor = -np.maximum(e.mae if "mae" in e else 0.0, 0.0) * e.usd
    return pd.DataFrame(dict(fecha=e.fecha, bruto=b, costo=e.costo_usd, peor=np.minimum(peor, np.minimum(b, 0.0)))).groupby("fecha").sum()


@lru_cache(maxsize=1)
def _orb() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    d = pd.read_csv(REFERENCIA); return d.fecha.to_numpy(np.int64), d.neto.to_numpy(float), d.peor.to_numpy(float)


@lru_cache(maxsize=4)
def _caminos(n: int) -> np.ndarray:
    g = np.random.default_rng(5); return ((g.integers(0, n, (CAMINOS, DIAS // TRAMO + 1))[:, :, None] + np.arange(TRAMO)) % n).reshape(CAMINOS, -1)[:, :DIAS]


def tamano(desvio: float, meta: float) -> int:
    """Contratos enteros para acercarse a `meta` dólares de desvío por día sin pasarla; nunca menos de uno."""
    return int(min(max(1, meta // max(desvio, 1e-9)), TOPE))


def cuenta(p: np.ndarray, peor: np.ndarray) -> dict[str, float]:
    """12 meses de cuentas Lucid Flex 50K, una por vez; los días se sortean en tramos de diez seguidos. `peor` es el peor momento del día, en negativo si perdía."""
    q = np.asarray(p) < 0
    if q.any() and np.median(np.asarray(peor)[q]) > 0: raise ValueError("`peor` va con signo: en los días que pierden no puede ser positivo (con el signo al revés la cuenta ignora las caídas dentro del día)")
    plan = RT.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2); lo = np.minimum(np.minimum(peor, p), 0.0)
    r = RT.rotar(_caminos(len(p)), np.stack([p, p]), np.stack([lo, lo]), np.stack([plan]), np.zeros(1, np.int64), np.ones(1), np.ones(1), 500.0, 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0)[:, 1]
    return dict(neto=float(r.mean()), pierde=float((r < 0).mean()))


def referencia() -> pd.DataFrame:
    """Días de ORB_NQ con un micro desde 2018, llevados al nivel de 2025-2026: contra esto se mide si otra regla acompaña."""
    from edgelab.sdk import estrategias as E, fichas as F, senales as S
    f = F.completar(E.catalogo()["ORB_NQ"]["ficha"]); M = S.cargar_con_pasado("NQ", ("DESC",)); o = F.operar(M, f); d = por_dia(en_dolares(M, f, o)); ses = M.ses[M.pedidas() & (M.ses >= 20180101)]; e = o[(o.clase == "EVENTO") & (o.fecha >= 20180101)]
    x = d.reindex(ses); neto = x.bruto - x.costo; quita = neto.mean() * (1 - ORB_NETO_R / e.R.mean()); z = pd.DataFrame(dict(neto=neto - quita, peor=x.peor - x.costo - quita)).fillna(0.0).round(2); z.index.name = "fecha"; z.to_csv(REFERENCIA, lineterminator="\n"); _orb.cache_clear(); return z


def lo_que_queda(queda: float) -> float:
    """Parte de la ventaja que se supone que queda: 1 es sin descuento y 0,3 deja el 30 %. Con 0 la regla no vale nada y la cuenta siempre pierde, así que se rechaza: es casi seguro un «sin descuento» mal escrito (pasó en `reparto_acompanadas_20261229`)."""
    if not 0 < queda <= 1: raise ValueError(f"`queda` = {queda}: tiene que estar entre 0 (sin incluir) y 1; sin descuento es 1")
    return float(queda)


def juzgar(o: pd.DataFrame, queda: float) -> dict[str, Any] | None:
    """La regla en la cuenta: cómo es hoy (días por mes, bruto, costo y desvío por día en dólares), con `queda` de su bruto sola y al lado de ORB_NQ. Vacío si no hay dólares o hay menos de 30 días desde 2018."""
    queda = lo_que_queda(queda)
    if "usd" not in o: return None
    fechas, orb, orb_peor = _orb(); d = por_dia(o).reindex(fechas); hay = d.bruto.notna().to_numpy(); n = int(hay.sum())
    if n < 30: return None
    b, c, lo = (d[k].fillna(0.0).to_numpy() for k in ("bruto", "costo", "peor")); m = float(b[hay].mean()); neto = b - c; s = neto[hay]; quita = np.where(hay, m * (1 - queda), 0.0) if m > 0 else 0.0; p, q = neto - quita, lo - c - quita
    k1, k2 = tamano(s.std(), SOLA_USD), tamano(s.std(), AL_LADO_USD)
    y = fechas // 10000; sola, base, con = cuenta(k1 * p, k1 * q), cuenta(orb, orb_peor), cuenta(orb + k2 * p, orb_peor + k2 * q); w = [float(neto[hay & (y % 2 == k)].mean()) if (hay & (y % 2 == k)).any() else np.nan for k in (0, 1)]
    te = s.mean() / s.std() * n ** .5; ve = "NO" if p.mean() <= 0 or min(w) <= 0 or te < T_MINIMO else "SOLA" if sola["pierde"] <= PIERDE and sola["neto"] > 0 else "ACOMPAÑA" if acompana(base, con) else "NO"
    r = lambda v, k=1: round(float(v), k)
    return dict(dias_mes=r(n / len(fechas) * 21, 1), bruto_usd=r(m), costo_usd=r(c[hay].mean()), bruto_sobre_costo=r(m / c[hay].mean()), neto_usd=r(s.mean()), desvio_usd=r(s.std(), 0), sharpe_hoy=r(neto.mean() / neto.std() * 252 ** .5, 2), t=r(te, 2), pares=r(w[0]), impares=r(w[1]),
                contratos=[k1, k2], corr_orb=r(np.corrcoef(neto, orb)[0, 1], 2), sola_neto=r(sola["neto"], 0), sola_pierde=r(sola["pierde"], 3), con_orb_neto=r(con["neto"] - base["neto"], 0), con_orb_pierde=r(con["pierde"] - base["pierde"], 3), veredicto=ve)


def por_mercado(o: pd.DataFrame, queda: float) -> dict[str, dict[str, Any]]:
    """`juzgar` con todos los mercados juntos y con cada uno: elegir después el mejor mercado es mirar muchas veces, por eso van todos a la vista."""
    ms = sorted(o.mercado.unique()); X = {"todos": juzgar(o, queda), **({m: juzgar(o[o.mercado == m], queda) for m in ms} if len(ms) > 1 else {})}
    return {k: v for k, v in X.items() if v}


def acompana(base: dict[str, float], con: dict[str, float]) -> bool:
    """Sumada a ORB_NQ deja al menos 50 USD más en 12 meses y la cuenta pierde menos seguido."""
    return con["neto"] - base["neto"] >= 50 and con["pierde"] < base["pierde"]


def exigencia(dias_mes: float, desvio_usd: float, costo_usd: float = 5.0, de: str = "otra", cuales: tuple[str, ...] = ("sola", "al_lado")) -> dict[str, Any]:
    """Cuánto tiene que ganar por día operado, neto y de verdad, para servir SOLA (la cuenta pierde a lo sumo `PIERDE`) o AL LADO de ORB_NQ (`acompana`, si no se parecen), y qué bruto y qué Sharpe
    habría que ver en DESC sabiendo cuánto conserva su familia (`de`). `desvio_usd` es el de un contrato por día operado. La forma de los días es la de ORB_NQ: muchas pérdidas chicas y pocas ganancias grandes."""
    fechas, orb, peor = _orb(); k = orb != 0; m, s = orb[k].mean(), orb[k].std(); g = np.random.default_rng(3); n = len(fechas); j = g.integers(0, int(k.sum()), n); z, q = ((orb[k] - m) / s)[j], ((peor[k] - m) / s)[j]; hay = g.random(n) < dias_mes / 21; z = (z - z[hay].mean()) / z[hay].std(); base = cuenta(orb, peor); R: dict[str, Any] = dict(dias_mes=dias_mes, desvio_usd=desvio_usd)
    for nom, meta in ((k, dict(sola=SOLA_USD, al_lado=AL_LADO_USD)[k]) for k in cuales):
        c = tamano(desvio_usd, meta); f = lambda x: (np.where(hay, x + z * desvio_usd, 0.0) * c, np.where(hay, x + q * desvio_usd, 0.0) * c); a, b = 0.0, 1.5 * desvio_usd
        def ok(x: float) -> bool:
            p, l = f(x)
            if nom == "al_lado": return acompana(base, cuenta(orb + p, peor + l))
            r = cuenta(p, l); return r["pierde"] <= PIERDE and r["neto"] > 0
        if ok(b):
            for _ in range(8): x = (a + b) / 2; a, b = (a, x) if ok(x) else (x, b)
            bruto = (b + costo_usd) / max(conservacion()[de], .01); sh = bruto / desvio_usd * (dias_mes * 12) ** .5
        else: b = bruto = sh = float("inf")
        R[nom] = dict(contratos=c, neto_dia=round(b, 1), bruto_desc=round(bruto, 1), sharpe_desc=round(sh, 2), veredicto="EN VANO" if sh > TECHO * 1.25 else "DIFÍCIL" if sh > TECHO else "POSIBLE")
    return R


def punteria_orb() -> float:
    """Bruto por operación sobre su desvío de ORB_NQ en DESC, de su Sharpe bruto (1,85) y los días que opera: la vara contra la que se lee `lugar`."""
    _, neto, _ = _orb(); return 1.85 / float((neto != 0).mean() * 252) ** .5


@lru_cache(maxsize=1)
def _cargado(sym: str, cargar: Any) -> Any:
    """El último mercado pedido queda en memoria: una tanda pregunta varias veces por el mismo y cada carga son 4 s. `cargar` va en la clave para que otro lector no reciba datos ajenos."""
    return cargar(sym, ("DESC",))


def movimientos(sym: str, ventanas: list[str], M: Any = None) -> dict[str, tuple[float, float]]:
    """Por ventana: (desvío en dólares de hoy de un contrato chico entre las dos horas, costo de hoy), con los días DESC desde 2018. No mira ganancias: no gasta pruebas."""
    from edgelab.sdk import senales as S
    M = S.cargar_con_pasado(sym, ("DESC",)) if M is None else M; c = contrato(sym); q = M.pedidas() & M.contigua & ~M.empalme & (M.ses >= 20180101); R = {}
    for v in ventanas:
        a, b = (S.minuto(h) for h in v.split("-"))
        if b <= a: raise ValueError(f"ventana {v}: la salida tiene que ser posterior a la entrada, dentro de la rueda de 18:00 a 17:00")
        x, y = M.primera(M.O, a, 15), M.primera(M.O, b, 15); k = q & np.isfinite(x) & np.isfinite(y)
        if k.sum() >= 100: R[v] = float(np.std((y[k] - x[k]) / x[k]) * x[k][-1] * costos.tick_value_usd(c) / costos.tick_size(c)), float(costos.friccion_rt_usd(c, "base"))
    return R


def movimiento(sym: str, ventana: str) -> tuple[float, float]:
    """`movimientos` de una sola ventana; falla si hay menos de 100 días."""
    from edgelab.sdk import senales as S
    r = movimientos(sym, [ventana], _cargado(sym, S.cargar_con_pasado))
    if not r: raise ValueError(f"{sym} {ventana}: menos de 100 días con precio en esas horas")
    return r[ventana]


VENTANAS = ("18:05-02:55", "18:05-09:25", "03:00-08:15", "03:00-11:30", "08:20-13:28", "09:00-14:28", "09:32-11:30", "09:32-13:00", "09:32-15:55", "11:30-15:55", "13:30-14:28", "14:00-15:55", "15:00-15:55")


def depende_de(sym: str) -> list[Path]:
    """Los archivos que deciden `movimiento` y `exigencia` de un mercado (visto con un gancho de `open`, 2026-12-30): si cambia uno, no vale lo recordado."""
    from edgelab.sdk.datos import raiz_datos
    return [raiz_datos() / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet", ROOT / "config/conservacion.json", ROOT / "config/costos/costos_canonicos.json", REFERENCIA]


def _lugar(x: tuple[str, tuple[float, ...], str]) -> list[dict[str, Any]]: return recordar("lugar", json.dumps(x), lambda: _calcular_lugar(x), depende_de(x[0]))


def _calcular_lugar(x: tuple[str, tuple[float, ...], str]) -> list[dict[str, Any]]:
    sym, dias, de = x; R = []
    try: M = movimientos(sym, list(VENTANAS))
    except (OSError, ValueError, KeyError) as e: return [dict(mercado=sym, veredicto=f"SIN DATO: {str(e)[:80]}")]
    for v, (s, c) in M.items():
        for d in dias: r = exigencia(d, s, c, de, ("al_lado",))["al_lado"]; R.append(dict(mercado=sym, ventana=v, dias_mes=d, se_mueve_usd=round(s), costo_usd=round(c, 2), bruto_pedido_usd=r["bruto_desc"], punteria=round(r["bruto_desc"] / s, 3), sharpe_pedido=r["sharpe_desc"], veredicto=r["veredicto"]))
    return R


def lugar(mercados: list[str], dias: tuple[float, ...], de: str) -> pd.DataFrame:
    """Dónde puede servir una regla que todavía no existe: por mercado, ventana y días por mes, el bruto que habría que ver en DESC para acompañar a ORB_NQ. `punteria` es ese bruto sobre lo que se mueve
    la ventana: cuánto hay que acertar. Se mira ANTES de pensar la idea: una hora de petróleo no se mueve lo suficiente aunque el motivo sea cierto (`miedo_propio_energia_oro_20261229`)."""
    from concurrent.futures import ProcessPoolExecutor
    from edgelab.sdk import fichas as F
    if de not in conservacion(): raise ValueError(f"familia desconocida: {de}")
    with ProcessPoolExecutor(F.procesos_posibles()) as ex: R = [f for L in ex.map(_lugar, [(m, tuple(dias), de) for m in mercados]) for f in L]
    return pd.DataFrame(R).sort_values("punteria" if any("punteria" in r for r in R) else "mercado", kind="stable").reset_index(drop=True)


def _repaso_mercado(sym: str, L: list[dict[str, Any]]) -> tuple[dict[str, pd.DataFrame], dict[str, Any], dict[str, str]]:
    """Un mercado: operaciones en dólares, juicio de cada ficha y las que no se pudieron medir con su motivo (un archivo que falta en esta máquina no frena a las demás)."""
    from edgelab.sdk import fichas as F, senales as S
    M = S.cargar_con_pasado(sym, ("DESC",)); O, X, mal = {}, {}, {}
    for f in L:
        if sym not in f["mercados"]: continue
        try: o = en_dolares(M, f, F.operar(M, f))
        except (OSError, ValueError, KeyError) as x: mal[f["id"]] = f"{type(x).__name__}: {str(x)[-90:]}"; continue
        if "usd" not in o: mal[f["id"]] = f"{contrato(sym)} sin costo cargado"; continue
        o = o[(o.clase == "EVENTO") & (o.fecha >= 20180101)]; O[f["id"]] = o[["fecha", "clase", "mercado", "bruto", "mae", "usd", "costo_usd"]]; X[f["id"]] = juzgar(o, conservacion()[familia(f)])
    return O, X, mal


def repasar(raiz: Path | None = None, guardar: Path | None = None) -> tuple[pd.DataFrame, dict[str, str]]:
    """Todas las fichas intradía de todos los lotes, medidas otra vez en DESC con el costo de hoy y pasadas por la cuenta: una fila por ficha y mercado (y otra con todos juntos),
    más las que no se pudieron medir. `guardar`: carpeta donde dejar las operaciones (`REPASO_OPS.parquet`, fuera del repo)."""
    import json
    from concurrent.futures import ProcessPoolExecutor
    from edgelab.sdk import fichas as F
    B: dict[str, tuple[str, dict[str, Any]]] = {}
    for p in sorted(((raiz or ROOT) / "docs" / "research").glob("*/FICHAS.json")):
        lote = json.loads(p.read_text(encoding="utf-8"))
        for f in F.expandir(lote) if isinstance(lote, dict) else []:          # una lista es una regla congelada de una lectura de REP u HOLDOUT, no un lote de exploración
            if not f.get("salida_dias"): B.setdefault(F.huella(f), (p.parent.name, f))
    L = [{**F.completar(f), "id": f"{l}|{f['id']}"} for l, f in B.values()]; ms = sorted({m for f in L for m in f["mercados"]}); fam = {f["id"]: F.grupo(f) for f in L}; fa = {f["id"]: familia(f) for f in L}; out, mal, J = [], {}, {}
    with ProcessPoolExecutor(F.procesos_posibles()) as ex:
        partes = list(ex.map(_repaso_mercado, ms, [L] * len(ms)))
        for m, (O, X, e) in zip(ms, partes):
            mal |= {f"{k} ({m})": v for k, v in e.items()}
            for k, o in O.items(): J.setdefault(k, []).append(o); out += [dict(ficha=k, mercado=m, **X[k])] if X[k] else []
        T = {k: pd.concat(v, ignore_index=True) for k, v in J.items() if len(v) > 1}; out += [dict(ficha=k, mercado="todos", **r) for k, r in zip(T, ex.map(juzgar, T.values(), [conservacion()[fa[k]] for k in T], chunksize=8)) if r]
    if guardar: pd.concat([o.assign(ficha=k) for k, v in J.items() for o in v], ignore_index=True).to_parquet(guardar / "REPASO_OPS.parquet")
    d = pd.DataFrame(out); d.insert(0, "lote", d.ficha.str.split("|").str[0]); d["idea"] = d.ficha.map(fam); d["familia"] = d.ficha.map(fa); d["ficha"] = d.ficha.str.split("|").str[1]; return d, mal
