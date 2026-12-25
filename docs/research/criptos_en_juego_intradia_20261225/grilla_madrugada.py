import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from madrugada import *
bl=list(bloques({'ELEGIR'})); di=dias_de({'ELEGIR'}); R=[]
for hh in (0,1,2,3):
  for lb in (8,16):
    for u in (1,1.5,2):
      for h in (16,32):
        R.append(dict(hh=hh,lb=lb//4,u=u,h=h//4,**ficha(operaciones(['ELEGIR'],hh,lb,u,h,bl=bl),di)))
R=pd.DataFrame(R); R.to_csv(AQUI/'MADRUGADA_ELEGIR.csv',index=False,float_format='%.3f')
pd.set_option('display.width',250); print(R.round(2).to_string(index=False))
