"""Antecedentes mira las ramas abiertas (2026-12-11): la subasta del Tesoro se midió dos veces el mismo día en dos familias
(PR 205 y PR 211) porque la ficha solo veía la rama propia. Sin red, la ficha lo dice y sigue."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import antecedentes as A  # noqa: E402

PRS = [{"pr": 211, "rama": "claude/generador-ronda2-20261211", "titulo": "ronda 2",
        "prereg": [{"ruta": "docs/research/subastas_tesoro_20261211/PREREGISTRO.md",
                    "texto": "# SUBASTAS-TESORO — ciclo de subastas del Tesoro en ZN y ZB\n"},
                   {"ruta": "docs/research/cot_liquidez_20261211/PREREGISTRO.md", "texto": "# COT — informe semanal de la CFTC\n"}],
        "factores": [{"id": "F-SUBASTAS-TESORO-CICLO", "estado": "NO_REPETIR", "factor": "ciclo de subastas del Tesoro en ZN y ZB"}]}]


def test_encuentra_la_misma_idea_en_otra_rama():
    md, corto = A.ramas_abiertas(A.palabras("subasta del tesoro ZN ZB"), fuente=lambda: PRS)
    texto = "\n".join(md)
    assert "subastas_tesoro_20261211" in texto and "F-SUBASTAS-TESORO-CICLO" in texto
    assert "cot_liquidez" not in texto  # no se parece
    assert "subastas_tesoro_20261211 (PR 211)" in corto


def test_sin_parecidos_y_sin_red():
    md, corto = A.ramas_abiertas(A.palabras("momentum de cripto los domingos"), fuente=lambda: PRS)
    assert corto == "ninguna" and any("Ninguna rama" in l for l in md)

    def caida():
        raise RuntimeError("sin gh")
    md, corto = A.ramas_abiertas(["tesoro"], fuente=caida)
    assert corto == "sin consultar" and any("No se pudo consultar" in l for l in md)


def test_la_linea_final_cita_las_ramas():
    linea = [l for l in A.ficha("subasta del tesoro ZN ZB", fuente=lambda: PRS).splitlines() if l.startswith("Antecedentes:")][-1]
    assert "ramas abiertas: subastas_tesoro_20261211 (PR 211)" in linea
    assert "ramas abiertas" not in A.ficha("subasta del tesoro", ramas=False).splitlines()[-1]


def test_fuentes_historicas_y_factores_vigentes(tmp_path):
    f=tmp_path/"docs/evidencia/procedencia.csv"
    f.parent.mkdir(parents=True)
    f.write_text("ruta,rama,fuente\ndocs/research/binarias_20261230/IDEAS.md,otra,idea\n"
                 "docs/research/binarias_20261230/EXPLORACION.md,otra,estudio\n",encoding="utf-8")
    hits=A.referencias_ramas(["binarias"],tmp_path)
    assert [r["fuente"] for r in hits]==["estudio"]
    libro=tmp_path/"memoria.jsonl"
    libro.write_text('{"id":"a","estado":"NO_REPETIR","factor":"yen binaria"}\n'
                     '{"id":"b","reemplaza":"a","factor":"yen binaria"}\n'
                     '{"id":"c","factor":"yen yen yen yen"}\n',encoding="utf-8")
    assert [r["id"] for r in A.factores_relevantes(["yen","binaria"],libro)]==["b","c"]


def test_cache_pr_invalida_ambas_puntas(tmp_path,monkeypatch):
    (tmp_path/"runs").mkdir()
    llamadas=[]
    def gh(ruta):
        llamadas.append(ruta)
        return [{"filename":"docs/research/nuevo/EXPLORACION.md","patch":"@@ -0 +1 @@\n+# Yen","status":"added"}]
    monkeypatch.setattr(A,"_gh",gh)
    pr=dict(number=5,base=dict(sha="b"),head=dict(sha="h",ref="rama"),title="t")
    for _ in range(2):
        assert A._leer_pr("repo",pr,tmp_path)["prereg"][0]["texto"]=="# Yen"
    assert len(llamadas)==1
    for punta in ["head","base"]:
        pr[punta]["sha"]+="2"
        A._leer_pr("repo",pr,tmp_path)
    assert len(llamadas)==3


def test_presupuesto_no_infiere_muestra_libre(tmp_path,monkeypatch):
    monkeypatch.setattr(A,"R",tmp_path)
    texto=" ".join(A.presupuesto("PRUEBA_A5"))
    assert "limpia para el linaje" not in texto
    assert "a5_bloque" in texto and "TERMINAL" in texto and "uso desconocido" in texto
