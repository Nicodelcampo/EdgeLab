"""Cierre de campaña por el sistema: números citados, documentos completos, idempotencia, y la guarda de que nada queda a medio cerrar."""
import json
import re
from pathlib import Path

import pytest

from edgelab.sdk import cierre_campana as CC

ROOT = Path(__file__).resolve().parents[1]
DESDE = 20261215            # la guarda rige para las campañas desde esta fecha


def _repo(tmp_path, **cambios):
    d = tmp_path / "docs/research/demo_20261216"; d.mkdir(parents=True)
    (d / "PREREGISTRO.md").write_text("x", encoding="utf-8")
    (d / "RESULTADO.json").write_text(json.dumps({"prueba": {"sharpe": 1.2, "p": 0.0122, "p_una_cola": 0.0122, "usd": -2355.0, "n": 1428}, "c": {"A|vol8|x": {"neto": 93}}, "v": [1, 2]}), encoding="utf-8")
    (tmp_path / CC.LIBRO_MEDIDO).write_text("# Libro\n\n## Viejo\n- algo\n", encoding="utf-8")
    (tmp_path / "docs/research/FACTORES.jsonl").write_text("", encoding="utf-8")
    L = CC.plantilla("DEMO_20261216") | dict(titulo="Demo", fecha="2026-12-16", familia="DEMO", veredicto="NO APTA: neto {{c/A|vol8|x/neto}}", gana="Sharpe {{prueba/sharpe}}, p {{prueba/p :.3f}}.",
        de_donde="De la señal.", hallazgos=["caída {{prueba/usd}} en {{prueba/n}} ops"], limites=["uno"], frecuencia="10 por mes", k68="no aplica", herramientas=[],
        factor=dict(id="F-DEMO", estado="SIN_FACTOR", factor="f", efecto="Sharpe {{prueba/sharpe}}", donde="DESC", siguiente="nada"), medido="Sharpe {{prueba/sharpe}}.", no_medido=["otra cosa"])
    L |= cambios; (d / "LECTURA.json").write_text(json.dumps(L, ensure_ascii=False), encoding="utf-8")
    return d


def test_cierre_completo_e_idempotente(tmp_path):
    d = _repo(tmp_path); r = CC.cerrar("demo_20261216", tmp_path); t = (d / "RESULTADO.md").read_text(encoding="utf-8")
    assert r["estado"] == "CERRADA" and r["factor"] == "agregado" and r["numeros_a_mano"] == []
    for x in ("Lectura en dos preguntas:", "Frecuencia:", "Diagnóstico de grilla:", "K68:", "Sharpe 1,2, p 0,012", "neto 93", "caída −2.355 en 1.428 ops", "| neto | 1,2 | 0,012 |"): assert x in t
    libro = tmp_path / CC.LIBRO_MEDIDO; a = libro.read_text(encoding="utf-8"); assert a.count("DEMO_20261216") == 3 and "## Viejo\n- algo" in a
    f = (tmp_path / "docs/research/FACTORES.jsonl").read_text(encoding="utf-8"); assert json.loads(f)["efecto"] == "Sharpe 1,2" and json.loads(f)["familia"] == "DEMO"
    CC.cerrar("demo_20261216", tmp_path)
    assert libro.read_text(encoding="utf-8") == a and (tmp_path / "docs/research/FACTORES.jsonl").read_text(encoding="utf-8") == f


def test_cita_inexistente_o_lectura_incompleta_cortan_sin_escribir(tmp_path):
    d = _repo(tmp_path, veredicto="{{prueba/sharp}}")
    with pytest.raises(SystemExit, match="cita inexistente"): CC.cerrar("demo_20261216", tmp_path)
    assert not (d / "RESULTADO.md").exists()
    L = json.loads((d / "LECTURA.json").read_text(encoding="utf-8")); L["de_donde"] = ""; (d / "LECTURA.json").write_text(json.dumps(L), encoding="utf-8")
    with pytest.raises(SystemExit, match="de_donde"): CC.cerrar("demo_20261216", tmp_path)


def test_no_pisa_un_resultado_escrito_a_mano_y_avisa_decimales(tmp_path):
    d = _repo(tmp_path, limites=["costo 5,5 pb"]); (d / "RESULTADO.md").write_text("a mano", encoding="utf-8")
    with pytest.raises(SystemExit, match="a mano"): CC.cerrar("demo_20261216", tmp_path)
    (d / "RESULTADO.md").unlink(); assert CC.cerrar("demo_20261216", tmp_path)["numeros_a_mano"] == ["5,5"]


def test_primera_vez_crea_la_plantilla(tmp_path):
    d = _repo(tmp_path); (d / "LECTURA.json").unlink(); r = CC.cerrar("demo_20261216", tmp_path)
    assert r["estado"] == "FALTA_LECTURA" and "prueba/sharpe" in r["citables"] and (d / "LECTURA.json").exists()


def test_abiertas(tmp_path):
    d = _repo(tmp_path); reg = tmp_path / "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl"
    reg.write_text(json.dumps({"campaign_id": "D", "note": "docs/research/demo_20261216/PREREGISTRO.md"}) + "\n", encoding="utf-8")
    assert [a["campania"] for a in CC.abiertas(tmp_path)] == ["demo_20261216"]
    CC.cerrar("demo_20261216", tmp_path); assert CC.abiertas(tmp_path) == []
    assert d.exists()


def test_abiertas_ve_la_tabla_corrida_fuera_de_la_carpeta(tmp_path):
    """La cadena de tablas escribe en docs/research/tablas/<familia>/: cinco campañas del 2026-12-02 figuraban «correr o descartar» ya corridas."""
    _repo(tmp_path); (tmp_path / "docs/research/demo_20261216/RESULTADO.json").unlink(); reg = tmp_path / "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl"
    reg.write_text(json.dumps({"campaign_id": "D", "family_id": "DEMO", "note": "docs/research/demo_20261216/PREREGISTRO.md"}) + "\n", encoding="utf-8")
    assert CC.abiertas(tmp_path)[0]["falta"] == "correr o descartar"
    t = tmp_path / "docs/research/tablas/DEMO/EXPLORACION.md"; t.parent.mkdir(parents=True); t.write_text("x", encoding="utf-8")
    assert "ya corrió" in CC.abiertas(tmp_path)[0]["falta"]


def test_ninguna_campania_nueva_queda_con_la_corrida_hecha_y_sin_cerrar():
    """Guarda del CI: si hay RESULTADO.json, la lectura, el factor y MEDIDO van en el mismo envío (2026-12-16: 5 campañas del 12-02 quedaron en el aire)."""
    mal = []; factores = (ROOT / "docs/research/FACTORES.jsonl").read_text(encoding="utf-8"); medido = (ROOT / CC.LIBRO_MEDIDO).read_text(encoding="utf-8")
    for p in ROOT.glob("docs/research/*/RESULTADO.json"):
        m = re.search(r"_(20\d{6})$", p.parent.name)
        if not m or int(m[1]) < DESDE or not (p.parent / "PREREGISTRO.md").exists(): continue
        n = p.parent.name
        if not list(p.parent.glob("RESULTADO*.md")): mal.append(f"{n}: sin RESULTADO.md")
        if f"docs/research/{n}/" not in factores: mal.append(f"{n}: sin entrada en FACTORES.jsonl")
        if n not in medido: mal.append(f"{n}: sin línea en MEDIDO / NO MEDIDO")
    assert not mal, "cerrar con `python -m edgelab cerrar <id>`:\n" + "\n".join(mal)


def test_todo_comando_del_cli_esta_en_el_mapa():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import mapa_recursos
    t = (ROOT / "docs/RECURSOS_EDGELAB.md").read_text(encoding="utf-8")
    assert all(f in t for f in mapa_recursos.comandos_cli())


def test_salidas_de_los_indices_existen():
    assert all((ROOT / s).is_file() for s in json.loads((ROOT / "config/indices.json").read_text(encoding="utf-8"))["salidas"])


def test_cierre_pone_current_al_dia(tmp_path):
    _repo(tmp_path); c = tmp_path / "docs/CURRENT.md"; c.write_text("# C\n\n**Fecha:** 2026-01-01\n**Corte:** 2026-01-01\n\n## Viejo\nx\n", encoding="utf-8")
    CC.cerrar("demo_20261216", tmp_path); a = c.read_text(encoding="utf-8"); CC.cerrar("demo_20261216", tmp_path)
    assert a.count("demo_20261216/RESULTADO.md") == 1 and "2026-01-01" not in a and "## Viejo" in a and c.read_text(encoding="utf-8") == a


def test_regla_apagada_exige_episodios(tmp_path):
    _repo(tmp_path, veredicto="se apagó en 2022")
    with pytest.raises(SystemExit, match="episodios"): CC.cerrar("demo_20261216", tmp_path)
