"""Incremento de las tres nocturnas y control de pérdidas predefinido de USD 240."""
import numpy as np
import pandas as pd
from evaluar import base_causal, DIR, costos, rt, calendario, serie, metricas, PLANES, exigir_desc
from barras import leer


def analizar(x, contrato):
    m = {"SIL":"SI","MGC":"GC","6J":"6J"}[contrato]
    b = leer(m)
    tick = costos.tick_size(contrato)
    valor = costos.tick_value_usd(contrato)
    distancia = int((240-costos.friccion_rt_usd(contrato))/valor)*tick
    z = x.copy()
    for i,r in x.iterrows():
        camino = b.loc[r.entrada:r.salida].iloc[:-1]
        lado = r.lado
        entrada = camino.open.iloc[0]
        nivel = entrada-lado*distancia
        hit = camino[camino.low<=nivel] if lado>0 else camino[camino.high>=nivel]
        if len(hit):
            real = min(-distancia,lado*(hit.open.iloc[0]-entrada))
            z.loc[i,"bruto"] = real*valor/tick
            z.loc[i,"neto"] = z.loc[i,"bruto"]-r.costo
            z.loc[i,"minimo"] = z.loc[i,"neto"]
    return z


def main():
    ops = pd.read_csv(DIR/"OPERACIONES.csv.gz")
    dias = calendario()
    base = base_causal(ops)
    x = pd.read_csv(DIR/"NOCTURNAS.csv")
    exigir_desc(x.sesion)
    exigir_desc(ops.sesion)
    x = x[x.evento & x.sesion.isin(dias)].copy()
    grupos = {"base":base}
    for c,y in x.groupby("contrato"):
        for nombre,w in [(c,y),(c+"_240",analizar(y,c))]:
            w = w.assign(pata=nombre,riesgo=240)
            print(nombre,len(w),w.neto.mean(),w.minimo.min())
            grupos[nombre] = pd.concat([base,w],ignore_index=True)
    filas = []
    for sem in (5,77):
        J = rt.indices(4000,253,len(dias),sem)
        for nombre,v in grupos.items():
            for ret in (0,.25,.5):
                p,lo = serie(v,dias,ret,0)
                filas.append(dict(semilla=sem,grupo=nombre,retencion=ret,
                                  **metricas(J,p,lo,PLANES["Flex50_50"])))
    pd.DataFrame(filas).round(6).to_csv(DIR/"APORTE.csv",index=False)


if __name__ == "__main__":
    main()
