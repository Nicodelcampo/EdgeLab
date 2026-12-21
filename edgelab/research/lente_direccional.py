"""Lente direccional: lo técnico como forma de entrar en la dirección que ya da una señal con ventaja, no como señal propia.

Dada una tabla de sesiones con dirección (+1 compra, −1 venta) y clase (EVENTO = la señal está; NADA = no está), mide un catálogo fijo
de entradas técnicas en la sesión regular (09:30–15:55 NY), sólo en la dirección dada, con salida a la apertura de las 15:55. Cada
entrada se compara con la base (apertura de las 09:30) el mismo día, por diferencia pareada. Sirve para cualquier señal direccional
(IBS, SOM, pre-FOMC, C2VZ): la señal decide el lado; el catálogo, el momento.

Todo es causal: el disparo usa velas cerradas y la entrada es la apertura de la vela siguiente (o el límite, si se toca). Las ventas se
miden en «espacio de dirección»: x = d · log(precio), con máximos y mínimos intercambiados, así cada entrada se escribe una sola vez como compra.
Sin volumen en las velas NT8: el «precio medio» es el promedio del precio típico (h + l + c) / 3 desde las 09:30."""
# K61: cada disparo usa sólo velas cerradas antes de la entrada; el mínimo de la víspera es de la sesión anterior.
# K68: la tabla de señales ya trae las sesiones con empalme excluidas.
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from edgelab.research import movimiento_costo as MC
from edgelab.sdk.datos import sesiones_y_velas_nt8

RTH, SALIDA = 570, 955          # 09:30 y 15:55 NY


def _m(hhmm: str) -> int: return MC.minuto(hhmm) - RTH          # índice de vela dentro de la sesión


def _ema(v: np.ndarray, n: int) -> np.ndarray: return pd.Series(v).ewm(span=n, adjust=False).mean().to_numpy()


def _rsi(c: np.ndarray, n: int) -> np.ndarray:
    d = np.diff(c, prepend=c[0]); up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    au, ad = _ema(up, 2 * n - 1), _ema(dn, 2 * n - 1)      # Wilder = EMA con alfa 1/n
    return 100 - 100 / (1 + au / np.where(ad > 0, ad, np.nan))


def _m5(o, h, l, c):
    k = len(c) // 5; s = slice(0, k * 5)
    return (o[s].reshape(k, 5)[:, 0], h[s].reshape(k, 5).max(1), l[s].reshape(k, 5).min(1), c[s].reshape(k, 5)[:, -1])


# Cada entrada recibe el día en espacio de dirección (o, h, l, c por vela de 1 min desde las 09:30; u = unidad en log; prev_l = mínimo de la
# víspera; gap = apertura 09:30 menos cierre 15:55 de la víspera) y devuelve (índice de vela de entrada, precio de entrada) o None.
Entrada = Callable[..., "tuple[int, float] | None"]


def _abrir(i: int, o) -> "tuple[int, float] | None": return (i, o[i]) if i < len(o) else None


def _primero(cond: np.ndarray, desde: int, hasta: int) -> int | None:
    idx = np.flatnonzero(cond[desde:hasta]); return int(desde + idx[0]) if idx.size else None


def base(o, h, l, c, u, prev_l, gap): return 0, o[0]


def esperar(minuto: str) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap): return _abrir(_m(minuto), o)
    return f


def retroceso(k: float, hasta: str = "12:00", *, inicio=0) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap):
        nivel = o[inicio] - k * u; i = _primero(l < nivel, inicio, _m(hasta)); return (i, min(nivel, o[i])) if i is not None else None
    return f


def precio_medio(desde: str = "09:45", hasta: str = "12:00", *, inicio=0) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap):
        tp = np.cumsum((h + l + c) / 3) / np.arange(1, len(c) + 1); prev = np.concatenate([[np.nan], tp[:-1]])
        i = _primero(l < prev, max(inicio, _m(desde)), _m(hasta)); return (i, min(prev[i], o[i])) if i is not None else None
    return f


def ruptura_apertura(minutos: int, hasta: str = "12:00", *, inicio=0) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap):
        tope = h[:minutos].max(); i = _primero(c > tope, max(inicio-1, minutos), _m(hasta)); return _abrir(i + 1, o) if i is not None else None
    return f


def trampa_bajista(minutos: int = 30, hasta: str = "12:00", *, inicio=0) -> Entrada:
    """Tras perforar, cierre adentro (la variante histórica admite la misma vela)."""
    def f(o, h, l, c, u, prev_l, gap):
        piso = l[:minutos].min(); j = _primero(l < piso, minutos, _m(hasta))
        if j is None: return None
        i = _primero(c > piso, max(j,inicio-1), _m(hasta)); return _abrir(i + 1, o) if i is not None else None
    return f


def cruce_media(rapida: int, lenta: int, desde: str = "09:45", hasta: str = "12:00", *, inicio=0) -> Entrada:
    """En velas de 5 min: la media rápida (o el cierre si rapida = 1) cruza hacia arriba a la lenta."""
    def f(o, h, l, c, u, prev_l, gap):
        _, _, _, c5 = _m5(o, h, l, c); r = c5 if rapida == 1 else _ema(c5, rapida); s = _ema(c5, lenta)
        x = np.flatnonzero((r[1:] > s[1:]) & (r[:-1] <= s[:-1])) + 1; x = x[(x * 5 + 4 >= _m(desde)) & (x * 5 + 4 < _m(hasta))]
        x = x[x * 5 + 5 >= inicio]
        return _abrir(int(x[0]) * 5 + 5, o) if x.size else None
    return f


def rsi_rebote(n: int = 14, nivel: float = 30, hasta: str = "13:00", *, inicio=0) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap):
        _, _, _, c5 = _m5(o, h, l, c); r = _rsi(c5, n)
        x = np.flatnonzero((r[1:] > nivel) & (r[:-1] <= nivel)) + 1; x = x[x * 5 + 4 < _m(hasta)]
        x = x[x * 5 + 5 >= inicio]
        return _abrir(int(x[0]) * 5 + 5, o) if x.size else None
    return f


def divergencia(n: int = 14, desde: str = "10:00", hasta: str = "13:00", *, inicio=0) -> Entrada:
    """Velas de 5 min: nuevo mínimo de la sesión con RSI más alto que en el mínimo anterior; entra si la vela siguiente cierra arriba."""
    def f(o, h, l, c, u, prev_l, gap):
        _, _, l5, c5 = _m5(o, h, l, c); r = _rsi(c5, n); j0, k0 = _m(desde) // 5, _m(hasta) // 5; ref = int(np.argmin(l5[:j0])) if j0 else 0
        for j in range(j0, min(k0, len(c5) - 1)):
            if l5[j] < l5[ref]:
                if j * 5 + 10 >= inicio and r[j] > r[ref] and c5[j + 1] > c5[j]: return _abrir(j * 5 + 10, o)
                ref = j
        return None
    return f


def donchian(ventana: int = 60, desde: str = "10:30", hasta: str = "13:00", *, inicio=0) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap):
        mx = pd.Series(h).rolling(ventana).max().shift(1).to_numpy(); i = _primero(c > mx, max(inicio-1,_m(desde)), _m(hasta))
        return _abrir(i + 1, o) if i is not None else None
    return f


def vela_a_favor_tras_contra(desde: str = "09:35", hasta: str = "12:00", *, inicio=0) -> Entrada:
    """Primera vela de 5 min a favor después de una en contra."""
    def f(o, h, l, c, u, prev_l, gap):
        o5, _, _, c5 = _m5(o, h, l, c); v = c5 > o5; j0, k0 = _m(desde) // 5, _m(hasta) // 5
        for j in range(max(j0, 1), min(k0, len(v))):
            if j * 5 + 5 >= inicio and v[j] and not v[j - 1]: return _abrir(j * 5 + 5, o)
        return None
    return f


def con_gap(en_contra: bool) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap): return (0, o[0]) if (gap < 0) == en_contra and gap != 0 else None
    return f


def primeros_15(en_contra: bool) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap): return _abrir(15, o) if (c[14] < o[0]) == en_contra and c[14] != o[0] else None
    return f


def recupera_minimo_previo(hasta: str = "13:00", *, inicio=0) -> Entrada:
    def f(o, h, l, c, u, prev_l, gap):
        if not np.isfinite(prev_l): return None
        j = _primero(l < prev_l, 0, _m(hasta))
        if j is None: return None
        i = _primero(c > prev_l, max(j,inicio-1), _m(hasta)); return _abrir(i + 1, o) if i is not None else None
    return f


def catalogo(inicio: int = 0) -> dict[str, Entrada]:
    """Catálogo fijo (declarado antes de medir). BASE es la referencia; el resto son las pruebas."""
    return {("BASE_DISPONIBLE" if inicio else "BASE_0930"): (lambda o, *args: (inicio, o[inicio])), "ESPERA_0945": esperar("09:45"), "ESPERA_1000": esperar("10:00"), "ESPERA_1030": esperar("10:30"),
            "ESPERA_1100": esperar("11:00"), "RETROCESO_025U": retroceso(0.25, inicio=inicio), "RETROCESO_050U": retroceso(0.5, inicio=inicio), "PRECIO_MEDIO": precio_medio(inicio=inicio),
            "RUPTURA_APERTURA_15": ruptura_apertura(15, inicio=inicio), "RUPTURA_APERTURA_30": ruptura_apertura(30, inicio=inicio), "TRAMPA_BAJISTA_30": trampa_bajista(30, inicio=inicio),
            "CIERRE_SOBRE_EMA20_M5": cruce_media(1, 20, inicio=inicio), "CRUCE_EMA9_21_M5": cruce_media(9, 21, inicio=inicio), "RSI_REBOTE_30_M5": rsi_rebote(inicio=inicio),
            "DIVERGENCIA_RSI_M5": divergencia(inicio=inicio), "DONCHIAN_60": donchian(inicio=inicio), "VELA_A_FAVOR_TRAS_CONTRA": vela_a_favor_tras_contra(inicio=inicio),
            "GAP_EN_CONTRA": con_gap(True), "GAP_A_FAVOR": con_gap(False), "PRIMEROS15_EN_CONTRA": primeros_15(True),
            "PRIMEROS15_A_FAVOR": primeros_15(False), "RECUPERA_MINIMO_PREVIO": recupera_minimo_previo(inicio=inicio)}


def _dias_y_visperas(datos, bloques):
    """Velas 09:30–15:55 por sesión completa (386 velas: la última es la apertura de salida), en log."""
    S, D = sesiones_y_velas_nt8(datos, bloques); D = D[(D.m >= RTH) & (D.m <= SALIDA)]
    out = {}
    for f, g in D.groupby("f"):
        if len(g) != SALIDA - RTH + 1 or not (g.m.to_numpy() == np.arange(RTH, SALIDA + 1)).all(): continue
        out[int(f)] = np.log(g[["o", "h", "l", "c"]].to_numpy(float))
    # No construir la adyacencia después de eliminar las sesiones incompletas.
    fechas = S.sort_index().index
    ant = {int(f): int(p) for p,f in zip(fechas, fechas[1:]) if S.at[f,"contigua"]
           and not S.at[f,"empalme"] and not S.at[p,"empalme"]}
    return out, ant


def dias(datos: str, bloques: tuple[str, ...]) -> dict[int, np.ndarray]:
    return _dias_y_visperas(datos, bloques)[0]


def medir(senal: pd.DataFrame, datos: str, costo_sym: str, bloques: tuple[str, ...], entradas: dict[str, Entrada] | None = None) -> pd.DataFrame:
    """`senal`: índice = sesión (AAAAMMDD), columnas `d` (±1), `clase` (EVENTO/NADA), `unidad_pb`, `bloque`. Devuelve una fila por
    (sesión, entrada) con R en la unidad de la sesión y la R de la base del mismo día (`R_base`).

    disponible_ny: minuto NY de primera apertura ejecutable, por defecto 570. La base y el ancla de
    retroceso se desplazan. Los indicadores conservan el historial RTH. Los horarios fijos ya
    vencidos no se trasladan. Una señal calculada con el cierre de 09:59 puede usar 600, nunca 599.
    """
    V, ant = _dias_y_visperas(datos, bloques)
    filas = []
    horarios = {}
    for f, s in senal.iterrows():
        f = int(f)
        if f not in V or not np.isfinite(s.unidad_pb) or s.unidad_pb <= 0: continue
        minuto = s.get("disponible_ny", RTH)
        if not np.isfinite(minuto) or not RTH <= minuto < SALIDA or int(minuto) != minuto or s.d not in (-1, 1):
            raise ValueError(f"señal inválida en {f}")
        inicio = int(minuto) - RTH
        if inicio not in horarios:
            horarios[inicio] = catalogo(inicio)
        E = entradas if entradas is not None else horarios[inicio]
        z = V[f]; d = float(s.d); p_prev = V.get(ant.get(f, -1))
        o, h, l, c = (d * z[:, 0], d * z[:, 1], d * z[:, 2], d * z[:, 3]) if d > 0 else (d * z[:, 0], d * z[:, 2], d * z[:, 1], d * z[:, 3])
        prev_l = (np.min(d * p_prev[:-1, 2]) if d > 0 else np.min(d * p_prev[:-1, 1])) if p_prev is not None else np.nan
        gap = o[0] - d * p_prev[-1, 0] if p_prev is not None else 0.0
        u = s.unidad_pb / 1e4; salida = o[-1]; o_, h_, l_, c_ = o[:-1], h[:-1], l[:-1], c[:-1]
        precio = float(np.exp(z[inicio, 0]))
        c_base = MC.costo_pb(costo_sym, precio, escenario="base") / 1e4; c_adv = MC.costo_pb(costo_sym, precio, escenario="adverso") / 1e4
        r_base = (salida - o_[inicio] - c_base) / u
        for nombre, fn in E.items():
            x = fn(o_, h_, l_, c_, u, prev_l, gap)
            if x is None or x[0] < inicio: continue
            i, pe = x; bruto = (salida - pe) / u
            filas.append((f, s.bloque, datos, s.clase, nombre, i, bruto, c_base / u, bruto - c_base / u, bruto - c_adv / u, r_base, s.unidad_pb))
    return pd.DataFrame(filas, columns=["fecha", "bloque", "mercado", "clase", "entrada", "vela", "bruto", "costo", "R", "R_adv", "R_base", "unidad_pb"])
