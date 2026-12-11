#!/usr/bin/env python3
"""Cartera cripto congelada en TERMINAL (>= 2026-10-01) y su forward: arma el kernel, lo lanza en Kaggle y trae el resultado.
  python tools/cripto_terminal.py abrir <commit>            # registra la apertura (acta + plan K27) y lanza 2026-10-01 → 2026-11-30
  python tools/cripto_terminal.py traer <slug_sufijo>
Acta: docs/research/cripto_combo_holdout_a5_20261205/ACTA_TERMINAL.md."""
import base64, io, json, subprocess, sys, time, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
FAMILIA = "CRIPTO_COMBO_HOLDOUT_A5"; CID = "cripto_combo_holdout_a5_20261205"; ACTA = "docs/research/cripto_combo_holdout_a5_20261205/ACTA_TERMINAL.md"  # CID: continuación de la apertura existente (Nico 2026-12-11)
KS = "nicolasbuttaro/edgelab-cripto-terminal"; OUT = ROOT / "docs/research/cripto_combo_holdout_a5_20261205/terminal"
DS = ["nicolasbuttaro/edgelab-cripto-pit-desarrollo", "nicolasbuttaro/edgelab-cripto-terminal-sellado"]
STUB = "def exigir_contada(*a, **k):\n    return None  # en el kernel el conteo se exige localmente antes de abrir\n"
ARCHIVOS = ["edgelab/__init__.py", "edgelab/cripto_builder_4h.py", "edgelab/cripto_builder_flujo.py", "edgelab/cripto_builder_v2.py",
            "edgelab/cripto_simulador.py", "edgelab/holdout.py", "edgelab/instruments.py", "tools/cripto_ofi_20261127.py", "tools/cripto_pit_v2.py",
            "docs/research/cripto_builder_v2_20261205/RESULTADO.json", "docs/research/cripto_builder_4h_20261205/RESULTADO.json"]


def construir(env):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for a in ARCHIVOS: z.write(ROOT / a, a)
        z.writestr("tools/registro_global.py", STUB)
    pre = "import os\nos.environ.update(" + repr({k: str(v) for k, v in env.items()}) + ")\nBUNDLE_B64 = " + repr(base64.b64encode(b.getvalue()).decode()) + "\n"
    k = ROOT / "data/cripto_terminal_kernel.py"; k.write_text(pre + (ROOT / "tools/kaggle_grilla/cripto_terminal_main.py").read_text(encoding="utf-8"), encoding="utf-8")
    return k


def abrir(commit, desde="2026-10-01", hasta="2026-11-30"):
    from edgelab.research import holdout_ventanas as HV
    plan = json.loads((ROOT / "docs/research/cripto_combo_holdout_a5_20261205/PLAN_TERMINAL.json").read_text())
    if (pr := HV.problemas(FAMILIA, 20261001, CID)): raise SystemExit("no se abre: " + "; ".join(pr))
    if not any(r.get("tipo") == "continuacion" and r["cid"] == CID for r in HV.leer()):     # misma apertura: registrar_apertura sería no-op
        with HV.LIBRO.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(dict(tipo="continuacion", familia=FAMILIA, cid=CID, desde=20261001, plan=plan, acta=ACTA,
                                    decision="Nico 2026-12-11: TERMINAL como continuación con e-proceso", ts=time.time()), ensure_ascii=False) + "\n")
    k = construir(dict(DESDE=desde, HASTA=hasta, ACTA_JSON=json.dumps(dict(acta=ACTA, commit=commit, familia=FAMILIA, cid=CID))))
    slug = f"{KS}-{hasta.replace('-', '')}"
    cmd = [sys.executable, "tools/kaggle_kernel.py", "push", "--slug", slug, "--title", f"edgelab cripto terminal {hasta}", "--script", str(k)]
    for d in DS: cmd += ["--dataset", d]
    subprocess.run(cmd, cwd=ROOT, check=True); print(slug)


def traer(sufijo):
    d = OUT / sufijo; d.mkdir(parents=True, exist_ok=True)
    for f in ("RESUMEN.json", "SERIES_TERMINAL.csv"):
        subprocess.run([sys.executable, "tools/kaggle_kernel.py", "output", "--slug", f"{KS}-{sufijo}", "--file", f, "--out", str(d / f)], cwd=ROOT, check=True)
    print((d / "RESUMEN.json").read_text()[:2000])


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
