# EdgeLab: Mini-Builder y SQX sobre el banco plantado, familia externas_estructurales_a5 repartida en 4 procesos (mismas semillas que la corrida entera).
# Pre-registro: docs/research/BANCO_GENERADORES_PREREGISTRO_20261211.md. Solo DESC de A5; ningun dataset sellado.
import os, subprocess, sys, time
import pandas as pd
R = "/kaggle/tmp/edgelab"; W = "/kaggle/working"; FAM = "externas_estructurales_a5"
os.makedirs("/kaggle/tmp", exist_ok=True)
subprocess.run(["git", "clone", "-q", "--depth", "5", "--branch", "claude/banco-generadores-20261211", "https://github.com/Nicodelcampo/EdgeLab", R], check=True)
subprocess.run(["git", "-C", R, "checkout", "-q", "303caa2a8d691840e855540523dc05098ecd616d"], check=True)
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONWARNINGS="ignore")
grupos = ["0", "1", "2,3,4", "5,6,7"]
ps = [subprocess.Popen([sys.executable, "tools/banco_generadores.py", f"edgelab.research.{FAM}", "--salida", f"{W}/gen_{FAM}_{i}.csv", "--tramos", g],
                       cwd=R, env=env, stdout=open(f"{W}/log_{i}.txt", "w"), stderr=subprocess.STDOUT) for i, g in enumerate(grupos)]
t0 = time.time()
while any(p.poll() is None for p in ps):
    time.sleep(60); print(round(time.time() - t0), [p.poll() for p in ps], flush=True)
for i in range(4):
    print("== tramo", grupos[i], ps[i].returncode, open(f"{W}/log_{i}.txt").read()[-1500:], flush=True)
fs = [f"{W}/gen_{FAM}_{i}.csv" for i in range(4) if os.path.exists(f"{W}/gen_{FAM}_{i}.csv")]
D = pd.concat([pd.read_csv(f) for f in fs]); D.to_csv(f"{W}/banco_gen_{FAM}.csv", index=False)
r = subprocess.run([sys.executable, "tools/banco_generadores.py", f"{W}/banco_gen_{FAM}.csv", "--resumir"], cwd=R, env=env, capture_output=True, text=True)
print("RESUMEN_FINAL"); print(r.stdout, r.stderr[-2000:], flush=True)
