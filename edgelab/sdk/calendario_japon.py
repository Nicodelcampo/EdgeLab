"""Feriados bancarios de Japón entre 2006 y 2026, por reglas (ley de feriados), más el cierre de fin de año (31 dic a 3 ene)."""
from __future__ import annotations

import datetime as dt

UNO = dt.timedelta(days=1)


def _lunes(a: int, m: int, n: int) -> dt.date: d = dt.date(a, m, 1); return d + dt.timedelta(days=(7 - d.weekday()) % 7 + 7 * (n - 1))


def feriados(a: int) -> set[dt.date]:
    D = dt.date; F = {D(a, 1, 1), _lunes(a, 1, 2), D(a, 2, 11), D(a, 5, 3), D(a, 5, 5), D(a, 11, 3), D(a, 11, 23), _lunes(a, 9, 3)}
    F.add(D(a, 3, int(20.8431 + .242194 * (a - 1980) - (a - 1980) // 4))); F.add(D(a, 9, int(23.2488 + .242194 * (a - 1980) - (a - 1980) // 4)))
    F.add(D(a, 4, 29)); F |= {D(a, 5, 4)} if a >= 2007 else set()
    F |= {D(a, 12, 23)} if a <= 2018 else {D(a, 2, 23)} if a >= 2020 else set()
    if a == 2020: F |= {D(a, 7, 23), D(a, 7, 24), D(a, 8, 10)}
    elif a == 2021: F |= {D(a, 7, 22), D(a, 7, 23), D(a, 8, 8)}
    else: F |= {_lunes(a, 7, 3), _lunes(a, 10, 2)} | ({D(a, 8, 11)} if a >= 2016 else set())
    if a == 2019: F |= {D(a, 5, 1), D(a, 10, 22)}
    for d in sorted(F):                                          # si cae domingo, pasa al primer día que no sea feriado
        if d.weekday() == 6:
            x = d + UNO
            while x in F: x += UNO
            F.add(x)
    F |= {d + UNO for d in list(F) if d + 2 * UNO in F and (d + UNO).weekday() != 6 and d + UNO not in F}      # un día entre dos feriados también lo es
    return F | {D(a, 12, 31), D(a, 1, 2), D(a, 1, 3)}


def habil(d: dt.date) -> bool: return d.weekday() < 5 and d not in feriados(d.year)


def anterior_habil(d: dt.date) -> dt.date:
    while not habil(d): d -= UNO
    return d


def dias_de_pago(a0: int, a1: int, dia: int = 25) -> dict[int, str]:
    """{AAAAMMDD: tipo}: el `dia` (o el hábil anterior en Japón) y el último hábil japonés del mes."""
    out = {}
    for a in range(a0, a1 + 1):
        for m in range(1, 13):
            fin = (dt.date(a + m // 12, m % 12 + 1, 1) - UNO); out[int(anterior_habil(fin).strftime("%Y%m%d"))] = "ultimo"; out[int(anterior_habil(dt.date(a, m, dia)).strftime("%Y%m%d"))] = "dia"
    return out
