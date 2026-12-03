# %%
import numpy as np
import pandas as pd


def nrmse(measured, predicted):

    daily_e = predicted - measured
    rmse = np.sqrt(np.mean(daily_e**2))

    result = rmse / np.mean(measured)

    return result


measured = pd.Series([100, 200, 300])
predicted = measured * 1.1

nrmse(measured, predicted)

# %%


def nrmse_heat(df):
    new = df[df["GASDAY"].dt.month.isin([10, 11, 12, 1, 2, 3])]
    result = nrmse(new["value"], new["pred"])
    return result


# %%
toy = pd.DataFrame(
    {
        "GASDAY": pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03", "2020-07-01", "2020-07-02", "2020-07-03"]),
        "value": [100, 200, 300, 100, 200, 300],
    }
)
toy["pred"] = toy["value"] * 1.1
toy.loc[3:, "pred"] = 999

nrmse_heat(toy)


# %%
def cold_spell_bias(df, start, end):

    df = df[(df["GASDAY"] >= start) & (df["GASDAY"] <= end)]
    result = (np.mean(df["pred"]) - np.mean(df["value"])) / np.mean(df["value"])

    return result


print(cold_spell_bias(toy, "2020-01-01", "2020-01-03"))
print(cold_spell_bias(toy, "2020-07-01", "2020-07-03"))


# %%


def peak_week_bias(df):
    df = df.sort_values("GASDAY")
    df = df.reset_index(drop=True)
    end = df["value"].rolling(7).mean().idxmax()
    df = df.loc[end - 6 : end]
    result = cold_spell_bias(df, df["GASDAY"].iloc[0], df["GASDAY"].iloc[-1])
    return result


toy2 = pd.DataFrame(
    {
        "GASDAY": pd.date_range("2020-01-01", periods=10),
        "value": [100, 100, 500, 500, 500, 500, 500, 500, 500, 100],
    }
)
toy2["pred"] = toy2["value"] * 1.2
toy2.loc[[0, 1, 9], "pred"] = 999

peak_week_bias(toy2)


# %%
def nrmse_cold10(df, threshold):
    df = df[df["temp_c"] <= threshold]

    return nrmse(df["value"], df["pred"])


toy["temp_c"] = [-2, 0, 1, 18, 20, 22]
nrmse_cold10(toy, 3.0)

# %%
