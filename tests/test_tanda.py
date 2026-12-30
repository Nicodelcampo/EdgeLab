"""Tanda de ideas: entra después de mirar, no usa futuro, encuentra un efecto plantado y no inventa uno."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import senales as Q
from edgelab.sdk import tanda as N


class M_:
    def __init__(s, n=600):
        g = np.random.default_rng(1); f = pd.bdate_range("2020-01-02", periods=n); s.ses = f.strftime("%Y%m%d").astype(int).to_numpy(); s.ok = np.ones(n, bool); s.u = np.full(n, 10.); s.F = 1000 + np.cumsum(g.normal(0, .3, (n, 1500)), 1)
    def p(s, a): return np.asarray(s.F[:, a - Q.M0 - 1], float)
    def ayer(s, x): return np.r_[np.nan, x[:-1]]


def _operar(plantado, efecto):
    def f(M, fila, ent, sal, lado, stop): g = np.random.default_rng(2).normal(0, .3, len(fila)); return pd.DataFrame(dict(fecha=M.ses[fila], bruto=lado * (g + efecto * plantado), costo=.01, u=10.))
    return f


def test_entra_despues_de_mirar():
    with pytest.raises(ValueError): N.Regla("RTY", np.sign, "10:00", "15:55", mira="10:00")


def test_encuentra_lo_plantado_y_no_inventa():
    M = M_(); w = np.random.default_rng(3).choice([-1., 0., 1.], len(M.ses)); r = N.Regla("RTY", lambda s: w, "09:32", "15:55")
    e, p = N.correr(M, _operar(w, .2), r); assert len(e) == (w != 0).sum() and e.bruto.mean() > .15 and p < .01
    assert abs(N.correr(M, _operar(w, 0.), r)[0].bruto.mean()) < .05


def test_no_usa_futuro_y_lo_detecta(monkeypatch):
    M = M_(); r = N.Regla("RTY", lambda s: np.ones(len(s)), "10:01", "15:55", mira="10:00"); F = M.F; assert N.cambian_con_futuro(M, r) == 0 and M.F is F
    monkeypatch.setattr(M_, "p", lambda s, a: np.asarray(s.F[:, a - Q.M0 + 5], float)); assert N.cambian_con_futuro(M, r) > 0


def test_tercios_no_cuenta_hoy():
    x = pd.Series(np.r_[np.arange(30.), 100., 0.]); t = N.tercios(x, 20); assert t.iloc[30] == 1 and t.iloc[31] == -1 and t.iloc[5] == 0


def test_base_se_carga_con_dos_nombres_y_el_mismo_cache(tmp_path):
    """2026-12-30: con la función compilada dentro de base.py, el segundo nombre daba ModuleNotFoundError al leer el caché."""
    import os, subprocess, sys
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[1]; ruta = raiz / "docs/research/momentum_con_motivo_20261226/base.py"
    codigo = ("import sys, numpy as np\nfrom importlib.util import module_from_spec as m, spec_from_file_location as s\ne = s(sys.argv[1], sys.argv[2]); B = m(e); sys.modules[sys.argv[1]] = B; e.loader.exec_module(B)\n"
              "x = np.ones((1, 9)); r = B._ejecutar(x, x, x, x, np.zeros(1, np.int64), np.ones(1, np.int64), np.full(1, 5), np.ones(1), np.ones(1), 5); assert r[0, 0] == 1 and r[0, 3] == 5")
    for nombre in ("base", "base_mom"):
        r = subprocess.run([sys.executable, "-c", codigo, nombre, str(ruta)], env={**os.environ, "NUMBA_CACHE_DIR": str(tmp_path), "PYTHONPATH": str(raiz)}, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]


def test_primeras_del_dia_no_mira_la_ganancia():
    from edgelab.sdk.tanda import primeras_del_dia
    T = pd.DataFrame([(1, "ES", 600, "b", -1.), (1, "RTY", 600, "a", -2.), (1, "RTY", 610, "c", 9.), (1, "YM", 700, "a", 9.), (2, "ES", 900, "a", 3.)], columns=["fecha", "sym", "ent", "regla", "bruto"]); o = ("RTY", "YM", "ES")
    a = primeras_del_dia(T, o); assert a.sym.tolist() == ["RTY", "ES"] and a.bruto.tolist() == [-2., 3.]
    b = primeras_del_dia(T.assign(bruto=-T.bruto).sample(frac=1, random_state=1), o, 2); assert list(zip(b.fecha, b.sym, b.ent)) == [(1, "RTY", 600), (1, "ES", 600), (2, "ES", 900)]
    with pytest.raises(ValueError, match="orden"): primeras_del_dia(T, ("ES", "YM"))


def test_tramo_siguiente_respeta_huecos_y_quita_la_deriva():
    from types import SimpleNamespace
    from edgelab.holdout import a5_bloque
    from edgelab.sdk.tanda import tramo_siguiente
    d = pd.bdate_range("2012-01-02", "2014-12-31").strftime("%Y%m%d").astype(int).to_numpy(); n = len(d); c = 100. + 2. * np.arange(n); cont = np.ones(n, bool); ok = np.ones(n, bool); cont[50] = False
    M = SimpleNamespace(ses=d, ok=ok, cont=cont, u=np.full(n, 2.), p=lambda m: c if m == 955 else c - 1.); f = np.arange(n); x, e = tramo_siguiente(M, f, np.ones(n)); q = np.isfinite(x)
    assert np.allclose(x[q], 1.) and np.allclose(e[q], 0.) and not q[49] and not q[-1]          # sube siempre lo mismo: el tramo gana y la regla no agrega nada
    b = np.array([a5_bloque(int(z)) == "DESC" for z in d]); assert not q[:-1][b[:-1] & ~b[1:]].any() and not q[~b].any()  # nunca termina fuera de DESC
    assert np.allclose(tramo_siguiente(M, f, -np.ones(n), 3)[0][np.isfinite(tramo_siguiente(M, f, -np.ones(n), 3)[0])], -3.) and np.allclose(tramo_siguiente(M, f, np.ones(n), 1, 571)[0][q], .5)


def test_entera_cuenta_las_que_tocaron_el_stop():
    from edgelab.sdk.tanda import entera
    neto, tramo, sigue = np.array([-.5, .3, -.5, .2]), np.array([9., .1, np.nan, -.1]), np.array([False, True, False, True])
    assert np.allclose(entera(neto, tramo, sigue), [-.5, .4, -.5, .1])
    with pytest.raises(ValueError, match="todas las operaciones"): entera(neto, tramo[sigue], sigue[sigue])


def test_usa_futuro_con_varios_mercados():
    from edgelab.sdk.tanda import usa_futuro
    A, C = M_(200), M_(200); C.F = np.array(C.F)[:, ::1] + np.random.default_rng(7).normal(0, 5, (200, 1)); f, g = A.F, C.F
    sana = lambda: np.sign((A.p(600) - A.ayer(A.p(960))) - (C.p(600) - C.ayer(C.p(960))))
    mira = lambda: np.sign((A.p(960) - A.ayer(A.p(960))) - (C.p(960) - C.ayer(C.p(960))) * 3)
    assert usa_futuro(sana, [A, C], A.ses, 600) == 0 and usa_futuro(mira, [A, C], A.ses, 600) > 0 and A.F is f and C.F is g
    with pytest.raises(ValueError, match="casi no da avisos"): usa_futuro(lambda: np.zeros(200), [A, C], A.ses, 600)


def test_exigir_subido_pide_el_plan_en_el_remoto(tmp_path):
    import subprocess
    from edgelab.sdk.tanda import exigir_subido
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path / "a"), "-c", "user.name=x", "-c", "user.email=x@x", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)
    subprocess.run(["git", "init", "-q", "--bare", str(tmp_path / "r")], check=True); (tmp_path / "a").mkdir(); git("init", "-q", "-b", "main"); git("remote", "add", "origin", str(tmp_path / "r"))
    f = tmp_path / "a" / "IDEAS.md"; f.write_text("motivo\n", encoding="utf-8"); git("add", "."); git("commit", "-qm", "plan")
    with pytest.raises(RuntimeError, match="no está subido"): exigir_subido(tmp_path / "a")
    git("push", "-qu", "origin", "main"); exigir_subido(tmp_path / "a")
    f.write_text("otro motivo\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="no está subido"): exigir_subido(tmp_path / "a")


def test_codigo_de_trae_el_de_aquel_dia_y_los_datos_de_hoy(tmp_path):
    import subprocess
    r = tmp_path / "r"; r.mkdir(); g = lambda *a: subprocess.run(["git", "-C", str(r), "-c", "user.name=x", "-c", "user.email=x@x", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True, text=True).stdout.strip()
    for d in ("edgelab", "tools", "config", "data"): (r / d).mkdir(); (r / d / "a.txt").write_text("viejo", encoding="utf-8")
    g("init"); g("add", "edgelab", "tools", "config"); g("commit", "-m", "a"); c = g("rev-parse", "HEAD")
    for d in ("edgelab", "data"): (r / d / "a.txt").write_text("nuevo", encoding="utf-8")
    d = N.codigo_de(c, tmp_path / "v", r); assert (d / "edgelab/a.txt").read_text() == "viejo" and (d / "data/a.txt").read_text() == "nuevo" and (r / "edgelab/a.txt").read_text() == "nuevo"
    with pytest.raises(FileExistsError): N.codigo_de(c, tmp_path / "v", r)


def test_minuto_utc_se_corre_con_el_cambio_de_hora():
    assert list(N.minuto_utc([20260115, 20260715, 20260306, 20260309], "05:30")) == [30, 90, 30, 90]


def test_usa_futuro_acepta_un_minuto_por_sesion():
    M = M_(); n = len(M.ses); e = np.where(np.arange(n) % 2, 700, 760); i = np.arange(n)
    def lado(corre): return lambda: np.sign(np.asarray(M.F)[i, e - Q.M0 - 1 + corre] - np.asarray(M.F)[i, 0])
    assert N.usa_futuro(lado(0), [M], M.ses, e, 30) == 0 and N.usa_futuro(lado(3), [M], M.ses, e, 30) > 0


class _Base:
    """Mercado de mentira para la tanda completa: la causa vale `efecto` y el control nada."""
    @staticmethod
    def Mkt(sym, dir_): return M_()
    @staticmethod
    def operar(M, fila, ent, sal, lado, stop, clase=1):
        assert np.all(np.asarray(ent) < np.asarray(sal)); q = np.asarray(lado) != 0; c = np.broadcast_to(clase, len(fila))[q]
        g = np.random.default_rng(int(np.mean(ent))).normal(0, .3, len(fila))[q]; return pd.DataFrame(dict(fecha=M.ses[fila][q], bruto=lado[q] * g + .2 * c, costo=.01, u=10., lado=lado[q], clase=c))


def test_con_control_mide_causa_y_control(tmp_path, monkeypatch):
    monkeypatch.setattr(N.K.EC, "movimiento", lambda *_: (300., 6.92))                 # sin esto lee el oro local, que en el CI no está
    def arma(M, X): n = len(M.ses); w = np.where(np.arange(n) % 2, 1., -1.); return w, np.full(n, 600), w, np.full(n, 480)
    noche = N.con_control(_Base, {"NOCHE": N.ConControl("GC", lambda M, X: tuple(a - (0 if k % 2 == 0 else 840) for k, a in enumerate(arma(M, X))), "08:15")}, ("GC",), tmp_path, [str(tmp_path), "--antes"]); assert noche.ventana[0] == "20:00-08:15"      # entra la noche anterior
    R = {"PLANTADA": N.ConControl("GC", arma, "15:00")}; T = N.con_control(_Base, R, ("GC",), tmp_path, [str(tmp_path), "--antes"]); assert T.cambian[0] == 0 and not (tmp_path / "TABLA.csv").exists()
    monkeypatch.setattr(N, "exigir_subido", lambda c: None); T = N.con_control(_Base, R, ("GC",), tmp_path, [str(tmp_path)]); assert T.bruto[0] > .1 and abs(T.control_bruto[0]) < .08 and (tmp_path / "TABLA.csv").exists()
