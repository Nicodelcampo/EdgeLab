"""El pronóstico de 4–8 h como reloj de las operaciones de CRIPTO_COMBO: esperar cuando va en contra. Uso: reloj_combo.py elige | prueba"""
import pickle
import sys

from sostiene import *  # noqa: F401,F403
from sostiene import _pon


def combo(t):
    """Posición que el COMBO TIENE en cada vela de 4 h que abre en t (peso diario de ayer y de 4 h de la vela previa). Sólo días DESC."""
    G = pd.DatetimeIndex(pd.to_datetime(t, unit="s"))
    assert all(a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in G.normalize().unique())
    L1, L4 = pickle.load(open("/home/user/EdgeLab/data/cripto_tope_1m/pesos.pkl", "rb"))["sin_tope"]
    w1, w4 = L1["W"], L4["W"]
    del L1, L4
    for w in (w1, w4):
        w.index = pd.DatetimeIndex(w.index)
        if w.index.tz is not None:
            w.index = w.index.tz_localize(None)
    c = sorted(set(w1.columns[(w1 != 0).any()]) | set(w4.columns[(w4 != 0).any()]))
    return (.5 * w1.shift(1).reindex(G.normalize()).set_axis(G).reindex(columns=c).fillna(0.) + .5 * w4.shift(1).reindex(G).reindex(columns=c).fillna(0.))


def junta(gr):
    q = pd.read_parquet(TMP / f"comb0_{gr}.parquet")
    q = q[q.t >= 1609459200].reset_index(drop=True)
    q["s"] = q.s.astype(str)
    return q


def camina(q, p, th, maximo=2, azar=None, prob=None):
    """Sigue el blanco del COMBO; cada cambio espera si el pronóstico va en contra por más de th. Devuelve por paso la mejora contra el COMBO y los giros."""
    t = np.unique(q.t.values)
    B = combo(t)
    c = list(B.columns)
    k = q.s.isin(c).values
    i, j = np.searchsorted(t, q.t.values[k]), np.searchsorted(c, q.s.values[k])
    M = lambda v: _pon(np.full((len(t), len(c)), np.nan), i, j, v[k])
    Pm, A = M(p), M((q.a16 - q.f16).values)
    B = B.values
    pos, esp = B[0].copy(), np.zeros(len(c), int)
    mejora, giro0, giro1, fr, cob = np.zeros(len(t)), np.zeros(len(t)), np.zeros(len(t)), [], []
    for n in range(len(t)):
        corte = n == 0 or t[n] - t[n - 1] != 14400
        if corte:
            pos, esp = B[n].copy(), np.zeros(len(c), int)
            continue
        dlt = B[n] - pos
        util = np.isfinite(Pm[n]) & np.isfinite(A[n])
        contra = np.sign(dlt) * np.nan_to_num(Pm[n])
        espera = (np.abs(dlt) > 1e-6) & util & (esp < maximo) & (contra < -th)
        if azar is not None:
            espera = (np.abs(dlt) > 1e-6) & util & (esp < maximo) & (azar.random(len(c)) < prob)
        nueva = np.where(espera, pos, B[n])
        esp = np.where(espera, esp + 1, 0)
        a = np.nan_to_num(A[n])
        mejora[n] = ((nueva - B[n]) * a).sum()
        giro1[n], giro0[n] = np.abs(nueva - pos).sum(), np.abs(B[n] - B[n - 1]).sum()
        fr.append((np.abs(dlt[espera]).sum(), np.abs(dlt).sum()))
        cob.append(np.abs(B[n])[util].sum() / max(np.abs(B[n]).sum(), 1e-9))
        pos = nueva
    fr = np.array(fr)
    return pd.DataFrame(dict(t=t, mejora=mejora, giro0=giro0, giro1=giro1)), fr[:, 0].sum() / fr[:, 1].sum(), float(np.mean(cob))


def resumen(r, frac, cob, costo_lado=0.0010):
    d = r.t // 86400
    x = 1e4 * (r.mejora + costo_lado * (r.giro0 - r.giro1)).groupby(d).sum()
    b = 1e4 * r.mejora.groupby(d).sum()
    return dict(dias=len(x), espera=frac, cubierto=cob, giro_dia=r.giro0.groupby(d).sum().mean(), mejora_bruta=b.mean(), mejora_neta=x.mean(), t=x.mean() / x.std() * len(x) ** .5,
                t_bruta=b.mean() / b.std() * len(b) ** .5, sin10=(x.sum() - x.nlargest(10).sum()) / len(x), pos=(x > 0).mean())


if __name__ == "__main__":
    e = junta("ELEGIR")
    R = []
    if sys.argv[1] == "elige":
        for h in (16, 32):
            p = fuera_de_mes(e, h, 0.1)
            for th in (0, 0.0005, 0.001, 0.002):
                for mx in (1, 2, 3):
                    r, f, c = camina(e, p, th, mx)
                    R.append(dict(h=h // 4, th=1e4 * th, max_h=4 * mx, **resumen(r, f, c)))
        R = pd.DataFrame(R)
        R.to_csv(AQUI / "RELOJ_ELEGIR.csv", index=False, float_format="%.4f")
    else:
        h, th, mx = int(sys.argv[2]), float(sys.argv[3]) / 1e4, int(sys.argv[4])
        w = pesos(e, h, 0.1)
        junto = []
        for gr in ("PROBAR", "RECIENTE"):
            q = junta(gr)
            r, f, c = camina(q, matriz(q) @ w, th, mx)
            junto.append(r)
            az = [resumen(*camina(q, matriz(q) @ w, th, mx, azar=np.random.default_rng(k), prob=f))["mejora_neta"] for k in range(20)]
            R.append(dict(datos=gr, **resumen(r, f, c), azar=np.mean(az), azar95=np.quantile(az, .95)))
        r = pd.concat(junto)
        R.append(dict(datos="JUNTOS", **resumen(r, np.nan, np.nan)))
        R = pd.DataFrame(R)
        R.to_csv(AQUI / "PRUEBA_RELOJ.csv", index=False, float_format="%.4f")
        s = (r.mejora + 0.001 * (r.giro0 - r.giro1)).groupby(r.t // 86400).sum()
        s.index = pd.to_datetime(s.index, unit="D").strftime("%Y-%m-%d")
        s.to_csv(TMP / "serie_reloj.csv", header=["mejora_neta"], index_label="fecha")
    pd.set_option("display.width", 230)
    print(R.round(3).to_string(index=False))
