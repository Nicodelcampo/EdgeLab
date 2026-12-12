#!/usr/bin/env python3
"""Arma el script de Kaggle de VOLUMEN-REVERSION (pre-registro docs/research/volumen_reversion_20261211/PREREGISTRO.md).

    python tools/kaggle_volumen_reversion_20261211.py > /tmp/vol_kaggle.py

Lee sólo meses DESC de A5 de 9 futuros no accionarios (filtro y lector del mapa de potencia, script_kaggle_enviado.py, más la
columna de volumen). Sin internet.
Imprime el resultado entre RES_INICIO y RES_FIN.
K68: excluye — descarta el retorno de toda sesión con empalme sospechoso que detecta `roll_nt8` (`sesiones_con_roll` del mapa de potencia, criterio de PR 205): ningún salto de roll entra en un retorno.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPA = ROOT / "docs/research/generador_ronda2_20261211/script_kaggle_enviado.py"
sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402

MERCADOS = ("GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B")
PRE = "docs/research/volumen_reversion_20261211/PREREGISTRO.md"

CUERPO = r'''
MS = ("GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B")
CANASTAS = {"V1": {"Metals": ["GC", "SI", "HG"], "Energy": ["CL", "NG"]},
            "V2": {"Rates": ["ZN", "ZB"], "FX": ["6E", "6B"]}}
N_VOL, N_UMBRAL = 20, 60     # volumen anormal contra las 20 sesiones válidas previas; tercil con las 60 previas (causal)

def leer_v(path, desc):
    """Mismo lector y filtro DESC que leer(), con la columna de volumen."""
    sch = pq.read_schema(path)
    meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = 'datetime' if 'datetime' in sch.names else idx[0] if idx else None
    assert 'volume' in sch.names, 'el parquet no trae volumen'
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp('ns')).cast(typ)
        fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp('ns')).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else expr | e
    D = pds.dataset(path, format='parquet').to_table(filter=expr, columns=[c for c in (col, 'open', 'high', 'low', 'close', 'volume') if c in sch.names]).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None: t = t.tz_convert('UTC').tz_localize(None)
    ny = t.astype('datetime64[ns]').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float),
                          v=D.volume.to_numpy(float)), index=ny)
    M = M[np.isin(fecha_operativa(M.index), np.fromiter(desc, int))].sort_index()
    assert set(np.unique(fecha_operativa(M.index))) <= desc, 'una vela fuera de DESC paso el filtro'
    return M

def boot_p(m, reps=10000, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m)
    b = rng.choice(m - m.mean(), size=(reps, n)).mean(1)
    return float((b >= m.mean()).mean())

def sharpe_ic90(m, reps=5000, bloque=3, semilla=SEMILLA):
    """Sharpe anual y su IC 90 % por bootstrap estacionario de meses (bloque medio 3), como pide LECTURA-A1."""
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m); sh = []
    for _ in range(reps):
        idx = []; i = rng.integers(n)
        while len(idx) < n:
            idx.append(i); i = rng.integers(n) if rng.random() < 1 / bloque else (i + 1) % n
        x = m[idx]; sh.append(x.mean() / x.std(ddof=1) * sqrt(12))
    return float(m.mean() / m.std(ddof=1) * sqrt(12)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]

def bh(ps, q=0.10):
    o = np.argsort(ps); k = len(ps); ok = np.zeros(k, bool); mx = -1
    for i, j in enumerate(o):
        if ps[j] <= q * (i + 1) / k: mx = i
    if mx >= 0: ok[o[:mx + 1]] = True
    return ok.tolist()


def main():
    desc = sesiones_desc(); prev = siguiente_desc(desc)
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True); base = os.path.dirname(arch[0])
    mk = {}
    for s in MS:
        M = leer_v(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        f = fecha_operativa(M.index); g = pd.DataFrame(dict(c=M["c"].to_numpy(), v=M["v"].to_numpy()), index=f).groupby(level=0)
        c = g["c"].last(); V = g["v"].sum(); roll = sesiones_con_roll(M, s); del M
        r = {}; pa_ = {}
        for b, x in c.items():
            a = prev.get(b)
            if a is None or a not in c.index or b in roll or a in roll: continue
            r[b] = x / c[a] - 1.0; pa_[b] = a
        r = pd.Series(r).sort_index(); vol = r.rolling(20, min_periods=15).std().shift(1)
        lv = np.log(V.reindex(r.index).clip(lower=1.0))
        av = lv - lv.rolling(N_VOL, min_periods=15).mean().shift(1)            # volumen anormal del día (contra días previos)
        alto = av.rolling(N_UMBRAL, min_periods=40).quantile(2 / 3).shift(1)   # tercil superior, causal
        bajo = av.rolling(N_UMBRAL, min_periods=40).quantile(1 / 3).shift(1)
        ok = vol.notna() & alto.notna()
        mk[s] = dict(r=r[ok], vol=vol[ok], z=(r / vol)[ok], av=av[ok], alto=alto[ok], bajo=bajo[ok], precio=c.reindex(r.index)[ok],
                     previa=pd.Series(pa_).reindex(r.index)[ok])
    def pos(s, modo="alto", retraso=0, signos=None):
        """Posición del día b (cierre de la sesión previa a b → cierre de b) = −signo(r_t) si el día t = sesión previa de b, retrasado
        `retraso` sesiones válidas, cumple la condición de volumen."""
        d = mk[s]; z = d["z"]; idx = list(z.index); i_de = {x: i for i, x in enumerate(idx)}; p = []; ev = []
        for b in idx:
            a = d["previa"][b]; i = i_de.get(a)
            if i is None or i - retraso < 0: p.append(0.0); ev.append(None); continue
            t = idx[i - retraso]
            if modo == "alto": cond = d["av"][t] > d["alto"][t]
            elif modo == "bajo": cond = d["av"][t] < d["bajo"][t]
            else: cond = True                                                 # reversión sin condición de volumen
            v = -float(np.sign(z[t])) if cond else 0.0
            if signos is not None and v != 0.0: v *= signos[(s, t)]
            p.append(v); ev.append(t if v != 0.0 else None)
        return pd.Series(p, index=idx), ev
    def neto(s, p, esc="base"):
        d = mk[s]; t = COSTO_RT[s][esc] / 2.0
        cambio = p.diff().abs().fillna(p.abs()) + 0.0
        # al saltar un hueco entre sesiones (otro tramo o día excluido) la posición previa se cerró: se cobra la salida
        cont = pd.Series([d["previa"][b] == a for a, b in zip([None] + list(p.index[:-1]), p.index)], index=p.index)
        cambio = cambio.where(cont, p.abs() + p.shift(1).abs().fillna(0.0))
        return p * d["z"] - cambio * (t / d["precio"]) / d["vol"]
    def canasta(nom, ys):
        cl = [pd.concat([ys[s] for s in ms], axis=1).mean(axis=1, skipna=True) for ms in CANASTAS[nom].values()]
        return pd.concat(cl, axis=1).mean(axis=1, skipna=True).dropna()
    def mensual(y): return y.groupby((y.index // 100).astype(int)).sum()
    out = dict(mercados={s: dict(dias=int(len(mk[s]["r"])), primera=int(mk[s]["r"].index.min()), ultima=int(mk[s]["r"].index.max())) for s in MS})
    P = {s: pos(s) for s in MS}; p1 = {}
    for nom in ("V1", "V2"):
        ms = [s for v in CANASTAS[nom].values() for s in v]
        ys = {s: neto(s, P[s][0]) for s in ms}; ya = {s: neto(s, P[s][0], "adverso") for s in ms}
        m = mensual(canasta(nom, ys)); sh, ic = sharpe_ic90(m.to_numpy())
        p1[nom] = dict(meses=int(len(m)), r_mes=float(m.mean()), sd_mes=float(m.std(ddof=1)), t=float(m.mean() / (m.std(ddof=1) / sqrt(len(m)))),
                       p_boot=boot_p(m.to_numpy()), meses_pos=float((m > 0).mean()), r_mes_adverso=float(mensual(canasta(nom, ya)).mean()),
                       sharpe_anual=sh, ic90_sharpe=ic, mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * m.std(ddof=1) / sqrt(len(m))),
                       por_mercado={s: float(mensual(ys[s]).mean()) for s in ms},
                       por_clase={k: float(mensual(pd.concat([ys[s] for s in v], axis=1).mean(axis=1).dropna()).mean()) for k, v in CANASTAS[nom].items()},
                       eventos_mes_por_mercado={s: float((P[s][0] != 0).sum() / max(1, len(mensual(ys[s])))) for s in ms},
                       bruto_por_evento={s: float((P[s][0] * mk[s]["z"])[P[s][0] != 0].mean()) for s in ms},
                       costo_por_evento_base={s: float((COSTO_RT[s]["base"] / mk[s]["precio"] / mk[s]["vol"]).median()) for s in ms})
    for nom, g in zip(("V1", "V2"), bh([p1["V1"]["p_boot"], p1["V2"]["p_boot"]])): p1[nom]["pasa_bh_q010"] = bool(g)
    out["pregunta1"] = p1; p2 = {}
    for nom in ("V1", "V2"):
        ms = [s for v in CANASTAS[nom].values() for s in v]; real = p1[nom]["r_mes"]
        mom = {str(k): float(mensual(canasta(nom, {s: neto(s, pos(s, retraso=k)[0]) for s in ms})).mean()) for k in (1, 5)}
        rng = np.random.default_rng(SEMILLA); sims = []
        for _ in range(300):
            yy = {}
            for s in ms:
                sg = {(s, t): float(rng.choice([-1.0, 1.0])) for t in mk[s]["z"].index}
                yy[s] = neto(s, pos(s, signos=sg)[0])
            sims.append(float(mensual(canasta(nom, yy)).mean()))
        larga = {s: float((P[s][0] != 0).mean()) * mk[s]["z"] for s in ms}
        p2[nom] = dict(momento_retrasado_sesiones=mom, direccion_azar_media=float(np.mean(sims)), direccion_azar_p=float((np.array(sims) >= real).mean()),
                       largo_siempre_misma_fraccion_r_mes=float(mensual(canasta(nom, larga)).mean()),
                       reversion_sin_volumen_r_mes=float(mensual(canasta(nom, {s: neto(s, pos(s, modo="todos")[0]) for s in ms})).mean()),
                       reversion_volumen_bajo_r_mes=float(mensual(canasta(nom, {s: neto(s, pos(s, modo="bajo")[0]) for s in ms})).mean()),
                       bruto_por_evento_alto_vs_bajo={s: [float((P[s][0] * mk[s]["z"])[P[s][0] != 0].mean()),
                                                         float((pos(s, modo="bajo")[0] * mk[s]["z"])[pos(s, modo="bajo")[0] != 0].mean())] for s in ms})
    out["pregunta2"] = p2
    print("RES_INICIO"); print(json.dumps(out, indent=1)); print("RES_FIN")

main()
'''


def main():
    src = MAPA.read_text(encoding="utf-8")
    head = src[:src.index("def z_diario")]
    head = re.sub(r"\A(#.*\n)+", "", head)
    with costos.estimados_permitidos(PRE):
        rt = {s: {"base": round(costos.friccion_rt_puntos(s), 8), "adverso": round(costos.friccion_rt_puntos(s, "adverso"), 8)} for s in MERCADOS}
    sys.stdout.write("# EdgeLab VOLUMEN-REVERSION (pre-registro docs/research/volumen_reversion_20261211/PREREGISTRO.md). Solo meses DESC.\n"
                     "# Generado por tools/kaggle_volumen_reversion_20261211.py; no editar a mano.\n"
                     + head + f"COSTO_RT = {rt!r}   # edgelab/costos.py, fricción ida y vuelta en puntos (spreads estimados, K33)\n" + CUERPO)


if __name__ == "__main__":
    main()
