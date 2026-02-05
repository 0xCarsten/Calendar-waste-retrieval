from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from ics import Calendar, DisplayAlarm, Event

YEAR = 2025
COLLECTION_START_TIME = "06:00"
COLLECTION_END_TIME = "08:00"
CONFIG_PATH = Path("data/muell_kalender_config.json")
DEFAULT_CONTENT_TYPE = "application/pdf"
ALARM_TEXT = "Müllabfuhr"
ALARM_HOURS_BEFORE = 12

MONTH_MAP = {
    "Januar": 1,
    "Februar": 2,
    "März": 3,
    "April": 4,
    "Mai": 5,
    "Juni": 6,
    "Juli": 7,
    "August": 8,
    "September": 9,
    "Oktober": 10,
    "November": 11,
    "Dezember": 12,
}


def create_calendar_event(waste_type: str, date_str: str, month: str) -> Event:
    """
    Create a calendar event for waste collection.

    Args:
        waste_type: Type of waste being collected
        date_str: Day of collection
        month: Month of collection

    Returns:
        Event object with collection details
    """
    event = Event()
    event.name = waste_type
    full_date_str = f"{date_str}.{MONTH_MAP[month]}.{YEAR}"
    event.begin = datetime.strptime(f"{full_date_str} {COLLECTION_START_TIME}", "%d.%m.%Y %H:%M")
    event.end = datetime.strptime(f"{full_date_str} {COLLECTION_END_TIME}", "%d.%m.%Y %H:%M")

    # Add reminder alarm
    alarm = DisplayAlarm()
    alarm.display_text = ALARM_TEXT
    alarm.trigger = timedelta(hours=-ALARM_HOURS_BEFORE)
    event.alarms = [alarm]

    return event


def create_ics_from_dataframe(df: pd.DataFrame, output_file: str) -> None:
    """
    Create an ICS calendar file from waste collection data.

    Args:
        df: DataFrame containing waste collection data
        output_file: Path to save the ICS file
    """
    calendar = Calendar()

    for month in df.columns.levels[0]:
        for _, row in df[month].iterrows():
            if row["Was"]:
                event = create_calendar_event(row["Was"], row["Datum"], month)
                calendar.events.add(event)

    with open(output_file, "w") as f:
        f.writelines(calendar.serialize().replace("Z", ""))
