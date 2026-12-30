"""El panorama que recibe el agente al abrir: al día, completo, que entre en el contexto y que nombre cosas que existen."""
import json
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pandas as pd
import pytest

from edgelab.research import panorama as P
from edgelab.sdk.lectura_ops import de_estrategia

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def pagina() -> str: return P.pagina(RAIZ)


def test_esta_al_dia(pagina):
    assert (RAIZ / "docs/PANORAMA.md").read_text(encoding="utf-8") == pagina, "correr python tools/panorama.py --write"


def test_cada_parte_entra_en_el_contexto():
    for q in ("estrategias", "datos"):
        t = subprocess.run([sys.executable, "tools/panorama.py", "--parte", q], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", check=True).stdout
        assert 1000 < len(t) <= P.TOPE, f"la parte {q} tiene {len(t)} caracteres: el gancho la cortaría"


def test_estan_todas_las_estrategias_y_todos_los_datos(pagina):
    A = json.loads((RAIZ / "docs/estrategias/AUDITORIA.json").read_text(encoding="utf-8")); assert all(f"| {k} |" in pagina for k in A)
    assert {d["id"] for d in P.permitidos(RAIZ)} == set(json.loads((RAIZ / "config/panorama.json").read_text(encoding="utf-8"))["datos"])


def test_lo_que_nombran_las_recetas_existe():
    t = " ".join(b for _, b in json.loads((RAIZ / "config/panorama.json").read_text(encoding="utf-8"))["recetas"]); r = re.findall(r"`(\w+)\.(\w+)", t)
    assert len(r) > 5 and all(hasattr(import_module(f"edgelab.sdk.{m}"), f) for m, f in r if m != "edgelab")
    assert all(hasattr(import_module("edgelab.sdk.variantes"), f) for f in ("preparar", "elegir_afuera", "prueba_neutra"))
    ayuda = subprocess.run([sys.executable, "-m", "edgelab", "--help"], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8").stdout
    for c in ("donde", "buscar", "exige", "armar", "leer", "trasladar", "aporte", "potencia", "bloquear", "puerta", "datos", "codigo", "nota"): assert re.search(rf"\b{c}\b", ayuda), c


def test_el_costo_de_cada_lista_es_el_de_la_auditoria():
    """K82: se reconstruía desde U y en las reglas con stop daba hasta siete veces menos."""
    A = json.loads((RAIZ / "docs/estrategias/AUDITORIA.json").read_text(encoding="utf-8"))
    for k, x in A.items():
        p = RAIZ / "docs/estrategias" / f"{k}.csv.gz"
        if not p.exists(): continue
        o = de_estrategia(pd.read_csv(p)); assert abs(o.costo.mean() - x["costo"]) < 2e-4 and abs(o.R.mean() - x["neto"]) < 2e-4, k
        v = (o.precio_salida - o.precio_entrada) * o.lado.map({"COMPRA": 1, "VENTA": -1}) / o.R_puntos; assert (v - o.bruto).abs().max() < .02, k


def test_una_lista_sin_costo_no_se_adivina():
    with pytest.raises(ValueError, match="rehacerla"): de_estrategia(pd.DataFrame(dict(sesion=[20200102], U=[100.], R_bruto=[.1], mercado=["NQ"])))
