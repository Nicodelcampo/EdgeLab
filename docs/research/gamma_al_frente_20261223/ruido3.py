"""Nulo exacto (media cero en los dias operados). a) prueba t en el peor caso; b) alternativa: correr la serie de vetos a otras fechas. Vetos en rachas de ~5 dias, como paredes que duran una semana."""
import sys; s=open('ruido.py',encoding='utf8').read(); i=s.index('for rho in'); j=s.index('L={}'); k=s.index('for n in (60,250,800)'); exec(s[:i]+s[j:k].replace("print(","(lambda *a:None)("))
C=['W','V','T','Q','S','F','P','A1']; Z=X[C]; Z=((Z-Z.mean())/Z.std()).fillna(0).to_numpy(); print('media por modulo',np.abs(Z.mean(0)).max().round(6))
def rachas(sh,p):
    a=np.zeros(sh,bool); u=g.random(sh); q=g.random(sh)<p; a[:,0]=q[:,0]
    for t in range(1,sh[1]): a[:,t]=np.where(u[:,t]<.8,a[:,t-1],q[:,t])
    return a
for n in (60,250,800):
    for p in (.1,.35):
        c=np.zeros(2); M=1000
        for _ in range(M//100):
            i=(g.integers(0,N,(100,1))+np.arange(n))%N; v=Z[i]; v=np.concatenate((v,v.mean(2,keepdims=True)),2); a=rachas((100,n,1),p); f=lambda a:-(v*a); x=f(a); sd=x.std(1,ddof=1); z=np.divide(x.mean(1)*n**.5,sd,out=np.zeros_like(sd),where=sd>0); c[0]+=(z>T.isf(.05/9,n-1)).any(-1).sum()
            e=lambda a:(-(v*(a-a.mean(1,keepdims=True))).sum(1)/n**.5); o=e(a).max(-1); G=np.stack([e(np.roll(a,int(r),1)).max(-1) for r in g.integers(5,n-5,99)]); c[1]+=((G>=o).sum(0)+1<=5).sum()
        print(f'{n} fechas, veto {p:.0%}: prueba t {c[0]/M*100:.1f} %, corrimiento de fechas {c[1]/M*100:.1f} % (limite 5; error +-0,7)')
