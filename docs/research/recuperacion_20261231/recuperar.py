"""Reconstrucción por sesión de las celdas de PRECIO, sólo DESC. K68, sin restar precios entre ruedas."""

import os, sys, tempfile, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
from riesgo44 import D, dias, a5_bloque

M = D.parent / "matriz_precio_20261222"
spec = importlib.util.spec_from_file_location("matriz44", M / "base.py")
base = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = base
spec.loader.exec_module(base)
from edgelab.holdout import mascara_a5_desc


def barras(path, minutos=False):
    # NT8 marca cierre. Se seleccionan sólo ventanas DESC en la lectura.
    f = ds.dataset(path, format="parquet")
    fechas = pd.date_range("2006-01-01", "2026-09-30", freq="D")
    fechas = fechas[mascara_a5_desc(fechas.strftime("%Y%m%d"))]
    inicio = (
        (fechas - pd.Timedelta(hours=6))
        .tz_localize("America/New_York")
        .tz_convert("UTC")
        .tz_localize(None)
    )
    fin = (
        (fechas + pd.Timedelta(hours=17))
        .tz_localize("America/New_York")
        .tz_convert("UTC")
        .tz_localize(None)
    )
    col = ds.field("datetime")
    bloques = []
    for _, g in pd.Series(np.arange(len(fechas)), index=fechas).groupby(
        fechas.to_period("M")
    ):
        i, j = g.iloc[0], g.iloc[-1]
        bloques.append(
            (col > inicio[i].to_pydatetime()) & (col <= fin[j].to_pydatetime())
        )
    while len(bloques) > 1:
        bloques = [
            bloques[i] | bloques[i + 1] if i + 1 < len(bloques) else bloques[i]
            for i in range(0, len(bloques), 2)
        ]
    cols = ["open", "high", "low", "close"]
    x = (
        f.to_table(columns=["datetime"] + cols, filter=bloques[0])
        .to_pandas(ignore_metadata=True)
        .sort_values("datetime", kind="stable")
    )
    ny = (
        x.datetime.dt.tz_localize("UTC")
        .dt.tz_convert("America/New_York")
        .dt.tz_localize(None)
    )
    local = ny + pd.Timedelta(minutes=359)
    dia = local.dt.normalize()
    b = (local.dt.hour * 60 + local.dt.minute) // 15
    y = x.groupby([dia, b]).agg(dict(open="first", high="max", low="min", close="last"))
    y = y[y.index.get_level_values(1) < 92]
    fch = y.index.levels[0]
    a = np.full((len(fch), 92, 5), np.nan)
    a[y.index.codes[0], y.index.get_level_values(1), :4] = y.to_numpy()
    ok = np.isfinite(a[:, :, 3]).sum(axis=1) >= 40
    ses = fch.strftime("%Y%m%d").astype(int).to_numpy()[ok]
    if not mascara_a5_desc(ses).all():
        raise ValueError("Fuera de DESC")
    if minutos:
        r = fch.get_indexer(dia)
        t = (local.dt.hour * 60 + local.dt.minute).to_numpy()
        u = np.full((len(fch), 1440, 4), np.nan)
        if x.datetime.duplicated().any():
            raise ValueError("Minutos duplicados")
        u[r, t] = x[cols].to_numpy()
        return ses, a[ok], u[ok]
    return ses, a[ok]


def calcular(m, path):
    ses, A = barras(path)
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            Path("barras").mkdir()
            np.savez(f"barras/{m}.npz", ses=ses, A=A)
            return base.reglas(m)
        finally:
            os.chdir(cwd)


def medir(s, g, k, canasta):
    op = (k > 0) & np.isfinite(g)
    net = g - k
    x = pd.Series(np.where(op, net, 0.0), index=s, dtype=float)
    a = canasta.reindex(x.index).dropna()
    u = x.loc[a.index]
    grupo = u.groupby(u.index // 100)
    control = ((grupo.transform("sum") - u) / (grupo.transform("size") - 1)).fillna(u)
    neg = a < 0
    return dict(
        n44=op.sum(),
        bruto44=g[op].mean(),
        costo44=k[op].mean(),
        neto44=net[op].mean(),
        hasta22=net[op & (s < 20230101)].mean(),
        desde23=net[op & (s >= 20230101)].mean(),
        doble=(g[op] - 2 * k[op]).mean(),
        comunes=len(a),
        activas=np.isin(s[op], a.index).sum(),
        corr=u.corr(a),
        rojos=u[neg].sum(),
        control=control[neg].sum(),
        sin5=u.sum() - u.nlargest(5).sum(),
    )


def main():
    canasta = dias()["con_orb", "historico"].neto
    a = (
        pd.read_csv(D.parent / "PARCIALES.csv")
        .query("unidad=='ATR20/op' and estado in ['REVISAR_COSTOS','SOLO_CONTEXTO']")
        .copy()
    )
    a["situacion"] = "pendiente_fuente"
    ops = []
    filas = []
    for m, z in a.groupby("mercado"):
        path = Path(os.environ["M1_DIR"]) / f"{m}_M1_nonadj_utc.parquet"
        if not path.exists() or not z.contexto.str.startswith("nt8/").all():
            continue
        s, n, g, k = calcular(m, path)
        for r in z.itertuples():
            _, e, x, stop = r.contexto.split("/")
            nombre = "|".join(
                [r.mecanismo, e.replace(":", ""), x.replace(":", "")]
                + ([] if stop == "-" else [stop])
            )
            if nombre not in n:
                a.loc[r.Index, "situacion"] = "sin_regla"
                continue
            j = n.index(nombre)
            b, c = g[:, j].astype(float), k[:, j].astype(float)
            op = (c > 0) & np.isfinite(b)
            if not op.any():
                a.loc[r.Index, "situacion"] = "sin_operaciones"
                continue
            ops.append(
                pd.DataFrame(dict(fila=r.fila, sesion=s[op], bruto=b[op], costo=c[op]))
            )
            v = medir(s, b, c, canasta)
            filas.append(dict(fila=r.fila, **v))
            a.loc[r.Index, "situacion"] = "recalculada"
        print(m, len(s), len(filas), flush=True)
    pd.concat(ops, ignore_index=True).to_parquet(
        D / "SESIONES44.parquet", index=False, compression="zstd"
    )
    a.merge(pd.DataFrame(filas), on="fila", how="left", validate="1:1").to_csv(
        D / "MATRIZ44.csv", index=False, float_format="%.8f"
    )


if __name__ == "__main__":
    main()
