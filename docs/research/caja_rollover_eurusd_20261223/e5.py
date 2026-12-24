from e2 import *
AC5=['15 min seguidos','120 min seguidos','50% tiempo a 2h','50% vol a 2h','15 min a .25 caja']
if __name__=='__main__':
    for a in sys.argv[1:]:
        p,h,L=a.split(':'); z=Par(p); L=int(L); t0,kk=z.cajas(int(h)*60,L,vida=1301)
        if len(t0)<400: print(a,'pocas',len(t0)); continue
        R=grilla(z,t0,kk,L,AC5); top=R.nlargest(50,'t_taller'); print(f"{p:7s} NY{(17+int(h))%24:02d} {L:4d}m n={len(t0)} reglas={len(R)} bruto={R.bruto.mean():+.4f} neto={R.neto.mean():+.4f} positivas={(R.neto>0).mean():.2f} top50 taller={top.n_taller.mean():+.3f} examen={top.n_examen.mean():+.3f} t_ex={top.t_examen.mean():+.2f}",flush=True)
