"""Tasa base v2: acierto por origen estructurado y por tipo de hipótesis (FACTORES.jsonl).

No toca datos de mercado. Ver docs/research/generador_ronda2_20261211/TASA_BASE_V2.md.
"""
import collections
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ECO = re.compile(r"fomc|fed|cpi|nfp|macro|roll|fin de mes|fin_de_mes|rebalance|subasta|settlement|liquidaci|carry|flujo|vencimiento|expir|feriado|calendario|estacional|turn of|cierre de mes|dividend|t[eé]sor|auction|opex|cupon|cup[oó]n|funding|basis|base ", re.I)
REG = re.compile(r"rsi|media m|sma|ema|breakout|ruptura|orb|patr[oó]n|vela|nivel|pivote|bollinger|macd|cruce|retroceso|gap|sweep|barrido|absorci|imbalance|vwap|volumen", re.I)
DEN = ("EN_SEGUIMIENTO", "PISTA_VIVA", "NO_REPETIR")


def tipo(texto: str) -> str:
    e, g = bool(ECO.search(texto)), bool(REG.search(texto))
    if e and g:
        return "mixto"
    return "economico" if e else "regla" if g else "otro"


def tasas(filas):
    por_origen = collections.defaultdict(collections.Counter)
    por_tipo = collections.defaultdict(collections.Counter)
    for r in filas:
        if r.get("estado") not in DEN:
            continue
        o = r.get("origen") or ""
        o = o if o in ("sesion", "humano", "agente", "nico") else "otro"
        por_origen[o][r["estado"]] += 1
        por_tipo[tipo(" ".join(str(r.get(k, "")) for k in ("factor", "efecto", "donde")))][r["estado"]] += 1

    def resumen(d):
        return {k: {"n": sum(v.values()), "acierto": round(v["EN_SEGUIMIENTO"] / sum(v.values()), 3),
                    "no_repetir": round(v["NO_REPETIR"] / sum(v.values()), 3)} for k, v in d.items()}
    return {"por_origen": resumen(por_origen), "por_tipo": resumen(por_tipo)}


if __name__ == "__main__":
    filas = [json.loads(l) for l in open(RAIZ / "docs/research/FACTORES.jsonl", encoding="utf-8") if l.strip()]
    print(json.dumps(tasas(filas), indent=2, ensure_ascii=False))
