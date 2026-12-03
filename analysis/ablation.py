# %%
"""Which of the 17 terms between the 7-term and the 24-term linear model matter?

Written by Claude on 2026-11-26 at the user's request. Not hand-written by the user.
Reuses the user's hand-written functions in hand/model.py (table, split, fit, rescale,
metrics); only the feature columns and the bookkeeping below are new.

Two measurements per group of terms, because they can disagree:
  add-one  : 7-term model + this group only   -> how much does the error fall?
  drop-one : 24-term model - this group only  -> how much does the error rise?
"""

import numpy as np
import pandas as pd

from hand.data import load_nl
from hand.model import COLS, build_table, evaluate, forward_years, loyo_years

LOYO_YEARS = range(2015, 2026)
FORWARD_YEARS = range(2018, 2024)
HEATING_THRESHOLD = 15.5


def heating_degrees(temperature):
    return np.maximum(0, HEATING_THRESHOLD - temperature)


# %% The 17 extra terms, in five groups
def add_extra_features(m):
    m = m.copy()

    # Group 1: temperature two and three days earlier.
    # Shifted on the continuous daily series, so the first days of a year use the
    # last days of the year before. Temperature only, no demand.
    # build_table() has already dropped the first six days of 2015, so the shifts are taken
    # on the full series from load_nl() and then matched back by date.
    full = load_nl().sort_values("GASDAY").reset_index(drop=True)
    full["h_T2"] = heating_degrees(full["temp_c"].shift(2))
    full["h_T3"] = heating_degrees(full["temp_c"].shift(3))
    m = m.merge(full[["GASDAY", "h_T2", "h_T3"]], on="GASDAY", how="left")

    # Group 2: the publisher's own effective temperature (column `tac`, already in the table).
    # It blends temperature, wind and sun of the current hour and the two previous days.
    m["h_tac"] = heating_degrees(m["tac"])

    # Group 3: wind and sun as stand-alone terms.
    # `wind_ms` on its own (the 7-term model only has wind x heating degrees).
    # Sun only on days that need heating: ghi x [heating degrees > 0].
    m["ghi_heating"] = m["ghi_wm2"] * (m["h_temp"] > 0).astype(int)

    # Group 4: a different heating response at weekends.
    m["weekend_h"] = m["weekend"] * m["h_temp"]

    # Group 5: one 0/1 column per month, February to December (January is the base).
    month = m["GASDAY"].dt.month
    for k in range(2, 13):
        m[f"month_{k}"] = (month == k).astype(int)

    return m


GROUPS = {
    "earlier temperatures (2 and 3 days back)": ["h_T2", "h_T3"],
    "publisher's effective temperature": ["h_tac"],
    "wind alone, sun on heating days": ["wind_ms", "ghi_heating"],
    "weekend x heating degrees": ["weekend_h"],
    "month of the year": [f"month_{k}" for k in range(2, 13)],
}

ALL_EXTRA = [col for cols in GROUPS.values() for col in cols]
COLS_24 = COLS + ALL_EXTRA


# %% One row of results for one list of columns
def score(m, cols):
    loyo = evaluate(m, LOYO_YEARS, loyo_years, cols).mean()
    forward = evaluate(m, FORWARD_YEARS, forward_years, cols).mean()
    return {
        "terms": len(cols),
        "loyo_nrmse_all": loyo["nrmse_all"],
        "loyo_nrmse_cold10": loyo["nrmse_cold10"],
        "loyo_peak_week": loyo["peak_week"],
        "loyo_cold_spell_2018": loyo["cold_spell_2018"],
        "loyo_cold_spell_2021": loyo["cold_spell_2021"],
        "forward_nrmse_all": forward["nrmse_all"],
    }


def run_ablation(m):
    rows = {}
    rows["7 terms"] = score(m, COLS)
    for name, cols in GROUPS.items():
        rows[f"7 + {name}"] = score(m, COLS + cols)
    for name, cols in GROUPS.items():
        rows[f"24 - {name}"] = score(m, [c for c in COLS_24 if c not in cols])
    rows["24 terms"] = score(m, COLS_24)
    return pd.DataFrame(rows).T


# %% Run
table = add_extra_features(build_table())
assert len(table) == 4012 and table[COLS_24].isna().sum().sum() == 0

results = run_ablation(table)
results.to_csv("ablation_7_to_24.csv")
print(results.round(4).to_string())

# %%
