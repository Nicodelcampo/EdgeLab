"""K68: excluye — sólo junta definiciones, no lee precios. Todas las fichas que el repo guardó en cualquier corrida, sin repetir (misma huella = misma regla)."""
import json, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(RAIZ / "opus_fed_macro_20261222"))
import senales_macro                                    # noqa: F401 — agrega en memoria las señales de esa tanda
from edgelab.sdk import fichas as F
FUERA = ("traslado_nq_20261228", "diez_mejores_rep_holdout_20261229", "treinta_mejores_rep_holdout_20261229")


def _lote(d):
    if isinstance(d, list) and d and isinstance(d[0], dict) and "senal" in d[0]: return {"fichas": d}
    if isinstance(d, dict): return d if "fichas" in d or "senales" in d else {"fichas": [d]} if "senal" in d and "ventana" in d else None


def fichas():
    """{huella: (carpeta, ficha completa)} y lo que no se pudo interpretar."""
    U, mal = {}, []
    for p in sorted(RAIZ.glob("*/*.json")):
        if p.parent.name in FUERA or p.stat().st_size > 5_000_000: continue
        try: d = _lote(json.loads(p.read_text(encoding="utf-8")))
        except ValueError: continue
        if d is None: continue
        if not isinstance(d.get("variantes", {}), dict) or not isinstance(d.get("senales", []), list): d = {"fichas": d.get("fichas", [])}      # ahí esos campos son una cuenta, no una grilla
        if not isinstance(d["fichas"] if "fichas" in d else [], list): continue
        try: L = F.expandir(d)
        except (KeyError, ValueError, TypeError, AttributeError) as e: mal.append((str(p.relative_to(RAIZ)), repr(e)[:80])); continue
        for x in L:
            try: g = F.completar({k: v for k, v in x.items() if k != "desde"}); U.setdefault(F.huella(g), (p.parent.name, g))
            except (KeyError, ValueError, TypeError) as e: mal.append((p.parent.name, x.get("id") if isinstance(x, dict) else "", repr(e)[:80]))
    for x in json.loads((RAIZ / "traslado_nq_20261228" / "ORIGEN.json").read_text(encoding="utf-8")): l = x.pop("lote"); U.setdefault(F.huella(F.completar(x)), (l, F.completar(x)))
    return U, mal


if __name__ == "__main__":
    U, mal = fichas(); print(len(U), "reglas distintas de", len({c for c, _ in U.values()}), "carpetas; sin interpretar", len(mal)); print(*mal[:12], sep="\n")
    import collections; print(collections.Counter(c for c, _ in U.values()).most_common(70)); print("varios dias", sum(bool(x.get("salida_dias")) for _, x in U.values())); print("celdas", sum(len(x["mercados"]) for _, x in U.values()))
