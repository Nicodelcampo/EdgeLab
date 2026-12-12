#!/usr/bin/env python3
"""Arma el script de Kaggle de SUBASTAS-TESORO (pre-registro docs/research/subastas_tesoro_20261211/PREREGISTRO.md).

    python tools/kaggle_subastas_tesoro_20261211.py > /tmp/subastas_kaggle.py

Lee sólo meses DESC de A5 de ZN y ZB (el filtro y el lector son los del mapa de potencia, script_kaggle_enviado.py), con el calendario
de subastas incrustado. Imprime el resultado entre RES_INICIO y RES_FIN.
K68: excluye — descarta el retorno de toda sesión con empalme sospechoso que detecta `roll_nt8` (`sesiones_con_roll` del mapa de potencia, criterio de PR 205): ningún salto de roll entra en un retorno.
"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPA = ROOT / "docs/research/generador_ronda2_20261211/script_kaggle_enviado.py"
SHA_KAGGLE = "6085e7bd2425b11caf811244765edea5e6efe1e85419bb00b9cd1888fbab8af9"   # texto CRLF que imprimió el notebook del calendario
CAL = ROOT / "docs/research/subastas_tesoro_20261211/subastas_tesoro.csv"

def _codificar(fechas):
    """Fechas como saltos en días desde 2007-01-01, un carácter por salto (chr(40 + salto)): el texto del notebook queda corto."""
    import datetime as dt
    d0 = dt.date(2007, 1, 1); prev = 0; out = []
    for f in fechas:
        n = (dt.date(f // 10000, f // 100 % 100, f % 100) - d0).days; g = n - prev; assert 0 < g < 80; out.append(chr(40 + g)); prev = n
    return "".join(out)


CUERPO = r'''
SUBASTAS = sorted(set(_SUB))
A = np.array([np.datetime64(f"{s//10000:04d}-{s//100%100:02d}-{s%100:02d}") for s in SUBASTAS], dtype="datetime64[D]")
# costo por pata, en puntos de precio (1 punto = 1000 USD): medio tick + 2,5 USD de comisión (base); 1,5 ticks + 2,5 USD (adverso)
TICK = {"ZN": 1 / 64, "ZB": 1 / 32}
COM = 2.5 / 1000

def d64(f): return np.datetime64(f"{f//10000:04d}-{f//100%100:02d}-{f%100:02d}")

def posiciones(fechas, A, desplazo=0):
    """V1: -1 si hay subasta en [d, d+4] hábiles y ninguna en [d-4, d-1]; +1 al revés; 0 si ambas o ninguna.
    V2: -1 si hay subasta en [d, d+2] y ninguna en [d-3, d-1]; 0 si no. desplazo mueve el calendario (placebo de momento)."""
    Ax = np.busday_offset(A, desplazo, roll="forward") if desplazo else A
    v1, v2 = [], []
    for f in fechas:
        d = d64(int(f)); ad = np.busday_count(d, Ax); da = np.busday_count(Ax, d)
        pre = ((ad >= 0) & (ad <= 4)).any(); post = ((da >= 1) & (da <= 4)).any()
        v1.append(-1 if pre and not post else (1 if post and not pre else 0))
        v2.append(-1 if (((ad >= 0) & (ad <= 2)).any() and not ((da >= 1) & (da <= 3)).any()) else 0)
    return np.array(v1, float), np.array(v2, float)

def neto(pos, r, vol, precio, s, esc):
    """Pago diario en desvíos (r/vol20 previa) menos costo al cambiar de posición, también en desvíos."""
    t = TICK[s] * (0.5 if esc == "base" else 1.5) + COM
    cambio = np.abs(np.diff(np.r_[0.0, pos]))
    return pos * r / vol - cambio * (t / precio) / vol

def boot_p(m, reps=10000, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m)
    b = rng.choice(m - m.mean(), size=(reps, n)).mean(1)
    return float((b >= m.mean()).mean())

def bh(ps, q=0.10):
    o = np.argsort(ps); k = len(ps); ok = np.zeros(k, bool); mx = -1
    for i, j in enumerate(o):
        if ps[j] <= q * (i + 1) / k: mx = i
    ok[o[:mx + 1]] = True if mx >= 0 else False
    return ok.tolist()

def main():
    desc = sesiones_desc(); prev = siguiente_desc(desc)
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True)
    base = os.path.dirname(arch[0])
    filas = {}
    for s in ("ZN", "ZB"):
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        f = fecha_operativa(M.index); c = pd.Series(M["c"].to_numpy(), index=f).groupby(level=0).last()
        roll = sesiones_con_roll(M, s); r = {}
        for b, v in c.items():
            a = prev.get(b)
            if a is None or a not in c.index or b in roll: continue
            r[b] = v / c[a] - 1.0
        r = pd.Series(r).sort_index(); vol = r.rolling(20, min_periods=15).std().shift(1)
        ok = vol.notna(); filas[s] = (r[ok], vol[ok], c.reindex(r[ok].index))
    dias = sorted(set(filas["ZN"][0].index) & set(filas["ZB"][0].index))
    mes = np.array([d // 100 for d in dias])
    out = dict(dias=len(dias), meses=int(len(set(mes))), primera=int(dias[0]), ultima=int(dias[-1]), subastas=len(SUBASTAS))
    def serie(desplazo, esc, signo=None):
        res = {}
        p1, p2 = posiciones(dias, A, desplazo)
        for nom, p in (("V1", p1), ("V2", p2)):
            ys = []
            for s in ("ZN", "ZB"):
                r, vol, pr = (x.loc[dias].to_numpy() for x in filas[s])
                ys.append(neto(p if signo is None else p * signo, r, vol, pr, s, esc))
            y = np.mean(ys, 0); res[nom] = (y, p, ys)
        return res
    base_ = serie(0, "base"); adv = serie(0, "adverso")
    p1 = {}
    for nom in ("V1", "V2"):
        y, p, ys = base_[nom]
        m = pd.Series(y).groupby(mes).sum()
        p1[nom] = dict(media_dia=float(y[p != 0].mean()), dias_con_pos_mes=float((p != 0).sum() / len(m)),
                       cambios_mes=float((np.abs(np.diff(p)) > 0).sum() / len(m)), r_mes=float(m.mean()), sd_mes=float(m.std(ddof=1)),
                       t=float(m.mean() / (m.std(ddof=1) / sqrt(len(m)))), p_boot=boot_p(m.to_numpy()),
                       meses_pos=float((m > 0).mean()), r_mes_adverso=float(pd.Series(adv[nom][0]).groupby(mes).sum().mean()),
                       por_mercado={s: float(pd.Series(yy).groupby(mes).sum().mean()) for s, yy in zip(("ZN", "ZB"), ys)},
                       mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * m.std(ddof=1) / sqrt(len(m))))
    q = bh([p1["V1"]["p_boot"], p1["V2"]["p_boot"]])
    for nom, g in zip(("V1", "V2"), q): p1[nom]["pasa_bh_q010"] = bool(g)
    out["pregunta1"] = p1
    # Pregunta 2 (no mata): momento (calendario corrido ±10 hábiles, mismo lado), dirección (signo al azar por tramo de posición),
    # exposición equivalente (corto siempre, escalado a la misma fracción de días con posición; bruto, sin costo)
    p2 = {}
    for nom in ("V1", "V2"):
        y, p, ys = base_[nom]
        mom = {str(k): float(pd.Series(serie(k, "base")[nom][0]).groupby(mes).sum().mean()) for k in (-10, 10)}
        rng = np.random.default_rng(SEMILLA); sims = []
        for _ in range(500):
            tramo = np.cumsum(np.r_[1, (np.diff(p) != 0).astype(int)])           # signo al azar por tramo de posición, no por día
            sg = rng.choice([-1.0, 1.0], size=tramo.max() + 1)[tramo]
            ys2 = [neto(p * sg, filas[s][0].loc[dias].to_numpy(), filas[s][1].loc[dias].to_numpy(), filas[s][2].loc[dias].to_numpy(), s, "base") for s in ("ZN", "ZB")]
            sims.append(pd.Series(np.mean(ys2, 0)).groupby(mes).sum().mean())
        frac = float((p != 0).mean()); corto = np.mean([-(filas[s][0].loc[dias] / filas[s][1].loc[dias]).to_numpy() for s in ("ZN", "ZB")], 0)
        fm = np.zeros(len(dias), bool)                                          # últimos 3 hábiles del mes (fin de mes de Tesoros)
        for i, d in enumerate(dias):
            dd = d64(int(d)); fin = np.datetime64(f"{int(d)//10000:04d}-{int(d)//100%100:02d}") + np.timedelta64(1, "M")
            fm[i] = np.busday_count(dd, fin.astype("datetime64[D]")) <= 3
        y_sin_fm = np.where(fm, 0.0, y)
        p2[nom] = dict(sin_fin_de_mes_r_mes=float(pd.Series(y_sin_fm).groupby(mes).sum().mean()), momento_desplazado=mom, direccion_azar_media=float(np.mean(sims)), direccion_azar_p=float((np.array(sims) >= p1[nom]["r_mes"]).mean()),
                       corto_siempre_misma_fraccion_r_mes=float(pd.Series(corto * frac).groupby(mes).sum().mean()))
    out["pregunta2"] = p2
    # descriptivo: curva promedio de r/vol alrededor de cada subasta (−6..+6 hábiles), sólo subastas con los 13 días en DESC
    curva = {}
    idx = {int(d): i for i, d in enumerate(dias)}
    for s in ("ZN", "ZB"):
        z = (filas[s][0] / filas[s][1]).loc[dias].to_numpy(); acum = []
        for a in A:
            ks = [int(str(np.busday_offset(a, k, roll="forward")).replace("-", "")) for k in range(-6, 7)]
            if all(k in idx for k in ks): acum.append([z[idx[k]] for k in ks])
        curva[s] = dict(n=len(acum), media=[float(x) for x in np.mean(acum, 0)] if acum else [])
    out["curva_evento"] = curva
    print("RES_INICIO"); print(json.dumps(out, indent=1)); print("RES_FIN")

main()
'''


def main():
    src = MAPA.read_text(encoding="utf-8")
    head = src[:src.index("def z_diario")]
    head = re.sub(r"\A(#.*\n)+", "", head)
    sub = sorted({int(r["auction_date"].replace("-", "")) for r in csv.DictReader(CAL.open(encoding="utf-8"))
                  if r["inflation_index_security"] != "Yes" and r["floating_rate"] != "Yes"})
    dec = ('import csv, hashlib, io, urllib.request\n'
           'def _calendario():\n'
           '    """Baja el calendario de la API pública del Tesoro y exige el mismo texto que el commiteado (hasta 2026-10-22)."""\n'
           '    B = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"\n'
           '    F = "auction_date,issue_date,security_type,security_term,reopening,inflation_index_security,floating_rate,cusip,offering_amt"\n'
           '    rows = []; p = 1\n'
           '    while True:\n'
           '        u = f"{B}?fields={F}&filter=auction_date:gte:2007-01-01,security_type:in:(Note,Bond)&sort=auction_date&page%5Bsize%5D=1000&page%5Bnumber%5D={p}"\n'
           '        d = json.load(urllib.request.urlopen(u, timeout=60)); rows += d["data"]\n'
           '        if p >= d["meta"]["total-pages"]: break\n'
           '        p += 1\n'
           '    rows = [r for r in rows if r["auction_date"] <= "2026-10-22"]\n'
           '    out = io.StringIO(); w = csv.writer(out); w.writerow(F.split(","))\n'
           '    for r in rows: w.writerow([r.get(k) for k in F.split(",")])\n'
           f'    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "{SHA_KAGGLE}", "el calendario cambio"\n'
           '    return sorted({int(r["auction_date"].replace("-", "")) for r in rows if r["inflation_index_security"] != "Yes" and r["floating_rate"] != "Yes"})\n')
    head = head + dec
    sys.stdout.write("# EdgeLab SUBASTAS-TESORO (pre-registro docs/research/subastas_tesoro_20261211/PREREGISTRO.md). Solo meses DESC.\n"
                     "# Generado por tools/kaggle_subastas_tesoro_20261211.py; no editar a mano.\n"
                     + head + "_SUB = _calendario()\n" + CUERPO)


if __name__ == "__main__":
    main()
