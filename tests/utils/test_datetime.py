import datetime

from src.utils.datetime import dates_to_datetimes, format_date_list


class TestDatetimeUtils:
    def test_dates_to_datetimes_converts_at_midnight(self) -> None:
        dates = [datetime.date(2026, 6, 25), datetime.date(2026, 6, 26)]

        result = dates_to_datetimes(dates)

        assert result == [
            datetime.datetime(2026, 6, 25, 0, 0),
            datetime.datetime(2026, 6, 26, 0, 0),
        ]

    def test_format_date_list_with_datetime_values(self) -> None:
        values = [datetime.datetime(2026, 6, 25, 15, 30)]

        assert format_date_list(values) == "2026-06-25"

    def test_format_date_list_with_date_values(self) -> None:
        values = [datetime.date(2026, 6, 25), datetime.date(2026, 6, 26)]

        assert format_date_list(values) == "2026-06-25, 2026-06-26"
