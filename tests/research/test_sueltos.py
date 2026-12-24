import json
from pathlib import Path

from edgelab.research import sueltos as S


def _w(p: Path, t: str) -> Path:
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8"); return p


def _repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"; _w(r / "docs/research/vieja_20261220/RESULTADO.md", "x"); _w(r / "docs/research/media_20261220/PREREGISTRO.md", "x")
    _w(r / S.CONFIG, json.dumps({"desde": "2026-01-01", "fuentes": {"ag": {"informes": str(tmp_path / "brain/*/*.md"), "ignorar": ["task.md"], "contiene": "ver|cambió"}}, "max_bytes_adjunto": 1000}))
    return r


def test_worktrees_dice_que_falta(tmp_path):
    r = _repo(tmp_path); o = tmp_path / "otro"
    for c, f in (("vieja_20261220", "RESULTADO.md"), ("media_20261220", "RESULTADO.json"), ("nueva_20261221", "PREREGISTRO.md"), ("anterior_20251201", "RESULTADO.md")): _w(o / "docs/research" / c / f, "x")
    assert {x["campania"]: x["falta"] for x in S.en_worktrees(r, worktrees=[o])} == {"media_20261220": "acá faltan RESULTADO.json", "nueva_20261221": "no está en esta rama"}


def test_absorber_trae_lo_citado_y_deja_de_avisar(tmp_path):
    r = _repo(tmp_path); b = tmp_path / "brain/c1"; _w(b / "task.md", "ver"); _w(b / "personal.md", "otra cosa"); s = _w(b / "scratch/medir.py", "print(1)"); g = _w(b / "scratch/grande.json", "0" * 2000)
    malo = _w(b / "scratch/clave.json", '{"api_key": "abcdefghijk"}'); fuera = _w(tmp_path / "ajeno/otro.json", "{}")
    i = _w(b / "informe.md", "ver " + " ".join(f"[a](file:///{p.as_posix()})" for p in (s, g, malo, fuera)))
    assert [Path(x["archivo"]).name for x in S.informes_externos(r)] == ["informe.md"]
    x = S.absorber([str(i)], "ag", "2026-12-21", r); d = r / x["carpeta"]
    assert sorted(p.name for p in d.iterdir()) == ["MANIFIESTO.json", "informe.md", "medir.py.txt"] and set(x["omitidos"]) == {"grande.json", "clave.json"}
    assert (d / "informe.md").read_text(encoding="utf-8").startswith("Estado: HISTORICO")
    assert "file:///" not in (d / "informe.md").read_text(encoding="utf-8") and S.informes_externos(r) == []
    i.write_text("cambió", encoding="utf-8"); assert len(S.informes_externos(r)) == 1
