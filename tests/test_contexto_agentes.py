"""El contexto de los agentes no se pierde: aviso al compactar, tanda anotada, datos con su lugar y pedidos con estado."""
import json
from pathlib import Path

import pytest

from edgelab.research import contexto_agentes as CA

ROOT = Path(__file__).resolve().parents[1]


def _copia(tmp_path):
    for f in ("config/contexto_agentes.json", "config/datasets_locales.json", "docs/research/FACTORES.jsonl"):
        d = tmp_path / f; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes((ROOT / f).read_bytes())
    (tmp_path / "docs/transferencias").mkdir(); return tmp_path


def test_el_aviso_corre_tambien_al_compactar():
    m = [h["matcher"] for h in json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"]]
    assert all(any(x in k.split("|") for k in m) for x in ("startup", "resume", "clear", "compact"))


def test_resumen_trae_lo_que_no_se_puede_perder():
    r = CA.resumen(); assert all(x in r for x in ("EN CURSO", "Sigue:", "DECISIONES VIGENTES", "YA GASTADOS", "LO ÚLTIMO MEDIDO")) and len(r) < 9000


def test_medir_sin_anotar_avisa_y_anotar_lo_arregla(tmp_path):
    r = _copia(tmp_path); f = r / "docs/research/FACTORES.jsonl"
    with f.open("a", encoding="utf-8") as h: h.write(json.dumps(dict(id="F-NUEVO", fecha="2030-01-01", estado="NO_REPETIR")) + "\n")
    assert "F-NUEVO" in CA.atrasado(r)
    CA.anotar("se midió F-NUEVO", "seguir con otra", "una herramienta", decision="una nueva", gastada="F-NUEVO", raiz=r)
    assert CA.atrasado(r) is None and CA.leer(r)["decisiones"][-1]["que"] == "una nueva" and "F-NUEVO" in CA.leer(r)["lecturas_gastadas"]
    assert CA.leer(r)["mejoras"][-1]["que"] == "una herramienta" and "una herramienta" in CA.resumen(r)
    with pytest.raises(ValueError): CA.anotar(en_curso="sin decir qué sigue", raiz=r)
    with pytest.raises(ValueError): CA.anotar("sin mejora", "seguir", raiz=r)


def test_el_vix_ya_pedido_aparece_con_su_fecha_y_su_lugar():
    """El 2026-12-29 se iba a pedir de nuevo el VIX por minuto, ya respondido dos días antes."""
    r = CA.datos(["vix", "minuto"]); assert "edgelab-vix-m1-20261227" in r and "2022-10-06" in r and "PEDIDO_DATOS_2026-12-27_vix_minuto.md" in r


def test_datasets_y_pedidos_completos():
    D = json.loads((ROOT / "config/datasets_locales.json").read_text(encoding="utf-8"))["datasets"]; assert len({x["id"] for x in D}) == len(D)
    assert not [x["id"] for x in D if not (x.get("ruta") and x.get("corte_temporal") and x.get("acceso_agente"))]
    assert not [a for a, s in CA.pedidos() if s == "SIN ESTADO"]


def test_el_enfoque_llega_en_cada_mensaje_a_los_tres_agentes():
    """Pedido de Nico (2026-12-29): que el enfoque se considere en cada mensaje, con cualquier agente."""
    import os, subprocess, sys
    texto = (ROOT / "config/enfoque.md").read_text(encoding="utf-8").strip()
    for d in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"): t = (ROOT / d).read_text(encoding="utf-8"); assert texto in t and len(t.encode()) < 24_000          # Antigravity corta en 24.000 bytes
    for f, ev in ((".claude/settings.json", "UserPromptSubmit"), (".codex/hooks.json", "UserPromptSubmit"), (".gemini/settings.json", "BeforeAgent")):
        c = json.loads((ROOT / f).read_text(encoding="utf-8"))["hooks"][ev][0]["hooks"][0]["command"]; assert f"tools/enfoque.py {ev}" in c
        r = subprocess.run([sys.executable, "tools/enfoque.py", ev], cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "ascii"}); s = json.loads(r.stdout)["hookSpecificOutput"]
        assert s["hookEventName"] == ev and s["additionalContext"].startswith(texto)


def test_toda_carpeta_de_holdout_leida_esta_anotada():
    """2026-12-30: se propuso mejorar el Donchian de oro sin ver que su HOLDOUT ya se había leído; la lista de gastadas no lo nombraba. Al agregar una carpeta acá, sumar también la regla a `lecturas_gastadas`."""
    import json
    from pathlib import Path
    R = Path(__file__).resolve().parents[1]; c = json.loads((R / "config/contexto_agentes.json").read_text(encoding="utf-8"))
    hay = {x.name for x in (R / "docs/research").iterdir() if x.is_dir() and "holdout" in x.name.lower() and (list(x.glob("RESULTADO*")) or list(x.glob("LECTURA*")))}
    assert not hay - set(c["carpetas_de_lectura"]), f"lecturas sin anotar: {sorted(hay - set(c['carpetas_de_lectura']))}"
    assert "DONCHIAN de oro" in " ".join(c["lecturas_gastadas"])
