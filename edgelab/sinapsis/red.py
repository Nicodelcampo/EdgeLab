"""Red: conexiones entre estrategias y estados. Una sinapsis dice cuánto mejora la estrategia A cuando dispara el estado B, en desvíos (z).

Cada sinapsis se estima con lo propio y con lo que ya aprendieron sus vecinas: la misma regla en otro mercado, otras reglas de su clase, todas las demás,
las que ganan los mismos días y los estados parecidos. Cuánto pesa cada vecindad, y en cuántos
ejes comunes se resume todo, se aprende partiendo en dos los años de entrenamiento. El examen predice
años que no vio y compara contra gemelos falsos: los mismos estados corridos en el calendario. Si no les gana, la red se apaga sola."""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sinapsis.memoria import Memoria

VECINDADES = ("propia", "misma regla", "misma clase", "todas", "conducta", "estados parecidos")
CORTES = {"pares → impares": lambda a: a % 2 == 0, "impares → pares": lambda a: a % 2 == 1, "hasta 2018 → desde 2019": lambda a: a < 2019}


def medir(Y: np.ndarray, Z: np.ndarray, minimo: int = 15) -> np.ndarray:
    """z de cada sinapsis: media de A con B activo contra la media de A. Vacío si hay menos de `minimo` días de un lado."""
    f = np.isfinite(Y); k = np.maximum(f.sum(1, keepdims=True), 1); y = np.where(f, Y, 0.0); y = np.where(f, y - y.sum(1, keepdims=True) / k, 0.0); s2 = (y ** 2).sum(1, keepdims=True) / k
    nb = f.astype(np.float64) @ Z; m = y @ Z / np.maximum(nb, 1); e = np.sqrt(np.maximum(s2 * (1 / np.maximum(nb, 1) - 1 / k), 1e-9)); return np.where((nb >= minimo) & (k - nb >= minimo), m / e, np.nan)


def vecinas(z: np.ndarray, Y: np.ndarray, Z: np.ndarray, M: Memoria) -> np.ndarray:
    """Lo que dice cada vecindad de cada sinapsis. Las vecinas son de otra campaña y no ganan los mismos días (salvo `conducta`): repetir ruido no es evidencia."""
    o = np.isfinite(z).astype(np.float64); v = np.nan_to_num(z); y = np.nan_to_num(Y).astype(np.float64); q = np.sqrt((y ** 2).sum(1)) + 1e-9; R = y @ y.T / q[:, None] / q[None]; otra = M.campana[:, None] != M.campana[None]; lejos = (np.abs(R) < .3) & otra
    c = Z - Z.mean(0); s = np.sqrt((c ** 2).sum(0)) + 1e-9; B = c.T @ c / s[:, None] / s[None]; np.fill_diagonal(B, 0); B = np.where(np.abs(B) > .3, B, 0)
    med = lambda W: (W @ v) / np.sqrt((W ** 2) @ o + 4)
    return np.stack([v, med((M.regla[:, None] == M.regla[None]) * lejos * 1.), med((M.clase[:, None] == M.clase[None]) * lejos * 1.), med(lejos * 1.), med(np.where((np.abs(R) > .1) & (np.abs(R) < .3) & otra, R, 0)), v @ B / np.sqrt(o @ B ** 2 + 4)], -1)


def _mitades(Y: np.ndarray, Z: np.ndarray, anios: np.ndarray, M: Memoria, vueltas: int) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Parte en dos los años de entrenamiento: lo que dice cada vecindad con una mitad, la z de esa mitad y la de la otra."""
    u = np.unique(anios); out = []
    for s in range(vueltas):
        a = np.isin(anios, np.random.default_rng(s).permutation(u)[::2]); za, zb = medir(Y[:, a], Z[a]), medir(Y[:, ~a], Z[~a])
        out += [(vecinas(za, Y[:, a], Z[a], M), za, zb), (vecinas(zb, Y[:, ~a], Z[~a], M), zb, za)]
    return out


def pesos(H: list[tuple[np.ndarray, np.ndarray, np.ndarray]]) -> np.ndarray:
    """Cuánto creerle a cada vecindad: la que mejor anticipa la otra mitad de los años, dentro del entrenamiento."""
    n = len(VECINDADES); G, h = np.zeros((n, n)), np.zeros(n)
    for q, x, w in H: ok = np.isfinite(x) & np.isfinite(w); G += q[ok].T @ q[ok]; h += q[ok].T @ w[ok]
    return np.linalg.solve(G + np.eye(n) * (np.trace(G) / n * .05 + 1e-9), h)


def _mezcla(z: np.ndarray, red: np.ndarray, rango: int = 0) -> np.ndarray:
    """Lo propio más la red, en partes iguales. Con `rango` se queda sólo con esa cantidad de ejes comunes a todas las estrategias."""
    ok = np.isfinite(z); e = lambda x: x / max(float(np.std(x[ok])), 1e-9) if ok.any() else x; A = np.where(ok, e(np.nan_to_num(z)) + e(red), 0.)
    if not rango: return A
    U, s, V = np.linalg.svd(A, full_matrices=False); return (U[:, :rango] * s[:rango]) @ V[:rango]


def predecir(M: Memoria, Z: np.ndarray, dias: np.ndarray, rangos: tuple[int, ...] = (0, 2, 4, 8, 16)) -> dict[str, np.ndarray]:
    """Con los `dias` de entrenamiento: z propia, lo que dicen sólo las otras campañas, la mezcla, y la misma resumida en pocos ejes (cuántos lo eligen las mitades del entrenamiento)."""
    Y, X, a = M.Y[:, dias], Z[dias], M.ses[dias] // 10000; z = medir(Y, X); q = vecinas(z, Y, X, M); H = _mitades(Y, X, a, M, 6); w = pesos(H); nota = np.zeros(len(rangos))
    for t, x, y in H[:4]:
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() > 50: nota += [np.corrcoef(_mezcla(x, t @ w, r)[ok], y[ok])[0, 1] for r in rangos]
    r = rangos[int(np.nan_to_num(nota).argmax())]; return {"propia": z, "ajena": q[..., 1:5] @ w[1:5], "mezcla": _mezcla(z, q @ w), "resumida": _mezcla(z, q @ w, r), "pesos": w, "rango": np.array(r)}


CAPAS = ("propia", "ajena", "mezcla", "resumida")


def _corte(x: tuple[Memoria, np.ndarray, str, int, np.ndarray, np.ndarray]) -> list[tuple[str, str, int, float, list[float]]]:
    M, Z, c, corrido, afuera, fam = x; Z = np.roll(Z, corrido, axis=0); m = CORTES[c](M.ses // 10000); p = predecir(M, Z, m); z = medir(M.Y[:, ~m], Z[~m]); ok = np.isfinite(p["propia"]) & np.isfinite(z); out = []
    def pon(n: str, k: str, f: np.ndarray) -> None:          # por familia se mide sin restar la media: si todos sus estados empujan igual, eso también es saber
        a, b = p[k][f], z[f]
        if len(a) < 50: return
        o = np.argsort(-np.abs(a)); t = len(a); s = (np.sign(a) * b)[o]
        v = a @ b / max(float(np.sqrt((a @ a) * (b @ b))), 1e-9) if n.startswith("familia ") else np.corrcoef(a, b)[0, 1]; out.append((n, c, corrido, float(v), [float((s[int(i * t):int(j * t)] > 0).mean()) for i, j in ((0, .02), (.02, .10), (.10, .30), (.30, 1))]))
    for k in CAPAS: pon(k, k, ok & ~afuera[:, None])
    if afuera.any(): pon("curadas", "resumida", ok & afuera[:, None])
    for f in np.unique(fam): pon("familia " + f, "resumida", ok & ~afuera[:, None] & (fam == f)[None])
    return out


def examen(M: Memoria, Z: np.ndarray, gemelos: int, procesos: int = 4, afuera: np.ndarray | None = None, familias: list[str] | None = None) -> dict[str, object]:
    """Predice años no vistos en tres cortes y compara contra `gemelos` corridos entre 60 y n − 60 sesiones. Aprueba si la red resumida supera al 95 % en promedio y es positiva en los tres.
    `afuera` marca estrategias que se examinan aparte; `familias`, la razón de cada estado, para saber de qué temas aprende y de cuáles no."""
    af = np.zeros(len(M.Y), bool) if afuera is None else afuera; fa = np.array([] if familias is None else familias); k = np.random.default_rng(20261226).choice(np.arange(60, len(Z) - 60), gemelos, replace=False)
    with ProcessPoolExecutor(procesos) as ex: R = [y for r in ex.map(_corte, [(M, Z, c, int(g), af, fa) for g in (0, *k) for c in CORTES], chunksize=3) for y in r]
    d = {}
    for q in dict.fromkeys(a for a, *_ in R):
        real = {c: v for a, c, g, v, _ in R if a == q and g == 0}; f = np.array([np.mean([v for a, _, h, v, _ in R if a == q and h == g] or [0.]) for g in k]); m = float(np.mean(list(real.values()) or [0.]))
        d[q] = dict(correlacion=round(m, 4), por_corte={c: round(v, 4) for c, v in real.items()}, gemelos_95=round(float(np.quantile(f, .95)), 4), gemelos_max=round(float(f.max()), 4), le_gana_a=round(float((f < m).mean()), 3))
    ac = np.mean([s for a, _, g, _, s in R if a == "resumida" and g == 0], 0); x = d["resumida"]; pasa = lambda v: bool(v["correlacion"] > v["gemelos_95"] and min(v["por_corte"].values()) > 0)
    return dict(**{q: v for q, v in d.items() if not q.startswith("familia ")}, familias={q[8:]: {**v, "sabe": pasa(v)} for q, v in d.items() if q.startswith("familia ")}, gemelos=gemelos, acierta_el_signo=dict(zip(("2 % más fuerte", "2 a 10 %", "10 a 30 %", "resto"), [round(float(v), 3) for v in ac])), aprueba=pasa(x))


def elegir(p: np.ndarray, Y: np.ndarray, Z: np.ndarray, minimo: float = .15) -> tuple[np.ndarray, np.ndarray]:
    """El mejor filtro de cada estrategia según `p`: (estado, 1 = sólo cuando dispara / −1 = nunca cuando dispara). Deja al menos `minimo` de los días."""
    f = np.isfinite(Y); r = f.astype(np.float64) @ Z / np.maximum(f.sum(1, keepdims=True), 1); q = np.nan_to_num(p)
    si = np.where((r >= minimo) & (r <= 1 - .05), q * np.sqrt((1 - r) / np.maximum(r, 1e-6)), -9); no = np.where((r <= 1 - minimo) & (r >= .05), -q * np.sqrt(r / np.maximum(1 - r, 1e-6)), -9)
    a, b = si.argmax(1), no.argmax(1); i = np.arange(len(q)); g = si[i, a] >= no[i, b]; return np.where(g, a, b), np.where(g, 1, -1)


def _filtros(x: tuple[Memoria, np.ndarray, int]) -> pd.DataFrame:
    """Elige el filtro con una mitad de los años y lo mide en la otra, en los dos sentidos. Todo en bruto y en desvíos por operación."""
    M, Z, g = x; Z = np.roll(Z, g, axis=0); par = M.ses // 10000 % 2 == 0; L = []
    for m in (par, ~par):
        k, l = elegir(predecir(M, Z, m)["resumida"], M.Y[:, m], Z[m]); Y, X = M.Y[:, ~m], Z[~m]
        with np.errstate(all="ignore"):
            on = np.where(l[:, None] > 0, X[:, k].T > 0, X[:, k].T <= 0) & np.isfinite(Y); n = on.sum(1); L.append(pd.DataFrame(dict(estado=k, lado=l, dias=n, antes=np.nanmean(Y, 1), despues=np.where(on, Y, 0).sum(1) / np.maximum(n, 1), entrena=np.nanmean(M.Y[:, m], 1))))
    return pd.concat(L, keys=("elige pares", "elige impares"), names=["corte", "i"]).reset_index()


def sugerir(M: Memoria, Z: np.ndarray, nombres: list[str], gemelos: int, procesos: int = 4) -> tuple[pd.DataFrame, dict[str, float]]:
    """Próximas pruebas: la estrategia y el filtro, con lo que dio en los años que no lo eligieron. El resumen compara la mejora media, pareja por campaña, con la de los gemelos."""
    G = np.random.default_rng(7).choice(np.arange(60, len(Z) - 60), gemelos, replace=False)
    with ProcessPoolExecutor(procesos) as ex: D = list(ex.map(_filtros, [(M, Z, int(g)) for g in (0, *G)]))
    def media(d: pd.DataFrame) -> float:
        d = d[(d.entrena > .03) & (d.dias >= 30)]; return float((d.despues - d.antes).groupby(M.campana[d.i]).mean().mean())
    v = [media(d) for d in D]; d = D[0]; w = d.pivot(index="i", columns="corte", values=["antes", "despues", "dias", "estado", "lado"]); K, L = elegir(predecir(M, Z, np.ones(len(Z), bool))["resumida"], M.Y, Z); out = []
    for i in w.index:
        a, b = w.loc[i, "antes"].mean(), w.loc[i, "despues"]
        if w.loc[i, "dias"].min() >= 30 and b.min() > 0 and b.mean() > a > 0: out.append(dict(campana=M.campana[i], regla=M.regla[i], mercado=M.mercado[i], filtro=("sólo con " if L[i] > 0 else "nunca con ") + nombres[K[i]], bruto_sin=round(float(a), 3), bruto_con=round(float(b.mean()), 3), peor_mitad=round(float(b.min()), 3), dias=int(w.loc[i, "dias"].sum())))
    t = pd.DataFrame(out, columns="campana regla mercado filtro bruto_sin bruto_con peor_mitad dias".split()).sort_values("peor_mitad", ascending=False, ignore_index=True)
    return t, dict(mejora=round(v[0], 4), gemelos_95=round(float(np.quantile(v[1:], .95)), 4), le_gana_a=round(float((np.array(v[1:]) < v[0]).mean()), 3))


def ejes(M: Memoria, Z: np.ndarray, nombres: list[str], familias: dict[str, str]) -> pd.DataFrame:
    """Estados que mejoran o empeoran a muchas estrategias a la vez. `campanas` y `acuerdo` cuentan campañas distintas, no variantes de la misma."""
    z = medir(M.Y, Z); L = []
    for c in ("INDICES", "RESTO"):
        f = (M.clase == "INDICES") == (c == "INDICES"); u = pd.DataFrame(z[f]).groupby(M.campana[f]).mean()
        for k, n in enumerate(nombres):
            v = u[k].dropna()
            if len(v) >= 5: L.append(dict(clase=c, estado=n, familia=familias[n], campanas=len(v), z_medio=round(float(v.mean()), 3), acuerdo=round(float((np.sign(v) == np.sign(v.mean())).mean()), 2)))
    return pd.DataFrame(L).assign(f=lambda d: -d.z_medio.abs() * np.sqrt(d.campanas)).sort_values("f", ignore_index=True).drop(columns="f")


def clima(z: np.ndarray, campana: np.ndarray, Z: np.ndarray, dias: np.ndarray) -> np.ndarray:
    """Un número por sesión: la suma de lo que cada estado que dispara le hace a las estrategias `z`, con las campañas pesando igual y los estados parecidos sin contarse dos veces."""
    w = np.nan_to_num(pd.DataFrame(z).groupby(campana).mean().mean().to_numpy()); X = (Z - Z[dias].mean(0)) / (Z[dias].std(0) + 1e-9); return X @ np.linalg.inv(np.nan_to_num(np.corrcoef(X[dias].T)) + np.eye(X.shape[1])) @ w


def _clima(x: tuple[Memoria, np.ndarray, str, int]) -> dict[str, float]:
    M, Z, c, g = x; Z = np.roll(Z, g, axis=0); m = CORTES[c](M.ses // 10000); z = medir(M.Y[:, m], Z[m]); v = np.nan_to_num(M.Y); q = np.sqrt((v ** 2).sum(1)) + 1e-9; R = np.abs(v @ v.T / q[:, None] / q[None]); L = []
    for k in np.unique(M.campana):
        yo = M.campana == k; otras = ~yo & (R[yo].max(0) < .3)          # ni la campaña medida ni ninguna regla que gane los mismos días
        if len(set(M.campana[otras])) < 4: continue
        a = clima(z[otras], M.campana[otras], Z, m); t = np.digitize(a[~m], np.quantile(a[m], [1 / 3, 2 / 3])); Y = M.Y[yo][:, ~m]; n = np.isfinite(Y).sum(0); y = np.nan_to_num(Y).sum(0) / np.maximum(n, 1)
        if min(((n > 0) & (t == j)).sum() for j in range(3)) >= 15: L.append([y[(n > 0) & (t == j)].mean() for j in range(3)])
    d = np.array(L); return dict(g=g, corte=c, campanas=len(d), malo=d[:, 0].mean(), medio=d[:, 1].mean(), bueno=d[:, 2].mean(), gana=(d[:, 2] > d[:, 0]).mean())


def examen_clima(M: Memoria, Z: np.ndarray, gemelos: int, procesos: int = 4) -> dict[str, object]:
    """¿El clima aprendido de unas campañas separa los días buenos y malos de OTRAS, en años no vistos? Sólo índices: en las demás clases hay pocas campañas."""
    f = M.clase == "INDICES"; N = Memoria(M.Y[f], M.ses, M.campana[f], M.regla[f], M.mercado[f], M.clase[f]); G = np.random.default_rng(11).choice(np.arange(60, len(Z) - 60), gemelos, replace=False)
    with ProcessPoolExecutor(procesos) as ex: d = pd.DataFrame(ex.map(_clima, [(N, Z, c, int(g)) for g in (0, *G) for c in CORTES], chunksize=3))
    d["brecha"] = d.bueno - d.malo; q = d.groupby("g").brecha.mean(); r = d[d.g == 0]; f_ = q[q.index > 0]; n = lambda v: round(float(v), 4)
    return dict(campanas=int(r.campanas.max()), malo=n(r.malo.mean()), medio=n(r.medio.mean()), bueno=n(r.bueno.mean()), brecha=n(q[0]), brecha_por_corte={c: n(v) for c, v in zip(r.corte, r.brecha)}, campanas_a_favor=n(r.gana.mean()), gemelos=gemelos, gemelos_95=n(f_.quantile(.95)), gemelos_max=n(f_.max()), le_gana_a=n((f_ < q[0]).mean()), aprueba=bool(q[0] > f_.quantile(.95) and r.brecha.min() > 0))


def actualizar(raiz: Path, forzar: bool = False) -> dict[str, object]:
    """El ciclo completo: absorbe lo nuevo, se reexamina y rehace sugerencias. Si nada cambió devuelve lo último, sin recalcular."""
    from edgelab.sinapsis import memoria as ME, neuronas as NE
    d = raiz / "docs/sinapsis"; e = d / "ESTADO.json"; M, h, _ = ME.cargar(raiz); antes = json.loads(e.read_text(encoding="utf-8")) if e.exists() else {}
    if antes.get("huella") == h and not forzar: return {**antes, "nuevo": False}
    Zt, fam = NE.cargar(raiz); i = np.isin(M.ses, Zt.index); M = Memoria(M.Y[:, i], M.ses[i], M.campana, M.regla, M.mercado, M.clase); Z = Zt.loc[M.ses].to_numpy(np.float64); g = int(json.loads((raiz / "config/sinapsis.json").read_text(encoding="utf-8"))["gemelos"])
    C = ME.curadas(raiz, M.ses); T = ME.unir(M, C); x = examen(T, Z, g, afuera=np.arange(len(T.Y)) >= len(M.Y), familias=[fam[k] for k in Zt]); s, u = sugerir(M, Z, list(Zt), g); E = ejes(M, Z, list(Zt), fam); cl = examen_clima(M, Z, 2 * g); d.mkdir(parents=True, exist_ok=True); prende = bool(x["aprueba"])
    r = dict(huella=h, estrategias=len(M.Y), curadas=len(C.Y), campanas=int(len(set(M.campana))), estados=len(fam), sesiones=len(M.ses), prendida=prende, filtros_pasan=bool(u["mejora"] > u["gemelos_95"]), examen=x, clima=cl, filtros=u, sugerencias=len(s) if prende and u["mejora"] > u["gemelos_95"] else 0, campanas_nuevas=sorted(set(map(str, M.campana)) - set(antes.get("lista_campanas", []))) if antes else [], lista_campanas=sorted(set(map(str, M.campana))))
    e.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); (s if r["sugerencias"] else s.iloc[:0]).to_csv(d / "SUGERENCIAS.csv", index=False, lineterminator="\n"); E.to_csv(d / "EJES.csv", index=False, lineterminator="\n")
    return {**r, "nuevo": True}


def texto(r: dict[str, object], raiz: Path, tope: int = 8) -> str:
    """Lo que aprendió, en pocas líneas. Lo que no aprueba su examen no se muestra como recomendación."""
    x, c, u = r["examen"], r["clima"], r["filtros"]; si = lambda b: "APRUEBA" if b else "NO PASA"
    L = [f"SINAPSIS: {r['estrategias']} estrategias de {r['campanas']} campañas × {r['estados']} estados, {r['sesiones']} sesiones (DESC, en bruto)." + (" Aprendió recién." if r["nuevo"] else " Sin corridas nuevas."),
         f"  Conexiones {si(x['aprueba'])}: correlación {x['resumida']['correlacion']:.3f} con años no vistos (gemelos falsos hasta {x['resumida']['gemelos_max']:.3f}); las más fuertes aciertan el signo {x['acierta_el_signo']['2 % más fuerte']:.0%}.",
         f"  En las {r['curadas']} estrategias auditadas, examinadas aparte: {x['curadas']['correlacion']:.3f} (gemelos hasta {x['curadas']['gemelos_max']:.3f}).",
         "  Sabe de: " + ", ".join(f"{k} {v['correlacion']:.2f}" for k, v in sorted(x["familias"].items(), key=lambda t: -t[1]["correlacion"]) if v["sabe"]) + ". Sin prueba de que sepa de: " + ", ".join(k for k, v in x["familias"].items() if not v["sabe"]) + ".",
         f"  Clima de índices {si(c['aprueba'])}: por operación, {c['bueno']:+.3f} desvíos en el tercio bueno y {c['malo']:+.3f} en el malo, en campañas y años no vistos.",
         f"  Un filtro por estrategia {si(r['filtros_pasan'])}: mejora {u['mejora']:+.4f} contra {u['gemelos_95']:+.4f} que logra el azar."]
    if r["campanas_nuevas"]: L.append("  Campañas nuevas: " + ", ".join(r["campanas_nuevas"]))
    if r["prendida"]:
        E = pd.read_csv(raiz / "docs/sinapsis/EJES.csv"); E = E[E.clase == "INDICES"].head(tope); L.append("  Estados que mueven a más estrategias de índices (z medio, campañas de acuerdo):"); L += [f"    {'a favor ' if q.z_medio > 0 else 'en contra'} {q.estado:18s} {q.z_medio:+.2f}  {q.acuerdo:.0%} de {q.campanas}" for q in E.itertuples()]
    else: L.append("  La red está APAGADA: no usar sus conexiones.")
    if r["sugerencias"]: L += ["  Próximas pruebas:"] + [f"    {q.regla[:50]} en {q.mercado}, {q.filtro}: {q.bruto_sin:+.3f} → {q.bruto_con:+.3f}" for q in pd.read_csv(raiz / "docs/sinapsis/SUGERENCIAS.csv").head(tope).itertuples()]
    return "\n".join(L + ["  Son pistas de DESC: ordenan qué probar, no confirman. No sabe nada de disparadores mecánicos sin una razón (docs/SINAPSIS.md)."])
