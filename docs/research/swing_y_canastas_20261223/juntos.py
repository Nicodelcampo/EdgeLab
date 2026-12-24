import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
C0=np.nanmean(PT,1); base=((C0>.7)&(IB<.3))*1.; vm=np.tile(vx/mov(vx,10),(len(MS),1)); pan=(D1<0)&(vm>=1.1)
print('## sobre los mismos dias'); linea('PANICO y CAPIT',pan*base); linea('PANICO o CAPIT',np.maximum(pan*1.,base)); linea('suma',pan*1.+base)
for a in(1.,1.05,1.1,1.15,1.2):
    for c in(0,.5,.6,.7,.8): 
        if (a,c)!=(1.,0): linea(f'VIX/ma>={a} capit>{c}',((D1<0)&(vm>=a)&(C0>c))*1.)
print('## cuatro indices sin EMD/RTY'); linea('PANICO y CAPIT NQ+ES',pan*base,['ES','NQ'])
