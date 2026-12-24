import sys; from etf import *
rg=np.random.default_rng(1)
for g in sys.argv[1:]:
    for lado in(1,-1):
        for c1,c2 in((.2,.2),(.3,.3)):
            for H in(1,2,3):
                a=corre(G[g],c1,c2,H,'si',lado); b=corre(G[g],c1,c2,H,'no',lado); pl=[corre(G[g],c1,c2,H,'si',lado,int(z))[2] for z in rg.integers(60,2500,8)]; print(f'{g:9s} lado {lado:+d} umbral {c1} H{H} ops/mes {a[0]:4.1f} neto {a[1]:+.3f} Sh {a[2]:5.2f} 18+ {a[3]:5.2f} ta {a[4]:4.1f} ex {a[5]:4.1f} | sin noche {b[1]:+.3f} Sh {b[2]:5.2f} | corrido {np.mean(pl):5.2f} max {max(pl):.2f}',flush=True)
