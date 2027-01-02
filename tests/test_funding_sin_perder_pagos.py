"""K87: redondear a 8 horas y quedarse con el último pago omite los demás en monedas que cobran cada 1 o 4 horas."""
import re
from pathlib import Path

import pandas as pd
import pytest

from edgelab.sdk import funding as F

RAIZ = Path(__file__).resolve().parents[1]
MALO = re.compile(r"""(?:round|floor|ceil)\(["']\d+h["']\)[\s\S]{0,400}?\.agg\([^\n]*(?:fund|_8h|rate|tasa|_fr)[^\n]*["']last["']""", re.I)
ERROR = '''bn_df["slot8h"] = pd.to_datetime(bn_df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    bn_g = bn_df.groupby("slot8h").agg(bn_8h=("bn_8h", "last"))'''


def pagos(cada, n): return pd.Series(1e-4, index=pd.date_range("2025-01-01 00:00", periods=n, freq=cada) + pd.Timedelta("7ms"))


def test_el_metodo_viejo_pierde_pagos_y_el_nuevo_no():
    for cada, por_dia in (("1h", 24), ("4h", 6), ("8h", 3)):
        p = pagos(cada, por_dia * 3 + 1); viejo = p.groupby(p.index.round("8h")).last()
        assert F.entre(p, "2025-01-01", "2025-01-03") == pytest.approx(por_dia * 2e-4) and F.por_tramo(p).sum() == pytest.approx(p.sum())
        assert (viejo.sum() < p.sum() * .6) == (cada != "8h")


def test_si_falta_un_pago_avisa_y_no_cuenta_el_de_la_hora_de_entrada():
    p = pagos("8h", 10)
    with pytest.raises(ValueError, match="K87"): F.entre(p.drop(p.index[3]), "2025-01-01", "2025-01-03")
    with pytest.raises(ValueError, match="K87"): F.entre(p, "2025-01-03", "2025-01-09")
    assert len(F.limpio(pd.concat([p, p]))) == 10


def test_ningun_script_del_repo_repite_el_error():
    assert MALO.search(ERROR)
    assert not [str(f.relative_to(RAIZ)) for d in ("docs/research", "tools", "edgelab") for f in (RAIZ / d).rglob("*.py") if MALO.search(f.read_text(encoding="utf-8", errors="replace"))]
