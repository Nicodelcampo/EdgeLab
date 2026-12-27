"""Cuenta en papel. Sólo vectores DESC. Plazos en sesiones CME desde la compra."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pandas_market_calendars as mcal

DIR = Path(__file__).resolve().parent
ROOT = DIR.parents[2]
sys.path[:0] = [str(ROOT), str(DIR.parent / "canon_props_intradia_20261225")]
from edgelab import costos
from edgelab.holdout import a5_bloque
import rotacion as rt

PATAS = {"ORB_NQ": ("NQ", "MNQ", .4), "TERCER_VIERNES": ("NQ", "MNQ", 1),
         "BCE_SIGUE": ("6E", "6E", .5), "TESTIMONIO": ("ES", "MES", 1.5)}
PLANES = {"Flex50_50": rt.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2),
          "Flex50_40": rt.PLANES["Lucid Flex 50K"],
          "FTMO_Growth": rt.PLANES["FTMO Futures Growth 50K"]}


def calendario():
    dias = mcal.get_calendar("CME_Equity").valid_days("2020-01-01", "2026-09-30")
    return pd.Index([int(d) for d in dias.strftime("%Y%m%d") if a5_bloque(d) == "DESC"], name="sesion")


def exigir_desc(fechas):
    if any(a5_bloque(int(d)) != "DESC" for d in set(fechas)):
        raise ValueError("Se esperaba exclusivamente DESC")


def operaciones():
    partes = []
    for nombre, (m, contrato, stop) in PATAS.items():
        f = ROOT / "docs" / "estrategias" / (nombre + ".csv.gz")
        exigir_desc(pd.read_csv(f, usecols=["sesion"]).sesion)
        x = pd.read_csv(f)
        x = x[(x.mercado == m) & (x.sesion >= 20200101)].sort_values("entra_ny").copy()
        # Homogeneizar a precio de referencia al final de DESC, sólo para escenarios de tamaño.
        punto = costos.tick_value_usd(contrato) / costos.tick_size(contrato)
        escala = x.precio_entrada.iloc[-1] / x.precio_entrada * punto
        x["escala"] = escala
        x["bruto"] = (x.precio_salida - x.precio_entrada) * np.where(x.lado == "COMPRA", 1, -1) * escala
        x["riesgo"] = x.U * stop * escala
        x["costo"] = costos.friccion_rt_usd(contrato) + (2 if nombre == "ORB_NQ" else 0)
        x["neto"] = x.bruto - x.costo
        partes.append(x.assign(pata=nombre, contrato=contrato))
    return pd.concat(partes, ignore_index=True)


def serie(ops, dias, retencion, excursion):
    """Reducir la media neta de cada pata, conservando la dispersión en USD."""
    x = ops.copy()
    if not x.sesion.isin(dias).all():
        raise ValueError("Operaciones fuera de calendario")
    mu = x.groupby("pata").neto.transform("mean")
    x["p"] = x.neto - (1 - retencion) * mu.clip(lower=0)
    # Suma conservadora de mínimos por operación, incluso cuando no fueron simultáneos.
    x["lo"] = x.minimo + x.p - x.neto - excursion * x.riesgo
    a = x.groupby("sesion")[["p", "lo"]].sum().reindex(dias, fill_value=0)
    if not np.isfinite(a.values).all():
        raise ValueError("Datos no finitos")
    return a.p.to_numpy(), a.lo.to_numpy()


def metricas(J, p, lo, plan):
    out = {}
    for h in (21, 30, 42, 60, 63, 90, 252):
        # La primera iteración del motor compra al cierre. Agregar esa sesión cero.
        R = rt.rotar(J[:, :h+1].copy(), np.stack([p,p]), np.stack([lo,lo]),
                     plan[None,:], np.zeros(1,np.int64), np.ones(1), np.ones(1),
                     500., 1., 1, 1, 1, 0, 1e18, 0, 0., 0., 0., -1, 10, 0)
        cobro = R[:,7] >= 0
        caja = R[:,1]
        out[f"cobra_{h}"] = cobro.mean()
        out[f"recupera_{h}"] = (cobro & (caja >= 0)).mean()
        out[f"pierde_{h}"] = (caja < 0).mean()
        out[f"mediana_{h}"] = np.median(caja)
        out[f"media_{h}"] = caja.mean()
    out["dia_condicional"] = np.median(R[cobro,7]) if cobro.any() else np.nan
    return out


def base_causal(ops):
    orden = ops.sort_values(["sesion","entra_ny","pata"])
    primera = orden.drop_duplicates(["sesion","contrato"])[["sesion","contrato","pata"]]
    return orden.merge(primera,on=["sesion","contrato","pata"],validate="many_to_one")


def main():
    dias, ops = calendario(), operaciones()
    from barras import contrastar
    ops = contrastar(ops)
    print(len(dias), ops.groupby("pata").neto.agg(["size","mean"]))
    # Prioridad a la primera entrada del día por contrato, sin mirar señales futuras.
    grupos = {"orb": ops[ops.pata=="ORB_NQ"], "cuatro": base_causal(ops)}
    for pata in list(PATAS)[1:]:
        grupos[pata] = base_causal(ops[ops.pata.isin(["ORB_NQ",pata])])
    filas = []
    for sem in (5,77):
        J = rt.indices(4000, 253, len(dias), sem)
        for nombre, x in grupos.items():
            for ret in (0, .25, .5, 1):
                for exc in (0, .25):
                    p, lo = serie(x, dias, ret, exc)
                    for plan, regla in PLANES.items():
                        filas.append(dict(semilla=sem, grupo=nombre, plan=plan, n=len(x),
                                          retencion=ret, excursion=exc, **metricas(J,p,lo,regla)))
    pd.DataFrame(filas).round(6).to_csv(DIR/"PLAZOS.csv",index=False)
    ops.to_csv(DIR/"OPERACIONES.csv.gz", index=False, compression={"method":"gzip","mtime":0})


if __name__ == "__main__":
    main()
