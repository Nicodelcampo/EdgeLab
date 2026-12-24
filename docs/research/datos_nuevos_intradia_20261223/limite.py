"""Mismas ideas, entrando solo si el precio retrocede lim x ATR en 45 min. Costo completo (honesto: la grilla es precio medio) y costo pasivo (optimista)."""
import sys; from ideas import *; from ideas import AQ
BA=['XAUUSD','USDJPY','EURUSD','GBPUSD','EURJPY','AUDJPY','GBPJPY','AUDUSD','USDCHF','DEUIDXEUR','FRAIDXEUR','GBRIDXGBP','JPNIDXJPY','USA500IDXUSD','USATECHIDXUSD','NLDIDXEUR','LIGHTCMDUSD','BRENTCMDUSD']
O={}
for m in BA[int(sys.argv[1])::2]:
    X=D(m); A0c=X.A
    for q in ID:
        if m not in q['mk']: continue
        for v,p in enumerate(q['ps']):
            o=q['fn'](X,p)
            for li in(.03,.08): O[(q['n'],v,m,li)]=[corre(X,{**o,'lim':li,'ex':np.asarray(o['e'])+45},k) for k in [0]+KS]
pd.to_pickle(O,f'{AQ}/lim_{sys.argv[1]}.pkl')
