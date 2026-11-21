import numpy as np
import pandas as pd
import pytest

from demand_forecasting.features import build_features
from demand_forecasting.learned import daily_lags, linear_features, linear_prediction
from demand_forecasting.rescale import to_annual_total
from demand_forecasting.work_package_2 import (
    DROP_ONE,
    GROUPS,
    LADDER,
    SUMMARY_METRICS,
    ablation_features,
    ablation_prediction,
    forward_table,
    group_contributions,
    ladder_selection,
    side_by_side,
    training_variant_prediction,
    training_variant_years,
    weekend_effect,
    weekend_table,
)


@pytest.fixture
def daily():
    index = pd.date_range("2018-01-01 06:00", "2021-01-01 06:00", inclusive="left", tz="Europe/Amsterdam").tz_convert(
        "UTC"
    )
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
        },
        index=index,
    )
    return daily_lags(build_features(frame, "daily", "Europe/Amsterdam"))


def test_ablation_groups_and_endpoints_preserve_original_features(daily):
    expected = {"h_temp_c", "h_T1", "h_T7", "wind_heat", "ghi", "weekend", "holiday"}
    assert set(ablation_features(daily, "LIN0")) == expected
    pd.testing.assert_frame_equal(ablation_features(daily, "M0"), linear_features(daily, enhanced=False))
    pd.testing.assert_frame_equal(ablation_features(daily, "M5"), linear_features(daily))
    for step, group in enumerate(GROUPS, 1):
        current = set(ablation_features(daily, f"M{step}"))
        previous = set(ablation_features(daily, f"M{step - 1}"))
        assert current - previous == set(GROUPS[group])
        assert set(ablation_features(daily, f"LIN2_without_{group}")) == set(linear_features(daily)) - set(
            GROUPS[group]
        )
    with pytest.raises(ValueError, match="Unspecified"):
        ablation_features(daily, "M6")


def test_ablation_predictions_have_no_heldout_daily_demand_and_m5_matches_lin2(daily):
    train, test = daily.loc[daily["year"] != 2020], daily.loc[daily["year"] == 2020].copy()
    for variant in [*LADDER, *DROP_ONE]:
        inputs = test.drop(columns="value")
        original = to_annual_total(ablation_prediction(train, inputs, variant), test["value"].sum())
        test["value"] = test["value"].to_numpy()[::-1]
        repeat = to_annual_total(ablation_prediction(train, test.drop(columns="value"), variant), test["value"].sum())
        np.testing.assert_allclose(original, repeat, atol=1e-9, rtol=0)
        if variant == "M5":
            expected = to_annual_total(linear_prediction(train, inputs), test["value"].sum())
            np.testing.assert_allclose(original, expected, atol=1e-9, rtol=0)
    with pytest.raises(ValueError, match="demand-free"):
        ablation_prediction(train, test, "M5")


def test_selection_excludes_drop_one_and_uses_both_fixed_limits():
    rows = [
        {"variant": name, "features": features, "nrmse_all": 0.1, "nrmse_cold10": 0.1}
        for name, features in zip(LADDER, [7, 24, 27, 33, 39, 41, 52], strict=True)
    ]
    rows[0].update(nrmse_all=0.05, nrmse_cold10=0.104)
    rows[1].update(nrmse_all=0.104, nrmse_cold10=0.05)
    rows[2].update(nrmse_all=0.103, nrmse_cold10=0.103)
    rows.append({"variant": "LIN2_without_G1", "features": 1, "nrmse_all": 0.01, "nrmse_cold10": 0.01})
    assert ladder_selection(pd.DataFrame(rows)).iloc[0]["ladder_candidate"] == "M1"


def test_contributions_and_forward_table_use_fixed_order_and_arithmetic_means():
    rows = []
    for i, variant in enumerate([*LADDER, *DROP_ONE]):
        rows.append({"variant": variant, **dict.fromkeys(SUMMARY_METRICS, i / 100)})
    contributions = group_contributions(pd.DataFrame(rows))
    assert list(contributions["group"]) == list(GROUPS)
    np.testing.assert_allclose(contributions["ladder_nrmse_all_pp"], 1)
    assert contributions.iloc[0]["drop_one_nrmse_all_pp"] == pytest.approx(1)
    forward = pd.DataFrame(
        [
            {
                "variant": "M0",
                "training": "all_earlier_years",
                "features": 24,
                "year": year,
                "nrmse_all": year - 2017,
                "peak_week": -(year - 2017),
            }
            for year in range(2018, 2024)
        ]
    )
    table = forward_table(forward, ["M0"], forward)
    assert list(table["variant"]) == ["M0", "R3"]
    assert table.iloc[0]["nrmse_all_mean"] == 3.5
    assert table.iloc[0]["peak_week_mean"] == -3.5


def test_training_variants_use_the_specified_pools_and_never_the_heldout_year(daily):
    available = list(range(2015, 2026))
    window = list(range(2020, 2024))
    assert training_variant_years(available, 2022, window, "R4", "within_window") == [2020, 2021, 2023]
    assert training_variant_years(available, 2022, window, "R4", "all_other_years") == list(range(2015, 2022)) + [2023]
    assert training_variant_years(available, 2022, window, "R5", "all_other_years") == list(range(2015, 2022)) + [
        2023,
        2024,
        2025,
    ]
    frame = daily.assign(profile_part=10.0, rest=daily["value"] - 10.0, NEDU=1.0, GXX=1.0)
    test = frame.loc[frame["year"] == 2020]
    for method in ("R4", "R5"):
        for variant in ("within_window", "all_other_years"):
            prediction, selected = training_variant_prediction(
                frame,
                test.drop(columns=["value", "rest"]),
                test["value"].sum(),
                [2019, 2020],
                method,
                variant,
            )
            changed = frame.copy()
            changed.loc[test.index, "value"] = test["value"].to_numpy()[::-1]
            changed["rest"] = changed["value"] - changed["profile_part"]
            repeat, _ = training_variant_prediction(
                changed,
                test.drop(columns=["value", "rest"]),
                test["value"].sum(),
                [2019, 2020],
                method,
                variant,
            )
            assert 2020 not in selected
            np.testing.assert_allclose(prediction, repeat, atol=1e-9, rtol=0)
            assert prediction.sum() == pytest.approx(test["value"].sum())


def test_training_comparison_keeps_both_variants_side_by_side():
    rows = []
    for i, (method, training) in enumerate(
        [
            ("R3", "official"),
            ("R4", "within_window"),
            ("R4", "all_other_years"),
            ("R5", "within_window"),
            ("R5", "all_other_years"),
        ]
    ):
        rows.append(
            {"window": "2020-2023", "method": method, "training": training, **dict.fromkeys(SUMMARY_METRICS, i)}
        )
    table = side_by_side(pd.DataFrame(rows))
    assert list(table["metric"]) == SUMMARY_METRICS
    assert table.iloc[0]["R4_within_window"] == 1 and table.iloc[0]["R4_all_other_years"] == 2
    assert table.iloc[0]["R5_within_window"] == 3 and table.iloc[0]["R5_all_other_years"] == 4


def test_weekend_effect_uses_pooled_unadjusted_day_means_and_june_august_filter():
    january = pd.date_range("2021-01-04 06:00", periods=7, tz="Europe/Amsterdam")
    june = pd.date_range("2021-06-07 06:00", periods=7, tz="Europe/Amsterdam")
    index = january.append(june).tz_convert("UTC")
    frame = pd.DataFrame(
        {
            "year": 2021,
            "month": [1] * 7 + [6] * 7,
            "profile_part": [100.0] * 5 + [50.0] * 2 + [100.0] * 5 + [80.0] * 2,
            "rest": [200.0] * 5 + [80.0] * 2 + [200.0] * 5 + [60.0] * 2,
        },
        index=index,
    )
    result = weekend_table(frame).set_index(["series", "period"])
    assert result.loc[("profile_part", "all_days"), "weekend_effect"] == pytest.approx(-0.35)
    assert result.loc[("profile_part", "June-August"), "weekend_effect"] == pytest.approx(-0.2)
    assert result.loc[("rest", "all_days"), "weekend_effect"] == pytest.approx(-0.65)
    assert result.loc[("rest", "June-August"), "weekend_effect"] == pytest.approx(-0.7)
    assert pd.isna(result.loc[("profile_part", "June-August"), "reference"])
    assert result.loc[("rest", "all_days"), "difference_pp"] == pytest.approx(-48)
    with pytest.raises(ValueError, match="both day types"):
        weekend_effect(frame["rest"].iloc[:5])
