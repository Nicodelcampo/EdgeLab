"""Reproducción posterior con posición agregada. Sólo DESC. No emite órdenes."""
from estabilidad38 import BASE,pd,np
from panel import exigir_desc


def capacidad(x,s):
    inicio=pd.to_datetime(s.ejecutada) if 'ejecutada' in s else pd.to_datetime(s.sesion.astype(str)+" 15:55")
    fin=pd.to_datetime(s.salida.astype(str)+" "+s.hora_salida)
    filas=[]
    for t in x.itertuples():
        i,j=pd.Timestamp(t.entra_ny),pd.Timestamp(t.sale_ny)
        # Antes de entrar, sólo considerar órdenes ya llenadas. Una nueva entrada
        # swing por límite durante el día no puede ocurrir entre 09:31 y 15:54.
        abierta=(inicio<=i)&(fin>i)
        nq=int((abierta & s.mercado.eq("NQ")).sum())
        signo=1 if t.lado=="COMPRA" else -1
        posiciones=int(abierta.sum())-nq+abs(nq+signo)
        filas.append(dict(sesion=t.sesion,entra=t.entra_ny,sale=t.sale_ny,lado=t.lado,
                         antes=nq,durante=nq+signo,restantes=int(abierta.sum())-nq,
                         pico=posiciones,aceptada=posiciones<=4,neto=t.neto,adverso=t.adverso))
        assert i.time()>=pd.Timestamp("09:30").time() and j.time()<=pd.Timestamp("15:55").time()
        assert not ((inicio>i)&(inicio<j)).any()
    return pd.DataFrame(filas)


def main():
    from aporte39 import dd
    x=pd.read_csv(BASE/"PATAS39.csv.gz").query("regla=='RUPTURA_PREVIA'")
    exigir_desc(x.sesion)
    d=pd.read_csv(BASE/"DIAS39.csv",index_col=0)
    todo=[]
    for k,s in [("base","38"),("espera","38F")]:
        a=pd.read_csv(BASE/f"OPS{s}.csv.gz").query("regla==@k and completo and sesion>=20200101")
        v=capacidad(x,a)
        todo.append(v.assign(base=k))
        z=v[v.aceptada].set_index("sesion").neto.reindex(d.index,fill_value=0)
        print(k,len(v),v.aceptada.sum(),z.sum(),dd(d[k]+z),z[d[k].nsmallest(10).index].sum(),v.durante.value_counts().to_dict())
    pd.concat(todo).to_csv(BASE/"CAPACIDAD39.csv",index=False)


if __name__=="__main__": main()
