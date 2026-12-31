"""Inventario DESC de efectos parciales por contexto. Exportar con --write o consultar por mercado."""

import argparse
import csv
import io
import math
import re
from collections import Counter, defaultdict
from statistics import median
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = "docs/research/PARCIALES.csv"
PRECIO = "docs/research/matriz_precio_20261222/PRECIO.csv"
FX = "docs/research/patas_y_binarias_20261231/DEMORAS42.csv"
APORTE = "docs/research/memoria_20261231/APORTE43.csv"
CAMPOS = "mercado mecanismo contexto unidad n bruto costo neto cortes minimo estado origen fila".split()


def numero(valor):
    if valor in ("", None):
        return None
    x = float(valor)
    if not math.isfinite(x):
        raise ValueError("Medición no finita")
    return x


def clasificar(bruto, neto, cortes):
    if neto is None or not cortes or None in cortes:
        return "INCOMPLETO"
    if bruto is not None and bruto <= 0:
        return "SIN_BRUTO_POSITIVO"
    if min(cortes) <= 0:
        return "CAMBIA_DE_SIGNO" if max(cortes) > 0 else "CORTES_NO_POSITIVOS"
    if neto <= 0:
        return "SOLO_CONTEXTO" if bruto is not None else "SIN_NETO"
    return "REVISAR_COSTOS"


def adaptar(path, r):
    if path == PRECIO:
        ctx = "/".join(r[k] or "-" for k in ("fuente", "entrada", "salida", "stop"))
        cortes = [numero(r[k]) for k in ("bruto_pares", "bruto_impares", "bruto_2021")]
        return (
            r["mercado"],
            r["mecanismo"],
            ctx,
            "ATR20/op",
            r["n"],
            r["bruto"],
            r["costo"],
            "bruto_pares_impares_desde21",
            cortes,
        )
    if path == FX:
        ctx = "/".join(r[k] for k in ("grupo", "plazo", "demora", "empate", "pago"))
        w, ev = numero(r["acierto"]), numero(r["ev"])
        coste = w * (1 - int(r["pago"]) / 100)
        return (
            r["par"],
            "binaria",
            ctx,
            "stake/evento",
            r["n"],
            ev + coste,
            coste,
            "neto_hasta22_desde23_faltantes",
            [numero(r[k]) for k in ("hasta22", "desde23", "faltan_pierden")],
        )
    if path == APORTE:
        return (
            "GC" if r["pata"] == "oro" else "NQ",
            r["pata"],
            r["contexto"],
            "USD_total",
            r["activos"],
            None,
            None,
            "neto_hasta22_desde23_sin5",
            [numero(r[k]) for k in ("hasta22", "desde23", "sin5")],
        )
    raise ValueError(path)


def inventario(root=ROOT):
    vistos = set()
    for path in (PRECIO, FX, APORTE):
        with (root / path).open(encoding="utf-8", newline="") as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                m, h, c, u, n, b, k, t, v = adaptar(path, r)
                clave = (m, h, c, u)
                if clave in vistos or int(n) <= 0:
                    raise ValueError(f"Duplicado o sin observaciones {path}:{i}")
                vistos.add(clave)
                b, k = numero(b), numero(k)
                net = (
                    numero(r["aporte"])
                    if path == APORTE
                    else (None if None in (b, k) else round(b - k, 10))
                )
                estado = clasificar(b, net, v)
                if path == APORTE:
                    estado = (
                        "APORTE_EN_ROJOS"
                        if numero(r["en_rojos"]) > 0
                        else "RIESGO_COMUN"
                    )
                yield [
                    *clave,
                    n,
                    b,
                    k,
                    net,
                    t,
                    None if None in v else min(v),
                    estado,
                    path,
                    i,
                ]


def generar(root=ROOT):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(CAMPOS)
    for fila in inventario(root):
        w.writerow([round(x, 10) if isinstance(x, float) else x for x in fila])
    return s.getvalue()


def cola(root=ROOT):
    """Orden descriptivo entre grupos completos de precio. Conservar también las pérdidas."""
    grupos = defaultdict(list)
    for m, h, c, u, n, b, k, net, t, v, estado, path, i in inventario(root):
        if path == PRECIO:
            grupos[m, h, c.split("/")[0]].append(
                min(b, v) / k if None not in (b, v, k) and k > 0 else None
            )
    filas = []
    for clave, valores in grupos.items():
        if None not in valores:
            filas.append((median(valores), *clave, len(valores)))
    return sorted(filas, reverse=True)


def consultar(ws, root=ROOT):
    """Agrupar horarios del mismo mecanismo, sin seleccionar el mejor resultado."""
    path = root / OUT
    if not path.exists():
        return ["Inventario ausente. Ejecutar python tools/parciales.py --write."]
    claves = set(ws)
    for alias, m in (
        ("oro", "gc"),
        ("nasdaq", "nq"),
        ("yen", "usdjpy"),
        ("binarias", "binaria"),
    ):
        if alias in claves:
            claves.add(m)
    grupos = {}
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            m, h = r["mercado"], r["mecanismo"]
            if not claves.intersection((m.lower(), h.lower())):
                continue
            ctx = r["contexto"]
            if h == "binaria":
                ctx = "/".join(ctx.split("/")[:2])
            elif r["origen"] == PRECIO:
                ctx = ctx.split("/")[0]
            key = f"{m} {h} {ctx}"
            score = len(claves.intersection(re.findall(r"\w+", key.lower())))
            grupos.setdefault((score, key), Counter())[r["estado"]] += 1
    if not grupos:
        return []
    lineas = [
        f"DESC · {len(grupos)} grupos. Escenarios solapados. Prevalece NO_REPETIR. Ver {OUT}."
    ]
    for _, k in sorted(
        grupos,
        key=lambda a: (
            -a[0],
            -int("USD" in a[1] or " oro " in a[1] or " orb " in a[1]),
            a[1],
        ),
    )[:6]:
        lineas.append(
            f"- {k} · " + ", ".join(f"{n} {e}" for e, n in grupos[_, k].items())
        )
    return lineas


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    modo = p.add_mutually_exclusive_group()
    modo.add_argument("--write", action="store_true")
    modo.add_argument("--check", action="store_true")
    modo.add_argument("--cola", action="store_true")
    p.add_argument("consulta", nargs="*")
    args = p.parse_args()
    if args.cola:
        print("cobertura_mediana,mercado,mecanismo,fuente,celdas")
        for ratio, m, h, f, n in cola():
            print(f"{ratio:.6f},{m},{h},{f},{n}")
    elif args.write or args.check:
        datos = generar()
        if args.write:
            (ROOT / OUT).write_text(datos, encoding="utf-8", newline="")
        elif (
            not (ROOT / OUT).exists()
            or (ROOT / OUT).read_text(encoding="utf-8") != datos
        ):
            raise SystemExit("Regenerar PARCIALES.csv")
    else:
        print("\n".join(consultar([x.lower() for x in args.consulta])))
