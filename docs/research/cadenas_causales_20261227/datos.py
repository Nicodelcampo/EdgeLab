"""K68: no toca precios de futuros. Arma SERIES.csv.gz (una fila por día, valores conocidos al cierre de ese día) desde archivos públicos ya bajados en la carpeta argv[1]."""
import glob, re, sys, zipfile
import numpy as np, pandas as pd
D, SAL = sys.argv[1], sys.argv[2]; FIN = "2026-10-01"
PAL = {"NQ": dict(TQQQ=3, QLD=2, SQQQ=-3, QID=-2, PSQ=-1), "ES": dict(UPRO=3, SSO=2, SPXU=-3, SDS=-2, SH=-1), "RTY": dict(URTY=3, UWM=2, SRTY=-3, TWM=-2, RWM=-1), "YM": dict(UDOW=3, DDM=2, SDOW=-3, DXD=-2, DOG=-1)}
VOL = dict(UVXY=1.5, VIXY=1, VIXM=1, SVXY=-.5)
h = pd.read_csv(D + "/hn.csv", usecols=["Date", "Ticker", "NAV", "Prior NAV", "NAV Change (%)", "Shares Outstanding (000)", "Assets Under Management"]); h.columns = ["d", "t", "nav", "nav0", "r", "so", "aum"]
h["d"] = pd.to_datetime(h.d); h = h[h.d < FIN].drop_duplicates(["d", "t"]).sort_values(["t", "d"]); p = lambda c: h.pivot(index="d", columns="t", values=c)
R, SO, AUM = p("r").astype(float) / 100, p("so").astype(float), p("aum").astype(float); A0 = AUM.shift(1); out = {}
flujo = AUM - A0 * (1 + R); flujo = flujo.where(flujo.abs() < .5 * A0)                              # lo que entró o salió, en dólares; un salto mayor es un desdoblamiento o un dato malo
for s, w in PAL.items():
    x = pd.Series(w); T = list(w); base = R[T[1]] / 2                                                # movimiento del índice, del fondo doble
    out[f"obligado_{s}"] = (A0[T] * (x * x - x)).sum(axis=1) * base; out[f"tamano_{s}"] = (A0[T] * (x * x - x)).sum(axis=1)
    out[f"publico_{s}"] = (flujo[T] * x).sum(axis=1, min_count=3) / (A0[T] * x.abs()).sum(axis=1)
v = pd.Series(VOL); out["proteccion"] = (flujo[list(VOL)] * v).sum(axis=1, min_count=2) / (A0[list(VOL)] * v.abs()).sum(axis=1)
def estado(t):
    z = zipfile.ZipFile(f"{D}/{t}.xlsx"); g = lambda n: z.read(n).decode()
    ss = [re.sub("<[^>]+>", "", x) for x in re.findall(r"<si>(.*?)</si>", g("xl/sharedStrings.xml"), re.S)]; f = []
    for fila in re.findall(r"<row .*?</row>", g("xl/worksheets/sheet1.xml"), re.S):
        c = [(ss[int(val)] if 't="s"' in a else val) for a, val in re.findall(r"<c ([^>]*)>.*?<v>(.*?)</v>", fila, re.S)]
        if len(c) >= 4 and re.match(r"\d\d-\w{3}-\d{4}", c[0]): f.append(c[:4])
    q = pd.DataFrame(f, columns=["d", "nav", "so", "aum"]); q["d"] = pd.to_datetime(q.d, format="%d-%b-%Y"); q = q[q.d < FIN].set_index("d").sort_index().apply(pd.to_numeric, errors="coerce"); return q
for t in ("spy", "dia", "mdy", "xlk"):
    q = estado(t); g = q.so.pct_change(); out["contado_" + t] = g.where(g.abs() < .15)
S = pd.DataFrame(out)
C = []
for a in sorted(glob.glob(D + "/vx/*.csv")):
    q = pd.read_csv(a, skiprows=lambda i: False, on_bad_lines="skip"); q["v"] = a[-14:-4]; C.append(q[["Trade Date", "v", "Settle", "Total Volume", "Open Interest"]])
C = pd.concat(C); C.columns = ["d", "v", "s", "vol", "oi"]; C["d"], C["v"] = pd.to_datetime(C.d, errors="coerce"), pd.to_datetime(C.v); C = C[(C.d < FIN) & (C.s > 0) & (C.v > C.d)].sort_values(["d", "v"]); C["k"] = C.groupby("d").cumcount()
u = C[C.k == 0].set_index("d"); w = C[C.k == 1].set_index("d"); dias = (u.v - u.index.to_series()).dt.days; vx = u.s * (dias / 30).clip(upper=1) + w.s * (1 - dias / 30).clip(lower=0)
vix = pd.read_csv(sys.argv[3]); vix = pd.Series(vix.CLOSE.to_numpy(), pd.to_datetime(vix.DATE)); vix = vix[vix.index < FIN]
S["seguro"] = vx / vix - 1; S["vx_abierto"] = C[C.k < 3].groupby("d").oi.sum()
F = [pd.read_csv(a, header=None, names=["f", "t", "c", "n"]).assign(d=a[-8:]) for a in sorted(glob.glob(D + "/fin/20*")) if __import__("os").path.getsize(a)]
if F:
    F = pd.concat(F); F["d"] = pd.to_datetime(F.d); K = F.pivot_table(index="d", columns="t", values="c") / F.pivot_table(index="d", columns="t", values="n")
    for t in ("SPY", "QQQ", "IWM", "DIA", "TQQQ", "SQQQ", "TOTAL"): S["corto_" + t.lower()] = K[t]
    S["corto_gigantes"] = K[["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AVGO"]].mean(axis=1)
S = S[S.index >= "2006-06-20"]; S.round(6).to_csv(SAL, index_label="fecha"); print(S.describe().T[["count", "mean", "std", "min", "max"]].to_string())
