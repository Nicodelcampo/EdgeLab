# Compara el resumen de Mini-Builder y SQX con el del PR 210 y aplica la regla pre-registrada.
# Uso: python tools/banco_generadores_comparar.py --resumen <resumen.csv>  |  <banco_gen_*.csv ...>
import sys, glob, pandas as pd, numpy as np
sys.path.insert(0, ".")
base = pd.read_csv("docs/research/banco_plantado_20261211/resumen_banco.csv")
if sys.argv[1] == "--resumen":
    nuevo = pd.read_csv(sys.argv[2])
    nuevo = nuevo[[c for c in base.columns if c in nuevo.columns]]
else:
    from edgelab.discovery import banco_plantado as BP  # solo hace falta para resumir CSV crudos
    D = pd.concat([pd.read_csv(f) for f in sys.argv[1:]], ignore_index=True)
    nuevo = BP.resumir(D)
todo = pd.concat([base, nuevo], ignore_index=True)
todo.to_csv("docs/research/banco_generadores_20261211/resumen_banco_generadores.csv", index=False)
prom = todo.groupby(["mundo", "protocolo", "efecto"]).agg(fams=("familia", "nunique"), potencia=("potencia", "mean"),
        p_algun_falso=("p_algun_falso", "mean"), desc_medias=("desc_medias", "mean")).reset_index()
prom.to_csv("docs/research/banco_generadores_20261211/resumen_promedio_generadores.csv", index=False)
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 500)
piv = prom[prom.mundo == "realista"].pivot(index="protocolo", columns="efecto", values="potencia").round(3)
print("POTENCIA realista (prom 4 familias)\n", piv)
print("\nP(algun falso) neto_cero / realista efecto 0\n", prom[prom.efecto == 0].pivot(index="protocolo", columns="mundo", values="p_algun_falso").round(3))
print("\nDesc medias efecto 0\n", prom[prom.efecto == 0].pivot(index="protocolo", columns="mundo", values="desc_medias").round(3))
pf = prom[(prom.mundo == "neto_cero") & (prom.efecto == 0)].set_index("protocolo").p_algun_falso
pw = prom[(prom.mundo == "realista") & (prom.efecto == 0.10)].set_index("protocolo").potencia
for pi in (0.01, 0.05, 0.2):
    fdr = (pf * (1 - pi)) / (pf * (1 - pi) + pw * pi)
    print(f"FDR pi={pi}:", fdr.round(3).to_dict())
fam = todo[(todo.mundo == "realista") & (todo.efecto == 0.10)].pivot(index="protocolo", columns="familia", values="potencia").round(2)
print("\nPotencia 0.10R por familia\n", fam)
print("\nRegla: pot>=0.16 y falso<=0.05:", {p: bool(pw.get(p, 0) >= 0.16 and pf.get(p, 1) <= 0.05) for p in pw.index})
