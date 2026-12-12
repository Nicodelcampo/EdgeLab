#!/usr/bin/env python3
"""Lote múltiple: muchas ideas baratas de un mercado por idea, en UNA sesión de Kaggle (diseño: docs/research/generador_ronda2_20261211/LOTE_MULTIPLE.md).

    python tools/kaggle_lote_multiple.py criba IDEAS.json            # puerta del asignador (efecto publicado encogido y costo medido)
    python tools/kaggle_lote_multiple.py armar IDEAS.json > lote.py  # script de Kaggle (sólo meses DESC de A5, sin internet)

IDEAS.json: {"lote": ..., "preregistro": "docs/.../PREREGISTRO.md", "ideas": [{"id", "mercado", "condicion", "direccion" (+1/-1),
"entrada" "HH:MM" NY, "salida" "HH:MM" NY, "dias" (0 = misma sesión; h = h-ésima sesión DESC siguiente), "familia", "mecanismo",
"efecto_publicado" (desvíos diarios por evento, opcional), "fuente"}]}.

Se reutiliza la cabeza del mapa de potencia (TRAMOS DESC, `leer`, `sesiones_con_roll`, `siguiente_desc`) como los lotes 4 y 5.
No sirve el banco de eventos (`edgelab/research/banco_eventos.py`): parte UNA tabla de eventos en mitades A/B y explora rasgos; acá
cada idea es una regla congelada distinta, en mercados y horarios distintos, con su serie mensual y su lectura en dos preguntas.
El P&L se mide en desvíos diarios (retorno / desvío de 20 sesiones previas): la unidad de R de estas reglas sin stop.
K68: excluye — un evento cuya tenencia cruza la reapertura de una sesión con empalme (roll) se descarta; las condiciones sólo usan
precios de sesiones previas o de relojes anteriores o iguales a la entrada (test por prefijo en tests/research/test_lote_multiple.py).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPA = ROOT / "docs/research/generador_ronda2_20261211/script_kaggle_enviado.py"
sys.path.insert(0, str(ROOT))

MERCADOS = ("ES", "NQ", "YM", "RTY", "EMD", "6E", "6B", "ZN", "ZB", "GC", "SI", "HG", "CL", "NG")
ENCOGIMIENTO = 0.42   # McLean y Pontiff: lo publicado conserva ≈ 42 % fuera de la muestra del paper
# Condición -> reloj NY más temprano en que se conoce (las que usan sesiones previas valen desde el comienzo de la sesión, 18:00).
CONDICIONES = {
    "siempre": "18:00", "lunes": "18:00", "martes": "18:00", "miercoles": "18:00", "jueves": "18:00", "viernes": "18:00",
    "fin_de_mes": "18:00", "cierre_extremo_alto": "18:00", "cierre_extremo_bajo": "18:00", "racha3_alza": "18:00",
    "racha3_baja": "18:00", "nr7": "18:00", "expansion": "18:00", "max10": "18:00", "min10": "18:00",
    "lejos_media_arriba": "18:00", "lejos_media_abajo": "18:00", "abre_fuera_arriba": "09:30", "abre_fuera_abajo": "09:30",
    "gap_arriba": "09:30", "gap_abajo": "09:30", "noche_estrecha": "09:30", "noche_alza": "09:30", "noche_baja": "09:30",
}


def op_min(hhmm: str) -> int:
    """Minuto de la sesión operativa (18:00 NY = 0)."""
    h, m = map(int, hhmm.split(":"))
    return (h * 60 + m + 360) % 1440


def validar(spec: dict) -> list[str]:
    err = []
    vistos = set()
    for k in ("lote", "preregistro", "ideas"):
        if k not in spec:
            err.append(f"falta {k}")
    for i in spec.get("ideas", []):
        n = i.get("id", "?")
        if n in vistos:
            err.append(f"{n}: id repetido")
        vistos.add(n)
        for k in ("id", "mercado", "condicion", "direccion", "entrada", "salida", "dias", "familia", "mecanismo"):
            if k not in i:
                err.append(f"{n}: falta {k}")
        if i.get("mercado") not in MERCADOS:
            err.append(f"{n}: mercado fuera del dataset")
        if i.get("condicion") not in CONDICIONES:
            err.append(f"{n}: condición desconocida")
            continue
        if i.get("direccion") not in (1, -1):
            err.append(f"{n}: dirección debe ser 1 o -1")
        try:
            e, s, d = op_min(i["entrada"]), op_min(i["salida"]), int(i["dias"])
        except Exception:
            err.append(f"{n}: relojes o días inválidos")
            continue
        if e < op_min(CONDICIONES[i["condicion"]]):
            err.append(f"{n}: entra antes de que la condición se conozca (causalidad)")
        if d == 0 and s <= e:
            err.append(f"{n}: salida no posterior a la entrada")
        if d < 0 or d > 20:
            err.append(f"{n}: días fuera de 0..20")
    pares = {}
    for i in spec.get("ideas", []):
        clave = (i.get("mercado"), i.get("entrada"), i.get("salida"), i.get("dias"), i.get("condicion"))
        if clave in pares:
            err.append(f"{i.get('id')}: misma regla que {pares[clave]} (sólo cambia la dirección o es un duplicado)")
        pares[clave] = i.get("id")
    return err


def criba(spec: dict, vol: dict | None = None) -> list[dict]:
    """Puerta del asignador por idea: efecto publicado × 0,42 contra 2 × costo ida y vuelta en desvíos diarios (vol medida, MAPA)."""
    from edgelab import costos
    from edgelab.generador_prior.presupuesto import MULT_COSTO
    vol = vol or json.loads((ROOT / "docs/research/generador_ronda2_20261211/VOL_REFERENCIA.json").read_text(encoding="utf-8"))
    out = []
    with costos.estimados_permitidos(spec["preregistro"]):
        for i in spec["ideas"]:
            v = vol[i["mercado"]]
            c = costos.friccion_rt_puntos(i["mercado"]) / v["precio"] / v["vol"]
            ef = i.get("efecto_publicado")
            b = None if ef is None else ef * ENCOGIMIENTO
            dec = "SIN_EFECTO_DECLARADO" if b is None else ("COSTO_ALTO" if b < MULT_COSTO * c else "ENTRA")
            out.append(dict(id=i["id"], mercado=i["mercado"], costo_desvios=round(c, 4), bruto_encogido=None if b is None else round(b, 4),
                            decision=dec))
    return out


CUERPO = r'''
COND_DESDE = __CONDICIONES__
IDEAS = __IDEAS__

def _opm(hhmm):
    h, m = map(int, hhmm.split(":")); return (h * 60 + m + 360) % 1440

def tabla_diaria(M, relojes):
    """Una fila por sesión operativa: precio al cierre de la última vela <= cada reloj, extremos de la sesión y de la noche (hasta 09:30)."""
    f = fecha_operativa(M.index); om = ((M.index.hour * 60 + M.index.minute + 360) % 1440).to_numpy()
    c = M["c"].to_numpy(); h = M["h"].to_numpy(); l = M["l"].to_numpy()
    T = pd.DataFrame(index=pd.Index(np.unique(f), name="f"))
    for r in relojes:
        k = _opm(r); sel = om <= k
        T["P" + r] = pd.Series(c[sel], index=f[sel]).groupby(level=0).last().reindex(T.index)
    T["cierre"] = pd.Series(c, index=f).groupby(level=0).last()
    T["H"] = pd.Series(h, index=f).groupby(level=0).max(); T["L"] = pd.Series(l, index=f).groupby(level=0).min()
    n = om <= _opm("09:29")
    T["Hn"] = pd.Series(h[n], index=f[n]).groupby(level=0).max().reindex(T.index)
    T["Ln"] = pd.Series(l[n], index=f[n]).groupby(level=0).min().reindex(T.index)
    return T

def condiciones(T, prev):
    """Booleanas por sesión, causales: sólo sesiones previas encadenadas (prev) o relojes <= COND_DESDE."""
    idx = T.index.to_numpy(); ant = np.array([prev.get(int(b), -1) for b in idx]); ok = np.isin(ant, idx)
    p = lambda col: pd.Series(T[col].reindex(ant).to_numpy(), index=T.index).where(ok)
    c1, h1, l1 = p("cierre"), p("H"), p("L")
    rng1 = (h1 - l1)
    atr = rng1.rolling(20, min_periods=15).mean()
    ret = (T["cierre"] / p("cierre") - 1.0)
    r1 = ret.shift(1); r2 = ret.shift(2); r3 = ret.shift(3)
    fecha = pd.to_datetime(T.index.astype(str)); dow = fecha.weekday
    bd = pd.bdate_range(fecha.min() - pd.Timedelta(days=40), fecha.max() + pd.Timedelta(days=40)); bs = pd.Series(bd, index=bd)
    ult = set(bs.groupby([bd.year, bd.month]).max()); pri = set(x for _, g in bs.groupby([bd.year, bd.month]) for x in g.iloc[:3])
    C = {"siempre": pd.Series(True, index=T.index)}
    for k, n in enumerate(("lunes", "martes", "miercoles", "jueves", "viernes")):
        C[n] = pd.Series(dow == k, index=T.index)
    C["fin_de_mes"] = pd.Series([(d in ult) or (d in pri) for d in fecha], index=T.index)
    pos = (c1 - l1) / rng1.replace(0, np.nan)
    C["cierre_extremo_alto"] = pos >= 0.9; C["cierre_extremo_bajo"] = pos <= 0.1
    C["racha3_alza"] = (r1 > 0) & (r2 > 0) & (r3 > 0); C["racha3_baja"] = (r1 < 0) & (r2 < 0) & (r3 < 0)
    C["nr7"] = rng1 <= rng1.rolling(7, min_periods=7).min()
    C["expansion"] = rng1 > 2 * atr.shift(1)
    cc = c1.rolling(10, min_periods=10)
    C["max10"] = c1 >= cc.max(); C["min10"] = c1 <= cc.min()
    dist = (c1 - c1.rolling(10, min_periods=10).mean()) / atr
    C["lejos_media_arriba"] = dist > 1.5; C["lejos_media_abajo"] = dist < -1.5
    a = T["P09:30"]
    C["abre_fuera_arriba"] = a > h1; C["abre_fuera_abajo"] = a < l1
    gap = (a - p("P16:00")) / atr
    C["gap_arriba"] = gap > 0.5; C["gap_abajo"] = gap < -0.5
    rn = (T["Hn"] - T["Ln"]) / atr
    C["noche_estrecha"] = rn < rn.shift(1).rolling(120, min_periods=60).quantile(0.2)
    C["noche_alza"] = a > T["P18:00"]; C["noche_baja"] = a < T["P18:00"]
    return {k: v.fillna(False).astype(bool) for k, v in C.items()}

def bh(ps, q=0.10):
    ps = np.asarray(ps, float); n = len(ps); o = np.argsort(ps); ok = np.zeros(n, bool)
    lim = ps[o] <= q * np.arange(1, n + 1) / n
    if lim.any(): ok[o[:np.max(np.flatnonzero(lim)) + 1]] = True
    return ok

def boot_p(m, reps=10000, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m)
    b = rng.choice(m - m.mean(), size=(reps, n)).mean(1)
    return float((b >= m.mean()).mean())

def sharpe_ic90(m, reps=2000, bloque=3, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m); sh = []
    if m.std(ddof=1) == 0: return 0.0, [0.0, 0.0]
    for _ in range(reps):
        idx = []; i = rng.integers(n)
        while len(idx) < n:
            idx.append(i); i = rng.integers(n) if rng.random() < 1 / bloque else (i + 1) % n
        x = m[idx]; sd = x.std(ddof=1); sh.append(0.0 if sd == 0 else x.mean() / sd * sqrt(12))
    return float(m.mean() / m.std(ddof=1) * sqrt(12)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]

def eventos(idea, D, desc_prev_sig):
    """(sesión de entrada, neto base, neto adverso, bruto) por evento; descarta tenencias que cruzan la reapertura de un roll."""
    T, C, vol, roll = D["T"], D["C"], D["vol"], D["roll"]; sig = desc_prev_sig
    h = int(idea["dias"]); pe, px = "P" + idea["entrada"], "P" + idea["salida"]; s = float(idea["direccion"])
    filas = []
    for d in T.index[C[idea["condicion"]].to_numpy()]:
        v = vol.get(d)
        if v is None or not np.isfinite(v) or v <= 0: continue
        x = int(d); cruza = False
        for _ in range(h):
            x = sig.get(x)
            if x is None: break
            if x in roll: cruza = True
        if x is None or cruza or x not in T.index: continue
        a, b = T.at[d, pe], T.at[x, px]
        if not (np.isfinite(a) and np.isfinite(b)) or a <= 0: continue
        z = s * (b / a - 1.0) / v
        filas.append((int(d), z - COSTO_RT[idea["mercado"]]["base"] / a / v, z - COSTO_RT[idea["mercado"]]["adverso"] / a / v, z))
    return filas

def leer_idea(idea, D, sig, meses_desc, semilla):
    E = eventos(idea, D, sig)
    if len(E) < 10: return dict(id=idea["id"], eventos=len(E), p_boot=1.0, lectura="SIN_EVENTOS")
    e = pd.DataFrame(E, columns=["f", "neto", "adv", "bruto"])
    mes = lambda col: e.groupby(e["f"] // 100)[col].sum().reindex(meses_desc).fillna(0.0)
    m = mes("neto"); sh, ic = sharpe_ic90(m.to_numpy(), semilla=semilla)
    sd = m.std(ddof=1)
    out = dict(id=idea["id"], mercado=idea["mercado"], eventos=int(len(e)), eventos_mes=float(len(e) / len(meses_desc)),
               bruto_evento=float(e["bruto"].mean()), costo_evento=float((e["bruto"] - e["neto"]).mean()), neto_evento=float(e["neto"].mean()),
               r_mes=float(m.mean()), r_mes_adverso=float(mes("adv").mean()), t=float(m.mean() / (sd / sqrt(len(m)))) if sd > 0 else 0.0,
               p_boot=boot_p(m.to_numpy(), semilla=semilla), meses_pos=float((m > 0).mean()), sharpe_anual=sh, ic90_sharpe=ic,
               mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * sd / sqrt(len(m))))
    out["lectura"] = "NO_GANA" if ic[1] < 0.30 else ("GANA" if ic[0] > 0.30 else "NO_CONCLUYENTE")
    # Pregunta 2 (no mata): la misma ventana y dirección todos los días, y el valor de la condición contra etiquetas permutadas por año.
    base = dict(idea, condicion="siempre"); EB = eventos(base, D, sig)
    if EB:
        eb = pd.DataFrame(EB, columns=["f", "neto", "adv", "bruto"]); out["siempre_neto_evento"] = float(eb["neto"].mean())
        cond = eb["f"].isin(set(e["f"])).to_numpy(); y = eb["bruto"].to_numpy(); anio = (eb["f"] // 10000).to_numpy()
        obs = y[cond].mean() - y[~cond].mean() if (~cond).any() else 0.0; rng = np.random.default_rng(semilla); sims = []
        for _ in range(400):
            cp = cond.copy()
            for a in np.unique(anio):
                k = anio == a; cp[k] = rng.permutation(cp[k])
            sims.append(y[cp].mean() - y[~cp].mean() if (~cp).any() else 0.0)
        out["condicion_vs_resto"] = float(obs); out["condicion_p_perm"] = float((np.array(sims) >= obs).mean())
    out["_mensual"] = m.to_numpy()
    out["_eventos"] = dict(dia=e["f"].astype(int).tolist(), neto=[round(float(v), 5) for v in e["neto"]])
    return out

def main():
    desc = sesiones_desc(); prev = siguiente_desc(desc); sig = {a: b for b, a in prev.items()}
    meses_desc = sorted(set(d // 100 for d in desc))
    relojes = sorted(set(["18:00", "09:30", "16:00"] + [i["entrada"] for i in IDEAS] + [i["salida"] for i in IDEAS]), key=_opm)
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True); base = os.path.dirname(arch[0])
    D = {}; MED = {}
    for s in sorted(set(i["mercado"] for i in IDEAS)):
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        T = tabla_diaria(M, relojes); roll = sesiones_con_roll(M, s); del M
        c = T["cierre"]; r = {}
        for b in T.index:
            a = prev.get(int(b))
            if a is None or a not in T.index or b in roll or a in roll: continue
            r[int(b)] = c[b] / c[a] - 1.0
        r = pd.Series(r).sort_index(); vol = r.rolling(20, min_periods=15).std().shift(1).reindex(T.index).ffill(limit=3)
        D[s] = dict(T=T, C=condiciones(T, prev), vol=vol.to_dict(), roll=roll)
        MED[s] = dict(sesiones=int(len(T)), precio_mediano=float(T["cierre"].median()), vol_mediana=float(vol.median()))
        print(s, len(T), "sesiones", flush=True)
    R_ = []
    for k, idea in enumerate(IDEAS):
        R_.append(leer_idea(idea, D[idea["mercado"]], sig, meses_desc, SEMILLA + k))
    ok = bh([x["p_boot"] for x in R_])
    for x, b in zip(R_, ok): x["bh_q010"] = bool(b)
    Mm = np.array([x["_mensual"] for x in R_ if "_mensual" in x])
    neff = None
    if len(Mm) > 1:
        Cc = np.nan_to_num(np.corrcoef(Mm)); lam = np.clip(np.linalg.eigvalsh(Cc), 0, None); neff = float(lam.sum() ** 2 / (lam ** 2).sum())
        canasta = Mm.mean(0); sh, ic = sharpe_ic90(canasta)
    for x in R_:
        m_ = x.pop("_mensual", None)
        if m_ is not None: x["mensual"] = [round(float(v), 4) for v in m_]   # para armar la cartera débil sin volver a correr
    out = dict(lote=LOTE, mercados=MED, ideas=R_, n_ideas=len(R_), nominadas_bh=[x["id"] for x in R_ if x["bh_q010"]], n_efectivo=neff,
               meses_desc=len(meses_desc))
    if len(Mm) > 1: out["canasta_igual_peso"] = dict(r_mes=float(canasta.mean()), sharpe_anual=sh, ic90_sharpe=ic)
    ev = {x["id"]: x.pop("_eventos") for x in R_ if "_eventos" in x}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "lote_eventos.json"), "w") as fh:   # R neto por operación y día: entrada de cartera_debil_uso.armar_cartera
        json.dump(dict(lote=LOTE, unidad="desvio_diario", eventos=ev), fh)
    print("RES_INICIO"); print(json.dumps(out, indent=1)); print("RES_FIN")

if __name__ == "__main__" or os.environ.get("LOTE_CORRER", "1") == "1":
    main()
'''


def cabeza() -> str:
    src = MAPA.read_text(encoding="utf-8")
    head = src[:src.index("def z_diario")]
    return re.sub(r"\A(#.*\n)+", "", head)


def armar(spec: dict) -> str:
    err = validar(spec)
    if err:
        raise SystemExit("ideas inválidas:\n  " + "\n  ".join(err))
    from edgelab import costos
    usados = sorted(set(i["mercado"] for i in spec["ideas"]))
    with costos.estimados_permitidos(spec["preregistro"]):
        rt = {s: {"base": round(costos.friccion_rt_puntos(s), 8), "adverso": round(costos.friccion_rt_puntos(s, "adverso"), 8)} for s in usados}
    ideas = [{k: i[k] for k in ("id", "mercado", "condicion", "direccion", "entrada", "salida", "dias")} for i in spec["ideas"]]
    cuerpo = CUERPO.replace("__CONDICIONES__", repr(CONDICIONES)).replace("__IDEAS__", json.dumps(ideas, ensure_ascii=True))
    return (f"# EdgeLab lote múltiple {spec['lote']} (pre-registro {spec['preregistro']}). Solo meses DESC.\n"
            "# Generado por tools/kaggle_lote_multiple.py; no editar a mano.\n" + cabeza()
            + f"LOTE = {spec['lote']!r}\nCOSTO_RT = {rt!r}   # edgelab/costos.py, fricción ida y vuelta en puntos\n" + cuerpo)


def main(argv=None):
    argv = argv or sys.argv[1:]
    if len(argv) != 2 or argv[0] not in ("armar", "criba", "validar"):
        raise SystemExit(__doc__)
    spec = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    if argv[0] == "validar":
        e = validar(spec)
        print("\n".join(e) or "ok")
        raise SystemExit(1 if e else 0)
    if argv[0] == "criba":
        for r in criba(spec):
            print(json.dumps(r, ensure_ascii=False))
        return
    sys.stdout.write(armar(spec))


if __name__ == "__main__":
    main()
