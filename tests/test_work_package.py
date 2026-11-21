from demand_forecasting.extract_volumes import parse_annual_page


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
