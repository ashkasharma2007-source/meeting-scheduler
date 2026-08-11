from datetime import datetime, timedelta


def find_common_free_slot(
    calendars,
    start_date,
    days_to_search=7,
    duration_minutes=30,
    work_start=9,
    work_end=18
):
    """
    Find the first time when ALL participants are free.

    calendars format:
    {
        "Alice": [
            ("2026-08-12 10:00", "2026-08-12 11:00"),
            ("2026-08-12 14:00", "2026-08-12 15:00")
        ],
        "Bob": [
            ("2026-08-12 09:30", "2026-08-12 10:30")
        ]
    }
    """

    duration = timedelta(minutes=duration_minutes)

    for day_number in range(days_to_search):

        current_date = start_date + timedelta(days=day_number)

        # Monday = 0, Sunday = 6
        if current_date.weekday() >= 5:
            continue

        current = datetime.combine(
            current_date,
            datetime.min.time()
        ).replace(
            hour=work_start
        )

        end_of_day = datetime.combine(
            current_date,
            datetime.min.time()
        ).replace(
            hour=work_end
        )

        while current + duration <= end_of_day:

            meeting_end = current + duration

            everyone_free = True

            for participant, busy_times in calendars.items():

                for busy_start, busy_end in busy_times:

                    if (
                        current < busy_end
                        and meeting_end > busy_start
                    ):
                        everyone_free = False
                        break

                if not everyone_free:
                    break

            if everyone_free:
                return current, meeting_end

            current += timedelta(minutes=15)

    return None, None
