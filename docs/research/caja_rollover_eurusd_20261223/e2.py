"""Etapa 2: aceptacion x entrada x freno x objetivo x hora de salida x reentrada. Spread real por minuto + 0,6 pip de comision + 0,2 de deslizamiento en el freno. Neto y bruto en ATR."""
from e1 import *; import itertools
ENT=['directa','lim borde','lim medio','lim opuesto','retest y confirma','Londres +8h','Londres +9h si sigue afuera','retest solo desde +8h','consolida 30m']; ST=[('opuesto',0,0.),('0.15 ATR',1,.15),('0.3 ATR',1,.3),('0.6 ATR',1,.6)]; TP=[0.,1.,2.,3.]; XT=[660,840,1300]; RE=[0,1,2]
@nb.njit(cache=True)
def entra(A,T,S,H,W,fin,atr,te,L,t0):
    n=len(T); I=np.full(n,-1,np.int64); P=np.zeros(n)
    for i in range(n):
        if T[i]<0: continue
        s=S[i]; b=H[i] if s>0 else W[i]; o=W[i] if s>0 else H[i]; e=t0[i]+L; j=T[i]+1
        if te==0: I[i]=j;P[i]=A[j,0]+s*A[j,4]/2;continue
        if te in(5,6):
            k=e+(480 if te==5 else 540)
            if k<=j: continue
            if te==6 and s*(A[k-1,3]-b)<=0: continue
            I[i]=k;P[i]=A[k,0]+s*A[k,4]/2;continue
        if te in(1,2,3,7):
            p=b if te in(1,7) else (H[i]+W[i])/2 if te==2 else o+s*.1*(H[i]-W[i])
            k0=max(j,e+480) if te==7 else j
            for k in range(k0,min(e+720,fin[i])):
                x=(A[k,2]+A[k,4]/2) if s>0 else -(A[k,1]-A[k,4]/2)
                if x<=s*p: 
                    q=A[k,0]+s*A[k,4]/2; I[i]=k;P[i]=q if s*(q-p)<0 else p;break
            continue
        if te==4:
            toco=False;r=0
            for k in range(j,min(e+720,fin[i]-1)):
                if not toco: toco=(A[k,2]<=b) if s>0 else (A[k,1]>=b); continue
                r=r+1 if s*(A[k,3]-b)>0 else 0
                if r>=15: I[i]=k+1;P[i]=A[k+1,0]+s*A[k+1,4]/2;break
            continue
        if te==8:
            for k in range(j+30,min(e+720,fin[i]-1)):
                h=-1e9;l=1e9
                for m in range(k-29,k+1): h=max(h,A[m,1]);l=min(l,A[m,2])
                if h-l<.08*atr[i] and s*(A[k,3]-b)>0: I[i]=k+1;P[i]=A[k+1,0]+s*A[k+1,4]/2;break
    return I,P
@nb.njit(cache=True)
def sale(A,I,P,S,H,W,atr,xt,ts,vs,tp,re,com,desl):
    n=len(I); N=np.full(n,np.nan); G=np.zeros(n); K=np.zeros(n)
    for i in range(n):
        if I[i]<0 or I[i]>=xt[i]-5: continue
        s=S[i];j=I[i];p=P[i];tot=0.;gr=0.;ops=0
        while True:
            o=W[i] if s>0 else H[i]; sl=o if ts==0 else p-s*vs*atr[i]
            if s*(p-sl)<.05*atr[i]: sl=p-s*.05*atr[i]
            R=s*(p-sl); ob=p+s*tp*R if tp>0 else s*1e9; pm=p-s*A[j,4]/2; k=j; par=False
            while k<xt[i]:
                sp=A[k,4]/2; mal=(A[k,2]-sp) if s>0 else (A[k,1]+sp); bien=(A[k,1]-sp) if s>0 else (A[k,2]+sp)
                if s*(mal-sl)<=0: q=A[k,0]-s*sp; q=q if (s*(q-sl)<0 and k>j) else sl; q-=s*desl; par=True; break
                if s*(bien-ob)>=0 and k>j: q=ob; break
                k+=1
            if k>=xt[i]: k=xt[i]; q=A[k,0]-s*A[k,4]/2
            tot+=s*(q-p)-com; gr+=s*(q+s*A[min(k,xt[i]),4]/2-pm); ops+=1
            if not par or re==0 or ops>=3: break
            r=0;r2=0;z=-1
            for m in range(k,xt[i]-30):
                c=A[m,3]; r=r+1 if c>H[i] else 0; r2=r2+1 if c<W[i] else 0
                if r>=15 and (re==2 or s>0): z=m+1;s2=1;break
                if r2>=15 and (re==2 or s<0): z=m+1;s2=-1;break
            if z<0: break
            s=s2;j=z;p=A[j,0]+s*A[j,4]/2
        N[i]=tot/atr[i];G[i]=gr/atr[i];K[i]=ops
    return N,G,K
AC=['cierre afuera','15 min seguidos','120 min seguidos','50% tiempo a 2h','80% tiempo a 2h','50% tiempo a 3h','vol afuera 2.0 caja','50% vol a 2h','15 min a .25 caja','dist 0.1 ATR']
def grilla(z,t0,kk,L=60,acs=AC,guarda=False):
    pip=.01 if 'JPY' in z.p else .0001; atr=z.atr[kk]; ex=z.parte[kk]==2; mm=z.fec[kk]//100; _,mi=np.unique(mm,return_inverse=True); M=mi.max()+1; em=np.array([ex[mi==j][0] for j in range(M)]); out=[]
    for ac in acs:
        T,S,H,W=acepta(z.A,t0,atr,L,360,*DEF[ac])
        for te in range(9):
            I,P=entra(z.A,T,S,H,W,t0+L+1300,atr,te,L,t0)
            for (sn,ts,vs),tp,x,re in itertools.product(ST,TP,XT,RE):
                if re and (tp>1.5 or te>4): continue
                N,G,K=sale(z.A,I,P,S,H,W,atr,t0+L+x,ts,vs,tp,re,.6*pip,.2*pip); q=np.isfinite(N)
                if q.sum()<150: continue
                pm=np.bincount(mi[q],N[q],M); f=lambda k:pm[k].mean()/pm[k].std()*k.sum()**.5; out.append((ac,ENT[te],sn,tp,x,re,K[q].sum()/M,G[q].mean(),N[q].mean(),N[q&~ex].mean(),N[q&ex].mean(),f(~em),f(em),f(em|~em)))
    return pd.DataFrame(out,columns='acepta entrada freno obj salida re ops_mes bruto neto n_taller n_examen t_taller t_examen t'.split())
if __name__=='__main__':
    p=sys.argv[1]; z=Par(p); R=[]
    for h in sys.argv[2].split(','): 
        t0,kk=z.cajas(1320,reloj='UTC',vida=1301) if h=='UTC' else z.cajas(int(h)*60,vida=1301)
        if len(t0)>400: R.append(grilla(z,t0,kk).assign(caja=h,n=len(t0)))
    pd.concat(R).to_pickle(f'e2_{p}_{sys.argv[3]}.pkl')
