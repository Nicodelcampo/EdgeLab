"""Kernel: cartera cripto congelada (50% 1D V2_ENS_FAMILIA_NET + 50% 4H H4_ENS_SQUEEZE_CTRL) en TERMINAL (>= 2026-10-01).
Lo arma tools/cripto_terminal.py (empaqueta el código del repo en BUNDLE_B64). Datos: edgelab-cripto-pit-desarrollo (< 2026-10-01) y
edgelab-cripto-terminal-sellado (zips de Binance de los meses TERMINAL). Sólo corre con acta (ACTA_JSON)."""
import base64, glob, io, json, os, re, shutil, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
DESDE, HASTA = os.environ["DESDE"], os.environ["HASTA"]; W = Path(os.getcwd()); json.dump(json.loads(os.environ["ACTA_JSON"]), open("ACTA.json", "w"))
KIN = os.environ.get("KIN", "/kaggle/input"); R = Path(os.environ.get("KREPO", "/kaggle/working/repo")); zipfile.ZipFile(io.BytesIO(base64.b64decode(BUNDLE_B64))).extractall(R)  # noqa: F821
for rel, a, b in (("tools/cripto_pit_v2.py", 'CORTE = "2026-10-01"', f'CORTE = "{pd.Timestamp(HASTA) + pd.Timedelta(days=1):%Y-%m-%d}"'),
                  ("edgelab/cripto_builder_flujo.py", "assert max_td < HOLDOUT_PRIMERA_SESION_INT, (", "assert True, (")):
    f = R / rel; s = f.read_text(encoding="utf-8"); assert s.count(a) == 1, rel; f.write_text(s.replace(a, b), encoding="utf-8")
import tarfile
_TX = Path(os.environ.get("KTAR", "/kaggle/working/tarx"))
for _t in glob.glob(KIN + "/**/*.tar", recursive=True):
    _d = _TX / Path(_t).stem; _d.mkdir(parents=True, exist_ok=True)
    with tarfile.open(_t) as _f: _f.extractall(_d, filter="data")
todos = glob.glob(KIN + "/**/*", recursive=True) + glob.glob(str(_TX) + "/**/*", recursive=True)
def por(pat): return [p for p in todos if re.search(pat, os.path.basename(p))]
def kz(p):
    z = zipfile.ZipFile(p); d = pd.read_csv(z.open(z.namelist()[0]), header=None)
    if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
    d = d.iloc[:, :11].astype(float); d.columns = ["t", "open", "high", "low", "close", "volume", "tc", "quote_volume", "count", "tbv", "taker_qvol"]
    d["dt"] = pd.to_datetime(d.t.astype("int64"), unit="ms", utc=True); return d
def sym_de(p, sep): return os.path.basename(p).split("__")[-1].split(sep)[0]
# ---- caches de desarrollo
for sub, pat in (("crypto_binance_pit_1d", r"_1d_funding\.parquet$"), ("crypto_binance_pit_4h", r"_4h\.parquet$"), ("crypto_binance_pit_ofi_1d", r"_ofi_1d\.parquet$")):
    (R / "data" / sub).mkdir(parents=True, exist_ok=True)
    for p in por(pat): shutil.copy(p, R / "data" / sub / os.path.basename(p).split("__")[-1])
# ---- diarios: desarrollo (jul-sep, todos los símbolos) + sellados
D1 = {}
for p in por(r"-1d-2026-\d\d\.zip$"):
    D1.setdefault(sym_de(p, "-1d-"), []).append(kz(p))
D1 = {s: pd.concat(v).drop_duplicates("dt").sort_values("dt").set_index("dt") for s, v in D1.items()}
FR = {}
for p in por(r"-fr-2026-\d\d\.zip$"):
    z = zipfile.ZipFile(p); f = pd.read_csv(z.open(z.namelist()[0])); f.columns = [c.lower() for c in f.columns]
    tc = "calc_time" if "calc_time" in f else f.columns[0]; rc = "last_funding_rate" if "last_funding_rate" in f else f.columns[-1]
    f = pd.DataFrame(dict(dt=pd.to_datetime(pd.to_numeric(f[tc]), unit="ms", utc=True).dt.normalize(), r=pd.to_numeric(f[rc])))
    FR.setdefault(sym_de(p, "-fr-"), []).append(f)
FR = {s: pd.concat(v).groupby("dt").r.sum() for s, v in FR.items()}
# ---- universo de los meses TERMINAL (mismo criterio pre-registrado: top-25 por volumen USDT 30 días previos, >= 60 días cotizando)
u0 = pd.read_csv(glob.glob(KIN + "/**/UNIVERSO_PIT.csv", recursive=True)[0])
qv = {}
for s in set(D1) | {os.path.basename(p).split("__")[-1].split("_1d_")[0] for p in por(r"_1d_funding\.parquet$")}:
    parts = []
    c = R / "data/crypto_binance_pit_1d" / f"{s}_1d_funding.parquet"
    if c.exists() and c.stat().st_size > 1000: parts.append(pd.read_parquet(c).quote_volume)
    if s in D1: parts.append(D1[s].quote_volume.set_axis(D1[s].index.normalize()))
    if parts: x = pd.concat(parts); qv[s] = x[~x.index.duplicated(keep="last")]
QV = pd.DataFrame(qv).sort_index(); QV.index = QV.index.tz_convert(None).normalize(); prim = QV.apply(lambda c: c.first_valid_index())
filas = []
for m in pd.period_range(pd.Period(DESDE[:7], "M"), pd.Period(HASTA[:7], "M"), freq="M"):
    if str(m) in set(u0.mes): continue                                    # meses ya congelados en el universo de desarrollo
    ini = m.start_time; ven = QV[(QV.index < ini) & (QV.index >= ini - pd.Timedelta(days=30))]; vol = ven.sum(min_count=20)
    ok = vol[(prim <= ini - pd.Timedelta(days=60)) & vol.notna()].sort_values(ascending=False)
    filas += [dict(mes=str(m), simbolo=s, rango=r, quote_vol_30d=float(v)) for r, (s, v) in enumerate(ok.head(25).items(), 1)]
U = pd.concat([u0, pd.DataFrame(filas)], ignore_index=True); (R / "docs/research/cripto_pit_20261127").mkdir(parents=True, exist_ok=True)
U.to_csv(R / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv", index=False); print("universo TERMINAL", filas[:3], flush=True)
# ---- caches extendidos con los meses TERMINAL
H4 = {}
for p in por(r"-4h-2026-\d\d\.zip$"): H4.setdefault(sym_de(p, "-4h-"), []).append(kz(p))
corte = pd.Timestamp(HASTA, tz="UTC") + pd.Timedelta(days=1); FRONTERA = pd.Timestamp("2026-10-01", tz="UTC")
for s in sorted(set(U.simbolo)):
    if s not in D1: continue
    if not len(D1[s][D1[s].index >= FRONTERA]): continue
    d = D1[s]; d = d[(d.index < corte) & (d.index >= FRONTERA)]; dn = d.index.normalize()   # sólo días TERMINAL: el desarrollo queda idéntico
    f1 = R / "data/crypto_binance_pit_1d" / f"{s}_1d_funding.parquet"
    viejo = pd.read_parquet(f1) if f1.exists() and f1.stat().st_size > 1000 else pd.DataFrame()
    nuevo = pd.DataFrame(dict(open=d.open.values, high=d.high.values, low=d.low.values, close=d.close.values, volume=d.volume.values,
                              quote_volume=d.quote_volume.values, funding=FR.get(s, pd.Series(dtype=float)).reindex(dn).fillna(0.0).values), index=dn)
    x = pd.concat([viejo, nuevo]); x = x[~x.index.duplicated(keep="first")].sort_index(); x.to_parquet(f1)
    fo = R / "data/crypto_binance_pit_ofi_1d" / f"{s}_ofi_1d.parquet"
    viejo = pd.read_parquet(fo) if fo.exists() and fo.stat().st_size > 1000 else pd.DataFrame()
    x = pd.concat([viejo, pd.DataFrame(dict(qvol=d.quote_volume.values, count=d["count"].values, taker_qvol=d.taker_qvol.values), index=dn)])
    x[~x.index.duplicated(keep="first")].sort_index().to_parquet(fo)
    if s in H4:
        h = pd.concat(H4[s]).drop_duplicates("dt").sort_values("dt"); h = h[(h.dt < corte) & (h.dt >= FRONTERA)]
        f4 = R / "data/crypto_binance_pit_4h" / f"{s}_4h.parquet"
        viejo = pd.read_parquet(f4) if f4.exists() and f4.stat().st_size > 1000 else pd.DataFrame()
        nuevo = pd.DataFrame(dict(open=h.open.values, high=h.high.values, low=h.low.values, close=h.close.values, qvol=h.quote_volume.values,
                                  count=h["count"].values, taker_qvol=h.taker_qvol.values), index=h.dt.dt.tz_convert(None).values)
        x = pd.concat([viejo, nuevo]); x[~x.index.duplicated(keep="first")].sort_index().to_parquet(f4)
# ---- cartera congelada (misma construcción que tools/run_cripto_combo_holdout_a5.py)
os.chdir(R); sys.path[:0] = [str(R), str(R / "tools")]
from cripto_pit_v2 import stats_serie  # noqa: E402
from edgelab.cripto_builder_4h import aplicar_control_squeeze_4h, cargar_paneles_4h_pit, generar_pesos_4h  # noqa: E402
from edgelab.cripto_builder_v2 import cargar_paneles_ohlc_flujo, generar_pesos_v2  # noqa: E402
from edgelab.cripto_simulador import simular_cartera_cripto  # noqa: E402
w1 = json.loads((R / "docs/research/cripto_builder_v2_20261205/RESULTADO.json").read_text())["ens_pesos_desc"]
w4 = json.loads((R / "docs/research/cripto_builder_4h_20261205/RESULTADO.json").read_text())["ens_pesos_desc"]
p1 = cargar_paneles_ohlc_flujo(); P1 = generar_pesos_v2(p1["C"], p1["QV"], p1["CNT"], p1["TQV"], p1["E_hyst"], p1["inv_vol"])
W1 = sum(float(w) * P1[c] for c, w in w1.items())
p4 = cargar_paneles_4h_pit(); P4 = generar_pesos_4h(p4["C"], p4["QV"], p4["CNT"], p4["TQV"], p4["E_hyst"], p4["inv_vol"])
W4 = aplicar_control_squeeze_4h(sum(float(w) * P4[c] for c, w in w4.items()), p4["r_safe"], max_w_short=0.125, target_vol_ann=0.35)
idx = p1["C"].index[(p1["C"].index >= DESDE) & (p1["C"].index <= HASTA)]
out = pd.DataFrame(index=idx); res = {}
for pf in ("binance_taker", "binance_bnb_postonly", "lighter_postonly", "stress_40bps"):
    s1 = simular_cartera_cripto(p1["O"], p1["H"], p1["L"], p1["C"], p1["QV"], p1["F"], W1, perfil=pf, capital_usd=10_000.0, dinamico=True, r_override=p1["r_safe"])
    s4 = simular_cartera_cripto(p4["O"], p4["H"], p4["L"], p4["C"], p4["QV"], p4["F"], W4, perfil=pf, capital_usd=10_000.0, dinamico=True, r_override=p4["r_safe"])
    d1 = s1["pnl_neto"].reindex(idx).fillna(0.0); d4 = s4["pnl_neto"].resample("D").sum().reindex(idx).fillna(0.0)
    out[pf] = 0.5 * d1 + 0.5 * d4
    if pf == "binance_taker": out["pata_1d"], out["pata_4h"] = d1, d4
    res[pf] = dict(usd_total=float(out[pf].sum()), usd_dia=float(out[pf].mean()), sd_dia=float(out[pf].std()), dias=int(len(idx)),
                   mensual={str(k): float(v) for k, v in out[pf].groupby(idx.to_period("M")).sum().items()})
out.to_csv(W / "SERIES_TERMINAL.csv"); json.dump(dict(desde=DESDE, hasta=HASTA, ultimo_dia=str(idx.max()), universo_terminal=filas, perfiles=res), open(W / "RESUMEN.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:3000])
