"""Ruptura de la zona de ruido anclada a una hora de NY. Señal: |close/open del ancla - 1| > k * media 14 días de ese |movimiento| a la misma hora."""
from base import *
def ruptura(X_, s, k=2., lado=1, ancla=570, hasta=1020, desde=60, paso=30, ult=60, dias=None, atraso=0, look=14, stop=None, costo=COSTO, filtro=None, completo=False):
    C, O, L = X_["C"], X_["O"], X_["L"]; a = np.flatnonzero(MN == ancla); n = ((hasta - ancla) % 1440 or 1440) // 15; a = a[a + n + 8 < len(G)]
    ii = a[:, None] + np.arange(n); M = C[ii] / O[a][:, None] - 1; V = pd.DataFrame(np.abs(M)).rolling(look, min_periods=look).mean().shift(1).to_numpy(); z = lado * M > k * V
    q = (np.arange(n) + 1) * 15; z[:, (q < desde) | (q % paso != 0) | (q > n * 15 - ult)] = False
    if dias is not None: z[~dias(DN[a])] = False
    if filtro is not None: z &= filtro(ii, a, M, V)
    hay = z.any(1); e = a[hay] + z.argmax(1)[hay] + 1 + atraso; sal = a[hay] + n
    if stop is not None:                                   # stop en fracción de la distancia recorrida desde el ancla (1 = volver al ancla); se ejecuta al open siguiente al cierre que lo toca
        for q_, (i0, j0, aa) in enumerate(zip(e, sal, a[hay])):
            lim = O[i0] - stop * (O[i0] - O[aa]); w = np.flatnonzero(lado * (C[i0:j0] - lim) < 0)
            if len(w): sal[q_] = i0 + w[0] + 1
    X.setdefault(s, X_); o = oper(e, sal, lado, s, costo); return o
def ambos(n=2, **kw): return pd.concat([ruptura(X[s], s, **kw) for s in ("BTCUSDT", "ETHUSDT")])
