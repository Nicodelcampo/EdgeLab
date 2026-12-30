"""Una tanda de ideas de calendario o flujo: cada idea es un lado por sesión (+1 compra, −1 vende, 0 nada) y un horario. El resto (contar antes de medir, probar que no usa futuro, medir, réplicas, tablas) está acá y no se copia.

Uso en un script: `principal(base, IDEAS, REPLICAS, carpeta, argumentos)`, con `base` = momentum_con_motivo_20261226/base.py y argumentos `MATRICES [--cuenta | --futuro]`.
Orden obligado: `--cuenta` y `--futuro` antes de medir. Al medir, lo que da EN VANO no se mide. Si las matrices no están (la memoria temporal se vacía), se arman solas. Sólo DESC."""
# K68: ajusta — las matrices de base.py quitan los escalones de contrato; se entra y se sale en la misma sesión.
from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

from edgelab.sdk import causa as K
from edgelab.sdk import senales as Q


@dataclass(frozen=True)
class Regla:
    """`lado` recibe las sesiones AAAAMMDD y devuelve el lado con lo sabido antes de cada una. Con `mira`, sólo entra si a esa hora el precio va más de `minimo` rangos hacia ese lado contra las 16:00 de ayer; `entra` va después de `mira`."""
    mercado: str
    lado: Callable[[np.ndarray], np.ndarray]
    entra: str
    sale: str
    mira: str | None = None
    minimo: float = .2

    def __post_init__(self) -> None:
        if self.mira and Q.minuto(self.mira) >= Q.minuto(self.entra): raise ValueError(f"mira a las {self.mira} y entra a las {self.entra}: tiene que entrar después")

    @property
    def ventana(self) -> str: return f"{self.entra}-{self.sale}"

    def en(self, mercado: str) -> Regla: return Regla(mercado, self.lado, self.entra, self.sale, self.mira, self.minimo)


@njit(cache=True)
def ejecutar(O, H, L, C, fila, ent, sal, lado, dist, tol):
    """Entrada a mercado, stop por vela y salida a la hora. Vive en el paquete y no en base.py: compilada con caché en un archivo que cada script carga con otro nombre, la segunda carga se cortaba."""
    n = len(fila); R = np.full((n, 4), np.nan)                 # entrada, salida, columna de entrada y de salida
    for k in range(n):
        i, g = fila[k], lado[k]; e = -1
        for j in range(ent[k], min(ent[k] + tol + 1, sal[k])):
            if O[i, j] == O[i, j]: e = j; break
        if e < 0: continue
        pe = O[i, e]; st = pe - g * dist[k]; px = np.nan; jx = -1; ult = np.nan; ju = -1
        for j in range(e, min(sal[k] + tol + 1, O.shape[1])):
            if O[i, j] != O[i, j]: continue
            if j >= sal[k]: px = O[i, j]; jx = j; break
            if j > e and g * (O[i, j] - st) <= 0: px = O[i, j]; jx = j; break          # hueco: se paga la apertura
            if (g > 0 and L[i, j] <= st) or (g < 0 and H[i, j] >= st): px = st; jx = j; break
            ult = C[i, j]; ju = j
        if jx < 0 and ju >= 0 and sal[k] - ju <= 30: px = ult; jx = ju                 # cierre anticipado o minuto sin velas
        if jx >= 0: R[k, 0] = pe; R[k, 1] = px; R[k, 2] = e; R[k, 3] = jx
    return R


def tercios(x: pd.Series, n: int) -> pd.Series:
    """+1 en el tercio alto y −1 en el bajo contra los n datos previos, sin contar el de hoy."""
    g = x.shift(1).rolling(n, min_periods=n // 2); return pd.Series(np.where(x > g.quantile(2 / 3), 1., np.where(x < g.quantile(1 / 3), -1., 0.)), x.index)


def camino(M: Any, r: Regla, ayer: np.ndarray | None = None) -> np.ndarray | None:
    """Cuánto va el precio, en rangos, a la hora de mirar contra las 16:00 de ayer. Vacío si la regla no mira precio."""
    return (M.p(Q.minuto(r.mira)) - M.ayer(M.p(960) if ayer is None else ayer)) / M.u if r.mira else None


def elegir(w: np.ndarray, x: np.ndarray | None, minimo: float) -> np.ndarray:
    with np.errstate(invalid="ignore"): return w if x is None else np.where(w * x > minimo, w, 0.)


def correr(M: Any, operar: Callable[..., pd.DataFrame], r: Regla, stop: float = .5) -> tuple[pd.DataFrame, float]:
    """Operaciones de la regla y p de la causa corriendo la serie de lados en el tiempo."""
    n = len(M.ses); a, b = (operar(M, np.arange(n), Q.minuto(r.entra), Q.minuto(r.sale), np.full(n, g), stop).set_index("fecha")[["bruto", "costo", "u"]].reindex(M.ses) for g in (1., -1.))
    x, w = camino(M, r), np.asarray(r.lado(M.ses), float); s = elegir(w, x, r.minimo); br = np.where(s > 0, a.bruto, b.bruto); q = (s != 0) & np.isfinite(br)
    e = pd.DataFrame(dict(fecha=M.ses, clase=1, bruto=br, costo=np.where(s > 0, a.costo, b.costo), u=a.u.to_numpy(), tam=1., lado=s))[q].reset_index(drop=True); ab, bb = a.bruto.to_numpy(), b.bruto.to_numpy()
    def mide(v: np.ndarray) -> float: z = elegir(v, x, r.minimo); t = np.where(z > 0, ab, np.where(z < 0, bb, np.nan)); return float(np.nanmean(t)) if np.isfinite(t).any() else float("nan")
    return e, K.p_corrida(w, np.arange(n), mide)[1]


def cuenta(M: Any, r: Regla) -> dict[str, Any]:
    """Días por mes y lo que pide la cuenta. No mira ganancias."""
    s = elegir(np.asarray(r.lado(M.ses), float), camino(M, r), r.minimo); return K.alcanza(M.ses[M.ok & (s != 0)], M.ses[M.ok], r.mercado, r.ventana)


def cambian_con_futuro(M: Any, r: Regla) -> int:
    """Sesiones cuyo lado cambia si se alteran los precios desde la hora de mirar: tiene que dar 0. Los lados que no miran precio no pueden cambiar."""
    if not r.mira: return 0
    w, antes, ayer, F = np.asarray(r.lado(M.ses), float), camino(M, r), M.p(960), M.F
    try: G = np.array(F); G[:, Q.minuto(r.mira) - Q.M0:] *= 1.5; M.F = G; return int((elegir(w, antes, r.minimo) != elegir(w, camino(M, r, ayer), r.minimo)).sum())
    finally: M.F = F


def principal(base: Any, ideas: dict[str, Regla], replicas: dict[str, Regla], carpeta: Path, args: list[str]) -> None:
    if not {"--cuenta", "--futuro"} & set(args): exigir_subido(carpeta)
    dir_ = Path(args[0]); az = np.random.default_rng(30); todas = {**ideas, **replicas}
    if any(not (dir_ / f"{r.mercado}_s.npz").exists() for r in todas.values()): dir_.mkdir(parents=True, exist_ok=True); print("armo las matrices", flush=True); subprocess.run([sys.executable, base.__file__, str(dir_)], check=True, stdout=subprocess.DEVNULL)
    F: dict[str, Any] = {}; L: dict[str, pd.Series] = {}
    for sym in dict.fromkeys(r.mercado for r in todas.values()):
        M = base.Mkt(sym, dir_)
        for k, r in todas.items():
            if r.mercado != sym: continue
            if "--futuro" in args: F[k] = dict(sesiones=len(M.ses), cambian=cambian_con_futuro(M, r)); continue
            c = cuenta(M, r); F[k] = c
            if "--cuenta" in args or k in ideas and c["veredicto"] == "EN VANO": continue
            e, p = correr(M, base.operar, r); x = K.resumen(e, sym, r.ventana, M.ses[M.ok], az); F[k] = {**{a: b for a, b in x.items() if a not in ("n_control", "control_bruto")}, "p_causa": p, "compras": int((e.lado > 0).sum())}; L[k] = e.bruto
    T = pd.DataFrame([dict(idea=k, mercado=r.mercado, ventana=r.ventana, **F[k]) for k, r in todas.items()])
    if not {"--cuenta", "--futuro"} & set(args):
        T["tope_azar_t"] = K.tope_azar([L[k] for k in ideas if k in L], az) if any(k in L for k in ideas) else np.nan; q = T.idea.isin(list(ideas)); T[q].round(4).to_csv(carpeta / "TABLA.csv", index=False); T[~q].round(4).to_csv(carpeta / "REPLICAS.csv", index=False)
    print(T.round(3).T.to_string())


def primeras_del_dia(T: pd.DataFrame, orden: tuple[str, ...], tope: int = 1) -> pd.DataFrame:
    """Varias reglas y mercados en una sola cuenta: quedan las `tope` primeras entradas de cada día. Si dos entran en el mismo minuto manda `orden`, fijado de antemano, y nunca se toma dos veces el mismo mercado.
    Elegir por la ganancia o por algo que pasa después de la primera entrada es mirar el futuro; acá sólo se usan la hora de entrada, el mercado y el nombre de la regla."""
    if not set(T.sym) <= set(orden): raise ValueError(f"mercados sin lugar en `orden`: {sorted(set(T.sym) - set(orden))}")
    x = T.assign(_o=T.sym.map({s: k for k, s in enumerate(orden)})).sort_values(["fecha", "ent", "_o", "regla"], kind="stable").drop_duplicates(["fecha", "sym"])
    return x.groupby("fecha").head(tope).drop(columns="_o").reset_index(drop=True)


def tramo_siguiente(M: Any, fila: Any, lado: Any, sesiones: int = 1, minuto: int = 955, cierre: int = 955) -> tuple[np.ndarray, np.ndarray]:
    """¿Conviene no cerrar? Lo que gana en rangos seguir desde `cierre` hasta `minuto` de `sesiones` más adelante, y lo mismo sin lo que ese mercado hizo en promedio ese año en ese tramo.
    El segundo es el que responde: quedarse comprado en índices gana solo. Vacío si en el medio hay un hueco, un empalme o una sesión que no es DESC: sostener cruza de un bloque al otro sin que se note."""
    from edgelab.holdout import a5_bloque
    if sesiones < 1: raise ValueError("el tramo empieza al otro día: `sesiones` tiene que ser 1 o más")
    n = len(M.ses); buena = np.asarray(M.ok, bool) & np.array([a5_bloque(int(x)) == "DESC" for x in M.ses]); k = np.arange(n) + sesiones; q = buena.copy()
    for j in range(1, sesiones + 1): i = np.minimum(np.arange(n) + j, n - 1); q &= (np.arange(n) + j < n) & buena[i] & np.asarray(M.cont, bool)[i]
    x = np.where(q, (np.asarray(M.p(minuto), float)[np.minimum(k, n - 1)] - np.asarray(M.p(cierre), float)) / M.u, np.nan); media = pd.Series(x).groupby(M.ses // 10000).transform("mean").to_numpy()
    f, g = np.asarray(fila, int), np.asarray(lado, float); return g * x[f], g * (x - media)[f]


def entera(neto: Any, tramo: Any, sigue: Any) -> np.ndarray:
    """La operación completa cuando sólo algunas siguen abiertas: `neto` del día más el `tramo` de las que siguen. Devuelve TODAS, también las que tocaron el stop.
    Promediar sólo las que siguieron es mirar cómo terminó el día: el 30/12 convertía +0,02 rangos en +0,16 con t 6."""
    a, b, s = np.asarray(neto, float), np.asarray(tramo, float), np.asarray(sigue, bool)
    if not a.shape == b.shape == s.shape: raise ValueError("`neto`, `tramo` y `sigue` van con todas las operaciones, no sólo con las que siguieron")
    return a + np.where(s, b, 0.0)


def usa_futuro(lados: Callable[[], np.ndarray], mercados: Any, ses: Any, minuto: Any, n: int = 40, semilla: int = 30) -> int:
    """Para reglas que miran varios mercados: en cuántas de `n` sesiones al azar cambia el lado de ESE día si se alteran los precios de TODOS los mercados desde `minuto` de ese día en adelante. Tiene que dar 0.
    `minuto` puede ser uno por sesión, para horarios que se corren con el cambio de hora o entradas que dependen del precio. `lados()` recalcula la regla entera con los `mercados` (leen `M.F`) y devuelve un lado por sesión de `ses`."""
    az = np.random.default_rng(semilla); ses = np.asarray(ses); corte = np.broadcast_to(np.asarray(minuto, int), len(ses)); base = np.asarray(lados(), float); hay = np.flatnonzero(np.isfinite(base) & (base != 0))
    if len(hay) < 2: raise ValueError("la regla casi no da avisos: no hay qué probar")
    prueba = az.choice(hay, min(n, len(hay)), replace=False); orig = {id(M): M.F for M in mercados}; mal = 0
    try:
        for M in mercados: M.F = np.array(orig[id(M)])
        for i in prueba:
            for M in mercados:
                j = int(np.searchsorted(M.ses, ses[i])); G = M.F; G[j + 1:] *= 1 + .1 * az.standard_normal((len(G) - j - 1, 1), dtype=np.float32)
                if j < len(G) and M.ses[j] == ses[i]: G[j, corte[i] - Q.M0:] *= 1.2
            mal += int(not np.array_equal(np.asarray(lados(), float)[i], base[i], equal_nan=True))
            for M in mercados: j = int(np.searchsorted(M.ses, ses[i])); M.F[j:] = orig[id(M)][j:]
        return mal
    finally:
        for M in mercados: M.F = orig[id(M)]


def exigir_subido(carpeta: Path, nombre: str = "IDEAS.md") -> None:
    """Corta si el plan no está ya en el repositorio remoto con el mismo contenido. El 30/12 se midió con el plan guardado pero con la subida todavía en marcha: que el motivo es anterior al número tiene que poder probarse."""
    def git(*a: str) -> str: return subprocess.run(["git", "-C", str(carpeta), *a], capture_output=True, text=True, check=False).stdout.strip()
    arriba, aca = git("rev-parse", f"@{{u}}:./{nombre}"), git("hash-object", nombre)
    if not aca or arriba != aca: raise RuntimeError(f"{nombre} no está subido tal como está acá: primero git push, después medir")


def codigo_de(commit: str, destino: Path, repo: Path) -> Path:
    """Deja en `destino` el código tal como estaba en `commit`, con los datos de hoy enlazados. Para saber por qué una cifra publicada ya no se repite:
    se corre el mismo cálculo con las dos raíces y se comparan las series (el 30/12 mostró en un minuto que era K76 y no los costos). Sólo con meses que se pueden mirar."""
    destino.mkdir(parents=True, exist_ok=False)
    paquete = subprocess.run(["git", "-C", str(repo), "archive", commit, "edgelab", "tools", "config"], capture_output=True, check=True).stdout
    subprocess.run(["tar", "x", "-C", str(destino)], input=paquete, check=True)
    for d in ("data", "artifacts"):
        if (repo / d).exists(): (destino / d).symlink_to((repo / d).resolve())
    return destino


def minuto_utc(ses: Any, hora: str) -> np.ndarray:
    """Minuto de Nueva York de una hora UTC fija, sesión por sesión. Lo que pasa en China no cambia de hora: en Nueva York se corre 60 minutos entre invierno y verano. La hora tiene que caer antes de las 18:00 de Nueva York."""
    t = pd.DatetimeIndex(pd.to_datetime(np.asarray(ses).astype(str)) + pd.Timedelta(hora + ":00")).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    return ((t - pd.to_datetime(np.asarray(ses).astype(str))) // pd.Timedelta("1min")).to_numpy(int)


@dataclass(frozen=True)
class ConControl:
    """Una idea que mira precios y trae su propio control. `arma(M, X)` devuelve cuatro columnas por sesión: lado con la causa, minuto de entrada, lado del control y minuto de entrada del control.
    `sale` es una hora de Nueva York; el control se mantiene lo mismo que la regla. `X` son todos los mercados pedidos. El minuto de entrada tiene que valer también los días sin aviso."""
    mercado: str
    arma: Callable[[Any, dict[str, Any]], tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]
    sale: str
    stop: float = .5


def con_control(base: Any, reglas: dict[str, ConControl], mercados: tuple[str, ...], carpeta: Path, args: list[str]) -> pd.DataFrame:
    """Tanda completa de ideas que miran precios. `args`: MATRICES [--antes]. Con --antes cuenta días y prueba que no usa futuro, sin mirar ganancias; sin eso exige el plan subido, mide y guarda TABLA.csv."""
    dir_, solo = Path(args[0]), "--antes" in args; az = np.random.default_rng(30); F: list[dict[str, Any]] = []; L: list[pd.Series] = []
    if not solo: exigir_subido(carpeta)
    X = {s: base.Mkt(s, dir_) for s in mercados}
    for k, r in reglas.items():
        M = X[r.mercado]; n = np.arange(len(M.ses)); w, e, v, d = (np.asarray(a) for a in r.arma(M, X)); sale = Q.minuto(r.sale); q = M.ok & (w != 0); hora = int(np.median(e)) % 1440; ventana = f"{hora // 60:02d}:{hora % 60:02d}-{r.sale}"
        if solo:
            F.append(dict(regla=k, ventana=ventana, **K.alcanza(M.ses[q], M.ses[M.ok], r.mercado, ventana), control_dias=int((M.ok & (v != 0)).sum()), cambian=usa_futuro(lambda: r.arma(M, X)[0], list(X.values()), M.ses, e, 12))); continue
        o = pd.concat([base.operar(M, n, e, np.full(len(n), sale), w, r.stop, np.ones(len(n))), base.operar(M, n, d, d + sale - e, v, r.stop, np.zeros(len(n)))], ignore_index=True); o["tam"] = 1.; a = o[o.clase == 1]
        largo, corto = (base.operar(M, n, e, np.full(len(n), sale), np.full(len(n), g), r.stop).set_index("fecha").bruto.reindex(M.ses).to_numpy() for g in (1., -1.))
        def mide(z: np.ndarray, x: np.ndarray = largo, y: np.ndarray = corto) -> float: return float(np.nanmean(np.where(z > 0, x, np.where(z < 0, y, np.nan))))
        f = K.resumen(o, r.mercado, ventana, M.ses[M.ok], az); f["p_corrida"] = K.p_corrida(w, n, mide)[1]; f["compra_neto"], f["venta_neto"] = ((a.bruto - a.costo)[a.lado == g].mean() for g in (1, -1)); F.append(dict(regla=k, ventana=ventana, **f)); L.append(a.bruto)
    T = pd.DataFrame(F)
    if not solo: T["tope_azar_t"] = K.tope_azar(L, az); T.round(4).to_csv(carpeta / "TABLA.csv", index=False)
    print(T.round(3).T.to_string()); return T
