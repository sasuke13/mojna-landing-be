import datetime


def dates_to_datetimes(dates: list[datetime.date]) -> list[datetime.datetime]:
    return [
        datetime.datetime.combine(date_value, datetime.time.min) for date_value in dates
    ]


def format_date_list(values: list[datetime.date | datetime.datetime]) -> str:
    return ", ".join(
        item.date().isoformat()
        if isinstance(item, datetime.datetime)
        else item.isoformat()
        for item in values
    )
