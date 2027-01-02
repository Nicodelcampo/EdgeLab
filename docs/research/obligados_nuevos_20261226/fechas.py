"""Reduce lo bajado del BCE, el Banco de Japón y la SEC a fechas (públicas). Uso: fechas.py BAJADO.json"""
import json, sys
from pathlib import Path
import pandas as pd
d = json.loads(Path(sys.argv[1]).read_text()); e = pd.DataFrame(d["EMP"], columns=["emp", "utc"]); t = pd.to_datetime(e.utc, utc=True).dt.tz_convert("America/New_York"); h = t.dt.hour * 60 + t.dt.minute
q = (h >= 960) & (h <= 1015); x = e[q].assign(f=t[q].dt.strftime("%Y%m%d")).drop_duplicates(["emp", "f"])
Path(__file__).with_name("FECHAS.json").write_text(json.dumps(dict(BCE=[int(k) for k in d["BCE"]], BOJ=[int(k) for k in d["BOJ"]], BALANCES=sorted({int(k) for k in x.f})), indent=0), encoding="utf-8"); print(len(x), x.f.nunique())
