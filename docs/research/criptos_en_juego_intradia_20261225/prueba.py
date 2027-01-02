"""Tanda 3: lectura única de R1, R2 y R3 en PROBAR y RECIENTE (y ELEGIR al lado para comparar)."""
from madrugada import *  # noqa: F401,F403


def reglas(solo, bl, **k):
    r1 = operaciones(solo, 2, 16, 2.0, 32, bl=bl, **k)
    q = operaciones(solo, 2, 16, 1.5, 32, bl=bl, **k)
    q3 = operaciones(solo, 14, 16, 2.0, 32, bl=bl, **k)
    return dict(R1=r1, R2=q[q.rv >= 2.5].reset_index(drop=True), R3=q3.assign(l=-q3.l, r=-q3.r, f=-q3.f, m=-q3.m))


if __name__ == "__main__":
    bl = list(bloques())
    R = []
    for g in ("ELEGIR", "PROBAR", "RECIENTE"):
        di = dias_de({g})
        for n, q in reglas([g], bl).items():
            q.to_parquet(TMP / f"ops_{n}_{g}.parquet")
            R.append(dict(regla=n, datos=g, **ficha(q, di)))
    R = pd.DataFrame(R).sort_values(["regla", "datos"])
    R.to_csv(AQUI / "PRUEBA.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 250)
    print(R.round(2).to_string(index=False))
