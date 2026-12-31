"""Diagnóstico posterior a observar los cinco días más influyentes de 6J en DESC."""

from minuto44 import D, Path, pd, np, base, os, barras
from riesgo44 import dias


def main():
    x = pd.read_csv(D / "YEN_OPS44.csv.gz").query("fila==697").set_index("sesion")
    v = x[x.index.isin(dias()["con_orb", "historico"].index)]
    s, a, u = barras(Path(os.environ["M1_DIR"]) / "6J_M1_nonadj_utc.parquet", True)
    tick = base.costos.tick_size("6J")
    rows = []
    for dia, r in v.nlargest(5, "base").iterrows():
        b = u[np.searchsorted(s, dia), :1320]
        hi, lo = np.nanmax(b[:360, 1]), np.nanmin(b[:360, 2])
        i = (
            np.where(
                (b[360:540, 1] > hi + 0.5 * tick) | (b[360:540, 2] < lo - 0.5 * tick)
            )[0][0]
            + 360
        )
        long = b[i, 1] > hi + 0.5 * tick
        lado = 1 if long else -1
        p = max(b[i, 0], hi + tick) if long else min(b[i, 0], lo - tick)
        t = np.where(np.isfinite(b[i:, 3]))[0] + i
        gaps = np.abs(b[t[1:], 0] - b[t[:-1], 3]) / tick
        gross = lado * (b[t[-1], 3] - p) / tick * base.costos.tick_value_usd("6J")
        if not np.isclose(gross, r.bruto):
            raise ValueError("No coincide el cierre")
        rows.append(
            dict(
                sesion=dia,
                lado=lado,
                entrada_ny=f"{(i - 360) // 60:02d}:{i % 60:02d}",
                minutos_sin_barra=1320 - i - len(t),
                mayor_salto_ticks=round(gaps.max()),
                ultimo_minuto=bool(t[-1] == 1319),
                bruto=gross,
                adverso=r.adverso,
            )
        )
    pd.DataFrame(rows).to_csv(D / "EXTREMOS44.csv", index=False, float_format="%.3f")
    out = []
    for muestra, z in [("todas", x), ("comunes", v)]:
        for tri, g in z.groupby(((z.index // 100) % 100) % 3 == 0):
            out.append(
                dict(
                    muestra=muestra,
                    mes_trimestral=tri,
                    n=len(g),
                    base=g.base.sum(),
                    adverso=g.adverso.sum(),
                )
            )
    pd.DataFrame(out).to_csv(D / "MESES44.csv", index=False, float_format="%.3f")


if __name__ == "__main__":
    main()
