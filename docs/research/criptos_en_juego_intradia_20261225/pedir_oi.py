import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from base import *
q=diario(); g=grupos(); w=q[(q.rk<=60)].copy(); f=pd.to_datetime(w.d,unit='D'); w['mes']=f.dt.strftime('%Y%m'); w['d']=f.dt.strftime('%Y-%m-%d')
w=w[w.mes>='202201']; w['g']=w.mes.map(g); w['s']=w.s.astype(str)
w=w[w.g=='ELEGIR'] if len(sys.argv)<2 else w
w[['s','d','mes']].to_parquet(TMP/'oi_pedidos.parquet'); print(len(w))
