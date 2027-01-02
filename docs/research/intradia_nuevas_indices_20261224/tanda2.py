"""Tanda 2: meseta y control de las cuatro que asoman (devolucion de la ultima media hora, 3er viernes, viernes con miedo, retroceso 14-15)."""
from tanda1 import *
def ideas2(p):
    a = p.atr; cal = CAL.reindex(p.fe); vix1 = VOL.vix_prev_close.reindex(p.fe).to_numpy(float); opx = cal.is_monthly_opex.eq(True).to_numpy()
    ant = p.prev(p.sig("16:00")); r = lambda t0, t1: (p.sig(t1) - p.px(t0)) / a; V = []
    w = lambda t0, t1: p.prev(r(t0, t1))
    for t0, t1 in (("15:00", "16:00"), ("15:30", "16:00"), ("15:45", "16:00"), ("15:30", "15:50"), ("14:30", "15:00"), ("13:00", "13:30"), ("11:00", "11:30"), ("09:30", "10:00")):
        for u in (0.15, 0.2, 0.3): V.append((f"A ayer {t0}-{t1} devuelve >{u}", -sg(w(t0, t1), u), "09:31", "15:55"))
    u30 = w("15:30", "16:00")
    for e, x in (("09:31", "12:00"), ("10:00", "15:55"), ("10:30", "15:55"), ("12:00", "15:55"), ("18:05", "15:55")): V.append((f"A ultima media hora >0.2 {e}-{x}", -sg(u30, .2), e, x))
    V += [("A solo compra >0.2", ev(u30 < -.2, 1), "09:31", "15:55"), ("A solo venta >0.2", ev(u30 > .2, -1), "09:31", "15:55")]
    noche = p.sig("09:29") - ant
    for x in ("10:30", "11:00", "12:00", "13:00", "15:55"): V.append((f"B 3er viernes corto {x}", ev(opx, -1), "09:31", x))
    V.append(("B 3er viernes corto noche arriba 13:00", ev(opx & (noche > 0), -1), "09:31", "13:00")); V.append(("B control: otros viernes corto noche arriba", ev(~opx & (p.dow == 4) & (noche > 0), -1), "09:31", "12:00"))
    for k, d in enumerate(("lun", "mar", "mie", "jue", "vie")): V.append((f"C {d} VIX>20 largo 14:00", ev((p.dow == k) & (vix1 > 20), 1), "14:00", "15:58"))
    for u in (16, 25): V.append((f"C vie VIX>{u} largo 14:00", ev((p.dow == 4) & (vix1 > u), 1), "14:00", "15:58"))
    V.append(("C vie VIX<16 largo 14:00", ev((p.dow == 4) & (vix1 < 16), 1), "14:00", "15:58"))
    for t in ("12:00", "13:00", "15:00"): V.append((f"C vie VIX>20 largo {t}", ev((p.dow == 4) & (vix1 > 20), 1), t, "15:58"))
    for c0, c1 in (("13:00", "14:00"), ("14:00", "15:00"), ("14:30", "15:00"), ("14:00", "14:30")):
        for u in (.3, .5):
            m, q = (p.sig(c0) - ant) / a, r(c0, c1); V.append((f"D dia >{u}, retroceso {c0}-{c1}: seguir dia", np.where(sg(m, u) * sg(q, .15) < 0, sg(m), 0), c1, "15:58"))
    return V
if __name__ == "__main__":
    T = corre(ideas2, "TANDA2", 40); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 999)
    print(T[T.mk.isin(["4sinEMD", "NQ"])].drop(columns=["par", "impar"]).to_string(index=False, header=True))
