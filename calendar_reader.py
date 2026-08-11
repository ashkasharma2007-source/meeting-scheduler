from datetime import datetime
from icalendar import Calendar


def read_calendar(filename):
    """
    Read an .ics calendar file and return busy time intervals.
    """

    busy_times = []

    with open(filename, "rb") as file:
        calendar = Calendar.from_ical(file.read())

    for event in calendar.walk("VEVENT"):
        start = event.get("DTSTART")
        end = event.get("DTEND")

        if not start or not end:
            continue

        start = start.dt
        end = end.dt

        # Convert date-only events to datetime
        if not isinstance(start, datetime):
            start = datetime.combine(start, datetime.min.time())

        if not isinstance(end, datetime):
            end = datetime.combine(end, datetime.min.time())

        # Remove timezone information so our first version
        # can compare all calendars consistently.
        if start.tzinfo:
            start = start.replace(tzinfo=None)

        if end.tzinfo:
            end = end.replace(tzinfo=None)

        busy_times.append((start, end))

    return sorted(busy_times)


if __name__ == "__main__":
    print("Calendar reader is ready.")