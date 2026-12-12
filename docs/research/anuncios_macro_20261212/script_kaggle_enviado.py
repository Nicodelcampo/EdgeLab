# EdgeLab ANUNCIOS-MACRO (pre-registro docs/research/anuncios_macro_20261212/PREREGISTRO.md). Solo meses DESC.
# Generado por tools/kaggle_anuncios_macro_20261212.py; no editar a mano.
_T=[20060103,20060629,20060904,20060928,20070202,20070329,20070502,20070629,20070801,20070831,20071001,20071030,20071204,20071231,20080201,20080429,20080702,20080731,20080901,20081127,20090303,20090430,20090702,20090731,20090901,20091231,20100302,20100330,20100504,20100528,20100702,20100930,20101101,20110428,20110602,20110830,20120102,20120131,20120301,20120329,20120502,20120731,20121102,20121231,20130304,20130329,20130604,20131030,20131203,20140131,20140501,20140627,20140902,20150226,20150402,20150731,20151102,20151127,20160104,20160128,20160302,20160331,20160502,20160629,20160802,20161028,20170102,20170130,20170403,20170830,20171201,20180131,20180301,20180329,20180601,20180830,20181002,20181030,20181204,20181228,20190204,20190429,20190604,20190731,20191002,20191129,20200101,20200131,20200302,20200330,20200504,20200630,20200803,20201029,20210104,20210128,20210302,20210331,20210503,20210629,20210803,20210930,20211101,20211129,20220104,20220330,20220503,20220728,20221101,20221129,20230302,20230331,20230501,20230530,20230704,20231031,20231201,20240229,20240502,20240530,20240702,20240731,20241002,20241231,20250203,20250430,20250602,20250828,20251104,20251127,20260203,20260330,20260504,20260529,20260701,20260731]
TRAMOS=[_T[i:i+2] for i in range(0,len(_T),2)]
CLASE = {"ES": "Equity_US", "NQ": "Equity_US", "YM": "Equity_US", "RTY": "Equity_US", "EMD": "Equity_US", "ZN": "Rates", "ZB": "Rates", "6E": "FX", "6B": "FX", "GC": "Metals", "SI": "Metals", "HG": "Metals", "CL": "Energy", "NG": "Energy"}
SRC_ROLL = r'''
from __future__ import annotations
import numpy as np
import pandas as pd
TRIMESTRAL = (3, 6, 9, 12)
CALENDARIO = {**{s: (TRIMESTRAL, (4, 18)) for s in ('ES', 'NQ', 'YM', 'RTY', 'EMD', '6E', '6B', '6J', '6A')}, **{s: ((2, 5, 8, 11), (18, 31)) for s in ('ZB', 'ZN', 'ZF', 'ZT')}, 'GC': ((1, 3, 5, 7, 9, 11), (18, 31)), **{s: ((2, 4, 6, 8, 11), (18, 31)) for s in ('SI', 'HG')}, 'CL': (tuple(range(1, 13)), (5, 25)), 'NG': (tuple(range(1, 13)), (18, 31))}
K_MEDIANA = 4.0

def reaperturas(D: pd.DataFrame, pausa_min: int=30) -> pd.DataFrame:
    t = D.index
    dt = np.diff(t.values)
    i = np.flatnonzero(dt >= np.timedelta64(pausa_min, 'm')) + 1
    horas = dt[i - 1] / np.timedelta64(1, 'h')
    salto = D['o'].to_numpy()[i] - D['c'].to_numpy()[i - 1]
    ti = pd.DatetimeIndex(t[i])
    minuto = ti.hour * 60 + ti.minute
    habitual = pd.Series(minuto[horas < 3]).groupby(ti.year[horas < 3]).agg(lambda x: x.mode().iloc[0])
    hab = habitual.reindex(ti.year).ffill().bfill().to_numpy()
    fuera_de_hora = np.abs((minuto - hab + 720) % 1440 - 720) >= 120
    tipo = np.where(horas < 3, 'corta', np.where(fuera_de_hora & (horas >= 4), 'anomala', np.where(horas >= 22, 'larga', 'otra')))
    return pd.DataFrame({'i': i, 'salto': salto, 'horas': horas, 'tipo': tipo}, index=t[i])
'''
import datetime as dt, glob, json, os, sys, types
from math import sqrt
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.dataset as pds, pyarrow.parquet as pq
from scipy import stats

def _modulo(nombre, src):
    m = types.ModuleType(nombre)
    sys.modules[nombre] = m
    exec(compile(src, nombre, 'exec'), m.__dict__)
    return m
for p in ('edgelab', 'edgelab.metasimu'):
    sys.modules.setdefault(p, types.ModuleType(p))
R = _modulo('edgelab.metasimu.roll_nt8', SRC_ROLL)
SEMILLA = 20261211
OUT = os.environ.get('SALIDA', '/kaggle/working')
ENTRADA = os.environ.get('ENTRADA', '/kaggle/input')
REPS = int(os.environ.get('REPS', '1000'))

def sesiones_desc():
    out = set()
    for a, b in TRAMOS:
        d = dt.date(a // 10000, a // 100 % 100, a % 100)
        h = dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= h:
            if d.weekday() < 5:
                out.add(int(d.strftime('%Y%m%d')))
            d += dt.timedelta(days=1)
    return out

def _utc(f, hh):
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hh)
    return d.tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)

def fecha_operativa(idx):
    t = idx + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy()

def leer(path, desc):
    sch = pq.read_schema(path)
    meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = 'datetime' if 'datetime' in sch.names else idx[0] if idx else None
    typ = sch.field(col).type
    campo = pds.field(col)
    expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp('ns')).cast(typ)
        fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp('ns')).cast(typ)
        e = (campo >= ini) & (campo < fin)
        expr = e if expr is None else expr | e
    D = pds.dataset(path, format='parquet').to_table(filter=expr, columns=[c for c in (col, 'open', 'high', 'low', 'close') if c in sch.names]).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None:
        t = t.tz_convert('UTC').tz_localize(None)
    ny = t.astype('datetime64[ns]').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = M[np.isin(fecha_operativa(M.index), np.fromiter(desc, int))].sort_index()
    assert set(np.unique(fecha_operativa(M.index))) <= desc, 'una vela fuera de DESC paso el filtro'
    return M

def sesiones_con_roll(M, s):
    meses, (d0, d1) = R.CALENDARIO[s]
    r = R.reaperturas(M)
    r = r[r['horas'] < 96]
    med = float(np.median(np.abs(r.loc[r['tipo'] == 'larga', 'salto']))) if (r['tipo'] == 'larga').any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v['tipo'] == 'anomala') | (v['tipo'] == 'larga') & (v['salto'].abs() >= R.K_MEDIANA * (med or 1e-12))]
    return set(fecha_operativa(pd.DatetimeIndex(sosp.index)).tolist())

def siguiente_desc(desc):
    orden = sorted(desc)
    prev = {}
    for a, b in zip(orden[:-1], orden[1:]):
        da = dt.date(a // 10000, a // 100 % 100, a % 100)
        db = dt.date(b // 10000, b // 100 % 100, b % 100)
        habiles = sum((1 for k in range(1, (db - da).days) if (da + dt.timedelta(days=k)).weekday() < 5))
        if habiles <= 1 and (db - da).days < 6:
            prev[b] = a
    return prev

COSTO_RT = {'ES': {'base': 0.8877, 'adverso': 1.3877}, 'RTY': {'base': 0.4436, 'adverso': 0.6436}, 'ZN': {'base': 0.049495, 'adverso': 0.080745}, 'ZB': {'base': 0.09651, 'adverso': 0.15901}}   # edgelab/costos.py, fricción ida y vuelta en puntos (ZN y ZB estimados, K33)
DIAS_COD = {'CPI': '00f01901e02102y03q04k05h06a07708108z09q0al0bi0bk0ca0d20dw0et0fl0gf0hc0i50j30jv0kp0lm0lo0mf0n60o50oy0pr0qj0ri0sa0t70tz0ut0vp0vr0wj0xc0y40z10zv10t11l12j13b14515315u15w16o17g18c1961a31aw1bq1cm1dg1e91f61g41g61gs1ho1ii1jf1k71l11ly1n51nq1oh1pb1q81qa1r01rs1sm1tj1ui1va1w31x21xv1ym1zg20f20l21b21z22y23p24i25f26727027x28p29p2aj2b92c22cz2dt2em2fi2gd2h92i32iv2jt2kj2kl2ld2m72mz2nw2oq2pi2qg2r92s62sy2ts2up2vg2w92x22xz2yt2zm30k31c32a33233w34r34t35k36d37738438x39u3ao3bg3ce3d63e43ew3ey3fp3gj3hf3i83j63jz3kt3lp3mj3nb3o93oz3p13pt3qr3rk3sd3ta3u33v13vu3wm3xg3yd3z43z63zy40v41o42i43f44745545z46r47o48i49f4a74b04bs4cq4dj4ec4fa4g34h04hs4im4jj4kb4l44m34mv4no4om4pe4q74r54rx4sw4to4ug4v94w64wz4xx4yp4zj50q529', 'PPI': '00e01g01k02502x03w04o05g06f07308008y09m0ak0bg0bh0bj0c90d10dv0es0fk0gj0hb0ia0j20ju0ku0lj0ll0ln0me0ne0o40ox0pq0qn0rh0s90t60ty0us0vo0vq0wi0xb0y30z00zu10s11k12i13a14415215t15v16n17f18819519z1av1bp1ci1df1e81f51g51gr1hk1ih1jb1k31l01lu1n41nr1od1pa1q41q91qw1ro1sl1tf1uc1v61w21wv1xt1yh1zf20d21021w22q23j24g25a26226z27t28l29k2ah2b82c12cv2ds2el2fe2gc2h52i22iu2jo2kg2kk2lc2m62my2nv2op2ph2qf2r82s52sx2tr2uq2vh2w82x12y02ys2zl30j31b32533134034s34u35l36e37638338y39q3an3be3cf3d73e53ez3f43fq3gi3hg3i93j23jy3ks3lq3mk3nc3ob3p33p83pv3qn3rl3si3tb3u43ux3vv3wl3xk3ye3z73zb40340w41p42m43g44845645y46w47k48o49h4a84b14bt4cr4dk4ed4fb4g24h14ht4in4jm4kd4l54m24mw4np4ol4pf4q84r64ry4sv4tp4uh4va4w84x04xy4yr4zi51m', 'EMPLEO': '00300v01u02m03e04d05405x06w07o08n09f0ae0b60by0cq0dp0eh0f80g80h00hs0ir0jj0ki0la0m20mu0nt0ol0pd0qc0r40s30sv0tn0um0ve0w60wy0xx0yp0zo10g11812712z13r14q15i16h17918118t19s1ak1bj1cb1d31e21e71eu1fm1gl1hd1i51i81j41jw1ko1ln1mx1ne1o61p51px1qp1rh1s91t81tz1us1vr1wj1xi1ya1z920120t21l22k23c24325325v26n27m28e29d2a52ax2bp2co2dg2ef2f72fz2gy2hq2ii2jh2k92l82m02ms2nk2oj2pb2q32r22ru2st2tl2ud2vc2w42ww2xo2yn2zf30e31631y32x33p34h35g36837037z38r39j3ai3ba3c23d13e03es3fk3gc3hb3he3i33iu3ju3km3le3md3n53o43ow3po3qg3rf3s73sz3ty3uq3vp3wh3x93y83z03zs40k41j42b43a44244u45t46l47d48c4944a34av4bn4cf4de4e64ey4fx4gp4ho4ig4j84k74kz4lr4mq4ni4oa4p94q14qt4rs4sr4tj4ub4v34vv4wu4xl4ye4zd51h527', 'AMPLIO': '00100200300600e00t00u00v00z01701m01n01q01s02002e02f02j02l02w03c03d03h03p04504604904b04j04x04y05205405g05w05x06006106906o06p06t06v07307h07k07m07o08008f08g08j08l08u09509609b09d09m09x09y0a70aa0ab0ac0aj0az0b20b40bc0br0bu0bw0c40ci0cj0co0cq0d10dg0dh0di0dm0du0ea0ed0ef0en0f10f20f70fc0fk0g10g40g50g60ge0gi0gl0gs0gt0gx0gz0hb0hq0hr0hv0i40ij0ik0in0ip0j10j90ja0jg0ji0jq0k10k20ke0kf0kg0kh0ko0l30l60l80lh0lv0ly0m00m90mn0mq0mt0my0n60nm0np0nr0o00od0oe0oi0ok0os0p60p90pc0ph0pp0q50q80q90qa0qj0qx0r00r20r40rf0rv0rw0s00sa0so0sr0st0t50td0te0tl0tn0ty0u60u70ui0uj0uk0ul0ut0v70va0vb0vd0vp0vz0w20w30w50wd0wr0wu0wy0x20xa0xp0xq0xt0xv0y30yh0yi0yn0yp0z00za0zd0zh0zm0zu10910c10d10e10j10n11111411711c11k11z12012312512e12r12s12w12y13a13h13i13q13u14214b14c14n14o14p14q14w15b15e15g15i15t16816916d16l17117217517717j17u17x17y18018c18s18t18x19519k19l19o19r1a21ad1ah1ai1ak1av1ba1bb1bg1bi1bq1c31c41c71c91cl1cw1cz1d21d61df1du1dv1dy1e01e81ef1eg1es1et1eu1ex1f51fk1fl1fm1fq1fy1gd1ge1gi1gq1h51h61h91hb1hk1hy1i11i31i51if1iw1ix1j01j21ja1jn1jo1js1ju1k61km1kn1ko1kr1ku1kz1l11lf1lg1lk1lm1lu1m71m81mc1me1n41n71nb1nd1ne1nq1o21o41o51o61oc1ok1on1ox1oy1p11p21p51p91pp1pq1pt1pv1q31qi1ql1qn1qv1r91ra1re1rg1rr1s71s81sc1sk1t01t11t41t61te1tr1ts1tx1tz1ub1uq1us1uw1v41vj1vk1vo1vq1vy1w31wc1wf1wh1wj1wv1xa1xb1xe1xg1xp1y01y11y61y81yg1ys1z21z51z61z71ze1zu1zx1zz20720m20p20r20z21e21h21j21o21w22b22c22d22h22p23523823a23i23v23w24224724f24v24z25125225925n25o25s25u26626g26j26m26q26z27e27f27i27k27t28428528b28d28l28w28x29929a29b29c29k29y2a12a32ac2aq2au2aw2b82bi2bl2bp2bt2c12cg2ch2ck2cm2cv2d92dd2de2dg2dr2e52e62e82ed2em2f02f32f42f52fe2fs2fv2fy2g32g52gc2gq2gr2gu2gw2h52hj2hm2hn2hp2i12if2ig2ih2il2iu2j22je2jf2jg2jh2jo2k22k52k72k92kl2ky2kz2l12ld2ls2lt2lw2ly2m72ml2mo2mq2mz2nd2nh2nj2nn2nw2ob2oc2of2oi2oq2p42p82pa2pm2q12q22q32q82qh2qu2qv2qy2qz2r02r92rn2rq2rs2ru2s62s72sk2sl2sm2sq2sz2t62t72ti2tj2tk2tl2ts2u62u92uc2ug2up2v32v42v82vh2vv2vw2w02w22we2wp2ws2wt2wv2x72xh2xm2xn2xo2xs2y12yf2yg2yj2ym2yx2z82zc2zd2zf2zr30530630b30d30l30y30z31231431g31r31u31x32132b32o32p32t32v33433b33n33o33p33s34h34l34u35835935d35j36036136436636l36t36w36y37037c37r37s37v37x38638j38k38n38p39239c39g39i39m39w3aa3ab3af3ah3ap3b23b33b73b93bm3c03c13c23c63cg3cs3cx3cz3d83df3ds3dt3dw3dx3e63ek3el3eo3eq3ez3fc3fd3fg3fi3fv3g43g53ga3gc3go3h23h33h43h83hi3hv3hw3hz3i13ie3in3io3it3iy3j83jm3jn3jq3js3k13ke3kf3kj3kl3ky3lc3ld3lh3ls3m53m63m93ma3mb3mo3mw3n23n43nh3nn3no3o03o13o23o33ob3oo3op3os3ou3p83pg3ph3pk3pm3pz3q83q93qf3qk3qt3r43r73r83rb3rd3rm3rz3s03s43s63si3sr3ss3sy3t33td3tq3tr3tu3tw3ty3u93uc3ui3uj3uo3uq3v33vb3vh3vi3vm3vw3w93wa3wd3wf3ws3x03x73x93xl3xs3xt3y43y53y63y73yf3ys3yt3yx3yz3zc3zk3zl3zp3zr40440i40j40k40o40x41841b41c41f41h41u42342442942b42n43143243343843h43u43v43y44044e44m44n44t44y45745l45m45p45r45s46046d46e46i46k46x47b47c47g47q47x47y48a48c48o48w48x49249449g49o49p49u49w4a84an4ao4ar4at4b24bf4bg4bj4bl4by4c74c84ce4ci4cs4d64d74da4dd4dp4dy4dz4e34e54eh4ew4ex4ey4f34fb4fp4fq4ft4fv4g84gh4gi4gn4gp4h14hf4hg4hh4hl4hu4i14i24ie4ig4is4j04j14j74jb4jl4jy4jz4k04k44kd4kr4ks4kv4kx4l94lj4lk4lp4lr4m34mi4mj4mm4mo4n14na4nb4ne4ng4nt4o24o34o94od4on4p14p24p64p84pk4pt4pu4py4q04qe4qr4qs4qt4qx4r74rj4ro4rq4s34s54s64sk4so4sx4tb4tc4tf4th4tq4u34u44u74u94ul4uv4uw4v04v24vf4vt4vu4vy4w84wm4wn4wq4ws4x54xe4xf4xj4xl4xz4yc4yd4ye4yi4ys4z54z64za4zc4zo4zx4zy50350551051251m51s51u51w527', 'FOMC': '00l00t02503c04w06107707t08e09q0ax0ca0dg0f00gd0hj0ip0jv0l10md0nk0p40qg0rm0st0ty0v50wh0xo0z810k11r12x14215916l17s19c1ai1bp1cu1e71fk1gx1i31jg1km1lz1n51oi1po1r11s71tk1uq1w31x91ym1zs21522b23o24u26827d28q29w2b92cf2ds2ey2gi2ho2iu2k72ld2mq2nw2p22qm2rs2sy2ub2vo2wu2y02zd30x32433934f35s36y38b39h3au3c03d63ej3fh3ft3g13h23i83jl3ky3mc3nh3on3q03r63sj3tp3v93wf3xl3yr40441h42n43t45d46j47p4924af4bl4cr4dx4fh4gn4ht4j64kj4lp4mv4o84pl4qz4s44ta4un4w04x64yc4zp50v521'}   # edgelab/research/eventos_datos.py, fechas de Nueva York codificadas
HUELLA = '245db5127279d0936b1456ee4fce9a96'   # md5 de las fechas: si el texto pegado en Kaggle se copió mal, el script se detiene

import hashlib
assert hashlib.md5("|".join(k + ":" + DIAS_COD[k] for k in sorted(DIAS_COD)).encode()).hexdigest() == HUELLA, "fechas copiadas con error"
def expandir(x):
    o = dt.date(2008, 1, 1)
    return [int((o + dt.timedelta(days=int(x[i:i + 3], 36))).strftime("%Y%m%d")) for i in range(0, len(x), 3)]
DIAS = {k: expandir(v) for k, v in DIAS_COD.items()}
CANASTA = ("ES", "RTY")
BONOS = ("ZN", "ZB")
FOMC = set(DIAS["FOMC"])
TIPO = {t: set(DIAS[t]) - FOMC for t in ("CPI", "PPI", "EMPLEO")}
EVENTO = set().union(*TIPO.values())
AMPLIO = (set(DIAS["AMPLIO"]) | EVENTO) - FOMC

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


def main():
    desc = sesiones_desc(); prev = siguiente_desc(desc)
    meses_desc = sorted(set(d // 100 for d in desc))
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True); base = os.path.dirname(arch[0])
    mk = {}
    for s in CANASTA + BONOS:
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        f = fecha_operativa(M.index); c = pd.Series(M["c"].to_numpy(), index=f).groupby(level=0).last()
        roll = sesiones_con_roll(M, s); del M
        r = {}; pa_ = {}
        for b, x in c.items():
            a = prev.get(b)
            if a is None or a not in c.index or b in roll or a in roll: continue
            r[b] = x / c[a] - 1.0; pa_[b] = a
        r = pd.Series(r).sort_index(); vol = r.rolling(20, min_periods=15).std().shift(1)
        ok = vol.notna()
        mk[s] = dict(r=r[ok], vol=vol[ok], z=(r / vol)[ok], precio=c.reindex(r.index)[ok], previa=pd.Series(pa_).reindex(r.index)[ok])
    def pos(s, dias, corrimiento=0):
        """1 en la sesión b si la sesión que está `corrimiento` sesiones válidas después de b (negativo: antes) es día de evento."""
        idx = list(mk[s]["z"].index); n = len(idx); p = np.zeros(n)
        for i, b in enumerate(idx):
            j = i + corrimiento
            if 0 <= j < n and idx[j] in dias: p[i] = 1.0
        return pd.Series(p, index=idx)
    def neto(s, p, esc="base"):
        d = mk[s]; t = COSTO_RT[s][esc] / 2.0
        cambio = p.diff().abs().fillna(p.abs())
        cont = pd.Series([d["previa"][b] == a for a, b in zip([None] + list(p.index[:-1]), p.index)], index=p.index)
        cambio = cambio.where(cont, p.abs() + p.shift(1).abs().fillna(0.0))
        return p * d["z"] - cambio * (t / d["precio"]) / d["vol"]
    def canasta(ys):
        return pd.concat([ys[s] for s in CANASTA], axis=1).mean(axis=1, skipna=True).dropna()
    def mensual(y):
        m = y.groupby((y.index // 100).astype(int)).sum()
        return m.reindex(meses_desc).fillna(0.0)          # un mes DESC sin evento vale 0
    def serie(dias, esc="base", corrimiento=0):
        return mensual(canasta({s: neto(s, pos(s, dias, corrimiento), esc) for s in CANASTA}))
    out = dict(mercados={s: dict(dias=int(len(mk[s]["r"])), primera=int(mk[s]["r"].index.min()), ultima=int(mk[s]["r"].index.max()))
                         for s in CANASTA + BONOS}, meses_desc=len(meses_desc))
    m = serie(EVENTO); sh, ic = sharpe_ic90(m.to_numpy()); P = {s: pos(s, EVENTO) for s in CANASTA + BONOS}
    p1 = dict(meses=int(len(m)), r_mes=float(m.mean()), sd_mes=float(m.std(ddof=1)), t=float(m.mean() / (m.std(ddof=1) / sqrt(len(m)))),
              p_boot=boot_p(m.to_numpy()), meses_pos=float((m > 0).mean()), r_mes_adverso=float(serie(EVENTO, "adverso").mean()),
              sharpe_anual=sh, ic90_sharpe=ic, mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * m.std(ddof=1) / sqrt(len(m))),
              eventos_por_mercado={s: int(P[s].sum()) for s in CANASTA}, eventos_mes=float(P["ES"].sum() / len(meses_desc)),
              bruto_por_evento={s: float((P[s] * mk[s]["z"])[P[s] != 0].mean()) for s in CANASTA},
              costo_por_evento_base={s: float((COSTO_RT[s]["base"] / mk[s]["precio"] / mk[s]["vol"]).median()) for s in CANASTA},
              por_mercado={s: float(mensual(neto(s, P[s])).mean()) for s in CANASTA})
    p1["pasa_p005"] = bool(p1["p_boot"] < 0.05 and p1["r_mes"] > 0)
    out["pregunta1"] = p1
    # Pregunta 2 (no mata)
    frac = {s: float(P[s].mean()) for s in CANASTA}
    larga = mensual(canasta({s: frac[s] * mk[s]["z"] for s in CANASTA}))
    rng = np.random.default_rng(SEMILLA); sims = []
    for _ in range(300):
        ys = {}
        for s in CANASTA:
            idx = mk[s]["z"].index; sin = np.array([b not in AMPLIO for b in idx]); pp = np.zeros(len(idx))
            for mes in sorted(set(idx // 100)):
                k = int(P[s][(idx // 100) == mes].sum())
                cand = np.where(((idx // 100) == mes) & sin)[0]
                if k and len(cand): pp[rng.choice(cand, size=min(k, len(cand)), replace=False)] = 1.0
            ys[s] = neto(s, pd.Series(pp, index=idx))
        sims.append(float(mensual(canasta(ys)).mean()))
    p2 = dict(largo_siempre_misma_fraccion_r_mes=float(larga.mean()), fraccion_dias=frac,
              dia_antes_r_mes=float(serie(EVENTO, corrimiento=1).mean()), dia_despues_r_mes=float(serie(EVENTO, corrimiento=-1).mean()),
              dias_al_azar_media=float(np.mean(sims)), dias_al_azar_p=float((np.array(sims) >= p1["r_mes"]).mean()),
              amplio_r_mes=float(serie(AMPLIO).mean()), amplio_eventos_mes=float(pos("ES", AMPLIO).sum() / len(meses_desc)),
              por_tipo={t: dict(r_mes=float(serie(TIPO[t]).mean()),
                                bruto_por_evento=float(np.mean([float((pos(s, TIPO[t]) * mk[s]["z"])[pos(s, TIPO[t]) != 0].mean()) for s in CANASTA])))
                        for t in TIPO},
              bonos_bruto_por_evento={s: float((P[s] * mk[s]["z"])[P[s] != 0].mean()) for s in BONOS},
              bonos_bruto_dias_sin_anuncio={s: float(mk[s]["z"][[b not in AMPLIO for b in mk[s]["z"].index]].mean()) for s in BONOS},
              bonos_costo_por_evento_base={s: float((COSTO_RT[s]["base"] / mk[s]["precio"] / mk[s]["vol"]).median()) for s in BONOS},
              acciones_bruto_dias_sin_anuncio={s: float(mk[s]["z"][[b not in AMPLIO for b in mk[s]["z"].index]].mean()) for s in CANASTA})
    out["pregunta2"] = p2
    print("RES_INICIO"); print(json.dumps(out, indent=1)); print("RES_FIN")

main()
