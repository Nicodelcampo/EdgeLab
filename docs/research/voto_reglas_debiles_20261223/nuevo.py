"""FIJADO 2026-12-23 antes de recoger: reglas nuevas del modo conjunto (nada del prototipo), hasta 1.500 mejores por t de taller (>=3), umbral 0,5, 13 modulos, dif t por dia. Falsas: igual. Control: mismas reglas reales con señales corridas."""
import pickle,sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja import conjunto as c,mando
w=int(sys.argv[1]); X=mando._lineas(mando.casa()/'conjunto.jsonl.gz'); S=c.distintas(X,3.); 
if w==0: print(c.resumen(X)); print({n:len(v) for n,v in S.items()},'t minima usada',S['real'][:1500][-1]['t'])
z=c.Mesa('E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas',solo=('NQ',)); x=z.Z['NQ']; D=pickle.load(open('duro.pkl','rb'))['D']; O=pd.read_pickle('ops_vorb.pkl'); R=S['real'][:1500]; F=S['falso'][:1500]
def dif(H):
    v=H[D.i,D.b]*D.lado.to_numpy(); s=np.sign(v)*(np.abs(v)>=.5); o=[]
    for p in (1,2): q=(D.p==p).to_numpy(); u=pd.Series(s[q]*D.nm.to_numpy()[q]).groupby(D.d.to_numpy()[q]).sum(); o.append(round(float(u.mean()/u.std()*len(u)**.5),2))
    return o,s
if w==0:
    H=c.voto(x,R); r,s=dif(H); print('REAL dif t [taller, examen]',r); pickle.dump(dict(H=H),open('voto_real.pkl','wb')); e=D.assign(v=s)
    for p in (1,2): print('mitad',p,e[e.p==p].groupby('v').nz.agg(['size','mean']).round(3).T.to_dict()); print(e[e.p==p].groupby(['mod','v']).nz.agg(['size','mean']).unstack().round(2).to_string())
elif w==1:
    H=c.voto(x,F) if len(F)>5 else np.zeros_like(x.P.c); print('FALSO',dif(H)[0]); pickle.dump(dict(H=H),open('voto_falso.pkl','wb')); print('GIROS a',[dif(c.voto(x,R,g))[0] for g in (23,71,131)])
else: print('GIROS b',[dif(c.voto(x,R,g))[0] for g in (181,257,353,401)])
pickle.dump(x.P.B.ses,open('ses_nq.pkl','wb'))
