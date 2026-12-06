#!/usr/bin/env python3
"""CRIPTO_PRE2021_UNIVERSO_COMPLETO (pre-registro: docs/research/cripto_pre2021_universo_completo_20261206/PREREGISTRO.md).

Re-mide la confirmación spot 2018–2020 de V2 con TODOS los pares *USDT de data.binance.vision (no la lista a mano CANDIDATOS),
reutilizando `_correr_pre2021` tal cual (pesos congelados de DESC) con el universo inyectado.

  python tools/cripto_pre2021_universo_completo.py descargar   # target-free: lista y baja velas 1D spot 2017-08..2020-12
  python tools/cripto_pre2021_universo_completo.py medir       # exige el pre-registro contado
"""
from __future__ import annotations

import concurrent.futures
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

import cripto_ofi_pre_2017_2020_20261128 as ofi  # noqa: E402
from cripto_pit import _listar  # noqa: E402

PRE = "docs/research/cripto_pre2021_universo_completo_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_pre2021_universo_completo_20261206"
DATA = ROOT / "data/crypto_binance_spot_full_2017_2020"
EXTRA_STABLE = {"FDUSDUSDT", "USDPUSDT", "TRYUSDT", "BRLUSDT", "AUDUSDT", "RUBUSDT", "NGNUSDT", "UAHUSDT", "BIDRUSDT", "IDRTUSDT",
                "ZARUSDT", "BKRWUSDT", "USTUSDT", "USDTUSDT", "AEURUSDT", "EURIUSDT", "XUSDUSDT", "PAXGUSDT"}
APALANCADOS = re.compile(r".*(UP|DOWN|BULL|BEAR)USDT$")  # 2026-12-06: ".+" dejaba pasar BULLUSDT/BEARUSDT (tokens apalancados de BTC)


def simbolos_spot() -> list[str]:
    f = DATA / "simbolos_spot.json"
    if f.exists():
        return json.loads(f.read_text())
    pre = _listar("data/spot/monthly/klines/")
    s = sorted({p.rstrip("/").split("/")[-1] for p in pre})
    s = [x for x in s if x.endswith("USDT") and x not in ofi.STABLES and x not in EXTRA_STABLE and not APALANCADOS.match(x)]
    DATA.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(s))
    return s


def _meses(sym: str) -> list[str]:
    keys = _listar(f"data/spot/monthly/klines/{sym}/1d/")
    ms = {m.group(1) for k in keys if (m := re.search(rf"{sym}-1d-(\d{{4}}-\d{{2}})\.zip$", k))}
    return sorted(ms & set(ofi.MESES))


def _bajar(sym: str):
    f = DATA / f"{sym}.parquet"
    if f.exists():
        return sym, "ya"
    ms = _meses(sym)
    partes = [p for _, p in (ofi._dl_spot_ofi((sym, ym)) for ym in ms) if p is not None and len(p)]
    if not partes:
        pd.DataFrame(columns=["open", "high", "low", "close", "qvol", "count", "taker_qvol"]).to_parquet(f); return sym, 0
    df = pd.concat(partes, ignore_index=True).drop_duplicates("t").sort_values("t")
    df["dt"] = pd.to_datetime(df["t"].astype("int64"), unit="ms", utc=True).dt.tz_localize(None).dt.normalize()
    df = df[df["dt"] < ofi.CORTE_SPOT].drop_duplicates("dt").set_index("dt")[["open", "high", "low", "close", "qvol", "count", "taker_qvol"]]
    assert not (df.index >= ofi.CORTE_SPOT).any()
    df.to_parquet(f); return sym, len(df)


def descargar() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    syms = simbolos_spot(); print(len(syms), "pares *USDT spot (vivos y dados de baja)", flush=True)
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        res = list(ex.map(_bajar, syms))
    con = [s for s, n in res if n == "ya" or (isinstance(n, int) and n >= 30)]
    print(len(con), "con ≥ 30 días antes de 2021", flush=True)


def universo_completo() -> dict[str, pd.DataFrame]:
    bars = {}
    for f in sorted(DATA.glob("*.parquet")):
        if APALANCADOS.match(f.stem) or f.stem in EXTRA_STABLE or f.stem in ofi.STABLES:
            continue
        df = pd.read_parquet(f)
        if len(df) >= 30:
            assert not (df.index >= ofi.CORTE_SPOT).any(), f.name
            bars[f.stem] = df
    return bars


def medir() -> None:
    from registro_global import exigir_contada
    exigir_contada(PRE)
    import run_cripto_v2_pre2021_y_15m as run
    v2 = json.loads((ROOT / "docs/research/cripto_builder_v2_20261205/RESULTADO.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    run.OUT = OUT                                         # la serie se escribe acá, nunca sobre la prueba original
    bars = universo_completo()
    run.load_spot_ofi_universe = lambda: bars
    nuevo = run._correr_pre2021(v2["ens_pesos_desc"])
    orig = json.loads((ROOT / "docs/research/cripto_builder_v2_pre2021_20261205/RESULTADO.json").read_text(encoding="utf-8"))["pre2021"]
    # diagnóstico: pares que alguna vez entran al top-25 y no estaban en CANDIDATOS
    QV = pd.DataFrame({s: d["qvol"] for s, d in bars.items()}).sort_index()
    top = (QV.resample("ME").sum().shift(1).where(lambda x: x > 0).rank(axis=1, ascending=False, method="first") <= 25)
    alguna = set(top.columns[top.any()])
    nuevos = sorted(alguna - set(ofi.CANDIDATOS))
    ens_n = nuevo["reglas"]["V2_ENS_FAMILIA_NET"]["LS_32m_20bps"]; ens_o = orig["reglas"]["V2_ENS_FAMILIA_NET"]["LS_32m_20bps"]
    veredicto = "SOBREVIVE" if ens_n["p_una_cola"] <= 0.05 else "INVALIDADA"
    res = dict(veredicto=veredicto, universo_completo=nuevo, original=orig, n_pares_completo=len(bars),
               top25_alguna_vez=len(alguna), top25_fuera_de_CANDIDATOS=nuevos)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps(dict(veredicto=veredicto, original=ens_o, completo=ens_n, n_pares=len(bars), top25_alguna=len(alguna),
                          fuera_de_candidatos=len(nuevos)), ensure_ascii=False, default=float))


if __name__ == "__main__":
    {"descargar": descargar, "medir": medir}[sys.argv[1]]()
