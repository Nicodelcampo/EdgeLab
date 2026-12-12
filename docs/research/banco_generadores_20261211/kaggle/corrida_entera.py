# EdgeLab — Mini-Builder y SQX sobre el banco de señales plantadas (pre-registro:
# docs/research/BANCO_GENERADORES_PREREGISTRO_20261211.md). Sólo DESC de A5; ningún dataset sellado.
import os, subprocess, sys, time
RAMA = "claude/banco-generadores-20261211"
COMMIT = "756fb0d14ea2e77a70d371410b8b316de2cae90a"
W = "/kaggle/working"; R = "/kaggle/tmp/edgelab"
os.makedirs("/kaggle/tmp", exist_ok=True)
subprocess.run(["git", "clone", "-q", "--depth", "5", "--branch", RAMA, "https://github.com/Nicodelcampo/EdgeLab", R], check=True)
head = subprocess.run(["git", "-C", R, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
print("HEAD", head, "esperado", COMMIT, flush=True)
subprocess.run(["git", "-C", R, "checkout", "-q", COMMIT], check=True)
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONWARNINGS="ignore")
fams = ["reversion_extremos_mc", "orb_v2_multiclase", "externas_estructurales_a5", "orb_v3_mecanica"]
procs = {}
for f in fams:
    log = open(f"{W}/log_{f}.txt", "w")
    procs[f] = subprocess.Popen([sys.executable, "tools/banco_generadores.py", f"edgelab.research.{f}", "--salida", f"{W}/banco_gen_{f}.csv"],
                                cwd=R, env=env, stdout=log, stderr=subprocess.STDOUT)
t0 = time.time()
while any(p.poll() is None for p in procs.values()):
    time.sleep(60)
    print(round(time.time() - t0), {f: p.poll() for f, p in procs.items()}, flush=True)
for f in fams:
    print("=====", f, procs[f].returncode); print(open(f"{W}/log_{f}.txt").read()[-4000:], flush=True)
ok = [f"{W}/banco_gen_{f}.csv" for f in fams if os.path.exists(f"{W}/banco_gen_{f}.csv")]
if ok:
    r = subprocess.run([sys.executable, "tools/banco_generadores.py", *ok, "--resumir"], cwd=R, env=env, capture_output=True, text=True)
    open(f"{W}/resumen_generadores.txt", "w").write(r.stdout + r.stderr); print(r.stdout[-6000:], r.stderr[-2000:])
