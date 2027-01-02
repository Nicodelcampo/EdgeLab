"""Compara la lectura con el código independiente de la lectura de REP del 23-dic (`orb_contexto_nq_rep_20261223/regla.py`, escrito desde los minutos), con el reloj corregido:
aquél resta un minuto suponiendo que la vela marca su final; acá se le entrega la hora corrida para que quede bien. Uso: verificar.py ensayo (DESC) | verificar.py (REP y HOLDOUT, después de leer).

K68: excluye — la comparación se hace sobre los días que operan las dos versiones; las que tocan un cambio de contrato se cuentan aparte."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import leer

DIR = Path(__file__).resolve().parent; S = importlib.util.spec_from_file_location("orb_vieja", DIR.parent / "orb_contexto_nq_rep_20261223/regla.py"); V = importlib.util.module_from_spec(S); S.loader.exec_module(V); original = pd.read_parquet; DATOS = leer.ROOT / "data/m1nt8"


def con_reloj(ruta, *a, **k):
    if "NQ_M1" not in str(ruta): return original(DATOS / "cboe_volatility_daily.parquet", *a, **k)
    d = original(ruta, columns=k["columns"]); d = d[(d.index >= "2016-01-01") & (d.index < "2026-09-30 21:00")]; return d.set_axis(d.index + pd.Timedelta(minutes=1))


pd.read_parquet = con_reloj; ensayo = sys.argv[1:] == ["ensayo"]; bloques = ("DESC",) if ensayo else ("REP", "HOLDOUT"); vieja = V.operaciones(bloques, str(DATOS / "NQ_M1_nonadj_utc.parquet")); pd.read_parquet = original; nueva = leer.operaciones(); out = {}
for b in bloques:
    a = vieja[(vieja.bloque == b) & (vieja.clase == "EVENTO")].groupby("fecha").agg(bruto=("bruto", "sum"), n=("R", "size")); c = nueva[(nueva.bloque == b) & (nueva.clase == "EVENTO")].set_index("fecha")[["bruto", "disparos"]]; J = a.join(c, how="outer", lsuffix="_a", rsuffix="_b"); T = J.dropna(); d = (T.bruto_a - T.bruto_b).abs()
    out[b] = dict(dias_independiente=len(a), dias_publicados=len(c), dias_comunes=len(T), iguales_a_un_centesimo=int((d <= .01).sum()), diferencia_media=round(float((T.bruto_a - T.bruto_b).mean()), 4), bruto_independiente=round(float(a.bruto.mean()), 4), bruto_publicado=round(float(c.bruto.mean()), 4), correlacion=round(float(np.corrcoef(T.bruto_a, T.bruto_b)[0, 1]), 4))
    print(b, out[b]); print(J[J.isna().any(axis=1)].head(12).to_string()); print(T[d > .01].head(8).to_string())
if not ensayo: (DIR / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
