import numpy as np
import pandas as pd
import pytest

from demand_forecasting.align import daily_grid
from demand_forecasting.behaviour import response_design, yearly_response
from demand_forecasting.extract_volumes import parse_annual_page
from demand_forecasting.features import build_features
from demand_forecasting.forward import forward_wins, forward_years
from demand_forecasting.gates import gate_a_row, gate_b
from demand_forecasting.gxx import parse_gxx
from demand_forecasting.hourly_output import distribute_hourly
from demand_forecasting.learned import (
    daily_lags,
    linear_features,
    linear_prediction,
    model_prediction,
    normalized_target,
)
from demand_forecasting.model_comparison import closest_years, hybrid_gain
from demand_forecasting.reconstructions import compare_window, reconstruct
from demand_forecasting.scope import profile_scope, scope_statistics
from demand_forecasting.share_sensitivity import set_profile_share
from demand_forecasting.work_metrics import nrmse, score_year, summarize


def test_extract_published_rows_and_leave_unavailable_fields_missing():
    rows = parse_annual_page(
        "2015 0,935 0,935 2015 0,983 17,2%\n2015 8856 3097 2015 9470 3313\n2016 0.986 0.963 2016 0.995 11.8%\n"
    )
    assert rows[2015] == {
        "g1a_mln_m3": 8856,
        "g2_mln_m3": 3097,
        "weather_corrected_volume_mln_m3": 12783,
        "mcf_year_mean": 0.983,
        "mismatch_pct": 17.2,
    }
    assert "g1a_mln_m3" not in rows[2016]
    assert rows[2016]["mcf_year_mean"] == 0.995


def test_scope_preserves_published_category_volumes_and_measured_residual():
    frame = pd.DataFrame(
        {
            "year": [2015] * 4,
            "value": [10.0, 11.0, 12.0, 13.0],
            "G1A": [1.0, 2.0, 3.0, 4.0],
            "G2A": [4.0, 3.0, 2.0, 1.0],
            "temp_c": [15.5, 14.5, 13.5, 12.5],
        }
    )
    volumes = pd.DataFrame({"year": [2015], "g1a_mln_m3": [1.0], "g2_mln_m3": [2.0]})
    split, annual = profile_scope(frame, volumes)
    expected = (frame["G1A"] / 10 + frame["G2A"] / 5) * 35.17 / 3.6
    np.testing.assert_allclose(split["profile_part"], expected)
    np.testing.assert_allclose(split["rest"] + split["profile_part"], frame["value"])
    assert annual.iloc[0]["profile_twh"] == pytest.approx(3 * 35.17 / 3600)
    assert annual.iloc[0]["share"] == pytest.approx(expected.sum() / 46)
    stats = scope_statistics(split)
    assert stats.loc[stats["series"].eq("value"), "slope_gwh_day_degree"].iloc[0] == pytest.approx(1)
    with pytest.raises(ValueError, match="Incomplete"):
        profile_scope(frame.assign(G1A=np.nan), volumes)


@pytest.mark.parametrize("separator,decimal", [(",", "."), (";", ",")])
def test_legacy_gxx_explicit_clock_and_decimal_formats(separator, decimal):
    text = separator.join(["", "", "Code", "GXX_TST", "GXX_RER", "GXX_TOP"]) + "\n"
    text += (
        separator.join(
            [
                "1-1-2018 7:00",
                "",
                "",
                "11.5".replace(".", decimal),
                "8.5E-06".replace(".", decimal),
                "0.00004".replace(".", decimal),
            ]
        )
        + "\n"
    )
    frame = parse_gxx(text)
    assert frame.index[0] == pd.Timestamp("2018-01-01 05:00Z")
    np.testing.assert_allclose(frame.iloc[0], [11.5, 8.5e-6, 0.00004])
    with pytest.raises(ValueError, match="unique"):
        parse_gxx(text + text.splitlines()[1] + "\n")


def daily_fixture():
    index = daily_grid(2018, "Europe/Amsterdam", 6).append(daily_grid(2019, "Europe/Amsterdam", 6))
    day = np.arange(len(index))
    temperature = 10 + 9 * np.sin(day * 2 * np.pi / 365.25)
    frame = pd.DataFrame(
        {
            "year": index.tz_convert("Europe/Amsterdam").year,
            "temp_c": temperature,
            "tac": temperature - 2,
            "wind_ms": 3 + np.cos(day / 5),
            "ghi_wm2": 100 + 20 * np.sin(day / 8),
            "value": 20 + 4 * np.maximum(0, 15.5 - temperature),
            "G1A": 1.0,
            "G2A": 1.0,
            "NEDU": 1.0,
            "GXX": 1.0,
        },
        index=index,
    )
    frame = daily_lags(build_features(frame, "daily", "Europe/Amsterdam"))
    frame["profile_part"] = 10.0
    frame["rest"] = frame["value"] - frame["profile_part"]
    return frame


def test_continuous_weather_lags_and_frozen_features():
    frame = daily_fixture()
    jan1 = frame.loc[frame["year"] == 2019].index[0]
    previous = frame.loc[frame["year"] == 2018].iloc[-1]["temp_c"]
    assert frame.loc[jan1, "T1"] == previous
    assert frame.index[0].tz_convert("Europe/Amsterdam").day == 7
    features = linear_features(frame)
    heat = np.maximum(0, 15.5 - frame["temp_c"])
    np.testing.assert_allclose(features["heat_squared"], heat**2)
    np.testing.assert_allclose(features["ghi_heat"], heat * frame["ghi_wm2"])
    assert "value" not in features and "rest" not in features
    np.testing.assert_allclose(normalized_target(frame).groupby(frame["year"]).mean(), 1)


def test_reconstructions_preserve_annual_total_and_do_not_leak_heldout_daily_demand():
    frame = daily_fixture()
    train, test = frame.loc[frame["year"] == 2018], frame.loc[frame["year"] == 2019]
    methods = ["R1", "R2", "R3", "R4", "R5"]
    pred = reconstruct(train, test.drop(columns=["value", "rest"]), test["value"].sum(), methods)
    np.testing.assert_allclose(pred.sum(), test["value"].sum())
    changed = frame.copy()
    changed.loc[test.index, "value"] = test["value"].to_numpy()[::-1]
    changed["rest"] = changed["value"] - changed["profile_part"]
    _, original = compare_window(frame, [2018, 2019], methods, [])
    _, perturbed = compare_window(changed, [2018, 2019], methods, [])
    np.testing.assert_allclose(original.loc[test.index, methods], perturbed.loc[test.index, methods], rtol=0, atol=1e-9)
    with pytest.raises(ValueError, match="disjoint"):
        linear_prediction(train, train.drop(columns="value"))
    with pytest.raises(ValueError, match="daily demand"):
        reconstruct(train, test, test["value"].sum(), methods)


def test_metrics_on_measured_peak_fixed_windows_and_yearwise_summary():
    frame = daily_fixture().loc[lambda f: f["year"] == 2018]
    prediction = frame["value"] * 1.1
    spells = [{"start": "2018-02-24", "end": "2018-03-04"}]
    score = score_year(frame, prediction, frame["temp_c"].quantile(0.1), spells)
    assert score["peak_week"] == pytest.approx(0.1)
    assert score["cold_spell_2018"] == pytest.approx(0.1)
    assert np.isnan(score["cold_spell_2021"])
    assert score["nrmse_all"] == pytest.approx(nrmse(frame["value"], prediction))
    row2 = {**score, "year": 2019, "peak_week": -0.2}
    result = summarize(pd.DataFrame([score, row2]).assign(method="test"), ["method"]).iloc[0]
    assert result["peak_week"] == pytest.approx(-0.05)
    assert result["peak_week_mean_absolute"] == pytest.approx(0.15)
    assert result["peak_week_min"] == -0.2 and result["peak_week_max"] == pytest.approx(0.1)


def test_closest_years_do_not_invent_a_tie_break():
    years = list(range(2015, 2026))
    assert closest_years(years, 2015, 3) == [2016, 2017, 2018]
    assert closest_years(years, 2016, 3) == [2015, 2017, 2018]
    with pytest.raises(ValueError, match="tie"):
        closest_years(years, 2020, 1)
    with pytest.raises(ValueError, match="tie"):
        closest_years(years, 2020, 3)


def test_hybrid_gain_bootstraps_paired_years_reproducibly():
    rows = pd.DataFrame(
        {"year": [2018, 2019] * 2, "method": ["LIN2"] * 2 + ["HYB"] * 2, "nrmse_all": [0.1, 0.2, 0.09, 0.22]}
    )
    gain, summary = hybrid_gain(rows)
    np.testing.assert_allclose(gain["relative_gain"], [0.1, -0.1])
    assert summary.iloc[0]["mean_gain"] == pytest.approx(0)
    assert summary.iloc[0]["positive_years"] == 1
    assert summary.iloc[0]["bootstrap_lower"] == pytest.approx(-0.1)
    pd.testing.assert_frame_equal(summary, hybrid_gain(rows)[1])


def test_tree_hybrid_and_linear1_do_not_use_heldout_demand_and_hybrid_base_is_oof(monkeypatch):
    import demand_forecasting.learned as learned

    train = daily_fixture()
    test = train.iloc[-30:].copy()
    test["year"] = 2020
    test.index = test.index + pd.DateOffset(years=1)
    calls = []
    original = learned.linear_prediction

    def checked_linear(inner_train, inputs, enhanced=True):
        calls.append((set(inner_train["year"]), set(inputs["year"])))
        return original(inner_train, inputs, enhanced)

    monkeypatch.setattr(learned, "linear_prediction", checked_linear)
    for method in ("LIN1", "TREE", "HYB"):
        prediction = model_prediction(train, test.drop(columns="value"), method)
        test["value"] = test["value"].to_numpy()[::-1]
        repeat = model_prediction(train, test.drop(columns="value"), method)
        np.testing.assert_array_equal(prediction, repeat)
        assert np.isfinite(prediction).all()
    assert ({2018}, {2019}) in calls and ({2019}, {2018}) in calls
    assert ({2018, 2019}, {2020}) in calls


def test_share_sensitivity_preserves_shape_and_leaves_r5_unchanged():
    frame = daily_fixture()
    scaled = set_profile_share(frame, 0.81)
    totals = scaled.groupby("year")[["value", "profile_part"]].sum()
    np.testing.assert_allclose(totals["profile_part"] / totals["value"], 0.81)
    for year, group in frame.groupby("year"):
        ratio = scaled.loc[group.index, "profile_part"] / group["profile_part"]
        assert ratio.max() == pytest.approx(ratio.min())
    _, original = compare_window(frame, [2018, 2019], ["R5"], [])
    _, altered = compare_window(scaled, [2018, 2019], ["R5"], [])
    np.testing.assert_array_equal(original["R5"], altered["R5"])


def test_forward_splits_exclude_present_and_future_years_and_count_strict_wins():
    years = list(range(2015, 2026))
    assert forward_years(years, 2018) == [2015, 2016, 2017]
    assert forward_years(years, 2023, 3) == [2020, 2021, 2022]
    assert forward_years(years, 2023, 1) == [2022]
    with pytest.raises(ValueError, match="Missing"):
        forward_years([2020, 2022], 2023, 3)
    scores = pd.DataFrame(
        {"year": [2021, 2022] * 2, "method": ["R3"] * 2 + ["R5_all"] * 2, "nrmse_all": [0.1, 0.1, 0.09, 0.1]}
    )
    wins = forward_wins(scores).iloc[0]
    assert wins["years_better_than_R3"] == 1 and wins["years"] == 2


def test_yearly_response_recovers_coefficients_and_averages_weather_year_totals():
    frame = daily_fixture()
    coefficients = np.array([20.0, 3.0, 2.0, -4.0])
    frame["value"] = response_design(frame) @ coefficients
    response, totals = yearly_response(frame)
    np.testing.assert_allclose(response["response_gwh_day_degree"], 5)
    np.testing.assert_allclose(response["weekend_coefficient_gwh_day"], -4)
    expected = frame.groupby("year")["value"].sum().mean()
    np.testing.assert_allclose(response["weather_normalized_annual_gwh"], expected)
    np.testing.assert_allclose(totals.groupby("coefficient_year")["predicted_annual_gwh"].mean(), expected)


@pytest.mark.parametrize("start,hours", [("2021-03-27 06:00", 23), ("2021-10-30 06:00", 25)])
def test_hourly_output_conserves_daily_energy_across_dst_and_rejects_missing_hours(start, hours):
    local = pd.Timestamp(start, tz="Europe/Amsterdam")
    index = pd.date_range(local.tz_convert("UTC"), periods=hours, freq="h")
    daily = pd.Series([240.0], index=pd.DatetimeIndex([local.tz_convert("UTC")]))
    shape = pd.Series(np.arange(1, hours + 1, dtype=float), index=index)
    result = distribute_hourly(daily, shape)
    assert len(result) == hours
    assert result.sum() == pytest.approx(240)
    np.testing.assert_allclose(result / 240, shape / shape.sum())
    with pytest.raises(ValueError, match="incomplete"):
        distribute_hourly(daily, shape.iloc[:-1])


def test_gate_a_uses_inclusive_one_point_tolerance_and_preserves_sign():
    assert gate_a_row("test", 7.0, 8.0)["status"] == "PASS"
    assert gate_a_row("test", 7.0, 8.00001)["status"] == "FAIL"
    assert gate_a_row("test", -0.2, 0.2)["status"] == "FAIL"
    assert gate_a_row("test", 0.0, 0.0)["status"] == "PASS"


def test_gate_b_counts_unrounded_strict_wins_and_checks_one_point_gap():
    rows = []
    for year in range(2018, 2024):
        for method, value in {
            "R3": 0.1,
            "R5_all": 0.09 if year != 2022 else 0.1,
            "R5_1": 0.081,
            "R5_3": 0.07,
            "R4_all": 0.08,
        }.items():
            rows.append({"year": year, "method": method, "nrmse_all": value})
    yearly, decision = gate_b(pd.DataFrame(rows))
    assert decision.iloc[0]["gate_b"] == "B1"
    assert decision.iloc[0]["lin2_all_wins"] == 5
    assert bool(decision.iloc[0]["one_year_worse_by_more_than_1pp"])
    assert yearly.loc[yearly["year"] == 2022, "R5_all"].iloc[0] == 10
    rows[1]["nrmse_all"] = 0.1
    assert gate_b(pd.DataFrame(rows))[1].iloc[0]["gate_b"] == "B2"
