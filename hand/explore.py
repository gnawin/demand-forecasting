# %%

import pandas as pd
from pathlib import Path

Path.cwd()

import sys

sys.executable
# %%
df = pd.read_csv("data/raw/ENAGAD.csv", skiprows=25)
print(df.shape)
print(df.dtypes)
df.head()
df = df.rename(columns={"PROC;": "PROC"})
df["PROC"] = df["PROC"].str.rstrip(";")
df["GASDAY"] = pd.to_datetime(df["GASDAY"])
nl = df[df["COUNTRY"] == "NL"]
print(nl.shape)  # 4138
nl[nl["GASDAY"] == "2015-01-01"]["DIS"]  # 941.867
nl["PROC"].value_counts()
nl["DIS"].isna().sum()  # 0
(nl["GASDAY"].max() - nl["GASDAY"].min()).days + 1  # 4138
nl.groupby("YEAR")["DIS"].sum() / 1e3  # TWh
# %%

heat = pd.read_parquet("data/processed/heat.parquet")
print(heat.shape)
print(heat.dtypes)
heat.head()
heat["gasday"] = heat.index.tz_convert("Europe/Amsterdam").tz_localize(None).normalize()

# %%
m = pd.merge(nl[["GASDAY", "DIS"]], heat, left_on="GASDAY", right_on="gasday")
# %%
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(12, 4))
ax.plot(m["GASDAY"], m["value"])
# ax.scatter(x, y, s=4, alpha=0.4)
ax.set_xlabel("Date")
ax.set_ylabel("GWh/day")
# ax.axvspan(start_date, end_date, alpha=0.2)
# %%

old = m[m["year"] <= 2021]
new = m[m["year"] >= 2022]

fig, ax = plt.subplots(figsize=(8, 6))

ax.scatter(old["temp_c"], old["value"], s=4, alpha=0.4, label="2015–2021")
ax.scatter(new["temp_c"], new["value"], s=4, alpha=0.4, label="2022–2025")
ax.legend()
ax.set_xlabel("Temperature (°C)")
ax.set_ylabel("GWh/day")
# %%
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 6), sharex="col")
c18 = m[(m["GASDAY"] >= "2018-02-10") & (m["GASDAY"] <= "2018-03-18")]
c21 = m[(m["GASDAY"] >= "2021-01-24") & (m["GASDAY"] <= "2021-02-28")]
ax1.plot(c18["GASDAY"], c18["temp_c"])
ax3.plot(c18["GASDAY"], c18["value"])
ax1.axvspan(pd.Timestamp("2018-02-24"), pd.Timestamp("2018-03-04"), color="white", alpha=0.25)
ax3.axvspan(pd.Timestamp("2018-02-24"), pd.Timestamp("2018-03-04"), color="white", alpha=0.25)
ax1.set_ylabel("Temperature (°C)")

ax2.plot(c21["GASDAY"], c21["temp_c"])
ax4.plot(c21["GASDAY"], c21["value"])
ax2.axvspan(pd.Timestamp("2021-02-07"), pd.Timestamp("2021-02-14"), color="white", alpha=0.25)
ax4.axvspan(pd.Timestamp("2021-02-07"), pd.Timestamp("2021-02-14"), color="white", alpha=0.25)
ax3.set_ylabel("GWh/day")

fig.autofmt_xdate()
# %%
ref = pd.read_csv("data/reference/nedu_annual_volumes.csv")
ref = ref.set_index("year")
ref["profile_twh"] = (ref["g1a_mln_m3"] + ref["g2_mln_m3"]) * 35.17 / 3600
nl_dis = nl.groupby("YEAR")["DIS"].sum() / 1e3

ref["profile_twh"] / nl_dis
share = (ref["profile_twh"] / nl_dis).dropna()

# %%

(m["GASDAY"] >= "2015-01-07") & (m["GASDAY"] <= "2025-12-31")

# %%
from hand.data import load_nl

data_nl = load_nl()

# %%
