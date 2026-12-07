"""LUXIMB-REACCIONES: casos chicos a mano + paridad exacta Python ↔ JS del visor (si hay node)."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from edgelab.research import luximb_reacciones as R

JS = Path(__file__).resolve().parents[2] / "viewer" / "nt8_bridge" / "luximb_reacciones.js"


def _caso_soporte():
    # baja desde 110 hasta tocar la zona [99, 100] (pico bajo en 99.6), y rebota a 106
    lows = [109, 108, 107, 105, 103, 101, 99.6, 101, 102, 104, 105, 106, 106, 106]
    l = np.array(lows, float); h = l + 1.0; t = np.arange(len(l)) * 60.0
    zonas = [dict(id="Z", top=100.0, bottom=99.0, t0=-60.0)]
    return t, h, l, zonas


def test_reaccion_simple():
    t, h, l, z = _caso_soporte()
    r = R.reacciones(t, h, l, z, dict(R.DEFAULT, w=2, ida=3.0, vuelta=3.0, pen=0.5, tol=0.5))
    assert [(x["lado"], x["i"], x["zona"]) for x in r] == [(1, 6, "Z")]
    assert r[0]["k"] == 8 and r[0]["det_i"] == 8                     # vuelta: h[8]=103 >= 100+3


def test_penetracion_y_vida_cortan():
    t, h, l, z = _caso_soporte()
    assert R.reacciones(t, h, l, z, dict(R.DEFAULT, w=2, pen=0.1)) == []          # entró 0,4 de 1,0 de alto
    z2 = [dict(z[0], t0=-10_000 * 60.0)]
    assert R.reacciones(t, h, l, z2, dict(R.DEFAULT, w=2, pen=0.5)) == []         # zona vencida


def test_zona_que_nace_despues_no_cuenta():
    t, h, l, z = _caso_soporte()
    z2 = [dict(z[0], t0=t[6] + 1)]
    assert R.reacciones(t, h, l, z2, dict(R.DEFAULT, w=2)) == []


def _sintetico(seed=0, n=1500, nz=120):
    rng = np.random.default_rng(seed)
    c = 100 + np.cumsum(rng.normal(0.02, 0.6, n)); c = np.round(c, 2)
    h = c + np.round(rng.uniform(0, 0.8, n), 2); l = c - np.round(rng.uniform(0, 0.8, n), 2); t = np.arange(n) * 60.0
    zonas = []
    for q in range(nz):
        i = int(rng.integers(5, n - 5)); top = round(float(c[i] + rng.normal(0, 2)), 2)
        zonas.append(dict(id=f"z{q}", top=top, bottom=round(top - float(rng.uniform(0.1, 1.5)), 2), t0=float(t[i])))
    return t, h, l, zonas


def test_secuencias_existen_en_sintetico():
    t, h, l, z = _sintetico()
    d = R.detectar(t, h, l, z)
    assert d["reacciones"], "el sintético debería tener reacciones"
    for s in d["secuencias"]:
        rr = s["reacciones"]; assert len(rr) >= 2 and all(x["lado"] == s["lado"] for x in rr)
        assert all((b["precio"] - a["precio"]) * s["lado"] > 0 for a, b in zip(rr, rr[1:]))


@pytest.mark.skipif(shutil.which("node") is None, reason="sin node")
@pytest.mark.parametrize("seed,p", [(0, {}), (1, dict(w=2, pen=1.5, tol=0.0, ida=2, vuelta=5, M=60, n_min=3, gap=120)),
                                    (2, dict(w=5, vida=60, tendencia=0))])
def test_paridad_js(seed, p, tmp_path):
    t, h, l, z = _sintetico(seed)
    py = R.detectar(t, h, l, z, p)
    f = tmp_path / "in.json"; f.write_text(json.dumps(dict(t=t.tolist(), h=h.tolist(), l=l.tolist(), z=z, p=p)))
    code = ("const L=require(process.argv[1]);const d=JSON.parse(require('fs').readFileSync(process.argv[2]));"
            "process.stdout.write(JSON.stringify(L.detectar(d.t,d.h,d.l,d.z,d.p)))")
    js = json.loads(subprocess.run(["node", "-e", code, str(JS), str(f)], capture_output=True, text=True, check=True).stdout)
    assert js["version"] == py["version"]
    assert json.loads(json.dumps(py["reacciones"])) == js["reacciones"]
    assert json.loads(json.dumps(py["secuencias"])) == js["secuencias"]
