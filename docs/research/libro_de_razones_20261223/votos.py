"""Votos sin ajustar: suma de signos por grupo de razones, y suma de todas las razones. Sin elegir nada."""
from mide import *
def tt(v): return v.mean()/v.std()*len(v)**.5 if len(v)>20 and v.std()>0 else np.nan
if __name__=='__main__':
    for c in CL:
        D,bl,S,Y,ok=clase(c); _,_,_,Yb,_=clase(c,'g'); a=D//10000; gr=[b.split()[0] for b in bl]; V=np.stack([np.sign(S[:,:,[i for i,g in enumerate(gr) if g==u]].sum(2)) for u in dict.fromkeys(gr)],2).sum(2); C=S.sum(2)
        for nom,W in(('grupos',V),('razones',C)):
            for u in((2,3,4) if nom=='grupos' or c not in('IND','EUR','JAP') else (3,5,7)):
                s=np.where(W>=u,1,np.where(W<=-u,-1,0))[:,:,None].astype('int8'); q=s*ok[...,None]; act=(q!=0).any(0)[:,0]
                if act.sum()<40: continue
                P=pnl(q,Y)[:,0]; G=pnl(q,Yb)[:,0]; nn=(q!=0).sum(); br=G.sum(0)/nn; Z=[]
                for k in KS[:16]: z=corrido(s,k)*ok[...,None]; Z.append(pnl(z,Yb)[:,0].sum(0)/max((z!=0).sum(),1))
                Z=np.array(Z); zz=(br-Z.mean(0))/Z.std(0); o=[f'{f} {P[:,j].sum()/nn:+.3f} t{tt(P[act,j]):+.1f} z{zz[j]:+.1f} 19+ {tt(P[act&(a>=2019),j]):+.1f}' for f in('noche','sesion','lim_noche','dia') for j in [FO.index(f)]]; print(c,nom,'>=',u,'dias',act.sum(),'largo %.2f'%((q>0).sum()/nn),'|',' | '.join(o),flush=True)
