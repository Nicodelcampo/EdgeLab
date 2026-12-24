"""Versiones finales a mano, congeladas antes del examen, con pronostico (chance de neto > 0)."""
from aire import *
FU=['ext1.0','banda1.5','ruido_de_otros','ext_del_lider']; OR=['orb15','orb60']
def contra(d): return d.assign(g=-d.g)     # ir contra: mismo horario y salida; el freno de la original pasa a ser objetivo
CON={'AIRE V1':(lambda:arma(FU,0),.15),'AIRE V2':(lambda:arma(FU,2),.60),'AIRE V3 (3er disparo)':(lambda:arma(TR,2,conf=3),.62),'AIRE NQ V3':(lambda:arma(FU,3,mk=['NQ']),.72),
 'ORB NQ V1':(lambda:arma(OR,0,mk=['NQ']),.15),'ORB NQ V2':(lambda:arma(OR,2,mk=['NQ']),.52),'ORB NQ V3':(lambda:arma(OR,3,mk=['NQ']),.68),
 'SIN AIRE contra V1':(lambda:contra(arma(FU,0).query('cx<=1')),.35),'SIN AIRE contra V2':(lambda:contra(arma(FU,0).query('cx==0')),.60),'SIN AIRE contra V3 NQ+RTY':(lambda:contra(arma(FU,0,mk=['NQ','RTY']).query('cx==0')),.62)}
if __name__=='__main__':
    import sys; ex=sys.argv[1]=='examen'; pd.set_option('display.width',250); r=pd.DataFrame({k:dict(fila(f(),ex),pron=p) for k,(f,p) in CON.items()}).T; print(r.to_string(float_format=lambda x:f'{x:.3f}')); r.to_pickle(f'{AQ}/mano_{sys.argv[1]}.pkl')
