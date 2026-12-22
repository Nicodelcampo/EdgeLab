"""Pares de índices según tasas/crédito, y futuros no-equity con señal macro cruzada. Sin stop en pares (dos patas, dos costos)."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from paso2_grilla import *
F = []; add = lambda *a: (lambda r: F.append(r) if r else None)(medir(*a))
EE = {c: np.sign(np.nan_to_num(MA.a_sesion(E[c], SES))) for c in E}; ZZ = {c: np.nan_to_num(MA.a_sesion(Z[c], SES)) for c in Z}; u = np.ones(len(SES))
for a, b in (("NQ", "YM"), ("NQ", "RTY"), ("ES", "RTY"), ("ES", "NQ")):
    for w in (("NOCHE_DIA", 0.0), ("DIA", 0.0), ("TARDE", 0.0)):
        for c in ("HYGIEF", "TLT", "USDBAJA", "DBC", "CURVA", "CICLICO", "EMFUERA", "VOTO"):
            for L in (5, 21, 63):
                s = EE[f"{c}_{L}"]; 
                for q in (1, -1): add(f"PAR_{a}-{b}{'+' if q > 0 else '-'}|{c}_{L}", np.stack([q * s, -q * s], 1), *w, [a, b])
        for c in ("TLT", "HYGIEF", "CICLICO", "SPY", "USD"):
            for q in (1, -1): s = q * np.where(abs(ZZ[c]) >= 1, np.sign(ZZ[c]), 0); add(f"PARCHOQUE_{a}-{b}{'+' if q > 0 else '-'}|{c}", np.stack([s, -s], 1), *w, [a, b])
NE = {"BONOS": ["ZN", "ZB"], "ORO": ["GC"], "CRUDO": ["CL"], "EURO": ["6E"], "YEN": ["6J"], "COBRE": ["HG"]}
for g, S in NE.items():
    for w in (("NOCHE_DIA", 1.5), ("DIA", 1.5), ("MANANA", 0.0)):
        for c in ZZ:
            for um in (1.0, 1.75):
                for q in (1, -1): add(f"CLASE_{g}{'+' if q > 0 else '-'}{um}|{c}", q * np.where(abs(ZZ[c]) >= um, np.sign(ZZ[c]), 0), *w, S)
        for c in ("HYGIEF", "TLT", "USDBAJA", "DBC", "GLD", "SPY", "VOTO"):
            for L in (5, 21):
                for q in (1, -1): add(f"CLASELADO_{g}{'+' if q > 0 else '-'}|{c}_{L}", q * EE[f"{c}_{L}"], *w, S)
G = pd.DataFrame(F); G["q"] = bh_fdr(G.p.tolist(), 0.10)[1]; G["fam"] = G.id.str.split("|").str[0].str.split("_").str[0]; G["g"] = G.id.str.split("|").str[0].str.rstrip("+-0123456789.").str.split("_").str[1]; G.to_csv(AQ / "grilla_pares_clases.csv", index=False)
pd.set_option("display.width", 230); print(len(G), (G.p < .05).sum(), G.q.min()); print(G.sort_values("p").head(22).drop(columns=["fam", "g"]).to_string())
print(G.groupby(["fam", "g"]).agg(n=("neto", "size"), bruto=("bruto", "median"), pos=("neto", lambda x: (x > 0).mean()), sh=("sharpe", "median"), mx=("sharpe", "max"), plac=("p_plac", lambda x: (x < .05).mean())).round(3).to_string())
g = pd.read_csv(AQ / "grilla_indices.csv"); g = g[~g.id.str.startswith(("IBS", "BASE"))]; print(g.sort_values("p").head(25).drop(columns="fam").to_string()); print(g[g.fam == "LARGO_SI-"].groupby(g.id.str.split("|").str[1]).sharpe.agg(["median", "max"]).sort_values("median").tail(14))
