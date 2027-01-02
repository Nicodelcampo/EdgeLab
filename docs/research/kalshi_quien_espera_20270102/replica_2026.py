"""Pone lo bajado por bajar_2026.py en el formato de juntar.py y corre dichos.py sin tocarlo: marzo y julio (la que decide), febrero y mayo, y mes por mes. Uso: python replica_2026.py <carpeta de bajar_2026.py> <series.json> <salida.json>. K68: sin futuros."""
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

GRUPOS = {"marzo y julio": ["2026-03", "2026-07"], "febrero y mayo": ["2026-02", "2026-05"]}; P, AQUI = Path(sys.argv[1]), Path(__file__).parent; m = pd.read_parquet(P / "contratos.parquet").drop_duplicates("ticker"); t = pd.concat([pd.read_parquet(f) for f in sorted(P.glob("t-*.parquet"))], ignore_index=True); m = m[m.ticker.isin(t.ticker)]; S = {}
for mes in ("marzo y julio", "febrero y mayo", "2026-02", "2026-03", "2026-05", "2026-07"):
    x = m[m.cierre.str[:7].isin(GRUPOS.get(mes, [mes]))]; x = x.sort_values("ticker").reset_index(drop=True); d = P / f"formato-{mes.replace(chr(32), chr(95))}"; d.mkdir(exist_ok=True)
    x.assign(r=x.si.map({True: "yes", False: "no"})).drop(columns="si").to_parquet(d / "contratos.parquet"); o = t.merge(pd.DataFrame({"ticker": x.ticker, "id": x.index + 1}), on="ticker"); o = o[["id", "seg", "p", "n", "compra"]].rename(columns={"p": "precio"}); o.to_parquet(d / "ops-0000.parquet")
    r = subprocess.run([sys.executable, str(AQUI / "dichos.py"), str(d), sys.argv[2], str(d / "salida.json")], capture_output=True, text=True); S[mes] = json.loads((d / "salida.json").read_text()) if r.returncode == 0 else r.stderr[-800:]
    print("==", mes, len(x), "contratos", x.ev.nunique(), "eventos", len(o), "operaciones"); print("\n".join(f"{k}: {v}" for k, v in S[mes].items() if "serie" not in k) if isinstance(S[mes], dict) else S[mes])
Path(sys.argv[3]).write_text(json.dumps(S, indent=1, ensure_ascii=False))
