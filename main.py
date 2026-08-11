from datetime import date
from calendar_reader import read_calendar
from scheduler import find_common_free_slot


def main():
    print("=" * 50)
    print("       AI MEETING SCHEDULER")
    print("=" * 50)

    calendars = {}

    number_of_people = int(
        input("\nHow many participants? ")
    )

    for i in range(number_of_people):
        print(f"\nParticipant {i + 1}")

        name = input("Name: ")
        filename = input(
            "Path to their .ics calendar file: "
        )

        try:
            busy_times = read_calendar(filename)
            calendars[name] = busy_times

            print(
                f"✓ Loaded {len(busy_times)} busy events "
                f"for {name}"
            )

        except FileNotFoundError:
            print(f"❌ File not found: {filename}")
            return

        except Exception as error:
            print(f"❌ Could not read calendar: {error}")
            return

    duration = int(
        input("\nMeeting duration in minutes: ")
    )

    days = int(
        input("How many days should we search? ")
    )

    print("\nSearching for a common free slot...")

    start, end = find_common_free_slot(
        calendars=calendars,
        start_date=date.today(),
        days_to_search=days,
        duration_minutes=duration
    )

    if start is None:
        print("\n❌ No common free slot found.")
        return

    print("\n" + "=" * 50)
    print("        COMMON FREE SLOT FOUND")
    print("=" * 50)

    print(
        f"\nDate: {start.strftime('%d %B %Y')}"
    )

    print(
        f"Time: {start.strftime('%I:%M %p')} - "
        f"{end.strftime('%I:%M %p')}"
    )

    print("\nParticipants:")

    for person in calendars:
        print(f"  ✓ {person}")

    print("\nMeeting can be scheduled at this time.")


if __name__ == "__main__":
    main()