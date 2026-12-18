"""V4 de forma M1: corrige lo que delataba a V3 ante el discriminador.

Diagnóstico V3 (runs/kreg4local/diag.json): los rasgos que más separaban real de
sintético no eran las colas sino (1) la fracción de minutos con cuerpo cero
(A de más al reescalar y redondear a tick; B de menos con innovaciones normales)
y (2) el peso de la sesión nocturna (perfil fijo de los años de entrenamiento).

Cambios, todos causales (sólo usan sesiones anteriores o el entrenamiento):
- A: reescala noche y día por separado con su propia mediana previa, redondeo
  estocástico a tick (no empuja movimientos chicos a cero) y donantes desde 2016.
- B: perfil intradía móvil de las 40 sesiones previas; innovaciones t de Student
  (más masa en cero y colas); estado diario AR(1) con residuos empíricos
  remuestreados y escala/persistencia calibradas en el entrenamiento contra el
  propio ruido de rango del simulador.
No mira rentabilidad ni direcciones. Sólo forma.
"""
import numpy as np
from edgelab.discovery import forma_m1 as F
from edgelab.discovery import regimen_v3 as V3

TICK = .25
NOCHE = 930          # minutos 0..929: 18:00–09:30 ET; 930..1379: 09:30–17:00 ET
VENTANA = 20
PERFIL = 40


def rangos_seg(x, a, b):
    return np.nanmax(x[:, :, a:b, 1], axis=2) - np.nanmin(x[:, :, a:b, 2], axis=2)


def previos_seg(f, x, a, b, ventana=None):
    ventana = VENTANA if ventana is None else ventana
    bl = F.bloques_contiguos(f, ["DESC"] * len(f))
    r = rangos_seg(x, a, b)
    p = np.full_like(r, np.nan)
    for i in range(ventana, len(f)):
        if bl[i] == bl[i - ventana]:
            p[:, i] = np.nanmedian(r[:, i - ventana:i], axis=1)
    return p


def escalas(f, x):
    """Escala previa de noche y de día, (2 segmentos, activos, sesiones)."""
    return np.stack([previos_seg(f, x, 0, NOCHE), previos_seg(f, x, NOCHE, F.MIN)])


def redondeo_estocastico(v, rng):
    t = v / TICK
    base = np.floor(t)
    return (base + (rng.random(t.shape) < (t - base))) * TICK


def remuestrear(f, x, esc, rng, largo=5, vecinos=30, signo_por="minuto", cola=1., extra=None):
    """esc: (2, activos, n) escala previa por segmento de los días objetivo.
    cola: exponente sobre la sorpresa del donante q = rango/mediana previa (q**cola; <1 achica colas, >1 las agranda).
    extra: log-multiplicador diario (n,) común a activos y segmentos (choques de varios días)."""
    pd_ = escalas(f, x)
    bl = F.bloques_contiguos(f, ["DESC"] * len(f))
    ok = np.isfinite(pd_).all(axis=(0, 1))
    inicios = np.flatnonzero((bl[largo - 1:] == bl[:len(bl) - largo + 1]) & ok[:len(bl) - largo + 1])
    n = esc.shape[2]
    ids = []
    for j in range(0, n, largo):
        dist = np.abs(np.log(pd_[:, :, inicios] / esc[:, :, j, None])).mean(axis=(0, 1))
        k = rng.choice(inicios[dist.argsort()[:vecinos]])
        ids.extend(range(k, k + largo))
    ids = np.array(ids[:n])
    if not np.isfinite(pd_[:, :, ids]).all():
        raise ValueError("historia insuficiente en donantes")
    rel, mask = F.innovaciones(f, x, n, rng, largo, indices=ids, signo_por=signo_por)
    factor = esc / pd_[:, :, ids]                                      # (2, m, n)
    if cola != 1. or extra is not None:
        # sorpresa del donante por tramo, contra la misma escala previa que ya exige el donante (siempre finita)
        q = np.stack([rangos_seg(x, 0, NOCHE), rangos_seg(x, NOCHE, F.MIN)])[:, :, ids] / pd_[:, :, ids]
        ajuste = np.where(np.isfinite(q) & (q > 0), q, 1.) ** (cola - 1.)
        if extra is not None:
            ajuste = ajuste * np.exp(extra)[None, None, :]
        factor = factor * ajuste
    factor = np.clip(factor, .3, 6.)
    fmin = np.where(np.arange(F.MIN) < NOCHE, 0, 1)
    fac = factor[fmin].transpose(1, 2, 0)                              # (m, n, MIN)
    r = redondeo_estocastico(rel * fac[..., None], rng)
    # el redondeo independiente puede cruzar extremos: máximo y mínimo envuelven apertura y cierre
    r[..., 1] = np.maximum(r[..., 1], np.maximum(r[..., 0], r[..., 3]))
    r[..., 2] = np.minimum(r[..., 2], np.minimum(r[..., 0], r[..., 3]))
    return F.reconstruir(r, mask)


# ----------------------------------------------------------------------------- B
def perfiles_moviles(f, x, base):
    """Perfil de |cuerpo| por media hora con las PERFIL sesiones previas del mismo tramo; base si falta."""
    cuerpo = np.abs(x[..., 3] - x[..., 0])
    slots = np.nanmean(cuerpo.reshape(x.shape[0], x.shape[1], 46, 30) ** 2, axis=3)
    slots = slots / np.nansum(slots, axis=2, keepdims=True)
    out = np.repeat(base[:, None, :], len(f), axis=1)
    for i in range(PERFIL, len(f)):
        out[:, i] = np.nanmean(slots[:, i - PERFIL:i], axis=1)
    out = np.sqrt(np.repeat(out, 30, axis=2))
    return out / np.linalg.norm(out, axis=2, keepdims=True)


def t_unit(rng, df, size):
    return rng.standard_t(df, size=size) / np.sqrt(df / (df - 2))


def _simular_b(escala, perfil, estado_u, correl, df, rng):
    """escala (m,n), perfil (m,n,MIN), estado_u (n,) log-multiplicador diario."""
    m, n = escala.shape
    df = np.broadcast_to(np.asarray(df, dtype=float), (m,))
    z = np.stack([t_unit(rng, d, (n, F.MIN)) for d in df])
    z[1] = correl * z[0] + np.sqrt(1 - correl ** 2) * z[1]
    vol = escala * np.exp(estado_u)[None, :]
    sd = perfil * vol[:, :, None]
    dx = redondeo_estocastico(z * sd, rng)
    a = redondeo_estocastico(rng.exponential(.38, size=(2, m, n, F.MIN)) * sd[None], rng)
    rel = np.stack([np.zeros_like(dx), dx.clip(min=0) + a[0], dx.clip(max=0) - a[1], dx], axis=-1)
    return F.reconstruir(rel, np.ones_like(dx, dtype=bool))


def _estado(n, rho, resid, s, rng):
    e = rng.choice(resid, size=n) * s
    u = np.empty(n)
    u[0] = e[0] / np.sqrt(max(1 - rho ** 2, 1e-6))
    for i in range(1, n):
        u[i] = rho * u[i - 1] + e[i]
    return u


class Parametrico:
    """Calibra en el entrenamiento (f, x) y simula días con escala previa dada."""

    def __init__(self, f, x, rng, df=None):
        p = V3.previos(f, x)
        ok = np.isfinite(p[0])
        self.u = np.log(V3.rangos(x)[:, ok] / p[:, ok]).mean(axis=0)   # shock diario común
        bl = F.bloques_contiguos(f[ok], ["DESC"] * ok.sum())
        self.ady = np.diff(bl) == 0
        uc = self.u - self.u.mean()
        self.rho_obj = float(np.corrcoef(uc[1:][self.ady], uc[:-1][self.ady])[0, 1])
        self.sd_obj = float(uc.std())
        cuerpo = (x[..., 3] - x[..., 0])[:, ok]
        c = cuerpo.reshape(2, -1)
        self.correl = float(np.corrcoef(c[:, np.isfinite(c).all(0)])[0, 1])
        slots = np.nanmean(np.abs(cuerpo).reshape(2, -1, 46, 30) ** 2, axis=(1, 3))
        self.base = slots / slots.sum(axis=1, keepdims=True)
        self.cero_obj = np.nanmean(cuerpo == 0, axis=(1, 2))
        self.f, self.x, self.p, self.ok = f, x, p, ok
        perfil = perfiles_moviles(f, x, self.base)[:, ok]
        esc = p[:, ok]
        # grilla chica, sólo entrenamiento: df por fracción de cuerpos cero; rho y s por la
        # dispersión y persistencia del log-rango simulado frente al real.
        mejor = None
        for df in ([df] if df else [(a, b) for a in (2.2, 3., 5.) for b in (2.2, 3., 5.)]):
            for rho in np.clip(self.rho_obj + np.array([.1, .2, .3]), 0, .95):
                for s in (.5, .7, .9):
                    resid = (uc[1:] - rho * uc[:-1])[self.ady]
                    resid = resid / resid.std()
                    est = _estado(len(esc[0]), rho, resid, s * self.sd_obj * np.sqrt(1 - rho ** 2), rng)
                    z = _simular_b(esc, perfil, est, self.correl, df, rng)
                    uz = np.log(V3.rangos(z) / esc).mean(axis=0)
                    uz = uz - uz.mean()
                    err = (abs(uz.std() - self.sd_obj) / self.sd_obj
                           + abs(np.corrcoef(uz[1:][self.ady], uz[:-1][self.ady])[0, 1] - self.rho_obj)
                           + np.mean(np.abs(np.mean((z[..., 3] - z[..., 0]) == 0, axis=(1, 2)) - self.cero_obj) / self.cero_obj))
                    k = (err, df, rho, s, float(np.mean(np.log(V3.rangos(z) / esc))))
                    if mejor is None or k[0] < mejor[0]:
                        mejor = k
        self.err, self.df, self.rho, self.s, self.sesgo = mejor
        self.resid = ((uc[1:] - self.rho * uc[:-1])[self.ady]) / ((uc[1:] - self.rho * uc[:-1])[self.ady]).std()

    def simular(self, g, y, escala, rng, historia=None):
        """historia=(fh, xh): sesiones reales anteriores a g, para que el perfil móvil no arranque en la base."""
        if historia is None:
            perfil = perfiles_moviles(g, y, self.base)
        else:
            fh, xh = historia
            perfil = perfiles_moviles(np.r_[fh, g], np.concatenate([xh, y], axis=1), self.base)[:, len(fh):]
        est = _estado(escala.shape[1], self.rho, self.resid,
                      self.s * self.sd_obj * np.sqrt(1 - self.rho ** 2), rng)
        # centrar el log-rango en el del entrenamiento: corregir el sesgo del simulador
        est = est + (self.u.mean() - self.sesgo)
        return _simular_b(escala, perfil, est, self.correl, self.df, rng)
