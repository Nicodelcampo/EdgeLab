import pandas as pd,numpy as np
B=['XAUUSD','USDJPY','EURUSD','GBPUSD','EURJPY','AUDJPY','GBPJPY','AUDUSD','USDCHF','DEUIDXEUR','FRAIDXEUR','GBRIDXGBP','JPNIDXJPY','USA500IDXUSD','USATECHIDXUSD','NLDIDXEUR','LIGHTCMDUSD','BRENTCMDUSD']
L={};T={}
for q in(0,1): L.update(pd.read_pickle(f'lim_{q}.pkl')); T.update({k+(0,):v for k,v in pd.read_pickle(f'acu_{q}.pkl').items() if k[2] in B})
import re; src=open('conjunto.py',encoding='utf-8').read(); src=src[:src.index('R={}')].split('A={}')[1]; src=src[src.index('K=['):]
for nom,A,fs in(('mercado',T,(1.,)),('limite .03',{k:v for k,v in L.items() if k[3]==.03},(1.,2.)),('limite .08',{k:v for k,v in L.items() if k[3]==.08},(1.,2.))):
    g={'A':A,'np':np,'pd':pd}; exec(src,g); y=g['an'][g['an']>=2019]
    print(nom,'(costo x2 = la entrada tambien paga su mitad)')
    for fc in fs:
        M=[g['mat'](r,fc) for r in range(17)]
        for u,mx in((1.,400),(1.5,100),(0.,30)):
            o,n=g['wf'](M[0],u,mx); p=np.array([g['sh'](g['wf'](m,u,mx)[0]) for m in M[1:]]); print(f'  costo x{fc} t>{u} max {mx}: {g["sh"](o):+.2f} placebo {p.mean():+.2f} max {p.max():+.2f} n {n}',flush=True)
