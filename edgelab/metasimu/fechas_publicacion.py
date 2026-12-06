"""Año aproximado en que cada regla del catálogo del meta-simulador quedó descrita en público (auditoría Claude 2026-11-28).

Sirve para el «generador fechado»: en el origen T_k sólo se habilitan las reglas que alguien podía conocer antes de T_k. Así el catálogo
deja de contener conocimiento del futuro: por ejemplo, TSMOM (Moskowitz, Ooi y Pedersen, borrador de 2010) no existe en un origen de 2008.

Los años son aproximados y conservadores: el de la primera descripción pública conocida, de libro o paper. Ninguno se eligió mirando
retornos. Una regla sin año queda bloqueada (`ValueError`) para no colarla sin fecha.
"""
from __future__ import annotations

ANIO = {
    # Reversión a la media (Lehmann 1990; Connors 2004–2009; IBS ~2011)
    "IBS": 2011, "RSI2": 2004, "RSI5": 2004, "D7": 2009, "Z3_MR": 1990, "FADE_ATR": 1990, "PB_SMA20": 2000,
    # Tendencia y rupturas (Donchian/Turtles 1983, Keltner 1960, Crabel 1990, MOP 2010)
    "DONCH20": 1983, "DONCH50": 1983, "DONCH20_C": 1983, "DONCH50_C": 1983, "TSMOM21": 2010, "TSMOM63": 2010, "TSMOM126": 2010,
    "EMA10_40": 1980, "EMA20_100": 1980, "KELT20": 1960,
    # Volatilidad (Crabel 1990; Connors 2008; Barroso y Santa-Clara 2015)
    "NR_BO": 1990, "VOL_PANIC": 2008, "VOL_SPIKE": 2008, "LOWVOL_MOM": 2015, "HIGHVOL_MR": 2008,
    # Calendario y sesión (Ariel 1987; French 1980; Turnaround Tuesday ~2008; deriva nocturna Cliff et al. 2008)
    "TOM": 1987, "MIDMO": 1987, "TURN_TUE": 2008, "MON_EFF": 1980,
    # Primas nuevas de MOTOR_V4_PRIMAS (2026-12-05): Ariel 1990 (víspera de feriado), Bouman y Jacobsen 2002 (Halloween), Lucca y
    # Moench 2011 (deriva pre-FOMC, informe del NY Fed), Cieslak, Morse y Vissing-Jorgensen
    # (ciclo FOMC; borrador 2014, se toma 2016 por prudencia), Fama y Bliss 1987 / Campbell y Shiller 1991 (pendiente de la curva)
    "PREHOL": 1990, "HALLOWEEN": 2002, "PREFOMC": 2011, "FOMCCYC": 2016, "TERM": 1991,
    # Intradía H1
    "H1_IBS": 2011, "H1_RSI3": 2004, "H1_RSI6": 2004, "H1_Z6": 1990, "H1_FADE_2ATR": 1990, "H1_DONCH12": 1983, "H1_DONCH24": 1983,
    "H1_DONCH48": 1983, "H1_EMA8_32": 1980, "H1_EMA24_96": 1980, "H1_TSMOM24": 2010, "H1_ORB_NY": 1990, "H1_ORB_LON": 1990,
    "H1_NR_BO": 1990, "H1_PANIC_REV": 2008, "H1_HIGHVOL_REV": 2008, "H1_RTH_NY": 2008, "H1_OVN": 2008,
    # Multi-activo (Asness, Moskowitz y Pedersen 2013; Moskowitz y Grinblatt 1999; Frazzini y Pedersen ~2010; Qian 2005)
    "XASSET_XSMOM": 2013, "XASSET_XSREV": 1990, "XASSET_LOWVOL_BETA": 2010, "XASSET_EQ_BOND_ROT": 2000, "XASSET_EQ_GOLD_ROT": 2000,
    "XASSET_SECT_MOM": 1999, "XASSET_SECT_REV": 1990, "XASSET_RISK_PARITY": 2005, "XASSET_BOND_TOM": 2012,
    "XASSET_ALL_XSMOM": 2013, "XASSET_ALL_XSREV": 1990, "XASSET_INTL_MOM": 1999, "XASSET_INTL_REV": 1990, "XASSET_FX_MOM": 2012,
    # Reglas D1 transferidas desde SQX (2003-2011), Mini-Builder bloques nativos y AlgoCloud SCORES (2026-12-05)
    "SQX_STOP_BB_HL": 1992, "SQX_STOP_KC_ATR": 1990, "SQX_STOP_NR7_BO": 1990, "SQX_STOP_RANGE_BO": 1990,
    "MB_IBS_NATIVO": 2011, "MB_TOM_VENTANA": 1987,
    "XSEC_AC_ROC": 1999, "XSEC_AC_NEG_RSI": 1990, "XSEC_AC_LINREG_SLOPE": 1995, "XSEC_AC_REL_STRENGTH": 1999,
}


def anio_regla(rule_name: str) -> int:
    """Año de la regla a partir de su nombre del catálogo (sin sufijo de lado ni de horizonte)."""
    base = rule_name.removeprefix("NULL_").removeprefix("NULO_SIM_").removeprefix("NULO_DIR_")
    for k in sorted(ANIO, key=len, reverse=True):
        if base == k or base.startswith(k + "_"):
            return ANIO[k]
    raise ValueError(f"regla sin año de publicación: {rule_name}")


def habilitada(rule_name: str, origen_ymd: int) -> bool:
    """True si la regla ya era pública antes del año del origen."""
    return anio_regla(rule_name) < origen_ymd // 10000
