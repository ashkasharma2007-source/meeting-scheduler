import streamlit as st
import tempfile
import os
from datetime import date

from calendar_reader import read_calendar
from scheduler import find_common_free_slot


st.set_page_config(
    page_title="Meeting Scheduler",
    page_icon="📅",
    layout="centered"
)

st.title("📅 Meeting Scheduler")
st.write("Find the first time when everyone is available.")

st.divider()

# -----------------------------
# Meeting settings
# -----------------------------

st.subheader("Meeting Settings")

meeting_date = st.date_input(
    "Start searching from",
    value=date.today()
)

days_to_search = st.number_input(
    "Number of days to search",
    min_value=1,
    max_value=30,
    value=7
)

duration = st.number_input(
    "Meeting duration (minutes)",
    min_value=15,
    max_value=480,
    value=30,
    step=15
)

st.divider()

# -----------------------------
# Participant calendars
# -----------------------------

st.subheader("Participants")

st.write(
    "Upload one `.ics` calendar file for each participant."
)

uploaded_files = st.file_uploader(
    "Upload calendar files",
    type=["ics"],
    accept_multiple_files=True
)

# -----------------------------
# Find meeting button
# -----------------------------

if st.button("🔎 Find Common Free Time", type="primary"):

    if not uploaded_files:
        st.warning("Please upload at least one calendar file.")

    else:
        calendars = {}

        for uploaded_file in uploaded_files:

            # Use the filename as the participant name
            participant_name = os.path.splitext(
                uploaded_file.name
            )[0]

            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".ics"
            ) as temp_file:

                temp_file.write(uploaded_file.getvalue())
                temp_filename = temp_file.name

            try:
                # Read the calendar
                busy_times = read_calendar(temp_filename)

                # Add it to the calendars dictionary
                calendars[participant_name] = busy_times

            finally:
                # Delete temporary file
                if os.path.exists(temp_filename):
                    os.remove(temp_filename)

        # -----------------------------
        # Find common free slot
        # -----------------------------

        meeting_start, meeting_end = find_common_free_slot(
            calendars=calendars,
            start_date=meeting_date,
            days_to_search=days_to_search,
            duration_minutes=duration,
            work_start=9,
            work_end=18
        )

        # -----------------------------
        # Display result
        # -----------------------------

        if meeting_start and meeting_end:

            st.success("🎉 A common free time was found!")

            st.subheader("Your Meeting Time")

            st.write(
                f"📅 **Date:** {meeting_start.strftime('%A, %d %B %Y')}"
            )

            st.write(
                f"🕐 **Time:** "
                f"{meeting_start.strftime('%I:%M %p')} - "
                f"{meeting_end.strftime('%I:%M %p')}"
            )

            st.divider()

            st.write("**Participants:**")

            for participant in calendars:
                st.write(f"• {participant}")

        else:

            st.error(
                "❌ No common free time was found "
                "within the selected search period."
            )