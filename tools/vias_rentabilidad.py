"""Vías de rentabilidad con confianza: unifica la evidencia de todas las candidatas en una sola escala y arma carteras por lugar de
ejecución. Descriptivo: no lee datos de precios ni holdouts, no suma pruebas; usa números ya medidos y citados en el libro.

Método (docs/research/vias_rentabilidad_20261129/METODO.md):
1. Unidad común: Sharpe anual NETO esperado en vivo de cada candidata (riesgo unitario).
2. Sólo cuentan como verosimilitud las muestras LIMPIAS respecto de la selección (holdout, pre-muestra, transferencia, forward,
   período posterior a la publicación). Lo usado para elegir se lista pero no entra (su información ya está gastada en la selección).
3. Cada muestra limpia i es y_i ~ N(theta, se_i^2 + h_i^2), con se_i = sqrt(12 / meses_i) (error del Sharpe anual) y h_i la
   heterogeneidad declarada entre esa muestra y el objetivo en vivo (0 si es el mismo activo y época; más si es otro mercado o época).
4. Prior N(mu0, tau^2) declarado por candidata con su justificación (mecanismo conocido ex ante o no). Posterior normal-normal.
5. Cartera por lugar de ejecución: pesos de riesgo w ∝ C^-1 mu (sin cortos, a vol unitaria por pata), Sharpe esperado y P(>0)
   con la incertidumbre del posterior. Tamaño: medio Kelly sobre el cuantil 20 % del Sharpe de la cartera.
6. Valor de la información: cuánto baja el desvío del posterior y qué potencia tiene cada prueba pendiente (holdout sellado o forward).

Uso: python tools/vias_rentabilidad.py [--libro RUTA] [--write]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LIBRO = ROOT / "docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json"
Z_CRIT = 1.6448536269514722  # una cola, alfa 0,05
_trapz = getattr(np, "trapezoid", None) or np.trapz


def phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def se_sharpe_anual(meses: float) -> float:
    """Error estándar del Sharpe anual estimado con `meses` meses (aprox. iid): sqrt(12/meses)."""
    return math.sqrt(12.0 / meses)


GRILLA = np.linspace(-3.0, 5.0, 8001)


def _componentes(prior: dict) -> list[dict]:
    return prior["mezcla"] if "mezcla" in prior else [dict(p=1.0, mu0=prior["mu0"], tau=prior["tau"])]


def _normal(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * math.pi))


def _resumen(dens: np.ndarray) -> dict:
    g = GRILLA
    d = dens / _trapz(dens, g)
    m = float(_trapz(g * d, g)); sd = float(math.sqrt(_trapz((g - m) ** 2 * d, g)))
    cdf = np.cumsum(d) * (g[1] - g[0])
    q = lambda a: float(g[np.searchsorted(cdf, a)])  # noqa: E731
    return dict(media=m, sd=sd, p_pos=float(1 - np.interp(0.0, g, cdf)), p_03=float(1 - np.interp(0.3, g, cdf)), q20=q(0.2), q80=q(0.8))


def _verosimilitud(evs: list[dict]) -> np.ndarray:
    lik = np.ones_like(GRILLA)
    for e in evs:
        h = float(e.get("h", 0.0)) + 0.15 * max(int(e.get("relectura", 1)) - 1, 0)    # HOLDOUT-A6: cada relectura pesa menos
        v = se_sharpe_anual(e["meses"]) ** 2 + h ** 2
        lik = lik * _normal(GRILLA, float(e["sharpe"]), math.sqrt(v))
    return lik


def posterior(c: dict) -> dict:
    """Posterior del Sharpe en vivo (grilla): prior normal o mezcla de normales × verosimilitud de las evidencias limpias."""
    comps = _componentes(c["prior"])
    prior = sum(k["p"] * _normal(GRILLA, k["mu0"], k["tau"]) for k in comps)
    evs = [e for e in c.get("evidencias", []) if e["tipo"] != "seleccion" and not e.get("invalidada")]   # invalidada: K de config/errores_afectados.json
    dens = prior * _verosimilitud(evs)
    r = _resumen(dens)
    sd_prior = _resumen(prior)["sd"]
    r.update(limpias=[e["fuente"] for e in evs], peso_dato=max(0.0, 1.0 - (r["sd"] / sd_prior) ** 2), dens=dens, prior=prior,
             mezcla="mezcla" in c["prior"])
    return r


def corr_matriz(ids: list[str], pares: dict) -> np.ndarray:
    n = len(ids)
    C = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n):
            k1, k2 = f"{ids[i]}|{ids[j]}", f"{ids[j]}|{ids[i]}"
            r = pares.get(k1, pares.get(k2, {"r": 0.0}))["r"]
            C[i, j] = C[j, i] = r
    # proyectar a definida positiva si hace falta
    w, V = np.linalg.eigh(C)
    if w.min() < 1e-6:
        C = V @ np.diag(np.clip(w, 1e-6, None)) @ V.T
        d = np.sqrt(np.diag(C))
        C = C / np.outer(d, d)
    return C


def cartera(ids: list[str], post: dict, pares: dict, rho_err: float = 0.0, vol_max: float = 0.10) -> dict:
    """Pesos de riesgo (vol unitaria por pata) w ∝ C^-1 mu sin cortos; Sharpe esperado y P(>0) con incertidumbre del posterior."""
    mu = np.array([max(post[i]["media"], 0.0) for i in ids])
    C = corr_matriz(ids, pares)
    activos = [k for k in range(len(ids)) if mu[k] > 0]
    w = np.zeros(len(ids))
    if activos:
        sub = np.ix_(activos, activos)
        x = np.linalg.solve(C[sub], mu[activos])
        while (x < 0).any():  # sacar las que quedan negativas y resolver de nuevo
            activos = [a for a, xx in zip(activos, x) if xx > 0]
            sub = np.ix_(activos, activos)
            x = np.linalg.solve(C[sub], mu[activos])
        w[activos] = x
    if w.sum() <= 0:
        return dict(pesos={}, sharpe=0.0, sd=0.0, p_pos=0.5, q20=0.0, kelly_medio=0.0, vol_objetivo=0.0)
    vol = math.sqrt(w @ C @ w)
    w = w / vol  # cartera a vol unitaria
    medias = np.array([post[i]["media"] for i in ids])
    sds = np.array([post[i]["sd"] for i in ids])
    m = float(w @ medias)
    E = np.full((len(ids), len(ids)), rho_err); np.fill_diagonal(E, 1.0)  # errores de los posteriores parcialmente comunes
    ws = w * sds
    sd = float(math.sqrt(ws @ E @ ws))
    q20 = m - 0.8416 * sd
    kelly = max(0.0, 0.5 * q20)
    return dict(pesos={i: round(float(x) / float(w.sum()), 3) for i, x in zip(ids, w) if x > 0}, sharpe=m, sd=sd,
                p_pos=phi(m / sd) if sd > 0 else 1.0, q20=q20, kelly_medio=kelly, vol_objetivo=min(kelly, vol_max))


def valor_informacion(c: dict, p: dict) -> list[dict]:
    """Por prueba pendiente: probabilidad de confirmar (potencia una cola 0,05 integrada sobre el posterior) y desvío esperado del
    posterior después de la prueba (aprox. normal)."""
    g = GRILLA
    d = p["dens"] / _trapz(p["dens"], g)
    filas = []
    for t in c.get("pendientes", []):
        v = se_sharpe_anual(t["meses"]) ** 2 + float(t.get("h", 0.0)) ** 2
        pot = 1.0 - np.array([phi(Z_CRIT - x / math.sqrt(v)) for x in g])
        sd_desp = math.sqrt(1.0 / (1.0 / p["sd"] ** 2 + 1.0 / v))
        filas.append(dict(prueba=t["prueba"], meses=t["meses"], cuando=t.get("cuando", ""), p_confirmar=float(_trapz(pot * d, g)),
                          sd_antes=p["sd"], sd_despues=sd_desp, reduccion=1.0 - sd_desp / p["sd"]))
    return filas


def meses_para_decidir(c: dict, theta: float, p_obj: float = 0.95) -> int | None:
    """Meses de forward hasta P(>0) >= p_obj si el Sharpe real es `theta` (datos iguales a su esperanza)."""
    if theta <= 0:
        return None
    base = posterior(c)
    if base["p_pos"] >= p_obj:
        return 0
    for meses in range(1, 361):
        dens = base["dens"] * _verosimilitud([dict(sharpe=theta, meses=meses)])
        if _resumen(dens)["p_pos"] >= p_obj:
            return meses
    return None


def evaluar(libro: dict) -> dict:
    cands = {c["id"]: c for c in libro["candidatas"]}
    post = {k: posterior(c) for k, c in cands.items()}
    vias = {}
    for v in libro["vias"]:
        ids = [i for i in v["candidatas"] if i in cands]
        vias[v["id"]] = dict(cartera(ids, post, libro.get("correlaciones", {}), libro.get("corr_errores", 0.0), libro.get("vol_max", 0.10)),
                             descripcion=v["descripcion"], candidatas=ids)
    voi = {k: valor_informacion(c, post[k]) for k, c in cands.items()}
    fwd = {k: dict(si_media=meses_para_decidir(c, post[k]["media"]),
                   si_real=meses_para_decidir(c, max(x["mu0"] for x in _componentes(c["prior"]))) if "mezcla" in c["prior"] else None)
           for k, c in cands.items()}
    for p in post.values():
        p.pop("dens"); p.pop("prior")
    return dict(post=post, vias=vias, voi=voi, forward=fwd)


def _variante(libro: dict, nombre: str) -> dict:
    import copy
    L = copy.deepcopy(libro)
    for c in L["candidatas"]:
        if nombre == "prior_escéptico":
            if "mezcla" in c["prior"]:  # baja la probabilidad del componente «real» (el de mayor media) a 0,15
                comps = sorted(c["prior"]["mezcla"], key=lambda x: -x["mu0"])
                comps[0]["p"] = 0.15
                for k in comps[1:]:
                    k["p"] = 0.85 / (len(comps) - 1)
            else:
                c["prior"]["mu0"] = 0.0
        if nombre == "heterogeneidad_x2":
            for e in c.get("evidencias", []):
                e["h"] = 2 * float(e.get("h", 0.0)) + (0.15 if e["tipo"] == "holdout" else 0.0)
    if nombre == "errores_correlacionados_0,6":
        L["corr_errores"] = 0.6
    if nombre == "motor_corr_0,8":
        L["correlaciones"]["CARRIL2|MOTOR_V2"] = {"r": 0.8}
        L["correlaciones"]["MACRO_RP|MOTOR_V2"] = {"r": 0.6}
    return L


VARIANTES = ["base", "prior_escéptico", "heterogeneidad_x2", "errores_correlacionados_0,6", "motor_corr_0,8"]


def sensibilidad(libro: dict) -> dict:
    out = {}
    for v in VARIANTES:
        r = evaluar(libro if v == "base" else _variante(libro, v))
        out[v] = dict(medias={k: p["media"] for k, p in r["post"].items()}, p_pos={k: p["p_pos"] for k, p in r["post"].items()},
                      vias={k: dict(sharpe=x["sharpe"], p_pos=x["p_pos"], q20=x["q20"]) for k, x in r["vias"].items()})
    return out


def _f(x, d=2):
    return "—" if x is None else f"{x:.{d}f}".replace(".", ",")


def informe(libro: dict, r: dict) -> str:
    L = ["# Tablas generadas por `python tools/vias_rentabilidad.py --write` (no editar a mano)", "",
         "Estado: GENERADO — síntesis descriptiva del libro `LIBRO_EVIDENCIA.json`; sin pruebas nuevas ni lecturas de holdout.", "",
         "## 1. Posterior del Sharpe neto en vivo por candidata", "",
         "| Candidata | Prior | Muestras limpias | Peso del dato | **Media** | Desvío | P(>0) | P(>0,3) | Cuantil 20 % | Meses de forward hasta P(>0) ≥ 0,95 si el Sharpe real es la media (si es el componente «real») |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    orden = sorted(libro["candidatas"], key=lambda c: -r["post"][c["id"]]["q20"])
    for c in orden:
        p = r["post"][c["id"]]
        pr = c["prior"]
        txt = (" + ".join(f"{_f(k['p'])}·N({_f(k['mu0'])}; {_f(k['tau'])})" for k in pr["mezcla"]) if "mezcla" in pr
               else f"N({_f(pr['mu0'])}; {_f(pr['tau'])})")
        fw = r["forward"][c["id"]]
        fwt = ("—" if fw["si_media"] is None else str(fw["si_media"])) + (f" ({fw['si_real']})" if fw["si_real"] is not None else "")
        L.append(f"| {c['id']} | {txt} | {len(p['limpias'])} | {_f(p['peso_dato'])} | "
                 f"**{_f(p['media'])}** | {_f(p['sd'])} | {_f(p['p_pos'])} | {_f(p['p_03'])} | {_f(p['q20'])} | {fwt} |")
    L += ["", "## 2. Vías (carteras por lugar de ejecución)", "",
          "| Vía | Pesos de riesgo | **Sharpe esperado** | Desvío | P(>0) | Cuantil 20 % | ½ Kelly sobre q20 | Vol objetivo (tope del libro) | Retorno esperado a esa vol |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, v in sorted(r["vias"].items(), key=lambda kv: -kv[1]["q20"]):
        pes = ", ".join(f"{i} {_f(x)}" for i, x in v["pesos"].items()) or "ninguna con media > 0"
        L.append(f"| {k} | {pes} | **{_f(v['sharpe'])}** | {_f(v['sd'])} | {_f(v['p_pos'])} | {_f(v['q20'])} | "
                 f"{_f(100 * v['kelly_medio'], 1)} % | {_f(100 * v['vol_objetivo'], 1)} % | {_f(100 * v['vol_objetivo'] * v['sharpe'], 1)} %/año |")
    L += ["", "## 3. Valor de la información de las pruebas pendientes", "",
          "| Candidata | Prueba | Meses | Cuándo | P(confirmar) | Desvío antes → después | Reducción |", "|---|---|---|---|---|---|---|"]
    filas = [(k, t) for k, ts in r["voi"].items() for t in ts]
    for k, t in sorted(filas, key=lambda kt: -kt[1]["p_confirmar"]):
        L.append(f"| {k} | {t['prueba']} | {t['meses']} | {t['cuando']} | {_f(t['p_confirmar'])} | {_f(t['sd_antes'])} → {_f(t['sd_despues'])} | "
                 f"{_f(100 * t['reduccion'], 0)} % |")
    sens = sensibilidad(libro)
    L += ["", "## 4. Sensibilidad a los supuestos declarados", "",
          "Variantes: prior escéptico (mu0 = 0 en todas; NQ_TR con p(real) 0,15); heterogeneidad ×2 (+0,15 a los holdouts); errores de los "
          "posteriores con correlación 0,6; motor con correlación 0,8 con Carril 2 y 0,6 con Macro.", "",
          "| Vía | " + " | ".join(VARIANTES) + " |", "|---" * (len(VARIANTES) + 1) + "|"]
    for k in r["vias"]:
        L.append(f"| {k} | " + " | ".join(f"{_f(sens[v]['vias'][k]['sharpe'])} (P {_f(sens[v]['vias'][k]['p_pos'])}; q20 {_f(sens[v]['vias'][k]['q20'])})"
                                          for v in VARIANTES) + " |")
    L += ["", "| Candidata (media) | " + " | ".join(VARIANTES) + " |", "|---" * (len(VARIANTES) + 1) + "|"]
    for c in orden:
        L.append(f"| {c['id']} | " + " | ".join(_f(sens[v]["medias"][c["id"]]) for v in VARIANTES) + " |")
    return "\n".join(L) + "\n"


def fusionar_resultados_limpios(libro: dict, root: Path = ROOT) -> dict:
    """Devuelve una copia del libro enriquecida con `muestras_limpias` declaradas en `docs/research/*/RESULTADO.json`.

    Ignora entradas con `tipo == "seleccion"` y evita duplicados por `(fuente, tipo)` dentro de cada candidata.
    """
    import copy
    out = copy.deepcopy(libro)
    cands = {c["id"]: c for c in out.get("candidatas", [])}
    rutas = [root / p for p in out.get("fuentes_resultado", [])]
    if not rutas:
        rutas = sorted((root / "docs/research").glob("*/RESULTADO.json"))

    for ruta in rutas:
        if not ruta.exists():
            continue
        try:
            data = json.loads(ruta.read_text(encoding="utf-8"))
        except Exception:
            continue
        muestras = data.get("muestras_limpias")
        if not isinstance(muestras, list):
            continue
        for m in muestras:
            if not isinstance(m, dict):
                continue
            cid = m.get("candidata_id")
            tipo = str(m.get("tipo", ""))
            fuente = str(m.get("fuente", ""))
            if cid not in cands or not tipo or tipo == "seleccion" or not fuente:
                continue
            evs = cands[cid].setdefault("evidencias", [])
            ya_esta = any((str(e.get("fuente", "")), str(e.get("tipo", ""))) == (fuente, tipo) for e in evs)
            if ya_esta:
                continue
            evs.append({
                "fuente": fuente,
                "tipo": tipo,
                "sharpe": float(m["sharpe"]),
                "meses": int(m["meses"]),
                "h": float(m.get("h", 0.0)),
            })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--libro", default=str(LIBRO))
    ap.add_argument("--write", action="store_true", help="escribe TABLAS.md y RESULTADO.json junto al libro")
    ap.add_argument("--sync-resultados", action="store_true", help="incorpora muestras_limpias de docs/research/*/RESULTADO.json")
    a = ap.parse_args()
    ruta = Path(a.libro)
    libro = json.loads(ruta.read_text(encoding="utf-8"))
    if a.sync_resultados:
        libro = fusionar_resultados_limpios(libro, root=ROOT)
    r = evaluar(libro)
    txt = informe(libro, r)
    print(txt)
    if a.write:
        (ruta.parent / "TABLAS.md").write_text(txt, encoding="utf-8")
        (ruta.parent / "RESULTADO.json").write_text(json.dumps(dict(r, sensibilidad=sensibilidad(libro)), indent=1, ensure_ascii=False,
                                                               default=float), encoding="utf-8")


if __name__ == "__main__":
    main()
