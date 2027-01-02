"""Tabla común: familia entera con el mismo peso (0 si no opera), antes y desde 2020, y elegir en una mitad para leer en la otra."""
import numpy as np,pandas as pd
def t(x): return x.mean()/x.std()*len(x)**.5 if len(x)>19 and x.std()>0 else np.nan
def fila(nom,A,B,N,corte=20200000):
    """A neto, B bruto por día y variante (columnas), N operaciones por día y variante."""
    d=A.index>=corte; p=~d; op=lambda X,q:X[q].sum().sum()/max(N[q].sum().sum(),1); D=A.mean(axis=1); G=B.mean(axis=1); m=lambda q:A[q].sum()/N[q].sum().clip(lower=1); y=A.index//10000; a=d&(y<=2022); b=y>=2023; T=lambda q:A[q].apply(t)
    M=m(d); i=T(a).idxmax() if T(a).notna().any() else None; j=T(b).idxmax() if T(b).notna().any() else None; z=D[d]; an=D.groupby(y).sum()
    return dict(regla=nom,var=A.shape[1],ops_mes=round(N[d].sum().mean()/max(d.sum(),1)*21,1),antes_bruto=op(B,p),t1=t(G[p]),antes_neto=op(A,p),desde_bruto=op(B,d),t2=t(G[d]),desde_neto=op(A,d),t3=t(z),ganan=f"{(M>0).mean():.0%}",mejor=M.max(),n20_22=op(A,a),n23_26=op(A,b),elijo1=m(b)[i] if i is not None else np.nan,elijo2=m(a)[j] if j is not None else np.nan,sin10=(z.sum()-z.nlargest(10).sum())/max(N[d].sum().mean(),1),anios=f"{int((an>0).sum())}/{len(an)}")
def ver(F): pd.set_option("display.width",330); pd.set_option("display.max_columns",40); print(pd.DataFrame(F).round(3).to_string(index=False),flush=True)
