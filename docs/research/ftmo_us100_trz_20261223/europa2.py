import io,contextlib
src=open('europa.py',encoding='utf8').read().split("H={0:")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
U4=['ES','NQ','YM','RTY']
for u in(.2,.3):
    A=(mn>u)&(md<-u); print('\numbral',u)
    for je,js,k,n in((16,44,1,'02:00-16:00 mismo dia'),(18,44,1,'03:00-16:00 mismo dia'),(18,35,1,'03:00-11:30 mismo dia'),(0,44,1,'18:05-16:00'),(16,44,2,'02:00, 2 sesiones'),(16,44,3,'02:00, 3 sesiones'),(0,44,3,'18:05, 3 sesiones')):
        a=np.nanmean([ret(m,je,js,k) for m in U4],0); b=np.nanmean([ret(m,je,js,k) for m in MK],0); a0=np.nanmean([ret(m,0,js,k) for m in U4],0); z=A&np.isfinite(a)&np.isfinite(b); f=lambda v:met(np.where(z,v,np.nan)[None]); c=np.polyfit(a[z],b[z],1); r=b-c[0]*a; se=r[z].std(ddof=1)/z.sum()**.5
        print(f'{n:24s} n {z.sum():3d} ({z.sum()/len(U):.2f}/mes) | EEUU {np.nanmean(a[z]):.2f} Sh {q(f(a)):.2f} | Europa {b[z].mean():.2f} Sh {q(f(b)):.2f} | mitad y mitad Sh {q(f((a+b)/2)):.2f} | corr {np.corrcoef(a[z],b[z])[0,1]:.2f} alfa Europa {c[1]:+.2f} t {c[1]/se:.1f}')
