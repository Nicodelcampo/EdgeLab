"""Ajuste por cambio de contrato del M1 continuo de NT8 (`MergeNonBackAdjusted`), para medir tendencia y retornos diarios en futuros.

El M1 de `edgelab-nt8-m1-futuros` encadena contratos sin ajustar: el día del roll, la primera vela del contrato nuevo salta por la diferencia
de calendario (contango/backwardation). Medir una regla de tendencia o un retorno de varios días sobre esa serie suma saltos que no se pueden
operar (F-YAHOO-FUTUROS-ROLL-NO-AJUSTADO, lista negra `LN_FUTUROS_YAHOO_SIN_AJUSTE_ROLL`).

Detección (sin retornos, sólo forma del dato; medido 2026-12-05 en ES, CL, GC, ZN y 6E): el empalme de NT8 deja una firma propia en el
cambio de contrato, una reapertura FUERA de la hora habitual tras ≥ 4 h de pausa (los feriados y fines de semana reabren a la hora habitual) con el salto del contrato: 6E el
viernes 01:00 NY antes del vencimiento trimestral, ZN a fin del mes previo a la entrega, CL a mitad de mes, GC en los meses impares, ES desde
2026 el jueves. En años anteriores (ES 2024–2025) el cambio cae en la reapertura del domingo. Por ventana de calendario del producto:
1) si hay reaperturas con pausa anómala, roll = la de mayor |salto| entre ellas (la pausa es la firma, sin umbral de salto); 2) si no, la reapertura de fin de semana de la ventana con mayor |salto| relativo a la mediana de los saltos de fin de semana, si
supera `k`. Un roll de salto chico no se detecta, pero tampoco sesga: su error es del tamaño del salto.

Ajuste: aditivo hacia atrás (todas las velas anteriores al roll se desplazan por el salto), como un continuo back-adjusted. Los retornos en
precio (puntos) quedan exactos; los porcentuales tienen el error usual del ajuste aditivo, chico frente al ruido diario.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Meses de roll (mes en que NT8 pasa al contrato siguiente) y días del mes en que puede caer.
TRIMESTRAL = (3, 6, 9, 12)
CALENDARIO = {
    **{s: (TRIMESTRAL, (4, 18)) for s in ("ES", "NQ", "YM", "RTY", "EMD", "6E", "6B", "6J", "6A", "NKD")},
    **{s: ((2, 5, 8, 11), (18, 31)) for s in ("ZB", "ZN", "ZF", "ZT")},       # fin del mes anterior a la entrega
    "GC": ((1, 3, 5, 7, 9, 11), (18, 31)),
    **{s: ((2, 4, 6, 8, 11), (18, 31)) for s in ("SI", "HG")},
    "CL": (tuple(range(1, 13)), (5, 25)),
    "NG": (tuple(range(1, 13)), (18, 31)),                                       # vence 3 días hábiles antes del mes
}
K_MEDIANA = 4.0


def reaperturas(D: pd.DataFrame, pausa_min: int = 30) -> pd.DataFrame:
    """Primera vela tras una pausa de ≥ `pausa_min` minutos: índice, salto open − close previo, horas de pausa y tipo
    (`corta` < 3 h; `anomala`: ≥ 4 h y reapertura a ≥ 2 h de la hora habitual del año, la del empalme; `larga` ≥ 22 h
    a la hora habitual: fin de semana o feriado; `otra`: el resto)."""
    t = D.index
    dt = np.diff(t.values)
    i = np.flatnonzero(dt >= np.timedelta64(pausa_min, "m")) + 1
    horas = dt[i - 1] / np.timedelta64(1, "h")
    salto = D["o"].to_numpy()[i] - D["c"].to_numpy()[i - 1]
    ti = pd.DatetimeIndex(t[i])
    minuto = ti.hour * 60 + ti.minute
    # hora habitual de reapertura por año (cambia entre épocas): la moda de las reaperturas tras pausas < 3 h
    habitual = pd.Series(minuto[horas < 3]).groupby(ti.year[horas < 3]).agg(lambda x: x.mode().iloc[0])
    hab = habitual.reindex(ti.year).ffill().bfill().to_numpy()
    fuera_de_hora = np.abs(((minuto - hab + 720) % 1440) - 720) >= 120
    # el empalme reabre FUERA de la hora habitual tras ≥ 4 h; los feriados y fines de semana reabren a la hora habitual
    tipo = np.where(horas < 3, "corta", np.where(fuera_de_hora & (horas >= 4), "anomala", np.where(horas >= 22, "larga", "otra")))
    return pd.DataFrame({"i": i, "salto": salto, "horas": horas, "tipo": tipo}, index=t[i])


def detectar_rolls(D: pd.DataFrame, simbolo: str, k: float | None = None) -> pd.DataFrame:
    k = K_MEDIANA if k is None else k
    meses, (d0, d1) = CALENDARIO[simbolo]
    r = reaperturas(D)
    med_larga = float(np.median(np.abs(r.loc[r["tipo"] == "larga", "salto"]))) or 1e-12
    en_ventana = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    out = []
    for (_, _), g in en_ventana.groupby([en_ventana.index.year, en_ventana.index.month]):
        a = g[g["tipo"] == "anomala"]
        if len(a):
            j = a["salto"].abs().idxmax()        # la pausa es la firma: se acepta aunque el salto sea chico
            out.append((j, int(a.loc[j, "i"]), float(a.loc[j, "salto"]), "pausa_anomala"))
            continue
        w = g[g["tipo"] == "larga"]
        if len(w):
            j = w["salto"].abs().idxmax()
            if abs(w.loc[j, "salto"]) >= k * med_larga:
                out.append((j, int(w.loc[j, "i"]), float(w.loc[j, "salto"]), "fin_de_semana"))
    cols = ["t", "i", "salto", "firma"]
    return pd.DataFrame(out, columns=cols).set_index("t") if out else pd.DataFrame(columns=cols[1:])


def ajustar(D: pd.DataFrame, rolls: pd.DataFrame, modo: str = "suma") -> pd.DataFrame:
    """Back-adjust del continuo: el tramo vigente no se toca y cada vela anterior a un roll se corrige por su salto.
    `suma`: se le suma el salto (retornos en puntos exactos). `razon`: se multiplica por (cierre previo + salto) / cierre previo (retornos
    porcentuales exactos y precios siempre positivos; usar éste para retornos en % de varios años, sobre todo en energía)."""
    if rolls.empty:
        return D.copy()
    A = D.copy()
    if modo == "suma":
        desplaz = np.zeros(len(D))
        for i, s in zip(rolls["i"].to_numpy(int), rolls["salto"].to_numpy(float)):
            desplaz[:i] += s
        for c in ("o", "h", "l", "c"):
            A[c] = A[c].to_numpy() + desplaz
        return A
    if modo != "razon":
        raise ValueError(f"modo desconocido: {modo}")
    factor = np.ones(len(D))
    cierre = D["c"].to_numpy(float)
    for i, s in zip(rolls["i"].to_numpy(int), rolls["salto"].to_numpy(float)):
        previo = cierre[i - 1]
        if previo > 0 and previo + s > 0:
            factor[:i] *= (previo + s) / previo
    for c in ("o", "h", "l", "c"):
        A[c] = A[c].to_numpy() * factor
    return A
