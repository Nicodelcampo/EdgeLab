import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path[:0]=['.','tools','tools/kaggle_mini_builder']
from tools.kaggle_mini_builder import run_motor_mini_builder as R
from tools.kaggle_mini_builder.loader_datos import cargar_desde_m1nt8
s=sys.argv[1]; out={}
F={v:json.load(open(f'docs/research/{d}/MOTOR_MINI_BUILDER_{s}.json'))['real']['firmas'] for v,d in (('v2','motor_mini_builder_20261204/v2'),('k68','motor_mini_builder_k68_20261209'))}
for aj in ('ninguno','suma'):
    rep,fric=cargar_desde_m1nt8(s,freq='1h',bloque_a5='REP',entrada='data/m1nt8',ajuste_roll=aj)
    atr=rep.atr(20)
    for v,f in F.items():
        e=R._evaluar_firmas_en_rep(rep,atr,f,fric); out[f'{v}_firmas|rep_{aj}']=(round(e['mediana_R_op'],4),e['n_trades_tot'])
print(s,json.dumps(out))
