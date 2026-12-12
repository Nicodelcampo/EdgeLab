"""Lee el log de Kaggle (JSON de list_notebook_session_output guardado en archivo) y reconstruye las tablas BP.resumir por familia."""
import json, re, sys, pandas as pd
log = json.loads(json.load(open(sys.argv[1]))["log"]) if sys.argv[1].endswith(".json") else None
txt = "".join(e["data"] for e in log if e["stream_name"] == "stdout")
open("docs/research/banco_generadores_20261211/log_generadores.txt", "w").write(txt)
filas = []
for line in txt.splitlines():
    m = re.match(r"\s*\d+\s+(edgelab\.research\.\S+|\S+)\s+(realista|neto_cero)\s+(\S+)\s+([\d.]+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(\S+)\s*$", line)
    if m:
        f, mu, p, ef, reps, pot, paf, dm, fdr = m.groups()
        filas.append(dict(familia=f.split(".")[-1], mundo=mu, protocolo=p, efecto=float(ef), reps=int(reps), potencia=float(pot),
                          p_algun_falso=float(paf), desc_medias=float(dm), fdr=float(fdr) if fdr != "NaN" else float("nan")))
D = pd.DataFrame(filas).drop_duplicates(["familia", "mundo", "protocolo", "efecto"])
D.to_csv("docs/research/banco_generadores_20261211/resumen_generadores_parse.csv", index=False)
print(D.groupby("familia").size())
