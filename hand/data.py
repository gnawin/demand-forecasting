# %%
import pandas as pd


def load_nl():
    df = pd.read_csv("data/raw/ENAGAD.csv", skiprows=25)

    df = df.rename(columns={"PROC;": "PROC"})
    df["PROC"] = df["PROC"].str.rstrip(";")
    df["GASDAY"] = pd.to_datetime(df["GASDAY"])
    nl = df[df["COUNTRY"] == "NL"]

    heat = pd.read_parquet("data/processed/heat.parquet")

    heat["gasday"] = heat.index.tz_convert("Europe/Amsterdam").tz_localize(None).normalize()

    m = pd.merge(nl[["GASDAY", "DIS"]], heat, left_on="GASDAY", right_on="gasday")

    m = m.drop(columns=["gasday", "DIS"])

    return m


# %%
