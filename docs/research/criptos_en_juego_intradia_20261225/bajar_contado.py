"""Velas de 15 min del CONTADO de Binance (pares USDT, vivos y dados de baja), meses DESC 2018-01 a 2020-07: años que no eligieron nada.
Mismo formato que los perpetuos, en TMP/contado/."""
import bajar
from bajar import *  # noqa: F401,F403

SAL = TMP / "contado"
SAL.mkdir(exist_ok=True)
base = "data/spot/monthly/klines/"
sim = [k[len(base):-1] for k in listar(base)]
sim = [s for s in sim if re.fullmatch(r"[A-Z0-9]+USDT", s) and not re.search(r"(UP|DOWN|BULL|BEAR)USDT$", s)]
print(len(sim), "pares", flush=True)
MES = [(a, m) for a in (2018, 2019, 2020) for m in range(1, 13) if desc_del_mes(a, m) and (a, m) <= (2020, 6)]


def meses(s):
    return s, {m for k in listar(f"{base}{s}/15m/", False) for m in re.findall(r"-(\d{4}-\d{2})\.zip$", k)}


with ThreadPoolExecutor(24) as ex:
    ind = {s: v for s, v in ex.map(meses, sim) if any(f"{a}-{m:02d}" in v for a, m in MES)}
print(len(ind), "pares con datos", MES, flush=True)
for a, m in MES:
    dias = desc_del_mes(a, m)
    t0 = int(dt.datetime(a, m, 1, tzinfo=dt.UTC).timestamp())
    n = ((dt.date(a + m // 12, m % 12 + 1, 1) - dt.date(a, m, 1)).days) * 96
    ok = np.zeros(n, bool)
    for d in dias:
        ok[(d.day - 1) * 96:d.day * 96] = True

    def uno(s):
        b = traer(DATOS, f"/data/spot/monthly/klines/{s}/15m/{s}-15m-{a}-{m:02d}.zip")
        if b is None or b == "ERROR":
            return s, None
        f = np.array([[x[0], x[1], x[2], x[3], x[4], x[7], x[10]] for x in filas(b)], float)
        i = ((f[:, 0] / 1000 - t0) / 900).round().astype(int)
        k = (i >= 0) & (i < n)
        p = np.full((n, 6), np.nan, np.float32)
        p[i[k]] = f[k, 1:]
        p[~ok] = np.nan
        return s, p

    with ThreadPoolExecutor(24) as ex:
        r = [(s, p) for s, p in ex.map(uno, sorted(s for s, v in ind.items() if f"{a}-{m:02d}" in v)) if p is not None]
    np.savez_compressed(SAL / f"v15_{a}{m:02d}.npz", x=np.stack([p for _, p in r], 1)[ok], sim=np.array([s for s, _ in r]),
                        t=(t0 + 900 * np.arange(n))[ok])
    print(a, m, len(r), flush=True)
