"""K68: excluye ventanas completas de posible empalme. Sólo sesiones DESC."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"payout_desc_20261227"))
from barras import leer,pd,np,exigir_desc,a5_bloque
from evaluar import mcal,costos
from m1 import MICRO,elegible

INDICES=["ES","NQ","YM","RTY"]


def ruedas():
    agenda=mcal.get_calendar("NYSE").schedule("2006-01-01","2026-09-30")
    i=agenda.index
    z=pd.DataFrame(index=i)
    z["sesion"]=i.strftime("%Y%m%d").astype(int)
    z["desc"]=z.sesion.map(a5_bloque).eq("DESC")
    z["larga"]=agenda.market_close.dt.tz_convert("America/New_York").dt.hour>=16
    return z


def datos(m,z):
    b=leer(m,2006)
    t=b.index.hour*60+b.index.minute
    a=z.copy()
    def precio(j):
        g=b[t==j].set_index("ses")
        return a.sesion.map(g.open)
    a["p"]=precio(955)
    a["demora"]=precio(956)
    a["am"]=precio(570)
    a["noche"]=precio(1110)
    g=b[(t>=570)&(t<955)].groupby("ses")
    a["alto"]=a.sesion.map(g.high.max())
    a["bajo"]=a.sesion.map(g.low.min())
    a["c"]=a.sesion.map(g.close.last())
    a["ibs"]=(a.c-a.bajo)/(a.alto-a.bajo)
    rango=a.alto-a.bajo
    valida=a.desc&a.larga&a.sesion.map(g.size()).ge(380)&(rango>0)&a.ibs.between(0,1)
    valida&=~a.sesion.isin([20201019,20201020,20201022])
    a["limpia"]=valida&a.sesion.map(lambda d:elegible(d,m))&a.p.notna()&a.demora.notna()
    a["valida"]=valida
    a["d7"]=a.c.eq(a.c.where(a.limpia).rolling(7).min())
    a["d7_ok"]=a.limpia.rolling(7).sum().eq(7)
    a["cabe"]=a.limpia.iloc[::-1].rolling(4).sum().eq(4).iloc[::-1]
    # El movimiento nocturno no cruza empalmes: ambos precios en la misma sesión CME.
    no=(a.am/a.noche-1).where(valida & (a.noche>0))
    hist=no.dropna().rolling(60)
    score=(hist.mean()/hist.std()).reindex(a.index).ffill().shift()
    a["prima"]=score
    a["mercado"]=m
    # Extremos de la posición de 15:55 anterior hasta 15:55 actual, incluye la reapertura.
    anterior=b[(t>=955)&(t<1020)].groupby("ses").low.min()
    resto=b[(t>=1080)|(t<955)].groupby("ses").low.min()
    a["minimo"]=np.minimum(a.sesion.map(anterior).shift(),a.sesion.map(resto))
    col=["sesion","mercado","p","demora","c","am","noche","alto","bajo","ibs","prima","d7","d7_ok","limpia","cabe","minimo"]
    return a.loc[a.desc,col].assign(pos=np.flatnonzero(a.desc))


if __name__=="__main__":
    z=ruedas()
    panel=[]
    for m in INDICES:
        print(m,flush=True)
        panel.append(datos(m,z))
    a=pd.concat(panel,ignore_index=True)
    exigir_desc(a.sesion)
    print(a.groupby("mercado")[["p","noche","prima"]].count())
    a.to_csv(D/"PANEL_DESC.csv.gz",index=False,compression={"method":"gzip","mtime":0})
