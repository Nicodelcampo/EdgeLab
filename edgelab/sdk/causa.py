"""La vara de una tanda de ideas con motivo, una versión de cada una: ¿paga?, ¿lo que la hace ganar es la causa?, ¿le gana a la mejor de N por azar?, ¿sirve en la cuenta con los días que de verdad opera?
Antes se copiaba en cada script. Entra una tabla de operaciones con `fecha` (AAAAMMDD), `clase` (1 con la causa, 0 control), `bruto` y `costo` en rangos, `u` (rango en puntos) y `tam` (tamaño del movimiento que la dispara).
Orden: `alcanza` con las fechas de las señales, ANTES de mirar ganancias; después `resumen` y `tope_azar`. Sólo DESC."""
# K68: no aplica — recibe operaciones ya armadas.
from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.sdk import en_cuenta as EC

PASADA = 1.5                         # veces la puntería de ORB_NQ (0,17: la mejor regla intradía que aguantó) desde la que ya no se mide


def t(x: Any) -> float:
    v = np.asarray(x, float); return float(v.mean() / v.std(ddof=1) * len(v) ** .5) if len(v) > 2 else float("nan")


def alcanza(fechas: Any, sesiones: Any, mercado: str, ventana: str, de: str = "otra") -> dict[str, Any]:
    """Con las señales que hay desde 2020, ¿cuánto tendría que ganar cada una al lado de ORB_NQ? Una idea con motivo que opera un día por mes puede ser EN VANO antes de medirla. No mira ganancias.
    `exigencia` juzga por Sharpe anual y con pocos días deja pasar pedidos absurdos (140 USD por operación en el oro, 29/12): acá además se compara la puntería por operación con la de ORB_NQ."""
    f, s = (np.unique(np.asarray(x)) for x in (fechas, sesiones)); f, s = f[f >= 20200101], s[s >= 20200101]; dias = len(f) / max(1, len(np.unique(s // 100)))
    if dias == 0: return dict(dias_mes=0.0, pide_usd=float("inf"), punteria=float("inf"), veredicto="EN VANO")
    mueve, costo = EC.movimiento(mercado, ventana); r = EC.exigencia(dias, mueve, costo, de, ("al_lado",))["al_lado"]; p = r["bruto_desc"] / mueve; orb = EC.punteria_orb()
    return dict(dias_mes=round(dias, 1), pide_usd=r["bruto_desc"], punteria=round(p, 3), veredicto="EN VANO" if p > PASADA * orb else "DIFÍCIL" if p > orb and r["veredicto"] == "POSIBLE" else r["veredicto"])


def p_causa(x: pd.DataFrame, az: np.random.Generator, n: int = 3000) -> float:
    """p de una cola de que la causa no importe: reparte la etiqueta al azar dentro del mismo año y la misma mitad de tamaño. Vacío con menos de 30 de cada lado.
    Tamaños iguales van a la misma mitad (K78): desempatados por el orden de la tabla, los casos quedaban en una mitad y los controles en la otra, y la p daba 0,5 hubiera o no causa."""
    if min((x.clase == 1).sum(), (x.clase == 0).sum()) < 30: return float("nan")
    y = x.fecha // 10000; g = (y * 10 + x.groupby(y).tam.transform(lambda s: (s.rank() > len(s) / 2).astype(int))).to_numpy(int); o = np.argsort(g, kind="stable")
    c, r, g = x.clase.to_numpy()[o] == 1, (x.bruto - x.costo).to_numpy()[o], g[o]; obs = r[c].mean() - 1e-12; return float((1 + sum(r[c[np.lexsort((az.random(len(r)), g))]].mean() >= obs for _ in range(n))) / (n + 1))


def p_corrida(serie: Any, cual: Any, mide: Callable[[np.ndarray], float], borde: int = 26) -> tuple[float, float]:
    """(medida, p de una cola) cuando la causa cambia despacio (posición semanal, régimen, tasa): muchas operaciones vecinas comparten el mismo dato y `p_causa` sale optimista.
    `serie` son los datos en orden, `cual` qué dato regía en cada operación y `mide` recibe el dato de cada operación. Corre la serie entera, así conserva cuánto dura cada estado."""
    w, k = np.asarray(serie, float), np.asarray(cual, int); n = len(w)
    if n < 4 * borde: raise ValueError(f"serie de {n} datos: con menos de {4 * borde} no hay corrimientos que alcancen")
    o = mide(w[k]); a = np.array([mide(w[(k + s) % n]) for s in range(borde, n - borde)]); a = a[np.isfinite(a)]; return float(o), float((1 + (a >= o - 1e-12).sum()) / (1 + len(a)))


def tope_azar(brutos: Iterable[Any], az: np.random.Generator, n: int = 4000) -> float:
    """t que supera sólo el 5 % de las veces la mejor de todas estas ideas si el lado de cada operación se sortea: la vara de haber mirado varias."""
    L = [np.asarray(b, float) for b in brutos if len(b) > 2]; return float(np.quantile([max(t(b * az.choice([-1., 1.], len(b))) for b in L) for _ in range(n)], .95))


def resumen(x: pd.DataFrame, mercado: str, ventana: str, sesiones: Any, az: np.random.Generator, de: str = "otra") -> dict[str, Any]:
    """Una fila por idea, con todo lo que hace falta para decir si pasa. En rangos, y en dólares de un contrato chico desde 2020."""
    x = x.assign(neto=x.bruto - x.costo, y=x.fecha // 10000); e, k = x[x.clase == 1], x[x.clase == 0]; z = e[e.y >= 2020]; c = EC.contrato(mercado); usd = costos.tick_value_usd(c) / costos.tick_size(c)
    R = dict(n=len(e), bruto=e.bruto.mean(), t_bruto=t(e.bruto), costo=e.costo.mean(), neto=e.neto.mean(), t_neto=t(e.neto), n_control=len(k), control_bruto=k.bruto.mean(), p_causa=p_causa(x, az), neto_antes_2020=e.neto[e.y < 2020].mean(), neto_2020_22=z.neto[z.y <= 2022].mean(), neto_2023_26=z.neto[z.y >= 2023].mean(),
             n_2020=len(z), usd_bruto_2020=(z.bruto * z.u).mean() * usd, usd_neto_2020=(z.neto * z.u).mean() * usd); return {**R, **alcanza(e.fecha, sesiones, mercado, ventana, de)}


def lados_barajados(lado: Any, este: Any, otro: Any, grupo: Any, az: np.random.Generator, peso: Any = None, n: int = 2000) -> tuple[float, float]:
    """(ventaja del lado elegido, p) contra los mismos días y tamaños con los lados barajados dentro de cada `grupo` (el año): igual cantidad de compras y ventas.
    `este` es lo que dejó el lado elegido y `otro` lo que dejaba el contrario ese día. Un vacío se rechaza: en oro_0301_rep_holdout_20261230 un feriado sin dato del otro lado dejó la p en 0,43 cuando era 0,72."""
    l, a, b = (np.asarray(x, float) for x in (lado, este, otro)); w = np.ones(len(l)) if peso is None else np.asarray(peso, float); g = np.unique(np.asarray(grupo), return_inverse=True)[1]
    if not (np.isfinite(l) & np.isfinite(a) & np.isfinite(b) & np.isfinite(w)).all(): raise ValueError("falta el resultado de algún lado: completar o sacar ese día antes de barajar")
    o = np.argsort(g, kind="stable"); l, a, b, w, g = l[o], a[o], b[o], w[o], g[o]; sube, baja = np.where(l > 0, a, b), np.where(l > 0, b, a); real = float((a * w).sum() / w.sum())
    N = np.array([(np.where(l[np.lexsort((az.random(len(l)), g))] > 0, sube, baja) * w).sum() / w.sum() for _ in range(n)]); return real - float(N.mean()), float((1 + (N >= real - 1e-12).sum()) / (n + 1))


def pruebas_distintas(R: pd.DataFrame) -> float:
    """A cuántas pruebas independientes equivalen las columnas (una variante u hora vecina por columna, un día por fila). Nueve horas que salen a la misma hora comparten casi todo el día: que ganen todas no son nueve confirmaciones."""
    c = R.fillna(0.).corr().fillna(0.).to_numpy(); return float(len(c) ** 2 / np.maximum(c.sum(), len(c))) if len(c) else 0.


def por_operacion(valor: Any, dia: Any) -> tuple[float, float]:
    """Media por operación y t agrupado por día. Para reglas con varias entradas en el día a horas distintas: la media de las medias diarias pesa más los días de pocas señales, y cuántas señales hubo se sabe recién al final (K85)."""
    from edgelab.research.a5 import cluster
    v = np.asarray(valor, float); ok = np.isfinite(v); m, e, _ = cluster(np.asarray(dia)[ok], v[ok]); return m, m / e if e else np.nan
