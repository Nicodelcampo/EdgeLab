"""Única puerta para leer precios desde el 2026-10-01: la señal del día del Núcleo 3P y de T, y el control de ejecución.

Autorizada por Nico el 2026-12-24 (docs/incidents/AMENDMENT_BOLETA-VIVA_2026-12-24.md). No sirve para medir ni ajustar reglas:
- sólo acepta la fecha de hoy o los `DIAS_ATRAS` días previos, así no se puede recorrer el tramo sellado;
- devuelve la señal, el último precio y el ATR; nunca retornos, series ni resultados;
- las reglas son las congeladas y se llaman sin modificarlas.

Fuentes públicas: Yahoo (futuros de índices en velas de 1 hora y 1 minuto, diario de ETF y de volatilidad) y data.binance.vision (perpetuos USDT-M, archivo del día anterior)."""
# K68: excluye — T no opera la sesión del cambio de contrato ni la siguiente; la historia de antes se lleva al nivel del contrato vigente (`_historia_t`).
from __future__ import annotations

import concurrent.futures
import contextlib
import datetime as dt
import io
import json
import re
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Iterator

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DIAS_ATRAS = 4
VIS = "https://data.binance.vision"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
COLS = ["open", "high", "low", "close", "qvol", "count", "taker_qvol"]
TARDE_MAX = 30                       # minutos: entrar hasta media hora tarde conservaba la ventaja de T en DESC (docs/research/t_siete_causas_20261228/)
YAHOO = {"YM": "YM=F", "RTY": "RTY=F"}
YAHOO_DEVUELVE = {"NQ": "NQ=F", "ES": "ES=F", **YAHOO}


def exigir_vivo(fecha: dt.date, hoy: dt.date | None = None) -> None:
    """Falla cerrado si `fecha` no es de estos días: la puerta es para operar hoy, no para mirar octubre."""
    h = hoy or dt.datetime.now(dt.timezone.utc).date()
    if not (h - dt.timedelta(days=DIAS_ATRAS) <= fecha <= h):
        raise ValueError(f"{fecha}: la lectura en vivo sólo admite de {h - dt.timedelta(days=DIAS_ATRAS)} a {h}; lo anterior sigue sellado")


def _get(url: str, intentos: int = 4) -> bytes | None:
    for _ in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except OSError: pass
    raise RuntimeError(f"sin respuesta de {urllib.parse.urlparse(url).netloc}")      # un faltante no puede parecer una señal


def _yahoo(simbolo: str, intervalo: str, rango: str) -> pd.DataFrame:
    j = json.loads(_get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(simbolo)}?interval={intervalo}&range={rango}") or b"{}")["chart"]["result"][0]
    q = j["indicators"]["quote"][0]; t = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert(j["meta"]["exchangeTimezoneName"]).tz_localize(None)
    return pd.DataFrame(dict(o=q["open"], h=q["high"], l=q["low"], c=q["close"]), index=t, dtype=float).dropna()


def sesiones_de_velas(M: pd.DataFrame) -> pd.DataFrame:
    """Sesión CME (18:00 a 17:00 NY, fecha de cierre) desde velas con hora de apertura en NY, con el ATR de 20 sesiones previas del repo."""
    d = M.index.normalize() + pd.to_timedelta((M.index.hour >= 18).astype(int), unit="D"); d = d + pd.to_timedelta(np.where(d.dayofweek == 5, 2, np.where(d.dayofweek == 6, 1, 0)), unit="D")
    g = M.groupby(d); S = pd.DataFrame(dict(h=g.h.max(), l=g.l.min(), c=g.c.last(), velas=g.size(), ultima=pd.Series(M.index, M.index).groupby(d).last())); cp = S.c.shift(1)
    tr = np.where(cp.notna(), np.maximum(S.h, cp) - np.minimum(S.l, cp), S.h - S.l); S["atr"] = pd.Series(tr, S.index).rolling(20, min_periods=15).mean().shift(1)
    S["fecha"] = S.index.strftime("%Y%m%d").astype(int); return S


def futuros(fecha: dt.date) -> dict[str, dict[str, Any]]:
    """Máximo, mínimo, último y ATR de la sesión de `fecha`. `completa` es False si todavía no llegó la vela de las 16:00 NY."""
    exigir_vivo(fecha); out = {}
    for s, y in YAHOO.items():
        S = sesiones_de_velas(_yahoo(y, "60m", "3mo")); S = S[S.fecha <= int(fecha.strftime("%Y%m%d"))]; r = S.iloc[-1]
        out[s] = dict(fecha=int(r.fecha), h=float(r.h), l=float(r.l), c=float(r.c), atr=float(r.atr), completa=bool(r.ultima.hour == 16))
    return out


def etf(simbolos: list[str], fecha: dt.date) -> dict[str, dict[str, Any]]:
    exigir_vivo(fecha); out = {}
    for s in simbolos:
        D = _yahoo(s, "1d", "3mo"); cp = D.c.shift(1); tr = np.maximum(D.h, cp.fillna(D.h)) - np.minimum(D.l, cp.fillna(D.l)); atr = tr.rolling(20, min_periods=15).mean().shift(1)
        k = D.index.normalize() <= pd.Timestamp(fecha); out[s] = dict(fecha=int(D.index[k][-1].strftime("%Y%m%d")), c=float(D.c[k].iloc[-1]), atr=float(atr[k].iloc[-1]))
    return out


# --- Cripto -----------------------------------------------------------------------------------------------------------------------------
def _velas(sym: str, iv: str, tramo: str, cache: Path) -> pd.DataFrame | None:
    """Un archivo de Binance: `tramo` AAAA-MM (mes cerrado) o AAAA-MM-DD. Se guarda sólo lo que existe."""
    f = cache / iv / f"{sym}_{tramo}.parquet"
    if f.exists(): return pd.read_parquet(f)
    b = _get(urllib.parse.quote(f"{VIS}/data/futures/um/{'monthly' if len(tramo) == 7 else 'daily'}/klines/{sym}/{iv}/{sym}-{iv}-{tramo}.zip", safe=":/"))
    if b is None: return None
    z = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False); x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
    x.index = pd.DatetimeIndex(pd.to_datetime(x[0].astype("int64"), unit="ms").astype("datetime64[ns]"), name="t"); x = x[[1, 2, 3, 4, 7, 8, 10]].set_axis(COLS, axis=1); f.parent.mkdir(parents=True, exist_ok=True); x.to_parquet(f); return x


def _perpetuos() -> list[str]:
    out: list[str] = []; m = ""
    while True:
        t = (_get(f"{S3}?delimiter=/&prefix=data/futures/um/monthly/klines/&marker={urllib.parse.quote(m)}") or b"").decode(); out += re.findall(r"<Prefix>data/futures/um/monthly/klines/([^<]+)/</Prefix>", t)
        if "<IsTruncated>true" not in t: break
        m = re.search(r"<NextMarker>([^<]+)<", t).group(1)
    return sorted(s for s in set(out) if s.endswith("USDT") and "_" not in s)


def _universo(meses: list[pd.Period], cache: Path, ex: concurrent.futures.Executor) -> pd.DataFrame:
    """Los 25 perpetuos con más volumen en los 30 días previos al mes y 60 días cotizando, la regla de tools/cripto_pit.py. Lo anterior a
    octubre sale del universo congelado del repo; los meses nuevos se calculan una vez y se guardan."""
    base = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")[["mes", "simbolo", "rango"]]; partes = [base]; sym: list[str] | None = None
    for m in meses:
        if str(m) in set(base.mes): continue
        f = cache / f"universo_{m}.csv"
        if not f.exists():
            sym = sym or _perpetuos(); ini = m.start_time; X = {}
            for a in (m - 2, m - 1):
                for s, x in zip(sym, ex.map(lambda s, a=a: _velas(s, "1d", str(a), cache), sym)):
                    if x is not None: X.setdefault(s, []).append(x)
            q = pd.DataFrame({s: pd.concat(v).qvol for s, v in X.items()}).sort_index(); v30 = q[(q.index >= ini - pd.Timedelta(days=30)) & (q.index < ini)]
            primero = q.apply(lambda c: c.first_valid_index()); v = v30.sum(min_count=20); v = v[(primero <= ini - pd.Timedelta(days=60)) & v.notna()].sort_values(ascending=False).head(25)
            f.parent.mkdir(parents=True, exist_ok=True); pd.DataFrame(dict(mes=str(m), simbolo=v.index, rango=range(1, len(v) + 1))).to_csv(f, index=False)
        partes.append(pd.read_csv(f))
    return pd.concat(partes, ignore_index=True)


def tokenizadas(V1: dict[str, pd.DataFrame], corte: float = 0.40) -> list[str]:
    """Acciones, metales y ETF tokenizados: casi no operan el fin de semana. En las últimas 8 semanas la mediana de sábado y domingo contra
    la de los días hábiles dio menos de 0,24 en todos los conocidos y más de 0,59 en toda la cripto (2026-12-24). La lista congelada de la
    regla no conoce los listados después de septiembre y la intención es la misma: dejarlos afuera."""
    out = []
    for s, x in V1.items():
        q = x.qvol.tail(56); f = q.index.dayofweek >= 5
        if f.any() and (~f).any() and q[f].median() < corte * q[~f].median(): out.append(s)
    return sorted(out)


@contextlib.contextmanager
def _guarda_viva(ultimo: dt.date, hoy: dt.date | None = None) -> Iterator[None]:
    """Mientras dura, los generadores de pesos aceptan datos hasta `ultimo`, que tiene que ser de estos días. Después vuelve la guarda original."""
    import edgelab.cripto_builder_4h as B4
    import edgelab.cripto_builder_v2 as B1
    exigir_vivo(ultimo, hoy); viejas = B1._assert_sin_terminal, B4._assert_sin_terminal
    def guarda(idx):
        if len(idx) and idx.max().date() > ultimo: raise AssertionError(f"dato posterior a {ultimo}")
    B1._assert_sin_terminal = B4._assert_sin_terminal = guarda
    try: yield
    finally: B1._assert_sin_terminal, B4._assert_sin_terminal = viejas


def pesos_combo(V1: dict[str, pd.DataFrame], V4: dict[str, pd.DataFrame], u: pd.DataFrame) -> pd.Series:
    """Peso objetivo por moneda del CRIPTO_COMBO (50 % diario + 50 % de 4 horas) al cierre de la última vela, a exposición 1x."""
    import edgelab.cripto_builder_4h as B4
    import edgelab.cripto_builder_v2 as B1
    from cripto_pit_v2 import _safe_close_returns
    p = lambda V, k: pd.DataFrame({s: x[k] for s, x in V.items()}).sort_index(); ens = lambda k: json.loads((ROOT / "docs/research" / k / "RESULTADO.json").read_text(encoding="utf-8"))["ens_pesos_desc"]
    C, Q, N, T = (p(V1, k) for k in ("close", "qvol", "count", "taker_qvol")); r = _safe_close_returns(C, max_gap=5).where(lambda x: x.abs() <= 2.5, 0.0); vol = lambda n, m: r.rolling(n, min_periods=m).std() * 365.0 ** 0.5
    E = B1._elegibilidad_pit_hyst(C, Q, u, vol(60, 30)); g = B1.generar_pesos_v2(C, Q, N, T, E, (1.0 / vol(30, 15).clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)); W1 = sum(float(v) * g[k] for k, v in ens("cripto_builder_v2_20261205").items())
    C, Q, N, T = (p(V4, k) for k in ("close", "qvol", "count", "taker_qvol")); r = _safe_close_returns(C, max_gap=18).where(lambda x: x.abs() <= 1.5, 0.0); vol = lambda n, m: r.rolling(n, min_periods=m).std() * (365.0 * 6.0) ** 0.5
    E = B4._elegibilidad_pit_4h(C, Q, u, vol(360, 120)); g = B4.generar_pesos_4h(C, Q, N, T, E, (1.0 / vol(180, 60).clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)); W4 = sum(float(v) * g[k] for k, v in ens("cripto_builder_4h_20261205").items())
    W4 = B4.aplicar_control_squeeze_4h(W4, r, max_w_short=0.125, target_vol_ann=0.35)
    w = (0.5 * W1.iloc[-1]).add(0.5 * W4.iloc[-1], fill_value=0.0); return w[w.abs() > 1e-6].sort_values(ascending=False)


def cripto(fecha: dt.date, cache: Path | None = None) -> dict[str, Any]:
    """Pesos del combo con velas cerradas hasta el fin de `fecha` (UTC). Binance publica cada día con unas horas de demora: si falta, avisa."""
    import sys
    if str(ROOT / "tools") not in sys.path: sys.path.insert(0, str(ROOT / "tools"))
    from cripto_pit_v2 import TRADFI_EXCLUDE
    cache = cache or ROOT / "data" / "vivo_cripto"
    with concurrent.futures.ThreadPoolExecutor(32) as ex:
        for d in range(DIAS_ATRAS + 1):                                    # último día publicado
            ult = fecha - dt.timedelta(days=d)
            if _velas("BTCUSDT", "4h", ult.isoformat(), cache) is not None: break
        else: raise RuntimeError("Binance no publicó ningún día reciente")
        exigir_vivo(ult); mes = pd.Period(ult, "M"); u = _universo([mes - k for k in range(4, -1, -1)], cache, ex); sel = u[u.mes >= str(mes - 4)]
        syms = sorted(s for s in sel.simbolo.unique() if s.isascii() and s not in TRADFI_EXCLUDE); tramos = [str(mes - k) for k in range(6, 0, -1)] + [x.strftime("%Y-%m-%d") for x in pd.date_range(mes.start_time, ult)]
        ped = [(s, iv, t) for iv in ("1d", "4h") for s in syms for t in tramos]; R = list(ex.map(lambda a: _velas(*a, cache), ped))
    V: dict[str, dict[str, list]] = {"1d": {}, "4h": {}}
    for (s, iv, _), x in zip(ped, R):
        if x is not None: V[iv].setdefault(s, []).append(x)
    J = {iv: {s: pd.concat(x).loc[lambda y: ~y.index.duplicated()].sort_index() for s, x in d.items()} for iv, d in V.items()}
    fuera = tokenizadas(J["1d"]); J = {iv: {s: x for s, x in d.items() if s not in fuera} for iv, d in J.items()}
    with _guarda_viva(ult): w = pesos_combo(J["1d"], J["4h"], u)
    act = [s for s in w.index if J["4h"].get(s) is None or J["4h"][s].index[-1].date() != ult]
    if act: raise RuntimeError(f"velas viejas en monedas con peso: {act}")
    return dict(cierre=ult.isoformat(), dias_de_atraso=(fecha - ult).days, monedas=len(w), bruto=round(float(w.abs().sum()), 4), neto=round(float(w.sum()), 4), mayor=round(float(w.abs().max()), 4), excluidas=fuera, pesos={k: round(float(v), 5) for k, v in w.items()})


def ruptura(fecha: dt.date, desde: str | None = None, cache: Path | None = None) -> dict[str, Any]:
    """Ruptura de Nueva York, sólo en papel: umbrales de la próxima sesión y entradas y salidas de los días cerrados después de `desde`.
    Baja los últimos 20 días de velas de 15 minutos; los umbrales los usan adentro y sólo se devuelven días que la puerta admite."""
    from . import ruptura_ny as R
    exigir_vivo(fecha); cache = cache or ROOT / "data" / "vivo_cripto"; piso = max(desde or "", (fecha - dt.timedelta(days=DIAS_ATRAS + 1)).isoformat()); umb: dict[str, Any] = {}; cerrados: list[dict[str, Any]] = []
    dias = [(fecha - dt.timedelta(days=k)).isoformat() for k in range(20 + DIAS_ATRAS, -1, -1)]
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        for s in R.SIMBOLOS:
            v = [x for x in ex.map(lambda d, s=s: _velas(s, "15m", d, cache), dias) if x is not None]; v = pd.concat(v).sort_index() if v else None; u = R.umbrales(v) if v is not None else None
            if u is None: umb[s] = None; continue
            exigir_vivo(dt.date.fromisoformat(u["sesion"]) - dt.timedelta(days=1)); umb[s] = u; o = R.operaciones(v)
            cerrados += [dict(simbolo=s, **{k: w for k, w in r.items() if w == w}) for r in o[o.dia > piso].to_dict("records")]
    return dict(umbrales=umb, cerrados=sorted(cerrados, key=lambda r: (r["dia"], r["simbolo"])))


def devuelve(fecha: dt.date, desde: str | None = None) -> dict[str, Any]:
    """Devolución del cierre, sólo en papel: señal de `fecha` para la próxima sesión y entradas y salidas de los días cerrados después de `desde`.
    Usa adentro 7 días de velas de 1 minuto y un año de 1 hora (ATR y marca de PÁNICO); sólo devuelve días que la puerta admite."""
    from . import devuelve_cierre as R
    exigir_vivo(fecha); f = int(fecha.strftime("%Y%m%d")); piso = max(desde or "", (fecha - dt.timedelta(days=DIAS_ATRAS + 1)).isoformat()); senal: dict[str, Any] = {}; cerrados: list[dict[str, Any]] = []
    dia = lambda s: _yahoo(s, "1d", "2y").pipe(lambda x: x.set_axis(x.index.normalize())).loc[lambda x: ~x.index.duplicated(keep="last")]
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        vol = [ex.submit(dia, s) for s in ("^VIX", "^VIX3M", "^VVIX")]; hora = {s: ex.submit(_yahoo, y, "60m", "1y") for s, y in YAHOO_DEVUELVE.items()}; minuto = {s: ex.submit(_yahoo, y, "1m", "7d") for s, y in YAHOO_DEVUELVE.items()}
    vix, v3, vv = (x.result() for x in vol); vix = vix[vix.index.isin(v3.index) & vix.index.isin(vv.index)]; miedo = R.motivos_miedo(vix, v3.c, vv.c)
    for s in R.INDICES:
        H, M = hora[s].result(), minuto[s].result(); T = sesiones_de_velas(H); T = T[T.fecha <= f]; dias = R.dias_de_velas(M)
        K = sesiones_de_velas(H[(H.index.hour < 16) | (H.index.hour >= 18)]).reindex(T.index); K["atr"] = T.atr; m = miedo.reindex(T.index); pan = (R.motivos_caida(K) >= 3) & (m >= 2)
        marca = pd.Series([None if np.isnan(x) else bool(p) for x, p in zip(m, pan)], T.fecha.to_numpy(), dtype=object); ses = T.set_index("fecha")
        cerradas = ses[[pd.Timestamp(str(x)) + pd.Timedelta(hours=16) <= M.index[-1] for x in ses.index]]; cerrados += [dict(indice=s, **r) for r in R.operaciones(dias, cerradas, marca) if r["dia"] > piso]
        z = dias.movimiento.get(f, np.nan) / ses.atr.get(f, np.nan); a = "SIN_DATO" if not np.isfinite(z) else {1: "COMPRAR", -1: "VENDER", 0: "NADA"}[R.lado(z)]
        senal[s] = dict(accion=a, movimiento_atr=round(float(z), 3) if np.isfinite(z) else None, panico=marca.get(f))
    return dict(sesion=fecha.isoformat(), senal=senal, cerrados=sorted(cerrados, key=lambda r: (r["dia"], r["indice"])))


# --- Boleta -----------------------------------------------------------------------------------------------------------------------------
MAX_SESIONES_IBS = 10      # la salida por tiempo de la regla congelada
TEMPORADA = {"DEUIDXEUR": ("EWG", "FESX"), "FRAIDXEUR": ("EWQ", "FESX"), "JPNIDXJPY": ("EWJ", "MNK"), "AUSIDXAUD": ("EWA", "SPI")}


def leer_papel(ruta: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()] if ruta.exists() else []


def senal_ibs(q: dict[str, Any], fecha: dt.date, entrada: str | None) -> tuple[str, float | None]:
    """Acción de IBS_US2. Sin la sesión de `fecha` no hay señal: una vela vieja nunca se usa callada."""
    from .senales import evaluar_ibs_dia
    if q["fecha"] != int(fecha.strftime("%Y%m%d")) or not np.isfinite(q["atr"]): return "SIN_DATO", None
    a, v = evaluar_ibs_dia(q["c"], q["h"], q["l"], entrada is not None)
    if a == "MANTENER" and np.busday_count(entrada, fecha.isoformat()) >= MAX_SESIONES_IBS: a = "CERRAR"
    return a, None if not np.isfinite(v) else round(v, 4)


def estado_vivo(fecha: dt.date, papel: list[dict[str, Any]], con_cripto: bool = True) -> dict[str, Any]:
    """Señales de `fecha` con el mismo formato que `estado_senales_fecha`. `papel` trae las posiciones abiertas de los días anteriores."""
    from .senales import en_ventana_temporada
    exigir_vivo(fecha); previos = [r for r in papel if r["fecha"] < fecha.isoformat()]; abiertas = previos[-1]["ibs_abiertas"] if previos else {}; avisos: list[str] = []; ibs = {}
    F = futuros(fecha)
    for s, e, m in (("YM", "DIA", "MYM"), ("RTY", "IWM", "M2K")):
        q = F[s]; a, v = senal_ibs(q, fecha, abiertas.get(s)); ibs[s] = dict(etf=e, micro=m, fecha_sesion=q["fecha"], precio_ref=q["c"], atr20=q["atr"], ibs=v, accion=a)
        if a == "SIN_DATO": avisos.append(f"{s}: no hay sesión del {fecha} (última {q['fecha']}); sin señal.")
        elif not q["completa"]: avisos.append(f"{s}: sesión en curso o de horario corto; la señal es provisoria.")
        elif fecha.weekday() == 4: avisos.append(f"{s}: los viernes Yahoo puede mostrar el precio de liquidación; confirmar el cierre en la plataforma.")
    act, dias = en_ventana_temporada(fecha); P = etf([x[0] for x in TEMPORADA.values()], fecha) if act else {}; tmp = {}
    for i, (e, f) in TEMPORADA.items():
        q = P.get(e, dict(fecha=None, c=0.0, atr=0.0)); a = "PLANO" if not act else ("CERRAR_VIERNES" if fecha.weekday() == 4 else "MANTENER_LARGO")
        tmp[i] = dict(etf=e, futuro=f, fecha_sesion=q["fecha"], precio_ref=q["c"], atr20=q["atr"], accion=a)
    c: dict[str, Any] = dict(accion="NO_CALCULADO"); rup: dict[str, Any] | None = None
    if con_cripto:
        ya = [x["dia"] for r in previos for x in r.get("ruptura_ny", [])]; rup = ruptura(fecha, max(ya) if ya else None)
        for s, u in rup["umbrales"].items():
            if u is None: avisos.append(f"RUPTURA_NY: faltan velas de {s}; sin umbral.")
            elif u["sesion"] < fecha.isoformat(): avisos.append(f"RUPTURA_NY: el umbral de {s} es para la sesión del {u['sesion']}; Binance todavía no publicó lo siguiente.")
        c = dict(accion="REBALANCEAR", **cripto(fecha))
        if c["excluidas"]: avisos.append(f"CRIPTO: fuera por ser activos tokenizados que no son cripto: {', '.join(c['excluidas'])}.")
        if c["dias_de_atraso"]: avisos.append(f"CRIPTO: último cierre publicado {c['cierre']} ({c['dias_de_atraso']} día(s) atrás).")
    ya = [x["dia"] for r in previos for x in r.get("devuelve_cierre", [])]; dev: dict[str, Any] | None = None
    try: dev = devuelve(fecha, max(ya) if ya else None)
    except Exception as e: avisos.append(f"DEVUELVE_CIERRE: no se pudo calcular ({type(e).__name__}: {e}); es una pista en papel y no afecta al resto.")
    if dev and (sin := [s for s, q in dev["senal"].items() if q["accion"] == "SIN_DATO"]): avisos.append(f"DEVUELVE_CIERRE: sin señal en {', '.join(sin)}; falta el tramo de 15:25 a 15:55 NY (sesión en curso, corta o sin velas).")
    return dict(fecha=fecha.isoformat(), ventana_temporada=dict(activa=bool(act), dias_desde_trimestre=dias), ibs_us2=ibs, temporada_intl4=tmp, cripto_combo=c, ruptura_ny=rup, devuelve_cierre=dev, avisos=avisos, ibs_abiertas_antes=abiertas)


def fila_papel(sen: dict[str, Any]) -> dict[str, Any]:
    """Renglón del registro en papel: señal, precio de referencia y posiciones que quedan. Sin resultados."""
    ab = dict(sen["ibs_abiertas_antes"])
    for s, q in sen["ibs_us2"].items():
        if q["accion"] == "COMPRAR": ab[s] = sen["fecha"]
        elif q["accion"] == "CERRAR": ab.pop(s, None)
    return dict(fecha=sen["fecha"], ibs={s: dict(accion=q["accion"], ibs=q["ibs"], precio=q["precio_ref"]) for s, q in sen["ibs_us2"].items()}, ibs_abiertas=ab,
                temporada=sen["ventana_temporada"]["activa"], cripto_cierre=sen["cripto_combo"].get("cierre"), cripto_pesos=sen["cripto_combo"].get("pesos", {}), ruptura_ny=(sen.get("ruptura_ny") or {}).get("cerrados", []),
                devuelve_cierre=(sen.get("devuelve_cierre") or {}).get("cerrados", []), devuelve_senal=(sen.get("devuelve_cierre") or {}).get("senal", {}), avisos=sen["avisos"])


def registrar(ruta: Path, fila: dict[str, Any]) -> bool:
    """Agrega el día una sola vez y en orden; lo ya anotado no se reescribe."""
    f = leer_papel(ruta)
    if f and f[-1]["fecha"] >= fila["fecha"]: return False
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as h: h.write(json.dumps(fila, ensure_ascii=False) + "\n")
    return True


# --- T en NQ ----------------------------------------------------------------------------------------------------------------------------
def _minutos(simbolo: str, consulta: str, iv: str = "1m") -> tuple[pd.DataFrame, pd.Timestamp, dict[str, Any]]:
    """Velas cerradas de Yahoo en hora de NY (la que se está formando se descarta), la hora del último dato y la ficha del mercado."""
    j = json.loads(_get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(simbolo)}?interval={iv}&{consulta}") or b"{}")["chart"]["result"][0]; q = j["indicators"]["quote"][0]
    t = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None); D = pd.DataFrame(dict(o=q["open"], h=q["high"], l=q["low"], c=q["close"], v=q["volume"]), index=t, dtype=float); D = D[D.o.notna()]; ult = D.index[-1]
    D = D[(D.index.second == 0) & (D.index + pd.Timedelta(iv.replace("m", "min")) <= ult.floor("min"))]; return D[~D.index.duplicated(keep="last")].fillna({"v": 0.0}), ult, j["meta"]


def _seguro_vix(hoy: dt.date) -> tuple[pd.Series, pd.Series]:
    """VIX al cierre y el «seguro» de la regla: futuro del VIX a 30 días contra el VIX, menos uno. Archivos diarios de CBOE."""
    v = pd.read_csv(io.BytesIO(_get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv") or b"")); v = pd.Series(v.CLOSE.to_numpy(float), pd.to_datetime(v.DATE)); C = []
    for k in range(-1, 4):
        m = pd.Period(hoy, "M") + k; p = (m + 1).start_time; vence = p + pd.Timedelta(days=(4 - p.dayofweek) % 7 + 14 - 30)          # 30 días antes del tercer viernes del mes siguiente
        for d in (vence, vence - pd.Timedelta(days=1)):
            b = _vx(d)
            if b is None: continue
            x = pd.read_csv(io.BytesIO(b)); C.append(pd.DataFrame(dict(d=pd.to_datetime(x["Trade Date"]), s=x.Settle.astype(float), v=d))); break
    q = pd.concat(C); q = q[(q.s > 0) & (q.v > q.d)].sort_values(["d", "v"]); q["k"] = q.groupby("d").cumcount(); a, b_ = (q[q.k == k].set_index("d") for k in (0, 1)); n = (a.v - a.index.to_series()).dt.days
    return v, ((a.s * (n / 30).clip(upper=1) + b_.s * (1 - n / 30).clip(lower=0)) / v - 1).dropna()


def _vx(d: pd.Timestamp) -> bytes | None:
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{d:%Y-%m-%d}.csv", headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r: return r.read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 404): return None          # ese día no vence ningún contrato
        raise


def _historia_t(hoy: dt.date, cache: Path) -> tuple[pd.DataFrame, frozenset[int]]:
    """Velas de NQ de las sesiones anteriores a hoy, en precios del contrato vigente, y las sesiones que hubo que armar con velas de 5 minutos.
    Hasta donde llega el archivo local de NT8, ése; después, Yahoo, que da 28 días de un minuto y 60 de cinco: lo que se baja queda guardado."""
    from . import boleta_t as T
    hoy_i = int(hoy.strftime("%Y%m%d")); g = cache / "NQ_1m.parquet"; ahora = int(dt.datetime.now(dt.timezone.utc).timestamp()); dia = 86400
    P = [_minutos("NQ=F", f"period1={ahora - (k + 7) * dia}&period2={ahora - k * dia}")[0] for k in (21, 14, 7, 0)]
    if g.exists(): P.insert(0, pd.read_parquet(g))
    U = pd.concat(P); U = U[~U.index.duplicated(keep="last")].sort_index(); U = U[T.sesiones(U.index) < hoy_i]; cache.mkdir(parents=True, exist_ok=True); U.to_parquet(g)
    c5 = _minutos("NQ=F", "range=60d", "5m")[0]; v5 = _minutos(f"NQ{T.contrato(hoy)}.CME", "range=60d", "5m")[0]; salto = (v5.c - c5.c).dropna().rolling(13, center=True, min_periods=1).median()          # Yahoo cambia de contrato en medio de una rueda: la diferencia va punto a punto
    f = ROOT / "data" / "m1nt8" / "NQ_M1_nonadj_utc.parquet"
    if not f.exists(): raise RuntimeError("falta data/m1nt8/NQ_M1_nonadj_utc.parquet: sin la historia de NT8 el módulo no se puede armar")
    d = pd.read_parquet(f, filters=[("datetime", ">=", pd.Timestamp(hoy) - pd.Timedelta(days=430))]); t = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); L = pd.DataFrame(dict(o=d.open, h=d.high, l=d.low, c=d.close, v=d.volume), dtype=float).set_axis(t).sort_index(); L = L[~L.index.duplicated(keep="last")]
    sl, su = T.sesiones(L.index), T.sesiones(U.index); L = L[sl < sl.max()]; fin = T.sesiones(L.index).max(); U = U[su > fin]; su = T.sesiones(U.index); n = pd.Series(1, su).groupby(level=0).size(); buenas = set(n[n > 1200].index) if len(n) else set()
    s5 = T.sesiones(c5.index); G = c5[(s5 > fin) & (s5 < hoy_i) & ~np.isin(s5, list(buenas))]; gruesas = frozenset(int(x) for x in np.unique(T.sesiones(G.index))); K = []
    for k in range(5): z = G if k == 0 else G.assign(o=G.c, h=G.c, l=G.c); K.append(z.assign(v=G.v / 5).set_axis(G.index + pd.Timedelta(minutes=k)))
    N = pd.concat([U[np.isin(su, list(buenas))], *K]).sort_index(); a = pd.Series(salto.to_numpy()[np.clip(np.searchsorted(salto.index, N.index, side="right") - 1, 0, None)], N.index); N[["o", "h", "l", "c"]] = N[["o", "h", "l", "c"]].add(a.where(a.abs() > 1, 0.0), axis=0); return _caja_entera(pd.concat([L, N])), gruesas


def _caja_entera(V: pd.DataFrame) -> pd.DataFrame:
    """Completa quietos los minutos sin operaciones entre la primera y la última vela de 09:30 a 16:00: en Yahoo a veces falta alguno y el módulo anula el día entero."""
    m = V.index.hour * 60 + V.index.minute; q = V[(m >= 570) & (m < 960)]; r = q.groupby(q.index.normalize()).apply(lambda x: pd.Series([x.index[0], x.index[-1], len(x)])); F = []
    for a, b, n in r.to_numpy():
        k = int((b - a) / pd.Timedelta(minutes=1)) + 1
        if 0 < k - n <= 15: F.append(pd.date_range(a, b, freq="min"))
    if not F: return V
    nuevos = V.index.append(F).unique().sort_values(); W = V.reindex(nuevos); c = W.c.ffill(); return W.assign(o=W.o.fillna(c), h=W.h.fillna(c), l=W.l.fillna(c), c=c, v=W.v.fillna(0.0))


def t_nq(cache: Path | None = None, memoria: dict[str, Any] | None = None, ahora: pd.Timestamp | None = None) -> dict[str, Any]:
    """La boleta de T para la sesión de hoy: estado, lado, precio, stop, objetivo, causas y micros. `memoria` guarda lo que no cambia en el día entre una consulta y otra."""
    from . import boleta_t as T
    cache = cache or ROOT / "data" / "vivo_t"; K = memoria if memoria is not None else {}; ahora = pd.Timestamp.now(tz="America/New_York").tz_localize(None) if ahora is None else ahora; hoy = ahora.date(); exigir_vivo(hoy); hoy_i = int(hoy.strftime("%Y%m%d")); R: dict[str, Any] = dict(fecha=hoy.isoformat(), hora_ny=f"{ahora:%H:%M}", contrato="MNQ " + T.contrato(hoy))
    if K.get("dia") != hoy_i:
        j = _minutos("SPY", "range=1d", "5m")[2]["currentTradingPeriod"]["regular"]; a, b = (pd.Timestamp(j[k], unit="s", tz="UTC").tz_convert("America/New_York").tz_localize(None) for k in ("start", "end")); K.clear(); K.update(dia=hoy_i, abre=a, cierra=b)
    if K["abre"].date() != hoy or K["cierra"].hour != 16: return R | dict(estado="NO_OPERA", motivo="mercado cerrado o media rueda")
    anterior = np.busday_offset(np.datetime64(hoy), -1, roll="backward").astype(object)
    if T.contrato(hoy) != T.contrato(anterior - dt.timedelta(days=0 if anterior.weekday() else 3)): return R | dict(estado="NO_OPERA", motivo="cambio de contrato, ayer u hoy")
    if "V" not in K:
        f = cache / "filas_modelo.parquet"; K["V"], K["gruesas"] = _historia_t(hoy, cache); K["vix"], K["seguro"] = _seguro_vix(hoy)
        if not f.exists():
            d = pd.read_parquet(ROOT / "data" / "m1nt8" / "NQ_M1_nonadj_utc.parquet", filters=[("datetime", ">=", pd.Timestamp("2010-01-01"))]); t = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); d = pd.DataFrame(dict(o=d.open, h=d.high, l=d.low, c=d.close, v=d.volume), dtype=float).set_axis(t); s = T.sesiones(t); T.filas_del_modelo(d[s < s.max()]).to_parquet(f)
        K["F"] = pd.read_parquet(f)
    cod = T.contrato(hoy); X = {s: _minutos(f"{s}{cod}.{'CBT' if s == 'YM' else 'CME'}", "range=2d") for s in ("NQ", "ES", "RTY", "YM")}; ult = X["NQ"][1]; R["demora_min"] = round((ahora - ult).total_seconds() / 60, 1); H = X["NQ"][0]; H = H[T.sesiones(H.index) == hoy_i]
    V = _caja_entera(pd.concat([K["V"], H])); Y = {s: x[0] for s, x in X.items()} | {"NQ": V}; faltan = sorted({int(x) for x in pd.bdate_range(K["V"].index[-1].normalize() - pd.Timedelta(days=30), pd.Timestamp(hoy) - pd.Timedelta(days=1)).strftime("%Y%m%d")} - set(T.sesiones(K["V"].index).tolist())); R["sesiones_sin_velas"] = faltan; K["hoy"], K["ultima"] = V, ult
    ca = lambda m, l: T.causas(Y, K["vix"], K["seguro"], hoy_i, m, l, set())
    if ahora < K["abre"] + pd.Timedelta(minutes=30): return R | dict(estado="ANTES", causas={n: ca(570, l) for n, l in (("compra", 1), ("venta", -1))})
    if ahora >= K["cierra"]: return R | dict(estado="CERRO", motivo="la rueda terminó")
    if R["demora_min"] > 25: return R | dict(estado="SIN_DATO", motivo=f"último precio de las {ult:%H:%M}")
    e = T.entrada(V, K["F"], K["gruesas"])
    if e is None: return R | dict(estado="ESPERA", motivo=f"sin entrada hasta las {ult:%H:%M}")
    c = ca(e["minuto"], e["lado"]); p = T.puntaje(c); tarde = (ahora - e["hora"]).total_seconds() / 60; R["ultimo"] = float(H.c.iloc[-1]); estado = "TERMINADA" if e["terminada"] else "ENTRAR" if tarde <= TARDE_MAX else "TARDE"
    return R | dict(estado=estado, tarde_min=round(tarde, 1), causas=c, puntaje=p, micros=T.micros(p), **{k: v for k, v in e.items() if k not in ("hora", "terminada")}, hora=f"{e['hora']:%H:%M}")


def canasta_nq(cache: Path | None = None, memoria: dict[str, Any] | None = None, ahora: pd.Timestamp | None = None) -> dict[str, Any]:
    """T, R y Z juntas, un micro cada una (docs/research/canasta_intradia_t_20261228/): lo de `t_nq` más el estado de R y de Z."""
    from . import boleta_t as T
    K = memoria if memoria is not None else {}; K.pop("hoy", None); r = t_nq(cache, K, ahora); r["micros"] = 1
    if "hoy" not in K or r["estado"] == "SIN_DATO": return r | dict(R=None, Z=None)
    V, ult = K["hoy"], K["ultima"]; ahora = pd.Timestamp.now(tz="America/New_York").tz_localize(None) if ahora is None else ahora; abierta = ult >= K["abre"]
    if "z" not in K: K["z"] = T.z_armada(V[V.index < K["abre"]])
    def pata(k: str) -> dict[str, Any]:
        if not abierta: return dict(estado="ARMADA" if k == "Z" and K["z"] else "NO_OPERA" if k == "Z" else "ANTES", **(dict(media=K["z"], stop_puntos=T._tic(T.STOP_RZ * T.ancho_medio(V, K["dia"]))) if k == "Z" and K["z"] else {}))
        e = T.acompanante(k, V); tarde = (ahora - (K["abre"].normalize() + pd.Timedelta(minutes=e["minuto"]))).total_seconds() / 60 if e else 0.0
        if e is None: return dict(estado="ESPERA" if ult < K["abre"].normalize() + pd.Timedelta(hours=11) and k == "R" else "NO_OPERA")
        return e | dict(estado="TERMINADA" if e["terminada"] else "ENTRAR" if tarde <= TARDE_MAX else "TARDE", tarde_min=round(tarde, 1))
    return r | dict(R=pata("R"), Z=pata("Z"), ultimo=float(V.c.iloc[-1]))
