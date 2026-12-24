"""K73: los anuncios del FOMC salen de una sola fuente (edgelab/calendario_fomc.py)."""
import re
from pathlib import Path

import pandas as pd

from edgelab import calendario_fomc as CF

ROOT = Path(__file__).resolve().parents[1]
CRUDO = re.compile(r"is_fomc_(?:statement_)?day")
FUENTE = re.compile(r"calendario_fomc|cargar_calendario_eventos")
# Corridas cerradas que leyeron la columna cruda (alcance en K73 de config/errores_afectados.json). No crece.
VIEJOS = {"edgelab/generador_prior/transferir.py", "edgelab/research/flujos_macro_a5.py", "edgelab/research/option_alpha_a5.py",
          "edgelab/research/regimen_meseta.py", "tools/lote9_intradia_desc.py", "tools/m1_relval_eventos_20261127.py",
          "tools/mecanismos_v5.py", "tools/post_fomc_deriva_20261217.py", "tools/pre_fomc_limpio_20261127.py"}


def test_ocho_anuncios_por_anio_y_horas():
    por = pd.Series([f // 10000 for f in CF.anuncios()]).value_counts()
    assert all(por[a] == (7 if a == 2020 else 8) for a in range(2006, 2026)) and por[2026] == 6
    a = CF.anuncios(); assert 20120801 in a and not {20120731, 20131016, 20140304, 20191004, 20200302} & set(a)
    assert a[20120125] == 750 and a[20240131] == 840 and max(a) < 20261001


def test_salida_despues_del_anuncio_queda_afuera():
    assert set(CF.anuncios()) - CF.sesiones_pre_fomc(835) == {f for f, m in CF.anuncios().items() if m == 750}


def test_corrige_columnas_y_distancia():
    d = pd.DataFrame(dict(is_fomc_day=False, market_days_to_next_fomc=0, days_to_next_fomc=0), index=pd.bdate_range("2019-10-01", "2019-10-31"))
    d.loc["2019-10-04", "is_fomc_day"] = True; c = CF.corregir_columnas(d)
    assert list(c.index[c.is_fomc_day]) == [pd.Timestamp("2019-10-30")]
    assert c.loc["2019-10-04", "days_to_next_fomc"] == 26 and c.loc["2019-10-30", "market_days_to_next_fomc"] == 0


def test_nadie_nuevo_lee_la_columna_cruda():
    mal = []
    for p in [*ROOT.glob("edgelab/**/*.py"), *ROOT.glob("tools/**/*.py")]:
        r = p.relative_to(ROOT).as_posix(); t = p.read_text(encoding="utf-8", errors="ignore")
        if r not in VIEJOS and CRUDO.search(t) and not FUENTE.search(t): mal.append(r)
    assert not mal, "leer el FOMC de edgelab.calendario_fomc o sdk.datos.cargar_calendario_eventos: " + ", ".join(mal)
