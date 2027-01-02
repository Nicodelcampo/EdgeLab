"""Baja lo que usan las mediciones de esta carpeta. Uso: python bajar.py <seis.pkl> <viejo.pkl> <us.zip>. K68: no baja futuros.
`us.zip`: Kaggle borismarjanovic/price-volume-data-for-all-us-stocks-etfs (500 MB, acciones y fondos de EE. UU. ajustados, 2005 a 2017-11). Granos 2000-2021: Kaggle mattiuzc/commodity-futures-price-history."""
import concurrent.futures as cf
import io
import re
import sys
import zipfile

import pandas as pd

from edgelab.sdk.acciones_ar import bajar

LOCAL = "GGAL YPFD BMA PAMP BBAR CEPU TGSU2 TECO2 LOMA EDN SUPV CRES IRSA".split(); ADR = "GGAL YPF BMA PAM BBAR CEPU TGS TEO LOMA EDN SUPV CRESY IRS".split()
CED = "AAPL AMZN MSFT GOOGL TSLA NVDA META BABA MELI KO VALE PBR ITUB BBD XOM JNJ WMT DIS PG INTC AMD C JPM PFE T VZ GE X HMY GOLD B NKE MCD V MA BA CAT CVX WFC BAC NFLX ADBE PYPL CRM ORCL CSCO IBM MMM PEP SBUX TGT COST ABEV GGB SID TXR NOK SONY TM HMC BIDU JD GLOB DESP ABT MRK LLY UNH FCX RIO BP SLB HAL BBVA SAN AZN NVS GSK QCOM TXN AVGO MU SPY QQQ DIA IWM EEM EWZ XLE XLF COIN MSTR SHOP UBER ARKK PAAS NEM LMT RTX DE HON AXP GS MO KMB CL DOW DD".split()
BRASIL = "VALE PBR PBR-A ITUB BBD BBDO BSBR ABEV GGB SID CIG SBS UGP VIV TIMB BAK SUZ PAGS STNE XP NU EBR ELP BRFS ERJ".split()
FONDOS = "ADX PDI UTF GOF PTY BST NVG NAD HYT GDV ETV ETY USA AOD GAB NEA NZF VMO NAC MQY MYI BTZ PFN JFR EAD TEI AWF KTF VKQ IQI MHD PML PMO PCN PCM PFL PHK BGT FRA EFR EVN MFM MMD NUV NMZ RQI RNP RVT GAM TY CET EXG EOS EOI ETG ETB BDJ BOE BGY CII GGT HIO HIX MIN DSU".split()
US = sorted({*ADR, *CED, *BRASIL, *FONDOS, "CORN", "SOYB", "WEAT"}); claves = ["stocks/" + x for x in LOCAL] + ["cedears/" + x for x in CED] + ["usa_stocks/" + x for x in US] + ["bonds/" + x for x in "GD30 GD35 GD38 GD41 AL30 AL35 AE38 AL41".split()]


def una(k):
    try: return k, bajar(k)
    except (OSError, KeyError, ValueError): return k, None                                     # la fuente no tiene ese símbolo


with cf.ThreadPoolExecutor(6) as ex: D = {k: v for k, v in ex.map(una, claves) if v is not None}
pd.to_pickle(D, sys.argv[1]); z = zipfile.ZipFile(sys.argv[3]); N = {m[1].upper(): n for n in z.namelist() if (m := re.search(r"/([\w\-.]+)\.us\.txt$", n))}
V = {s: pd.read_csv(io.StringIO(t))[["Date", "Close", "Volume"]] for s in US if s in N and (t := z.read(N[s]).decode())}; pd.to_pickle(V, sys.argv[2]); print(len(D), "series de data912;", len(V), "del archivo viejo")
