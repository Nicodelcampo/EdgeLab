"""Lanzamiento congelado del evaluador de fuentes v3 (plan: docs/research/OPUS_EVALUADOR_FUENTES_V1_PLAN.md).

  python tools/evaluador/lanzamiento.py congelar <manifiesto.json>
  python tools/evaluador/lanzamiento.py verificar <manifiesto.json>
  python tools/evaluador/lanzamiento.py correr <manifiesto.json> --etapa calibracion|evaluacion --lote k --lotes n
         --salida <dir> [--intensidades <calibracion.jsonl>]

`congelar` fija de una vez el hash de todo el código importado de edgelab, del manifiesto de candidatos y de este
archivo, los parámetros, las semillas y la lista de mundos. `correr` se niega a correr si el hash de fuentes actual
difiere del congelado, o si la firma de generador_viable.py del manifiesto de candidatos no coincide. Cada línea de
salida lleva el hash de fuentes. La etapa de evaluación exige el archivo de calibración y registra su hash."""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(k, "1")
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
import numpy as np  # noqa: E402

from edgelab.discovery import evaluador_fuentes as E  # noqa: E402

SHA_CANDIDATOS = "c134162dc7854ce10c25a38c8c03abda42bc25a3bb2a5852c8fd8d16d465ac64"


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def parametros():
    return dict(semilla=20261220, niveles=[2, 4, 8], replicas_regimen=8, sorteos=999, semilla_detector=20261220,
                minimo=30, alfa=.05, alfa_regimen=.05, bloque=5, iteraciones=30, intensidad_ref=1.,
                replicas_calibracion=8, z_objetivo=3., factores=[.5, 1., 2.], tasa_umbral=.05)


def mundos(filas, prm):
    """Lista completa y ordenada de mundos: (rol, id, fuente, factor, semilla)."""
    S = prm["semilla"]
    out = []
    base = {(f["plantilla"], f["inst"]): f for f in filas if f["regimen"] == "base" and f["lado"] == "cont"}
    fu = {x["id"]: x for x in E.fuentes_de_prueba(filas)}
    for j, (pl, inst) in enumerate(sorted(base)):
        fid = f"P_{pl}_{inst}_base_cont"
        out += [("calibracion_intensidad", f"CI_{fid}_{i}", fid, 1., [S, 0, j, i]) for i in range(20)]
    out += [("calibracion_umbral", f"CU_nulo_{i}", "nulo", 0., [S, 1, i]) for i in range(300)]
    out += [("evaluacion", f"EV_nulo_{i}", "nulo", 0., [S, 2, i]) for i in range(300)]
    props = [x for x in fu.values() if x["clase"] == "propuesta"]
    for j, x in enumerate(props):
        for a, fac in enumerate(prm["factores"]):
            out += [("evaluacion", f"EV_{x['id']}_x{fac}_{i}", x["id"], fac, [S, 3, j, a, i]) for i in range(8)]
    otras = [x for x in fu.values() if x["clase"] in ("no_propuesta", "fuera")]
    for j, x in enumerate(otras):
        out += [("evaluacion", f"EV_{x['id']}_{i}", x["id"], 1., [S, 4, j, i]) for i in range(20)]
    for j, x in enumerate(E.fuentes_compartidas(filas)):
        out += [("evaluacion", f"EV_{x['id']}_{i}", x["id"], 1., [S, 5, j, i]) for i in range(20)]
    for j, x in enumerate(E.nulos_dependientes(filas)):
        out += [("evaluacion", f"EV_{x['id']}_{i}", x["id"], 1., [S, 6, j, i]) for i in range(100)]
    return [dict(rol=r, id=i, fuente=f, factor=fa, semilla=s) for r, i, f, fa, s in out]


def codigo():
    """Hash de cada módulo de edgelab importado por el evaluador (y de este archivo)."""
    import edgelab.discovery.banco_dr  # noqa: F401  (importados dentro de funciones)
    import edgelab.discovery.recuperacion_dr2  # noqa: F401
    arch = {Path(m.__file__).resolve() for n, m in list(sys.modules.items())
            if n.startswith("edgelab") and getattr(m, "__file__", None)}
    arch.add(Path(__file__).resolve())
    return {p.relative_to(RAIZ).as_posix(): _sha(p.read_bytes()) for p in sorted(arch)}


def _hash_fuentes(cod):
    return _sha(json.dumps(cod, sort_keys=True).encode())


def _filas():
    carpeta = RAIZ / "runs" / "puerta_fuentes_copia"
    m = E.cargar(carpeta, SHA_CANDIDATOS)
    return m, E.mapa(m)


def congelar(salida):
    m, filas = _filas()
    fir = E.firmas_locales(m, RAIZ)
    if fir.get("edgelab/research/generador_viable.py") is not True:
        raise SystemExit("generador_viable.py no coincide con la firma del manifiesto de candidatos")
    prm = parametros()
    ms = mundos(filas, prm)
    cod = codigo()
    datos = sorted((p.name, p.stat().st_size) for p in Path(os.environ.get("EDGELAB_M1NT8", "E:/EdgeLab-fabrica/data/m1nt8")).glob("*"))
    doc = dict(version=E.VERSION, candidatos=SHA_CANDIDATOS, firmas_dependencias=fir, parametros=prm, codigo=cod,
               hash_fuentes=_hash_fuentes(cod), numpy=np.__version__, datos=datos,
               mundos_por_rol={r: sum(x["rol"] == r for x in ms) for r in sorted({x["rol"] for x in ms})},
               hash_mundos=_sha(json.dumps(ms, sort_keys=True).encode()), n_mundos=len(ms))
    Path(salida).write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf8")
    print(json.dumps({k: doc[k] for k in ("hash_fuentes", "hash_mundos", "n_mundos", "mundos_por_rol")}, indent=1))


def verificar(manifiesto):
    doc = json.loads(Path(manifiesto).read_text(encoding="utf8"))
    m, filas = _filas()
    cod = codigo()
    prob = [k for k in set(cod) | set(doc["codigo"]) if cod.get(k) != doc["codigo"].get(k)]
    ms = mundos(filas, doc["parametros"])
    if _sha(json.dumps(ms, sort_keys=True).encode()) != doc["hash_mundos"]:
        prob.append("lista de mundos")
    if E.firmas_locales(m, RAIZ).get("edgelab/research/generador_viable.py") is not True:
        prob.append("firma de generador_viable.py")
    if prob:
        raise SystemExit("no coincide con lo congelado: " + ", ".join(sorted(prob)))
    return doc, filas, ms


def correr(manifiesto, etapa, lote, lotes, salida, intensidades=None):
    from edgelab.discovery import recuperacion_dr2 as X
    doc, filas, ms = verificar(manifiesto)
    prm = doc["parametros"]
    fu = {x["id"]: x for x in E.fuentes_de_prueba(filas) + E.fuentes_compartidas(filas) + E.nulos_dependientes(filas)}
    roles = ("calibracion_intensidad",) if etapa == "calibracion" else ("calibracion_umbral", "evaluacion")
    mios = [x for x in ms if x["rol"] in roles][lote::lotes]
    inten, hash_int = None, None
    if etapa == "evaluacion":
        b = Path(intensidades).read_bytes()
        hash_int = _sha(b)
        regs = [json.loads(x) for x in b.decode("utf8").splitlines() if x.strip()]
        por = {}
        for r in regs:
            por.setdefault(r["fuente"], []).append(r)
        inten = {fid.split("_")[1] + "_" + fid.split("_")[2]: E.intensidad_calibrada(rs, prm["intensidad_ref"], prm["z_objetivo"])
                 for fid, rs in por.items()}  # clave "D0830_ES"
    X._acelerar()
    datos = X.preparar(os.environ.get("EDGELAB_M1NT8", "E:/EdgeLab-fabrica/data/m1nt8"))
    Path(salida).mkdir(parents=True, exist_ok=True)
    with open(Path(salida) / f"{etapa}_{lote:03d}.jsonl.tmp", "w", encoding="utf8") as fh:
        for w in mios:
            f = fu[w["fuente"]]
            if w["rol"] == "calibracion_intensidad":
                r = E.mundo_calibracion(datos, filas, f, prm["intensidad_ref"], w["semilla"], prm["replicas_calibracion"])
            else:
                it = intensidad_de(f, inten, w["factor"])
                r = E.mundo_evaluacion(datos, filas, f, it, w["semilla"], tuple(prm["niveles"]), prm["replicas_regimen"],
                                       prm["sorteos"], prm["semilla_detector"], prm["minimo"], prm["alfa"],
                                       prm["alfa_regimen"], bloque=prm["bloque"], iteraciones=prm["iteraciones"])
            r.update(mundo=w["id"], rol=w["rol"], hash_fuentes=doc["hash_fuentes"], hash_intensidades=hash_int)
            print(json.dumps(r, ensure_ascii=False), file=fh, flush=True)
    os.replace(Path(salida) / f"{etapa}_{lote:03d}.jsonl.tmp", Path(salida) / f"{etapa}_{lote:03d}.jsonl")


def intensidad_de(fuente, inten, factor):
    """Intensidad declarada ex ante: propuesta y fuera usan la calibrada de su exposición e instrumento (compresión =
    la de su base) × factor; AEU (sin columna en el manifiesto) usa la mediana de las seis calibradas; compartidas y
    nulos dependientes reciben el dict por instrumento (cada componente aplica su propio factor)."""
    if E.es_nulo(fuente) and fuente["clase"] == "nulo":
        return 0.
    if "componentes" in fuente:
        pl = fuente["plantilla"]
        return {i: inten[f"{pl}_{i}"] for i in E.INSTRUMENTOS}
    clave = fuente["id"].split("_")[1] + "_" + fuente["inst"]
    base = inten.get(clave, float(np.median(list(inten.values()))))
    return base * factor


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=("congelar", "verificar", "correr"))
    ap.add_argument("manifiesto")
    ap.add_argument("--etapa", choices=("calibracion", "evaluacion"))
    ap.add_argument("--lote", type=int, default=0)
    ap.add_argument("--lotes", type=int, default=1)
    ap.add_argument("--salida")
    ap.add_argument("--intensidades")
    a = ap.parse_args()
    if a.accion == "congelar":
        congelar(a.manifiesto)
    elif a.accion == "verificar":
        d = verificar(a.manifiesto)[0]
        print("ok", d["hash_fuentes"], d["n_mundos"])
    else:
        correr(a.manifiesto, a.etapa, a.lote, a.lotes, a.salida, a.intensidades)
