"""Paridad de las 14 curvas de FundedSync contra la imagen del vendedor (2026-11-30), con tramos limpios y sin ajustes por módulo.

Qué hace (descriptivo, sin P&L nuevo de research: compara curvas ya conocidas contra una imagen publicada):
  vectorizar  imagen → puntos (x, y) por módulo SÓLO donde la línea está clara y sola:
              - color de cada línea muestreado EN el gráfico (la leyenda sale lavada por la compresión);
              - cada píxel se proyecta sobre la mezcla fondo→color de cada módulo (antialiasing) y se asigna sólo si el ajuste es
                bueno (residuo < 14), opaco (alfa > 0,7) y claramente mejor que el segundo módulo (margen > 6);
              - una columna vale para un módulo si tiene UNA sola corrida de ≤ 5 px de ese color y ningún otro módulo a ±3 px;
              - continuidad: se descarta el punto que se aparta > 6 px de la mediana móvil de 15 columnas del mismo módulo.
  correr      los 15 módulos de `edgelab.research.fundedsyncstack` (perfil il_fabrica, tamaño por defecto del vendedor, USD bruto)
              sobre M1 NQ 2020-06 → 2026-04-30 (no toca el holdout terminal).
  grillas     operación por operación contra 3 corridas del FUNDEDSYNCSTACK original en el Strategy Analyzer de NT8
              (grillas de Nico del 2026-11-20, 2024-01-01 → 2026-09-30, modo cartera, NQ DEC26 ajustado hacia atrás):
              EdgeLab corre desde 2024-01-01 sin historia (como NT8) sobre la serie ajustada con los escalones medidos; se
              comparan las ÓRDENES de entrada de cada módulo (en modo cartera NT8 empareja entradas de un módulo con salidas de otro).
  originales  <carpeta> [salida.json]: lo mismo para exportaciones nuevas del producto (*.csv o *.csv.gz de la solapa Trades), idealmente
              una por módulo y con la PC en hora de Chicago. Compara entradas Y salidas, en los dos sentidos, y lista las primeras
              diferencias. Rechaza archivos con operaciones desde el 2026-10-01 (frontera sellada).
  comparar    eje temporal (barrido de desfase), una escala por módulo (el gráfico no tiene escala común: se mide), nulo cruzado
              (imagen del módulo m contra la curva de EdgeLab de otro módulo) y techo de medición (la curva de EdgeLab
              rasterizada a 1 px y muestreada en las mismas columnas que la imagen).

Uso:
  python tools/paridad_imagen_vendedor_20261130.py vectorizar
  python tools/paridad_imagen_vendedor_20261130.py correr          # ~2 min
  python tools/paridad_imagen_vendedor_20261130.py comparar
  python tools/paridad_imagen_vendedor_20261130.py grillas         # ~2 min
  python tools/paridad_imagen_vendedor_20261130.py originales E:/DatosNT8/fundedsync_original
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/research/paridad_imagen_vendedor_20261130"
IMG = OUT / "vendedor_20261130.webp"
PUNTOS = OUT / "PUNTOS_LIMPIOS.csv"
USD = OUT / "EDGELAB_USD_DIARIO.csv.gz"            # backtest desde 2020-06-01 (con historia previa)
USD_SEP = OUT / "EDGELAB_USD_DIARIO_DESDE_20210901.csv.gz"   # backtest que ARRANCA el 2021-09-01 (como el vendedor)
OPS = ROOT / "docs/research/remedicion_fs_il_20261121/FS_OPS_NQ_IL.csv.gz"

MODULOS = ["A1", "E", "S", "T", "V", "W", "Z", "A20", "C", "F", "O", "P", "Q", "R"]
# Color de cada línea muestreado en el núcleo de tramos aislados del gráfico (no de la leyenda).
COLOR = {"A1": "#cce6a7", "E": "#97be9a", "S": "#5eaa97", "T": "#85cdbf", "V": "#cdcb9f", "W": "#bca594", "Z": "#a9b2a1",
         "A20": "#92a8d5", "C": "#a4a3c3", "F": "#c5a5b7", "O": "#aaa0c1", "P": "#86b4c3", "Q": "#b19293", "R": "#788f99"}
FONDO = np.array([17.0, 26.0, 27.0])
Y0, Y1 = 25, 540                 # franja del gráfico (sin título ni eje)
X_TICK_2022, PX_ANIO = 88.0, 277.25   # centro de la etiqueta «2022» y separación media entre etiquetas anuales (88, 365, 642, 920, 1197)
Y_CERO, PX_GRILLA = 481.0, 103.0      # línea de cero y separación de la grilla horizontal (70, 172, 275, 378, 481)
X_INICIO = 5                          # primera columna con curvas


def fecha_px(x, desfase_anios: float = 0.0):
    x = np.asarray(x, dtype=float)
    return pd.Timestamp("2022-01-01") + pd.to_timedelta(((x - X_TICK_2022) / PX_ANIO + desfase_anios) * 365.25, unit="D")


def vectorizar() -> pd.DataFrame:
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        from PIL import Image
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/paridad_imagen_vendedor_20261130.py") from _e
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        from scipy import ndimage
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/paridad_imagen_vendedor_20261130.py") from _e
    im = np.asarray(Image.open(IMG).convert("RGB")).astype(float)[Y0:Y1]
    C = np.array([[int(COLOR[m][i:i + 2], 16) for i in (1, 3, 5)] for m in MODULOS], dtype=float)
    v, u = im - FONDO, C - FONDO
    a = np.clip(np.einsum("hwc,kc->hwk", v, u) / (u ** 2).sum(1), 0, 1.3)
    res = np.sqrt(((v[:, :, None, :] - a[..., None] * u) ** 2).sum(-1))
    o = np.argsort(res, -1)
    k = o[..., 0]
    r1 = np.take_along_axis(res, o[..., :1], -1)[..., 0]
    r2 = np.take_along_axis(res, o[..., 1:2], -1)[..., 0]
    al = np.take_along_axis(a, o[..., :1], -1)[..., 0]
    ok = (al > 0.7) & (r1 < 14) & (r2 - r1 > 6)
    filas = []
    for j, m in enumerate(MODULOS):
        mia = ok & (k == j)
        otros = ndimage.binary_dilation(ok & (k != j), np.ones((7, 1)))
        for x in range(mia.shape[1]):
            ys = np.flatnonzero(mia[:, x])
            if len(ys) == 0:
                continue
            corr = np.split(ys, np.flatnonzero(np.diff(ys) > 2) + 1)
            if len(corr) != 1 or len(corr[0]) > 5 or otros[corr[0], x].any():
                continue
            filas.append((m, x, float(corr[0].mean()) + Y0))
    df = pd.DataFrame(filas, columns=["modulo", "x_px", "y_px"])
    limp = []
    for _, g in df.groupby("modulo"):
        g = g.sort_values("x_px")
        med = g["y_px"].rolling(15, center=True, min_periods=5).median()
        limp.append(g[(g["y_px"] - med).abs() <= 6])
    df = pd.concat(limp).sort_values(["modulo", "x_px"])
    df["fecha"] = fecha_px(df["x_px"]).strftime("%Y-%m-%d")
    df["nivel_grilla"] = ((Y_CERO - df["y_px"]) / PX_GRILLA).round(4)
    df.to_csv(PUNTOS, index=False)
    print(df.groupby("modulo").size().to_string())
    return df


def correr(desde: str = "2020-06-01", destino: Path = USD) -> None:
    sys.path.insert(0, str(ROOT))
    from edgelab.research.fundedsyncstack import build_multi_series, correr_modulo, load_m1_data
    m = pd.read_parquet(ROOT / "data/m1nt8/NQ_M1_nonadj_utc.parquet")
    m = m[(m.index >= desde) & (m.index < "2026-05-01")]          # sello de apertura; el constructor pasa a cierre
    raw = pd.DataFrame({"ts_ns": m.index.asi8, "open": m.open.values, "high": m.high.values, "low": m.low.values,
                        "close": m.close.values, "volume": m.volume.values})
    ms = build_multi_series(load_m1_data(raw, tz_input="UTC", allow_sellado=False), tz_input="UTC", allow_sellado=False)
    cal = pd.bdate_range(desde, "2026-04-30")
    cols, qty = {}, {}
    for mod in MODULOS:
        d = correr_modulo(mod, ms, perfil="il_fabrica")
        t = pd.to_datetime(d.exit_time_utc, unit="ns", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
        cols[mod] = d.pnl_usd.groupby(t).sum().reindex(cal).fillna(0.0)
        qty[mod] = dict(operaciones=len(d), qty_min=int(d.qty.min()), qty_mediana=float(d.qty.median()), qty_max=int(d.qty.max()))
        print(mod, qty[mod], flush=True)
    pd.DataFrame(cols).rename_axis("dia").to_csv(destino)
    (OUT / f"CORRIDA_TAMANOS_{desde}.json").write_text(json.dumps(qty, indent=1), encoding="utf-8")


def _curvas_puntos() -> pd.DataFrame:
    d = pd.read_csv(OPS)
    d["dia"] = pd.to_datetime(d["dia"].astype(str))
    return d.pivot_table(index="dia", columns="modulo", values="neto", aggfunc="sum").reindex(
        pd.bdate_range("2020-06-01", "2026-09-30")).fillna(0.0)


def _medir(xs, niv, diario: pd.Series, desfase: float = 0.0) -> dict:
    f0 = fecha_px(X_INICIO, desfase)
    cum = diario[diario.index >= f0].cumsum()
    e = cum.reindex(fecha_px(xs, desfase), method="ffill").fillna(0.0).to_numpy()
    if not np.any(e):
        return dict(r_nivel=np.nan, r_dmes=np.nan, escala=np.nan)
    b = float(e @ niv / (e @ e))
    bins = np.asarray(xs) // 23                                   # ≈ 1 mes por bloque de 23 px
    dv = pd.Series(niv).groupby(bins).mean().diff()
    de = pd.Series(e).groupby(bins).mean().diff()
    return dict(r_nivel=float(np.corrcoef(e, niv)[0, 1]), r_dmes=float(dv.corr(de)), escala=1.0 / b if b else np.nan,
                rmse_unid=float(np.sqrt(np.mean((niv - b * e) ** 2))))


def _techo(xs, diario: pd.Series, escala: float, rng: np.random.Generator, ruido_px: float = 0.29) -> float:
    """r de incrementos mensuales que se obtiene con la curva VERDADERA (EdgeLab) rasterizada a 1 px (+ ruido de ±0,5 px de
    antialiasing; o el ruido empírico del módulo) y muestreada en las mismas columnas: lo máximo que la imagen permite medir."""
    f0 = fecha_px(X_INICIO)
    cum = diario[diario.index >= f0].cumsum()
    e = cum.reindex(fecha_px(xs), method="ffill").fillna(0.0).to_numpy()
    rs = []
    for _ in range(50):
        y = np.round(e / escala * PX_GRILLA + rng.normal(0.0, ruido_px, len(e))) / PX_GRILLA
        bins = np.asarray(xs) // 23
        rs.append(pd.Series(y).groupby(bins).mean().diff().corr(pd.Series(e).groupby(bins).mean().diff()))
    return float(np.nanmean(rs))


# Barrido del día de arranque del backtest (8 fechas, sólo V, T y O, los módulos con calentamiento largo; scratch del 2026-11-30):
# error cuadrático de V en unidades de grilla. Fuera de 2021-08-16 → 2021-10-01 V empeora; se toma 2021-09-01 (pista de Nico).
ARRANQUE = {"2021-06-01": 0.155, "2021-07-01": 0.121, "2021-08-01": 0.094, "2021-08-16": 0.078, "2021-09-01": 0.078,
            "2021-09-13": 0.082, "2021-10-01": 0.080, "2021-11-01": 0.074}


def _ruido_px(g: pd.DataFrame) -> float:
    """Ruido de la vectorización: desvío robusto (MAD×1,4826) del punto contra la mediana de sus 5 vecinos. Incluye parte del
    movimiento real de la curva, así que el techo que produce es conservador (más bajo que el verdadero)."""
    y = g.sort_values("x_px")["y_px"]
    r = (y - y.rolling(5, center=True, min_periods=3).median()).dropna()
    return float(1.4826 * (r - r.median()).abs().median()) if len(r) else 0.0


def comparar() -> dict:
    pts = pd.read_csv(PUNTOS)
    usd = pd.read_csv(USD_SEP, index_col=0, parse_dates=True)       # principal: backtest que arranca el 2021-09-01
    usd20 = pd.read_csv(USD, index_col=0, parse_dates=True)         # comparación: con historia previa desde 2020-06
    pnt = _curvas_puntos()
    rng = np.random.default_rng(20261130)
    res = {}
    # 1) eje temporal: desfase común que maximiza la coincidencia de incrementos (todas las curvas a la vez)
    barrido = {}
    for dd in range(-180, 181, 15):
        o = dd / 365.25
        barrido[dd] = float(np.nanmean([_medir(g.x_px.values, g.nivel_grilla.values, usd[m], o)["r_dmes"]
                                        for m, g in pts.groupby("modulo")]))
    res["eje_temporal"] = dict(barrido_dias_r_dmes_medio=barrido, mejor_desfase_dias=max(barrido, key=barrido.get),
                               fecha_primera_columna=str(fecha_px(X_INICIO).date()), fecha_borde_derecho=str(fecha_px(1279).date()))
    # 2) por módulo: dos versiones de EdgeLab, nulo cruzado y techo
    tabla = {}
    for m, g in pts.groupby("modulo"):
        xs, niv = g.x_px.values, g.nivel_grilla.values
        a = _medir(xs, niv, usd[m])
        b = _medir(xs, niv, pnt[m]) if m in pnt else {}
        nulo = [_medir(xs, niv, usd[k])["r_dmes"] for k in MODULOS if k != m]
        tabla[m] = dict(puntos=len(g), cobertura_meses=int(len(np.unique(xs // 23))),
                        usd_tamano_vendedor=a, usd_con_historia_2020=_medir(xs, niv, usd20[m]), puntos_1_contrato=b,
                        nulo_cruzado_r_dmes_p95=float(np.nanpercentile(nulo, 95)), nulo_cruzado_r_dmes_max=float(np.nanmax(nulo)),
                        techo_r_dmes=_techo(xs, usd[m], a["escala"], rng),
                        ruido_px=_ruido_px(g),
                        techo_r_dmes_ruido_empirico=_techo(xs, usd[m], a["escala"], rng, _ruido_px(g)))
    res["modulos"] = tabla
    # 3) ¿escala común? (una sola escala USD → unidades para los 14)
    E, V = [], []
    for m, g in pts.groupby("modulo"):
        f0 = fecha_px(X_INICIO)
        E.append(usd[m][usd.index >= f0].cumsum().reindex(fecha_px(g.x_px.values), method="ffill").fillna(0).to_numpy())
        V.append(g.nivel_grilla.values)
    E, V = np.concatenate(E), np.concatenate(V)
    b = float(E @ V / (E @ E))
    res["escala_comun"] = dict(usd_por_unidad=round(1 / b), r2=round(1 - float(((V - b * E) ** 2).sum() / ((V - V.mean()) ** 2).sum()), 3))
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    res["arranque_barrido_V_T_O"] = ARRANQUE
    _graficar(pts, usd, tabla)
    _superponer(pts)
    for m, t in tabla.items():
        a = t["usd_tamano_vendedor"]
        print(f"{m:4s} n {t['puntos']:4d} r_nivel {a['r_nivel']:.2f} r_dmes {a['r_dmes']:.2f} techo {t['techo_r_dmes']:.2f}/{t['techo_r_dmes_ruido_empirico']:.2f} ruido {t['ruido_px']:.1f}px "
              f"nulo p95 {t['nulo_cruzado_r_dmes_p95']:.2f} | 1 contrato r_dmes {t['puntos_1_contrato'].get('r_dmes', float('nan')):.2f}")
    print(json.dumps({k: v for k, v in res.items() if k != "modulos"}, indent=1, default=float))
    return res


def _graficar(pts, usd, tabla) -> None:
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        import matplotlib
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/paridad_imagen_vendedor_20261130.py") from _e
    matplotlib.use("Agg")
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        import matplotlib.dates as mdates
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/paridad_imagen_vendedor_20261130.py") from _e
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        import matplotlib.pyplot as plt
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/paridad_imagen_vendedor_20261130.py") from _e
    fig, ax = plt.subplots(4, 4, figsize=(18, 13))
    ax = ax.ravel()
    f0 = fecha_px(X_INICIO)
    for i, m in enumerate(MODULOS):
        g = pts[pts.modulo == m]
        t = tabla[m]["usd_tamano_vendedor"]
        cum = usd[m][usd.index >= f0].cumsum() / t["escala"]
        ax[i].plot(cum.index, cum.values, color="#2a6fdb", lw=1.1, label="EdgeLab (arranque 2021-09-01, tamaño del vendedor, 1 escala)")
        ax[i].scatter(pd.to_datetime(g.fecha), g.nivel_grilla, s=3, color="#d6453d", label="imagen (tramos limpios)")
        ax[i].set_title(f"{m}: r nivel {t['r_nivel']:.2f} · r Δmes {t['r_dmes']:.2f} (techo {tabla[m]['techo_r_dmes']:.2f})", fontsize=10)
        ax[i].set_xlim(pd.Timestamp("2021-09-01"), pd.Timestamp("2026-05-01"))
        ax[i].xaxis.set_major_locator(mdates.YearLocator())
        ax[i].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax[i].grid(alpha=0.3)
    ax[0].legend(fontsize=8, loc="upper left")
    for j in range(len(MODULOS), 16):
        ax[j].axis("off")
    fig.suptitle("FundedSync: imagen del vendedor contra EdgeLab, por módulo (eje temporal de las etiquetas; backtest desde 2021-09-01; una escala por módulo)")
    plt.tight_layout()
    plt.savefig(OUT / "COMPARACION_14_MODULOS.png", dpi=80)


def _superponer(pts) -> None:
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        from PIL import Image, ImageDraw
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/paridad_imagen_vendedor_20261130.py") from _e
    im = Image.open(IMG).convert("RGB")
    a = (np.asarray(im) * 0.3).astype(np.uint8)
    can = Image.fromarray(a).resize((im.width * 2, im.height * 2))
    d = ImageDraw.Draw(can)
    vivos = {"A1": (200, 255, 80), "E": (60, 200, 60), "S": (0, 200, 150), "T": (0, 255, 255), "V": (255, 230, 0), "W": (255, 140, 0),
             "Z": (170, 170, 110), "A20": (60, 100, 255), "C": (150, 80, 255), "F": (255, 80, 200), "O": (220, 120, 255),
             "P": (80, 200, 255), "Q": (255, 90, 90), "R": (130, 160, 220)}
    for r in pts.itertuples():
        x, y = r.x_px * 2, r.y_px * 2
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=vivos[r.modulo])
    for i, (m, c) in enumerate(vivos.items()):
        d.text((40 + i * 70, im.height * 2 - 60), m, fill=c)
    can.save(OUT / "VECTORIZACION_SUPERPUESTA.png")


GRILLAS = OUT / "grillas_nt8"
# Escalones del ajuste hacia atrás de NQ DEC26 (precio NT8 − precio sin ajustar), medidos en las operaciones emparejadas de la grilla
# 18317f22: (último día con el escalón anterior, escalón nuevo). Antes del primero: 2.731,5.
ESCALONES = [("2024-03-08", 2484.0), ("2024-06-14", 2223.25), ("2024-09-13", 1988.25), ("2024-12-13", 1702.25), ("2025-03-14", 1498.75),
             ("2025-06-13", 1284.25), ("2025-09-12", 1046.75), ("2025-12-12", 790.25), ("2026-03-13", 581.5), ("2026-06-11", 299.25),
             ("2026-09-11", 0.0)]
HUSOS = ["America/Argentina/Buenos_Aires", "America/Chicago"]   # la grilla está en hora de la PC; Z, O y F siguen la hora CT


def _horas(t: pd.Series) -> pd.Series:
    """Hora de NT8: «1/1/2024 22:02:00» o «01/01/2024 10:02:00 p. m.» (según el formato regional de Windows)."""
    x = t.str.replace("\u00a0", " ").str.replace("\u202f", " ")
    x = x.str.replace(r"\s*([ap])\.?\s*m\.?$", r" \1m", regex=True, case=False)
    ampm = x.str.contains(r" [ap]m$", case=False, na=False).any()
    return pd.to_datetime(x, format="%d/%m/%Y %I:%M:%S %p" if ampm else "%d/%m/%Y %H:%M:%S")


def _leer_trades(f: Path) -> pd.DataFrame:
    """CSV de la solapa Trades, con separador «;» (decimal coma) o «,» (decimal punto)."""
    d = pd.read_csv(f, sep=None, engine="python", dtype=str, index_col=False, encoding_errors="replace")
    d.columns = [c.strip() for c in d.columns]
    return d.loc[:, [c for c in d.columns if c and not c.startswith("Unnamed")]]


def _leer_grilla(f: Path) -> pd.DataFrame:
    d = _leer_trades(f)
    n = pd.concat([d[["Entry name", "Entry time", "Entry price"]].set_axis(["nombre", "t", "px"], axis=1),
                   d[["Exit name", "Exit time", "Exit price"]].set_axis(["nombre", "t", "px"], axis=1)], ignore_index=True)
    x = n.nombre.str.extract(r"^([A-Z0-9]+)_E_([LS])_(\d+)$")
    ok = x[0].notna()
    n, x = n[ok].copy(), x[ok]
    n["modulo"], n["lado"] = x[0].values, np.where(x[1].values == "L", 1, -1)
    n["t"] = _horas(n.t)
    n["px"] = pd.to_numeric(n.px.str.replace(",", "."), errors="coerce")
    return n.groupby("nombre").agg(t=("t", "min"), px=("px", "first"), modulo=("modulo", "first"), lado=("lado", "first")).reset_index()


def _ops_edgelab_ajustado(modulos: list[str], ajustar: bool = True) -> dict[str, pd.DataFrame]:
    sys.path.insert(0, str(ROOT))
    from edgelab.research.fundedsyncstack import build_multi_series, correr_modulo, load_m1_data
    m = pd.read_parquet(Path(os.environ.get("EDGELAB_DATOS", ROOT / "data")) / "m1nt8/NQ_M1_nonadj_utc.parquet",
                        filters=[("datetime", ">=", pd.Timestamp("2024-01-01")), ("datetime", "<", pd.Timestamp("2026-10-01"))])
    m = m[(m.index >= "2024-01-01") & (m.index < "2026-10-01")].copy()
    off = pd.Series(2731.5, index=m.index)
    for dia, nuevo in ESCALONES:
        off[m.index >= pd.Timestamp(dia) + pd.Timedelta(hours=21, minutes=30)] = nuevo
    for c in ("open", "high", "low", "close"):
        m[c] = m[c] + (off.values if ajustar else 0.0)
    raw = pd.DataFrame({"ts_ns": m.index.asi8, "open": m.open.values, "high": m.high.values, "low": m.low.values,
                        "close": m.close.values, "volume": m.volume.values})
    ms = build_multi_series(load_m1_data(raw, tz_input="UTC", allow_sellado=False), tz_input="UTC", allow_sellado=False)
    out = {}
    for mod in modulos:
        d = correr_modulo(mod, ms, perfil="il_fabrica")
        out[mod] = pd.DataFrame({"tu": pd.to_datetime(d.entry_time_utc, unit="ns").astype("datetime64[ns]"), "lado": d.side.values,
                                 "px_e": d.entry_price.values,
                                 "tx_e": pd.to_datetime(d.exit_time_utc, unit="ns").astype("datetime64[ns]"), "pxs_e": d.exit_price.values})
    return out


FRONTERA = pd.Timestamp("2026-10-01")       # HOLDOUT-A4
TODOS = ["T", "R", "Z", "A20", "V", "S", "E", "C", "O", "W", "P", "F", "A1", "Q", "N"]


def _a_utc(t: pd.Series, huso: str) -> pd.Series:
    return t.dt.tz_localize(huso, ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC").dt.tz_localize(None).astype("datetime64[ns]")


def _leer_original(f: Path) -> pd.DataFrame:
    """Operaciones de una exportación del producto: una fila por orden de entrada (junta los cierres parciales)."""
    d = _leer_trades(f)
    x = d["Entry name"].str.extract(r"^([A-Z0-9]+)_E_([LS])_(\d+)$")
    mods = set(d["Entry name"].str.extract(r"^([A-Z0-9]+)_", expand=False).dropna())
    t_max = _horas(pd.concat([d["Entry time"], d["Exit time"]])).max()
    if t_max >= FRONTERA:
        raise SystemExit(f"{f.name}: tiene operaciones desde el 2026-10-01 (sellado). Exportar de nuevo con fin 2026-09-30.")
    if len(mods) > 1:      # modo cartera: NT8 cruza módulos y una entrada puede figurar en la columna de salida
        g = _leer_grilla(f)
        return g.assign(ts=g.t, pxs=np.nan)
    ajenas = sorted(set(d.loc[x[0].isna(), "Entry name"].dropna().str.replace(r"\d+$", "#", regex=True)))
    if ajenas:
        print(f"  aviso {f.name}: nombres de entrada no reconocidos {ajenas[:6]}")
    d = d.assign(modulo=x[0], lado=np.where(x[1] == "L", 1, -1))[x[0].notna()]
    for a, b in (("Entry time", "t"), ("Exit time", "ts")):
        d[b] = _horas(d[a])
    for a, b in (("Entry price", "px"), ("Exit price", "pxs")):
        d[b] = pd.to_numeric(d[a].str.replace(",", "."), errors="coerce")
    d = d.sort_values(["t", "ts"], kind="stable")
    return d.groupby(["modulo", "Entry name"], sort=False).agg(t=("t", "min"), px=("px", "first"), lado=("lado", "first"), ts=("ts", "max"),
                                                               pxs=("pxs", "last")).reset_index()


def _comparar_ops(v: pd.DataFrame, e: pd.DataFrame, huso: str) -> tuple[dict, pd.DataFrame]:
    """Coincidencia uno a uno de entradas (±1 min y mismo lado) y, sobre las emparejadas, de salidas."""
    v = v.assign(tu=_a_utc(v.t, huso), tsu=_a_utc(v.ts, huso)).dropna(subset=["tu"]).sort_values("tu").reset_index(drop=True)
    if len(v):
        e = e[(e.tu >= v.tu.min().normalize()) & (e.tu <= v.tu.max().normalize() + pd.Timedelta("1D"))]
    e = e.sort_values("tu").reset_index(drop=True).assign(k=lambda x: x.index, te=lambda x: x.tu)
    a = pd.merge_asof(v, e, on="tu", by="lado", direction="nearest", tolerance=pd.Timedelta("1min"))
    a.loc[a.k.duplicated() & a.k.notna(), ["k", "te", "px_e", "tx_e", "pxs_e"]] = None
    emp = a[a.k.notna()]
    dv, de = set(zip(v.tu.dt.date, v.lado)), set(zip(e.tu.dt.date, e.lado))
    sal = (emp.tsu - pd.to_datetime(emp.tx_e)).abs() <= pd.Timedelta("1min")
    pct = lambda x, n: round(float(x) / n, 3) if n else None
    r = dict(huso=huso.split("/")[-1], entradas_nt8=len(v), entradas_edgelab=len(e), nt8_en_edgelab=pct(len(emp), len(v)),
             edgelab_en_nt8=pct(len(emp), len(e)), mismo_precio=pct((emp.px - emp.px_e.astype(float)).abs().lt(0.01).sum(), len(emp)),
             misma_salida=pct(sal.sum(), len(emp)), mismo_precio_salida=pct((emp.pxs - emp.pxs_e.astype(float)).abs().lt(0.01).sum(), len(emp)),
             mismo_dia_y_lado=pct(len(dv & de), len(dv)))
    solo_nt8 = a[a.k.isna()][["tu", "lado", "px"]].assign(falta_en="edgelab")
    solo_el = e[~e.k.isin(emp.k)][["tu", "lado", "px_e"]].rename(columns={"px_e": "px"}).assign(falta_en="nt8")
    return r, pd.concat([solo_nt8, solo_el]).sort_values("tu")


def _salidas_cartera(f: Path, e: pd.DataFrame, mod: str, huso: str) -> dict:
    """En modo cartera el emparejado de NT8 no vale, pero cada orden lleva el nombre de su módulo: compara las órdenes de salida."""
    d = _leer_trades(f)
    n = pd.concat([d[[f"{a} name", f"{a} time", f"{a} price"]].set_axis(["nombre", "t", "px"], axis=1) for a in ("Entry", "Exit")])
    n = n[n.nombre.str.startswith(mod + "_", na=False) & ~n.nombre.str.contains(r"_E_[LS]_\d+$", na=True)].drop_duplicates("nombre")
    v = pd.DataFrame({"tu": _a_utc(_horas(n.t), huso), "px": pd.to_numeric(n.px.str.replace(",", "."), errors="coerce")}).dropna().sort_values("tu")
    a = pd.merge_asof(e[["tx_e", "pxs_e"]].rename(columns={"tx_e": "tu"}).sort_values("tu"), v, on="tu", direction="nearest",
                      tolerance=pd.Timedelta("1min"))
    ok = a.px.notna()
    return dict(misma_salida=round(float(ok.mean()), 3), mismo_precio_salida=round(float((a.px - a.pxs_e)[ok].abs().lt(0.01).mean()), 3) if ok.any() else None)


def originales(carpeta: str, salida: str = "") -> dict:
    fs = sorted([*Path(carpeta).glob("*.csv"), *Path(carpeta).glob("*.csv.gz")])
    if not fs:
        raise SystemExit(f"No hay exportaciones .csv en {carpeta}")
    G = {f.name: _leer_original(f) for f in fs}
    # NQ cotizaba cerca de 17.000 en enero-febrero de 2024; la serie ajustada le suma 2.731,5.
    niveles = {n: float(g.px[g.t < "2024-03-01"].median()) > 19000 for n, g in G.items()}
    if len(set(niveles.values())) > 1:
        raise SystemExit(f"Hay exportaciones ajustadas y sin ajustar mezcladas: {niveles}")
    ajustar = next(iter(niveles.values()))
    print("precios " + ("ajustados hacia atrás" if ajustar else "sin ajustar"))
    E = _ops_edgelab_ajustado([m for m in TODOS if any((g.modulo == m).any() for g in G.values())], ajustar)
    res: dict = {}
    for nombre, g in G.items():
        una = g.modulo.nunique() == 1
        print(f"{nombre} ({'un módulo' if una else 'modo cartera: salidas por nombre de orden'})")
        res[nombre] = {}
        for mod in [m for m in E if (g.modulo == m).any()]:
            r, dif = max((_comparar_ops(g[g.modulo == mod], E[mod], h) for h in HUSOS), key=lambda x: x[0]["nt8_en_edgelab"] or 0)
            if not una:
                huso = next(h for h in HUSOS if h.endswith(r["huso"]))
                r.update(_salidas_cartera(Path(carpeta) / nombre, E[mod], mod, huso))
            r["primeras_diferencias"] = [f"{t:%Y-%m-%d %H:%M} UTC {'largo' if l > 0 else 'corto'} falta en {q}"
                                         for t, l, q in zip(dif.tu.head(5), dif.lado, dif.falta_en)]
            res[nombre][mod] = r
            print(f"  {mod:4s} " + " ".join(f"{k}={x}" for k, x in r.items() if k != "primeras_diferencias"))
    if salida:
        Path(salida).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    return res


def grillas() -> dict:
    E = _ops_edgelab_ajustado(["A1", "A20", "R", "Z", "V", "S", "W", "P", "F", "E", "C", "O"])
    res = {}
    for f in sorted(GRILLAS.glob("*.csv.gz")):
        g = _leer_grilla(f)
        fila = {}
        for mod, e in E.items():
            mejor = None
            for tz in HUSOS:
                v = g[g.modulo == mod].copy()
                v["tu"] = v.t.dt.tz_localize(tz, ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC").dt.tz_localize(None)
                v = v.dropna(subset=["tu"]).assign(tu=lambda x: x.tu.astype("datetime64[ns]")).sort_values("tu")
                a = pd.merge_asof(v, e.assign(te=e.tu).sort_values("tu"), on="tu", by="lado", direction="nearest",
                                  tolerance=pd.Timedelta("1min"))
                emp = a.dropna(subset=["te"])
                dias = len(set(zip(v.tu.dt.date, v.lado)) & set(zip(e.tu.dt.date, e.lado))) / max(len(set(zip(v.tu.dt.date, v.lado))), 1)
                r = dict(huso=tz.split("/")[-1], entradas_nt8=len(v), entradas_edgelab=len(e), misma_entrada=round(len(emp) / max(len(v), 1), 3),
                         mismo_precio=round(float((emp.px == emp.px_e).mean()), 3) if len(emp) else None, mismo_dia_y_lado=round(dias, 3))
                if mejor is None or r["misma_entrada"] > mejor["misma_entrada"]:
                    mejor = r
            fila[mod] = mejor
        res[f.name] = fila
    (OUT / "RESULTADO_GRILLAS_NT8.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for k, fila in res.items():
        print(k)
        for mod, r in fila.items():
            print(f"  {mod:4s} {r}")
    return res


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"vectorizar": vectorizar, "correr": correr, "correr_sep": lambda: correr("2021-09-01", USD_SEP), "comparar": comparar, "grillas": grillas,
     "originales": lambda: originales(*sys.argv[2:4])}.get(cmd, lambda: print(__doc__))()
