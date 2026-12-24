"""Dos pistas con razón económica: (A) el día después de un choque de riesgo, el refugio (yen, bonos) devuelve; (B) comprar índices con la macro débil (voto de crédito, dólar, materias primas y cíclicos)."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from paso2_grilla import *
F = []; add = lambda *a: (lambda r: F.append(r) if r else None)(medir(*a))
Z["RIESGO"] = Z[["SPY", "HYGIEF", "CICLICO", "EEMSPY"]].mean(axis=1); Z["RIESGO"] /= Z.RIESGO.std()
ZZ = {c: np.nan_to_num(MA.a_sesion(Z[c], SES)) for c in Z}
for c in ("SPY", "HYGIEF", "CICLICO", "RIESGO"):
    for u in (1.0, 1.25, 1.5, 1.75, 2.0):
        for caras in ("AMBAS", "SUBE", "BAJA"):
            x = ZZ[c]; s = np.where(abs(x) >= u, np.sign(x), 0.0); s = s if caras == "AMBAS" else np.where(s > 0, 1.0, 0) if caras == "SUBE" else np.where(s < 0, -1.0, 0)
            for w in W[:4] + [("NOCHE", 0.0)]:
                for g, S in (("YEN", ["6J"]), ("BONOS", ["ZN", "ZB"]), ("REFUGIO", ["6J", "ZN", "ZB"]), ("ORO", ["GC"])): add(f"A_{g}_{caras}_{u}|{c}", s, *w, S)
P2 = {}
usd = np.exp(-(np.log(P[["EURUSD", "GBPUSD", "AUDUSD", "JPYUSD"]]).mean(axis=1))); cic = np.exp(np.log(P[["XLY", "XLK", "XLI"]]).mean(axis=1) - np.log(P[["XLP", "XLU", "XLV"]]).mean(axis=1))
for L in (10, 15, 21, 30, 42):
    comp = dict(cred=MA.mom(P.HYG / P.IEF, T, L), usd=-MA.mom(usd, T, L), dbc=MA.mom(P.DBC, T, L), cic=MA.mom(cic, T, L)); C4 = pd.DataFrame(comp)
    v = np.sign(C4).sum(axis=1).where(C4.notna().all(axis=1))
    for th in (-1, -2, -4): P2[f"V4<={th}_{L}"] = v <= th
    for k in comp: P2[f"V3sin_{k}<=-1_{L}"] = np.sign(C4.drop(columns=k)).sum(axis=1).where(C4.notna().all(axis=1)) <= -1
    sp = MA.mom(P.SPY, T, L); P2[f"V4<=-2&SPY-_{L}"] = (v <= -2) & (sp < 0); P2[f"V4<=-2&SPY+_{L}"] = (v <= -2) & (sp > 0); P2[f"V4>=0&SPY-_{L}"] = (v >= 0) & (sp < 0)
noibs = np.where(ibs == 1, 0.0, 1.0)
for k, b in P2.items():
    a = np.nan_to_num(MA.a_sesion(b.astype(float), SES))
    for w in W[:4]: add(f"B_{k}", a, *w, IDX)
    add(f"B_{k}_SIN_IBS", a[:, None] * noibs, "NOCHE_DIA", 1.5, IDX)
G = pd.DataFrame(F); G["q"] = bh_fdr(G.p.tolist(), 0.10)[1]; G.to_csv(AQ / "grilla_dos_pistas.csv", index=False); pd.set_option("display.width", 230)
print(len(G), G.q.min()); A = G[G.id.str.startswith("A_")]; A = A.assign(g=A.id.str.extract(r"A_([A-Z]+_[A-Z]+)")[0], c=A.id.str.split("|").str[1])
print(A.groupby(["g", "ventana", "stop"]).agg(n=("neto", "size"), bruto=("bruto", "median"), neto=("neto", "median"), pos=("neto", lambda x: (x > 0).mean()), sh=("sharpe", "median"), sh22=("sh22", "median"), mx=("sharpe", "max")).round(3).to_string())
print(A.sort_values("p").head(20).to_string()); B = G[G.id.str.startswith("B_")]; print(B[(B.stop == 0) & (B.ventana == "NOCHE_DIA") | B.id.str.endswith("IBS")].to_string())
