"""La competencia entre ideas elige sin mirar ganancias y deja la mejor versión que entra en la cuenta."""
import json

import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import competencia as C
from edgelab.sdk import fichas as F
from edgelab.sinapsis import memoria as ME

ROOT = C.ROOT


def _ficha(i, hora="10:00", motivo="alguien tiene que comprar", **k): return dict(id=i, senal="SIEMPRE", ventana=[hora, "11:30"], mercados=["NQ", "RTY"], motivo=motivo, **k)


def _mundo(monkeypatch, tmp_path, media=0., vano=lambda desvio: False):
    """Operaciones inventadas: el desvío crece con las horas y NQ se mueve el doble que RTY. `media` es la ganancia: no debe cambiar nada."""
    dias = pd.date_range("2018-01-02", periods=500, freq="B").strftime("%Y%m%d").astype(int).to_numpy()
    def operaciones(fs, bloques, procesos=1, faltan=None):
        out = {}
        for f in fs:
            g = np.random.default_rng(sum(map(ord, f["ventana"][0] + f["id"].split("__")[0]))); h = C.minuto(f["ventana"][1]) - C.minuto(f["ventana"][0])
            out[f["id"]] = pd.concat([pd.DataFrame(dict(fecha=dias, mercado=m, clase="EVENTO", bruto=g.standard_normal(500) + media, usd=e * h ** .5, costo_usd=4., mae=-1., R=0.)) for m, e in (("NQ", 20.), ("RTY", 10.))], ignore_index=True)
        return out
    monkeypatch.setattr(C.F, "operaciones", operaciones); monkeypatch.setattr(C.F, "medidas", lambda i=None: {}); monkeypatch.setattr("edgelab.sdk.ya_leidas.comparar", lambda s, k=1, **_: [])
    ex = lambda dm, desvio, costo, fam: {k: dict(bruto_desc=1., veredicto="EN VANO" if vano(desvio) else "POSIBLE") for k in ("sola", "al_lado")}
    monkeypatch.setattr(C.Q, "exigencia", ex); monkeypatch.setattr(C.Q, "_orb", lambda: (np.arange(500), None, None))


def test_la_ganancia_no_cambia_quien_gana(monkeypatch, tmp_path):
    fs = [_ficha("A"), _ficha("B", "11:00"), _ficha("D", "09:45")]; r = []
    for media in (-1., 0., 3.): _mundo(monkeypatch, tmp_path, media); T = C.competir(fs); r.append((list(T.id), list(T.pasa), [json.dumps(f, sort_keys=True) for f in T.ficha]))
    assert r[0] == r[1] == r[2] and all(r[0][1])          # y ninguna sana queda afuera


def test_la_mejor_version_entra_en_la_cuenta(monkeypatch, tmp_path):
    """El error: elegía la de menor costo aunque dos contratos juntos no entraran, y descartaba la idea sin mirar las que sí."""
    _mundo(monkeypatch, tmp_path); libre = C.competir([_ficha("A")]).iloc[0]; assert libre.ficha["mercados"] == ["NQ"] and libre.ficha["ventana"][1] == "15:55"
    _mundo(monkeypatch, tmp_path, vano=lambda d: d > 250); x = C.competir([_ficha("A")]).iloc[0]; assert x.pasa and x.se_mueve_usd <= 250


def test_descarta_con_su_motivo(monkeypatch, tmp_path):
    _mundo(monkeypatch, tmp_path); T = C.competir([_ficha("A"), _ficha("SIN", "10:30", motivo=""), dict(_ficha("ROTA"), senal="DIA_EXTREMO")], quedan=3).set_index("id")
    assert "su tipo conservó" in C.tabla(T.reset_index()) and T.pasa.to_dict() == dict(A=True, SIN=False, ROTA=False) and T.porque["SIN"] == "sin motivo escrito" and T.porque["ROTA"].startswith("mal armada")
    monkeypatch.setattr("edgelab.sdk.ya_leidas.comparar", lambda s, k=1, **_: [("lote|VIEJA", .8, 100)]); x = C.competir([_ficha("A")]).iloc[0]; assert x.pasa and "VIEJA, ya leída" in x.aviso


def test_dos_ideas_que_son_la_misma_apuesta_se_miden_con_aviso(monkeypatch, tmp_path):
    _mundo(monkeypatch, tmp_path); monkeypatch.setattr(C, "_parecido", lambda a, b: .9); T = C.competir([_ficha("A"), _ficha("B", "11:00")], quedan=2); assert T.pasa.all() and T.aviso.str.contains("misma apuesta").sum() == 1


def test_guarda_lo_propuesto_y_no_compite_despues_de_medir(monkeypatch, tmp_path):
    _mundo(monkeypatch, tmp_path); d = tmp_path / "lote"; d.mkdir(); lote = dict(pregunta="¿?", fichas=[_ficha("A"), _ficha("B", "11:00"), _ficha("D", "09:45")]); (d / "FICHAS.json").write_text(json.dumps(lote), encoding="utf-8")
    assert C.toca(d); C.correr(d); assert json.loads((d / "PROPUESTAS.json").read_text(encoding="utf-8")) == lote and len(F.expandir(json.loads((d / "FICHAS.json").read_text(encoding="utf-8")))) == 6 and not C.toca(d)          # las tres como vinieron y las tres retocadas
    C.correr(d); assert json.loads((d / "PROPUESTAS.json").read_text(encoding="utf-8")) == lote                                  # repetir parte de lo propuesto, no de lo que quedó
    (d / "MEDIDAS.json").write_text("{}")
    with pytest.raises(ValueError, match="ya se midió"): C.correr(d)


def test_la_sinapsis_lee_solo_estrategias():
    """K83: YA_LEIDAS.csv.gz vive en la misma carpeta y cortaba `explorar` al final."""
    dias = np.array([int(x) for x in pd.date_range("2016-01-01", "2026-12-31").strftime("%Y%m%d")]); M = ME.curadas(ROOT, dias); hay = set(M.regla)
    assert "YA_LEIDAS" not in hay and {"ORB_NQ", "RUPTURA_PREVIA", "PANICO"} <= hay


def test_misma_senal_en_otro_mercado_con_otro_motivo_es_otra_idea(monkeypatch, tmp_path):
    """El error: de 24 ideas dos desaparecían sin aviso."""
    _mundo(monkeypatch, tmp_path); T = C.competir([_ficha("A"), dict(_ficha("B", motivo="otro obligado"), mercados=["RTY"])]); assert set(T.id) == {"A", "B"}
