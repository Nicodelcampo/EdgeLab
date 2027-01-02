"""Ticks al contado por mes de sesión: ni un tick reservado, ni de otro día, y el segundo bien resumido."""
import json

import numpy as np
import pandas as pd
import pytest

from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS
from tools import ticks_forex as TF


def _dia(carpeta, dia, horas, bid=1.1):
    carpeta.mkdir(exist_ok=True); t = [pd.Timestamp(f"{dia}T{h}").value for h in horas]; n = len(t)
    pd.DataFrame(dict(time_utc_ns=t, bid=np.full(n, bid), ask=np.full(n, bid + .0001), bid_vol=1., ask_vol=1.)).to_parquet(carpeta / f"{dia}.parquet", index=False)


def test_corta_en_la_apertura_del_sellado_y_no_abre_lo_posterior(tmp_path):
    o = tmp_path / "o"; _dia(o, "2026-09-30", ["12:00:00", "21:59:59.999", "22:00:00", "23:00:00"]); (o / "2026-10-01.parquet").write_text("si se abre, falla")
    r = TF.armar("EURUSD", tmp_path / "s", [o]); x = pd.concat(pd.read_parquet(f) for f in (tmp_path / "s/EURUSD").glob("ticks_*.parquet"))
    assert r["ticks"] == len(x) == 2 and x.time_utc_ns.max() < HOLDOUT_APERTURA_UTC_NS


def test_el_mes_es_el_de_la_sesion(tmp_path):
    o = tmp_path / "o"; _dia(o, "2024-07-31", ["12:00:00", "23:00:00"]); _dia(o, "2024-08-01", ["01:00:00"]); r = TF.armar("EURUSD", tmp_path / "s", [o])
    assert {k: (m["ticks"], m["sesiones"]) for k, m in r["meses"].items()} == {"202407": (1, [20240731]), "202408": (2, [20240801])}
    assert json.loads((tmp_path / "s/EURUSD/MANIFIESTO.json").read_text())["ticks"] == 3 and not list((tmp_path / "s/EURUSD").glob("*.part"))


def test_parquet_grande_y_carpeta_sin_repetir_dias(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"; _dia(a, "2024-03-05", ["10:00:00", "11:00:00"]); _dia(a, "2024-03-06", ["10:00:00"]); _dia(b, "2024-03-06", ["10:00:00", "10:00:01"]); _dia(b, "2024-03-08", ["10:00:00"])
    g = tmp_path / "EURUSD_ticks.parquet"; pd.concat(pd.read_parquet(f) for f in sorted(a.glob("*"))).to_parquet(g, index=False, row_group_size=2)
    r = TF.armar("EURUSD", tmp_path / "s", [g, b]); assert r["ticks"] == 4 and r["sin_datos"] == [20240307]


def test_hora_que_no_es_utc_frena(tmp_path):
    o = tmp_path / "o"; _dia(o, "2024-03-05", ["10:00:00"]); (o / "2024-03-05.parquet").rename(o / "2024-03-06.parquet")
    with pytest.raises(ValueError, match="otro día"): TF.armar("EURUSD", tmp_path / "s", [o])


def test_segundo_usa_lo_ultimo_y_descarta_puntas_cruzadas():
    t = pd.DataFrame(dict(time_utc_ns=[1_000_000_000, 1_400_000_000, 1_900_000_000, 3_000_000_000], bid=[1.0, 1.2, 9.0, 1.1], ask=[1.1, 1.3, 1.0, 1.2]))
    s = TF.segundos(t); assert s.time_utc_ns.tolist() == [1_000_000_000, 3_000_000_000] and s.bid.tolist() == [1.2, 1.1] and s.bid_min[0] == 1.0 and s.ask_max[0] == 1.3 and s.n.tolist() == [2, 1]
