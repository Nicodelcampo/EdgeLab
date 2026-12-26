import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from madrugada import *
bl=list(bloques({'ELEGIR'})); di=dias_de({'ELEGIR'}); R=[]; pd.set_option('display.width',250)
def inv(q): return q.assign(l=-q.l,r=-q.r,f=-q.f,m=-q.m)
for hh in (12,13,14,15):
  for lb in (8,16,32):
    for u in (1.5,2):
      for h in (16,32):
        R.append(dict(hh=hh,lb=lb//4,u=u,h=h//4,**ficha(inv(operaciones(['ELEGIR'],hh,lb,u,h,bl=bl)),di)))
R=pd.DataFrame(R); R.to_csv(AQUI/'TARDE_ELEGIR.csv',index=False,float_format='%.3f')
c=['hh','lb','u','h','n','dias','bruto_op','exc','t_exc','Sh0','Sh10','Sh20','mpos','sin10','suma']; print(R[c].round(2).sort_values('t_exc').iloc[list(range(6))+list(range(-14,0))].to_string(index=False)); print('medias',R[c].mean().round(2).to_dict())
R=[]
base=dict(hh=2,lb=16,u=1.5,h=32)
for n,k in dict(base={},rvbajo=dict(rvmax=2.5),umax4=dict(umax=4),h6=dict(h=24),h10=dict(h=40),h12=dict(h=48),tope40=dict(tope=40),tope60=dict(tope=60),tope150=dict(tope=150),dem1=dict(demora=1),dem2=dict(demora=2),lb3=dict(lb=12),lb6=dict(lb=24),u25=dict(u=2.5),u3=dict(u=3)).items():
    q=operaciones(['ELEGIR'],**{**base,**k},bl=bl); R.append(dict(v=n,**ficha(q,di)))
q=operaciones(['ELEGIR'],**base,bl=bl); 
R.append(dict(v='rv>=2.5',**ficha(q[q.rv>=2.5],di))); R.append(dict(v='sin cubrir',**ficha(q,di,cubre=False))); fd=((q.t//86400+3)%7)>=5
R.append(dict(v='finde',**ficha(q[fd],di))); R.append(dict(v='semana',**ficha(q[~fd],di))); R.append(dict(v='vende',**ficha(q[q.l<0],di))); R.append(dict(v='compra',**ficha(q[q.l>0],di)))
print(pd.DataFrame(R).round(2).to_string(index=False))
