from tools import evidencia as ev


def test_catalogo_separa_reglas_y_versiones():
    records = {}
    ev.collect(records, "a", "1", {"T": "old"})
    ev.collect(records, "b", "2", {"T": "new", "Z": "old"})
    ev.collect(records, "c", "3", {"T": "old"})
    assert records == {("T", "old"): ("a", "1"), ("T", "new"): ("b", "2"), ("Z", "old"): ("b", "2")}


def test_remoto_nuevo_y_avance():
    assert ev.changes({"a":"1","b":"2","c":"3"}, {"a":"1","b":"4","d":"5"}) == {"b":"4","d":"5"}


def test_solo_documentos():
    raw = "100644 abc 0\tdocs/una ruta.md\0" + "100644 def 0\tdocs/OPS.csv.gz\0" + "100644 ghi 0\tdocs/FACTORES.jsonl\0"
    assert ev.entries(raw) == {"docs/una ruta.md":"abc", "docs/FACTORES.jsonl":"ghi"}


def test_avisa_sin_sobrescribir(tmp_path, monkeypatch):
    history = tmp_path / "history.csv"
    monkeypatch.setattr(ev, "HISTORY", history)
    monkeypatch.setattr(ev, "REFS", tmp_path / "refs.json")
    monkeypatch.setattr(ev, "git", lambda *args: "100644 aaa 0\tdocs/T.md\0")
    monkeypatch.setattr(ev, "tree", lambda sha: {"docs/T.md":sha})
    monkeypatch.setattr(ev.subprocess, "run", lambda *a, **kw: type("OK", (), {"returncode":0}))
    assert ev.refresh({}, {"a":"aaa"}, False) == 0
    assert ev.refresh({}, {"a":"bbb"}, False) == 1
    assert not history.exists()
    assert ev.refresh({}, {"a":"bbb"}, True) == 0
    assert ev.refresh({}, {"a":"bbb"}, False) == 0
    assert ev.refresh({}, {"a":"ccc"}, False) == 1
