"""Tanda 1: 13 mecanismos con flujo obligado, pocas variantes cada uno. Sólo DESC."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
CAL = pd.read_parquet(ROOT / "data/m1nt8/us_market_events_calendar_2006_2026.parquet"); VOL = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")
for q in (CAL, VOL): q.index = pd.DatetimeIndex(q.index).strftime("%Y%m%d").astype(int)
sg = lambda x, u=0.0: np.where(np.isfinite(x) & (np.abs(x) >= u), np.sign(x), 0.0)
ev = lambda b, k: np.where(b, float(k), 0.0)

def ideas(p):
    a = p.atr; c16 = p.sig("16:00"); ant = p.prev(c16); r = lambda t0, t1: (p.sig(t1) - p.px(t0)) / a
    cal = CAL.reindex(p.fe); vix1 = VOL.vix_prev_close.reindex(p.fe).to_numpy(float)      # cierre del VIX de la víspera
    opx, vx = cal.is_monthly_opex.eq(True).to_numpy(), cal.is_vix_expiry.eq(True).to_numpy()
    R1 = p.prev((c16 - ant) / a); R2 = p.prev(R1)                                         # retorno 16:00-16:00 de ayer y anteayer
    V = []
    for t in ("14:00", "15:00", "15:30"):
        for u in (0.5, 1.0): V.append((f"01 cierre sigue al dia >{u}", sg((p.sig(t) - ant) / a, u), t, "15:58"))
    for u in (0.03, 0.06): V.append((f"02 imbalance 15:50 seguir >{u}", sg(r("15:50", "15:52"), u), "15:52", "15:59"))
    V.append(("02b control: misma regla a las 15:20", sg(r("15:20", "15:22"), 0.03), "15:22", "15:29"))
    for u in (0.08, 0.15): V.append((f"03 poscierre devuelve 15:50-16:00 >{u}", -sg(r("15:50", "16:01"), u), "16:01", "16:35"))
    for u in (0.08, 0.15): V.append((f"04 salto 16:00-16:06 sigue >{u}", sg(r("16:00", "16:06"), u), "16:06", "16:38"))
    V += [("05 3er viernes: corto tras SOQ", ev(opx, -1), "09:31", "12:00"), ("05b 3er viernes: largo previo", ev(opx, 1), "03:00", "09:29"),
          ("05c corto si la noche subio", ev(opx & ((p.sig("09:29") - ant) > 0), -1), "09:31", "12:00"), ("06 venc. VIX: corto tras SOQ", ev(vx, -1), "09:31", "12:00")]
    f = pd.Series(p.dt); op = pd.DatetimeIndex(CAL.index[CAL.is_monthly_opex].astype(str)); sem = f.dt.to_period("W").astype(str).to_numpy(); so = set(op.to_period("W").astype(str)); sp = set((op + pd.Timedelta(days=7)).to_period("W").astype(str))
    V += [("07 semana de vencimiento lun-jue largo", ev(np.array([x in so for x in sem]) & (p.dow < 4), 1), "09:31", "15:55"), ("07b semana posterior corto", ev(np.array([x in sp for x in sem]), -1), "09:31", "15:55")]
    ca = R1 < -1
    V += [("08 dia tras caida>1: corto apertura", ev(ca, -1), "09:31", "10:30"), ("08b largo 10:30-cierre", ev(ca, 1), "10:30", "15:55"), ("08c largo 14:00-cierre", ev(ca, 1), "14:00", "15:55")]
    V += [("09 control de vol: corto 15:00 1d", ev(np.abs(R1) > 1.25, -1), "15:00", "15:58"), ("09b idem 2d", ev(np.abs(R2) > 1.25, -1), "15:00", "15:58")]
    V += [("10 viernes VIX>20 corto 14:00", ev((p.dow == 4) & (vix1 > 20), -1), "14:00", "15:58"), ("10b lunes VIX>20 largo", ev((p.dow == 0) & (vix1 > 20), 1), "09:31", "11:00")]
    u30 = p.prev(r("15:30", "16:00"))
    for u in (0.15, 0.3):
        for t in ("10:30", "15:55"): V.append((f"11 devuelve ultima media hora >{u}", -sg(u30, u), "09:31", t))
    k = slice(col("09:30"), col("10:00")); of = np.nansum(np.sign(p.C[:, k] - p.O[:, k]) * p.V[:, k], axis=1); o1, o2 = p.prev(of), p.prev(of, 2)
    V += [("12 flujo 09:30-10 cae 2 dias: largo hoy", ev((of < o1) & (o1 < o2), 1), "10:01", "15:55"), ("12b idem, dia siguiente", ev(p.prev(((of < o1) & (o1 < o2)).astype(float)) == 1, 1), "09:31", "15:55"),
          ("12c sube 2 dias: corto hoy", ev((of > o1) & (o1 > o2), -1), "10:01", "15:55")]
    ult = (p.sig("15:00") - p.px("14:00")) / a; man = (p.sig("14:00") - ant) / a
    V += [("13 dia fuerte y 14-15 gira en contra: seguir giro", np.where(sg(man, .5) * sg(ult, .15) < 0, sg(ult), 0), "15:00", "15:58"), ("13b dia fuerte y 14-15 a favor", np.where(sg(man, .5) * sg(ult, .15) > 0, sg(ult), 0), "15:00", "15:58")]
    return V

def corre(ideas, tag, nplac=60):
    Ps = [P(s) for s in SYMS]; Vs = [ideas(p) for p in Ps]; meses = sorted(set(Ps[0].mes)); F = []; rng = np.random.default_rng(1); ks = rng.integers(7, 400, nplac)
    for i, (nom, _, t0, t1) in enumerate(Vs[0]):
        X = [ops(p, v[i][1], t0, t1) for p, v in zip(Ps, Vs)]
        for et, Y in [("TODOS", pd.concat(X)), ("4sinEMD", pd.concat(X[:4]))] + list(zip(SYMS, X)):
            if et not in ("TODOS", "NQ", "4sinEMD") and tag != "todo": pass
            r = res(Y, meses if et != "RTY" else sorted(set(Ps[3].mes)))
            if r["n"] >= 20 and et in ("4sinEMD", "NQ"):
                g = Ps[:4] if et != "NQ" else Ps[:1]; vv = Vs[:4] if et != "NQ" else Vs[:1]; pl = []
                for k in ks:
                    Z = pd.concat([ops(p, np.roll(v[i][1], k), t0, t1) for p, v in zip(g, vv)]); pl.append(Z.bruto.mean())
                r["z_pl"] = round((Y.bruto.mean() - np.mean(pl)) / np.std(pl), 2)
            F.append(dict(idea=nom, t0=t0, t1=t1, mk=et, **r))
    T = pd.DataFrame(F); T.to_csv(Path(__file__).parent / f"{tag}.csv", index=False); return T

if __name__ == "__main__":
    T = corre(ideas, "TANDA1"); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 999)
    print(T[T.mk.isin(["4sinEMD", "NQ"])].drop(columns=["par", "impar"]).to_string(index=False))
