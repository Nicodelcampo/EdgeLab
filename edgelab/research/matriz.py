"""Matriz de conocimiento, capa de precio: qué hace cada mercado a cada hora, contra su costo (docs/MATRIZ_CONOCIMIENTO.md).

La tabla (`PRECIO.csv`) trae bruto y costo por mercado × mecanismo × hora × salida, en ATR20, sólo DESC. El bruto medido casi todo es
ruido: `estimar` lo contrae hacia sus parientes (mismo mecanismo, mercado y hora) con la porción que se repite entre años pares e
impares. `examen` comprueba que lo contraído predice los años que no vio mejor que el dato crudo, que cero y que la media general.
Consultarla cuenta como mirar: `consultar` devuelve cuántas casillas se compararon.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

TABLA = Path("docs/research/matriz_precio_20261222/PRECIO.csv")
IDEAS = Path("docs/research/cien_ideas_20261222/IDEAS.csv")
SUGERENCIAS = Path("docs/research/factores_transferibles_20261223/SUGERENCIAS.csv")
NUMEROS = ("n", "ops_mes", "bruto", "desvio", "costo", "bruto_pares", "bruto_impares", "bruto_2021")


def leer(raiz: Path) -> dict[str, np.ndarray]:
    with open(Path(raiz) / TABLA, encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    d = {c: np.array([x[c] for x in filas]) for c in filas[0] if c not in NUMEROS}
    d |= {c: np.array([float(x[c] or "nan") for x in filas]) for c in NUMEROS}
    d["tipo"] = np.array([m.rstrip("0123456789h") if m.startswith("RUPT") else m for m in d["mecanismo"]])
    return d


def _parientes(y: np.ndarray, grupos: list[np.ndarray], vueltas: int = 8) -> np.ndarray:
    """Media general + efectos aditivos de cada grupo, contraídos por su tamaño (ajuste por turnos)."""
    mu = np.full(len(y), y.mean()); ef = [np.zeros(len(y)) for _ in grupos]
    for _ in range(vueltas):
        for k, g in enumerate(grupos):
            r = y - mu - sum(e for j, e in enumerate(ef) if j != k)
            n = np.bincount(g); m = np.bincount(g, r) / np.maximum(n, 1)
            ruido = np.bincount(g, (r - m[g]) ** 2) / np.maximum(n - 1, 1) / np.maximum(n, 1)
            senal = max(float(np.average(m**2, weights=n) - np.average(ruido, weights=n)), 0.0)
            ef[k] = (m * senal / np.maximum(senal + ruido, 1e-12))[g]
    return mu + sum(ef)


def _grupos(d: dict[str, np.ndarray]) -> list[np.ndarray]:
    pares = (("tipo",), ("tipo", "mercado"), ("tipo", "entrada"))
    return [np.unique(["|".join(t) for t in zip(*(d[c] for c in p))], return_inverse=True)[1].ravel() for p in pares]


def estimar(d: dict[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray, float]:
    """(bruto esperado, desvío de esa estimación, porción propia que se conserva)."""
    g = _grupos(d); base = _parientes(d["bruto"], g)
    bp, bi = _parientes(d["bruto_pares"], g), _parientes(d["bruto_impares"], g)   # cada mitad contra su propia base: si no, el ruido se filtra
    propia = max(float(np.mean((d["bruto_pares"] - bp) * (d["bruto_impares"] - bi))), 0.0)
    ruido = d["desvio"] ** 2 / d["n"]
    k = propia / (propia + ruido) if propia > 0 else np.zeros(len(base))
    error_base = float(np.mean((bp - bi) ** 2)) / 4                          # cuánto cambia la base entre mitades de años
    return base + k * (d["bruto"] - base), np.sqrt(k * ruido + error_base), float(np.mean(k))


def examen(d: dict[str, np.ndarray]) -> dict[str, float]:
    """Error cuadrático (×1e6) al predecir una mitad de los años con la otra; promedio de los dos sentidos."""
    e = {"cero": 0.0, "media": 0.0, "crudo": 0.0, "parientes": 0.0}
    for de, a in (("bruto_pares", "bruto_impares"), ("bruto_impares", "bruto_pares")):
        x, y = d[de], d[a]
        for n, p in (("cero", 0 * x), ("media", x.mean()), ("crudo", x), ("parientes", _parientes(x, _grupos(d)))):
            e[n] += float(np.mean((y - p) ** 2)) * 5e5
    return e


def consultar(d: dict[str, np.ndarray], mercado: str | None = None, mecanismo: str | None = None, entrada: str | None = None, tope: int = 12) -> tuple[list[dict], int]:
    bruto, sd, _ = estimar(d); ok = np.ones(len(bruto), bool)
    if mercado: ok &= np.char.upper(d["mercado"]) == mercado.upper()
    if mecanismo: ok &= np.char.startswith(np.char.upper(d["mecanismo"]), mecanismo.upper())
    if entrada: ok &= d["entrada"] == entrada
    i = np.flatnonzero(ok); i = i[np.argsort(-(np.abs(bruto) - d["costo"])[i], kind="stable")][:tope]   # el signo dice el lado: se puede operar al revés
    return [{**{c: str(d[c][j]) for c in ("mercado", "mecanismo", "entrada", "salida", "stop")}, "ops_mes": float(d["ops_mes"][j]), "medido": float(d["bruto"][j]),
             "esperado": float(bruto[j]), "sd": float(sd[j]), "costo": float(d["costo"][j]), "neto": float(abs(bruto[j]) - d["costo"][j])} for j in i], int(ok.sum())


def buscar_ideas(raiz: Path, texto: str = "", mercado: str | None = None) -> list[dict[str, str]]:
    """Capa de ideas: la mejor variante de cada idea ya medida que nombra todas las palabras pedidas, de mayor a menor t neto."""
    with open(Path(raiz) / IDEAS, encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    palabras = texto.lower().split(); mejor: dict[str, dict[str, str]] = {}
    for x in filas:
        if any(w not in f"{x['nombre']} {x['familia']}".lower() for w in palabras): continue
        if mercado and mercado.upper() not in x["mercados"].split(): continue
        if x["idea"] not in mejor or float(x["t"]) > float(mejor[x["idea"]]["t"]): mejor[x["idea"]] = x
    return sorted(mejor.values(), key=lambda x: -float(x["t"]))


def sugerir(raiz: Path, texto: str = "", mercado: str | None = None) -> list[dict[str, str]]:
    """Capa de sugerencias: qué factor probar en qué regla. Primero los que apuntan al mismo lado en las dos mitades de meses, después por neto esperado."""
    with open(Path(raiz) / SUGERENCIAS, encoding="utf-8", newline="") as f:
        filas = [x for x in csv.DictReader(f) if texto.lower() in f"{x['regla']} {x['factor']}".lower() and (not mercado or x["mercado"].upper() == mercado.upper())]
    return sorted(filas, key=lambda x: (-int(x["coincide"]), -float(x["neto_esperado"])))
