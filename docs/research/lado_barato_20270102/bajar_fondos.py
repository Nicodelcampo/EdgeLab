"""Baja los fondos cerrados de la réplica y los ADR con apertura. Uso: python bajar_fondos.py <us.zip> <salida.pkl>. K68: sin futuros."""
import concurrent.futures as cf
import io
import re
import sys
import zipfile

import pandas as pd

from edgelab.sdk.acciones_ar import bajar

MUNI = "NXP NXR NIM NXN NXC NAN NKX NRK NXJ NQP NOM MYN MYJ MPA MIY MUE MVF MVT MQT BFK BTT BKN BYM BAF MUA MUC MUS MUJ MUH MFL MHN MHI EIM ENX EOT EVM VGM VPV VCV VTN PMX PYN PNF PCQ PCK PZC PNI DSM LEO DMF KSM MAV MIO NBH AFB CMU MFM SBI MMU MHF MNP DTF VFL".split()
RENTA = "AVK NCV NCZ CHI CHY BHK BIT BLW DHY DHF ERC EHI ESD GHY ISD HPI HPF HPS PDT FFC PFD PFO FLC JPC JPS JPI LDP PSF DSL DBL FTF FAX FCO IGR MMT MGF MSD EDD NHS PHD HNW PPR VVR JRO JQC JSD ARDC ACP KIO WIA WIW TSI BGB BSL BGX GBAB BBN GIM JGH EFT EFF EFL FHY HYI KMM KHI MCI MPV INSI IVH VBF VTA VLT XFLT CIK DUC PAI BKT HYB EVG EVF FSD FPF FMY".split()
ACC = "BME BCX BGR DPG DNP DDF EVT ETJ ETW GRX GLU GDL GCV HTD HTY HQH HQL THQ THW IGD IGA IAE IHD JCE JTA JTD DIAX QQQX SPXX BXMX NFJ LGI MGU MXF NIE PEO RFI SOR STK TDF TWN UTG ZTR ZF KYN TYG NTG FEI FIF FEN CEM EMO CTR CRF CLM DIV ASG BIF BTO CHN CAF CEE EEA GF IIF JOF KF LDF MSF SWZ TTF TKF IRL SPE FUND SCD FMO FGB FFA FAM ERH AGD AOD BUI CBA GGZ GNT GGN JRS JRI JMF LCM MCN NRO IGI NML SRV TTP TPZ".split()
MUNI = [x for x in MUNI if x != "MFM"]; RENTA = [x for x in RENTA if x != "EVG"]; ACC = [x for x in ACC if x not in {"AOD", "DIV"}]; GRUPOS = (MUNI, RENTA, ACC)
ADR = "GGAL YPF BMA PAM BBAR BFR CEPU TGS TEO LOMA EDN SUPV CRESY IRS".split()


def una(k):
    try: return k, bajar("usa_stocks/" + k).drop_duplicates("date").set_index("date").c.astype(float)
    except (OSError, KeyError, ValueError): return k, None


def de_copia(carpeta):
    """Lo mismo que deja este programa, desde la copia privada de Kaggle (`fondos_replica_*.parquet`)."""
    a, b = (pd.read_parquet(f"{carpeta}/fondos_replica_{n}.parquet") for n in ("nuevo", "viejo")); return {"nuevo": {s: x.set_index("date").c for s, x in a.groupby("s")}, "viejo": {s: x.drop(columns="s").reset_index(drop=True) for s, x in b.groupby("s")}}


if __name__ == "__main__":
    q = sorted({x for g in GRUPOS for x in g})
    with cf.ThreadPoolExecutor(6) as ex: N = {k: v for k, v in ex.map(una, q + ["MUB", "HYG", "SPY"]) if v is not None and len(v)}
    z = zipfile.ZipFile(sys.argv[1]); I = {m[1].upper(): n for n in z.namelist() if (m := re.search(r"/([\w\-.]+)\.us\.txt$", n))}; V = {s: pd.read_csv(io.StringIO(t)) for s in {*q, *ADR, "MUB", "HYG", "SPY"} if s in I and (t := z.read(I[s]).decode())}
    pd.to_pickle({"nuevo": N, "viejo": V}, sys.argv[2]); print("pedidos", len(q), "nuevo", len(N), "viejo", len(V), [s for s in ADR if s in V], {n: sum(x in N or x in V for x in g) for n, g in zip("mra", GRUPOS)})
