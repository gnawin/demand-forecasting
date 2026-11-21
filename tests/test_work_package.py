import numpy as np
import pandas as pd
import pytest

from demand_forecasting.extract_volumes import parse_annual_page
from demand_forecasting.gxx import parse_gxx
from demand_forecasting.scope import profile_scope, scope_statistics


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
