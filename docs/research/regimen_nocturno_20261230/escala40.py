"""Sensibilidad posterior en series DESC ya marcadas. No son órdenes."""
from gestion40 import BASE,cuenta,pd,np


def main():
    d=pd.read_csv(BASE/"DIAS40.csv.gz")
    filas=[]
    for (base,modo,caso),g in d.groupby(["base","modo","caso"]):
        if modo not in ("referencia","con_orb"): continue
        for nombre in ("FTMO_DOS_PASOS","FTMO_SWING_PAISES"):
            plan=cuenta.planes()[nombre]
            for h in (90,252):
                for escala in (1,2,3,4):
                    u=cuenta.correr(g.neto*escala/plan["saldo"],g.piso*escala/plan["saldo"],plan,
                          caminos=10000,dias=h,bloque=10,costo_plano=20*escala/plan["saldo"],seed=40)
                    ok=u[:,5]>0
                    filas.append(dict(base=base,modo=modo,caso=caso,plan=nombre,h=h,escala=escala,
                        fondeada=(u[:,3]>0).mean(),retiro=ok.mean(),positivo=(ok & (u[:,1]>0)).mean(),
                        caja=u[:,1].mean(),mediana=np.median(u[:,1]),p10=np.quantile(u[:,1],.1),
                        recompra=(u[:,2]>1).mean(),primera=(ok&(u[:,6]==1)).mean()))
    pd.DataFrame(filas).to_csv(BASE/"ESCALA40.csv",index=False,float_format="%.6f")


if __name__=="__main__": main()
