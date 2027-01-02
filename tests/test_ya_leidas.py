"""Guardas de la segunda vuelta contra la fricción (2026-12-30): lo ya leído se reconoce por sus días, y lo recordado se descarta si algo cambió."""
import json

import numpy as np
import pandas as pd

from edgelab.research import memoria_corta as MC
from edgelab.research import por_contenido as PC
from edgelab.sdk import ya_leidas as Y


def _raiz(tmp_path):
    g = np.random.default_rng(1); f = pd.date_range("2019-01-01", periods=400).strftime("%Y%m%d").astype(int)
    a = pd.Series(g.standard_normal(200), index=f[::2]); b = pd.Series(g.standard_normal(200), index=f[1::2]); (tmp_path / "docs/estrategias").mkdir(parents=True)
    pd.concat([s.rename("bruto").rename_axis("fecha").reset_index().assign(regla=n) for n, s in (("lote|A", a), ("lote|B", b))]).to_csv(tmp_path / "docs/estrategias/YA_LEIDAS.csv.gz", index=False); return a, g


def test_reconoce_la_misma_regla_con_otro_nombre_y_no_marca_una_ajena(tmp_path):
    """El error: REBALANCEO_60_40 pasó por nueva y era CAIDA_FUERTE, ya leída en REP."""
    a, g = _raiz(tmp_path); casi = a.iloc[:160] + .2 * g.standard_normal(160)
    assert Y.aviso(casi, tmp_path).startswith("LA MISMA APUESTA") and "lote / A" in Y.aviso(casi, tmp_path)
    assert Y.aviso(pd.Series(g.standard_normal(200), index=a.index), tmp_path) == ""


def test_toda_ficha_leida_esta_en_la_lista():
    q, _ = Y.leidas(); hay = set(pd.read_csv(Y.ROOT / "docs/estrategias/YA_LEIDAS.csv.gz").regla); falta = [f["id"] for f in q.values() if f["id"] not in hay]
    assert not falta, f"reglas leídas en REP u HOLDOUT que no están en YA_LEIDAS: {falta}. Correr: python -m edgelab leer --rehacer-leidas"


def test_lo_recordado_se_rehace_si_cambia_un_archivo(tmp_path):
    (tmp_path / "runs").mkdir(); f = tmp_path / "dato.txt"; f.write_text("1"); veces = []
    pide = lambda: PC.recordar("x", "k", lambda: veces.append(1) or int(f.read_text()), [f], tmp_path)
    assert (pide(), pide(), len(veces)) == (1, 1, 1)
    f.write_text("2"); assert (pide(), len(veces)) == (2, 2)
    f.unlink(); (tmp_path / "otro").write_text("")
    assert PC.recordar("y", "k", lambda: 7, [f], tmp_path) == 7                   # falta un archivo: calcula y no guarda


def test_analizar_no_reusa_un_texto_cambiado(tmp_path):
    (tmp_path / "runs").mkdir(); cod = tmp_path / "c.py"; cod.write_text("1"); u = lambda t, fn=len: PC.analizar("z", [("a", t)], fn, cod, raiz=tmp_path)["a"]
    assert u("hola") == 4 and u("hola", lambda x: 99) == 4 and u("holas") == 5
    cod.write_text("2"); assert u("holas", lambda x: 99) == 99                     # cambió el código que analiza


def test_buscar_entiende_otras_palabras(tmp_path):
    (tmp_path / "config").mkdir(); (tmp_path / "config/sinonimos.json").write_text(json.dumps(dict(grupos=[["oro", "gold", "metal amarillo"], ["noche", "madrugada"]])))
    g = MC.equivalentes("el metal amarillo de madrugada", tmp_path); assert g == [{"oro", "gold"}, {"noche", "madrug"}]
    p = MC.Indice(["oro de noche", "maiz de dia", "trigo"]).puntajes("el metal amarillo de madrugada", g); assert p[0] > 0 and p[1] == p[2] == 0


def test_dos_operaciones_del_mismo_dia_se_suman_y_los_mercados_se_promedian():
    """El error del 2026-12-30: ORB_NQ con dos stops en un día figuraba como uno, y por eso no se parecía a su propia lectura."""
    d = pd.DataFrame(dict(fecha=[1, 1, 1, 2], mercado=["NQ", "NQ", "ES", "NQ"], R=[-1., -1., 1., 3.]))
    from edgelab.sdk.lectura_ops import ganado_por_dia
    assert ganado_por_dia(d, "R").to_dict() == {1: -.5, 2: 3.} and ganado_por_dia(d.drop(columns="mercado"), "R").to_dict() == {1: -1., 2: 3.}


def test_una_regla_que_empieza_mas_tarde_se_reconoce_igual(tmp_path):
    a, _ = _raiz(tmp_path); assert Y.comparar(a.iloc[120:], tmp_path)[0][1] > .99
