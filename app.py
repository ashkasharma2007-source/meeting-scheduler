import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import date

from calendar_reader import read_calendar
from scheduler import find_common_free_slot


class MeetingSchedulerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Meeting Scheduler")
        self.root.geometry("700x650")
        self.root.resizable(False, False)

        self.participants = []

        self.build_interface()

    def build_interface(self):
        title = tk.Label(
            self.root,
            text="AI Meeting Scheduler",
            font=("Arial", 24, "bold")
        )
        title.pack(pady=20)

        subtitle = tk.Label(
            self.root,
            text="Find the best time when everyone is available",
            font=("Arial", 11)
        )
        subtitle.pack()

        # Participants section
        participants_frame = tk.LabelFrame(
            self.root,
            text="Participants",
            padx=15,
            pady=15
        )
        participants_frame.pack(
            padx=25,
            pady=20,
            fill="x"
        )

        tk.Label(
            participants_frame,
            text="Name:"
        ).grid(row=0, column=0, padx=5, pady=5)

        self.name_entry = tk.Entry(
            participants_frame,
            width=25
        )
        self.name_entry.grid(
            row=0,
            column=1,
            padx=5,
            pady=5
        )

        tk.Button(
            participants_frame,
            text="Choose Calendar",
            command=self.add_participant
        ).grid(
            row=0,
            column=2,
            padx=10
        )

        self.participant_list = tk.Listbox(
            participants_frame,
            width=70,
            height=7
        )
        self.participant_list.grid(
            row=1,
            column=0,
            columnspan=3,
            pady=15
        )

        # Meeting settings
        settings_frame = tk.LabelFrame(
            self.root,
            text="Meeting Settings",
            padx=15,
            pady=15
        )
        settings_frame.pack(
            padx=25,
            pady=10,
            fill="x"
        )

        tk.Label(
            settings_frame,
            text="Duration:"
        ).grid(row=0, column=0, padx=5)

        self.duration_box = ttk.Combobox(
            settings_frame,
            values=[15, 30, 45, 60, 90, 120],
            state="readonly",
            width=10
        )
        self.duration_box.set(30)
        self.duration_box.grid(
            row=0,
            column=1,
            padx=10
        )

        tk.Label(
            settings_frame,
            text="minutes"
        ).grid(row=0, column=2)

        tk.Label(
            settings_frame,
            text="Search days:"
        ).grid(row=1, column=0, padx=5, pady=10)

        self.days_box = ttk.Combobox(
            settings_frame,
            values=[1, 3, 5, 7, 14, 30],
            state="readonly",
            width=10
        )
        self.days_box.set(7)
        self.days_box.grid(
            row=1,
            column=1,
            padx=10
        )

        # Find button
        tk.Button(
            self.root,
            text="FIND BEST TIME",
            command=self.find_time,
            font=("Arial", 13, "bold"),
            padx=20,
            pady=10
        ).pack(pady=20)

        # Result
        self.result_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 12),
            justify="center"
        )
        self.result_label.pack(pady=10)

        self.create_button = tk.Button(
            self.root,
            text="CREATE MEETING",
            command=self.create_meeting,
            state="disabled",
            font=("Arial", 11, "bold"),
            padx=15,
            pady=8
        )
        self.create_button.pack(pady=10)

        self.selected_slot = None

    def add_participant(self):
        name = self.name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Missing name",
                "Please enter the participant's name."
            )
            return

        filename = filedialog.askopenfilename(
            title=f"Select {name}'s calendar",
            filetypes=[
                ("Calendar files", "*.ics"),
                ("All files", "*.*")
            ]
        )

        if not filename:
            return

        try:
            busy_times = read_calendar(filename)

            self.participants.append(
                {
                    "name": name,
                    "file": filename,
                    "busy": busy_times
                }
            )

            self.participant_list.insert(
                tk.END,
                f"{name}  —  {len(busy_times)} busy events"
            )

            self.name_entry.delete(0, tk.END)

        except Exception as error:
            messagebox.showerror(
                "Calendar Error",
                f"Could not read calendar:\n\n{error}"
            )

    def find_time(self):
        if not self.participants:
            messagebox.showwarning(
                "No participants",
                "Please add at least one participant."
            )
            return

        calendars = {
            participant["name"]: participant["busy"]
            for participant in self.participants
        }

        duration = int(self.duration_box.get())
        days = int(self.days_box.get())

        start, end = find_common_free_slot(
            calendars=calendars,
            start_date=date.today(),
            days_to_search=days,
            duration_minutes=duration
        )

        if start is None:
            self.selected_slot = None
            self.create_button.config(state="disabled")

            self.result_label.config(
                text="❌ No common free time found.",
                fg="red"
            )
            return

        self.selected_slot = (start, end)

        self.result_label.config(
            text=(
                "✓ COMMON FREE SLOT FOUND\n\n"
                f"{start.strftime('%A, %d %B %Y')}\n"
                f"{start.strftime('%I:%M %p')} - "
                f"{end.strftime('%I:%M %p')}"
            ),
            fg="green"
        )

        self.create_button.config(
            state="normal"
        )

    def create_meeting(self):
        if not self.selected_slot:
            return

        start, end = self.selected_slot

        # Temporary meeting link.
        # Later we will connect this to Google Meet / Teams.
        meeting_link = (
            "https://meet.example.com/"
            + start.strftime("%Y%m%d%H%M")
        )

        messagebox.showinfo(
            "Meeting Created",
            f"Meeting scheduled!\n\n"
            f"Date: {start.strftime('%d %B %Y')}\n"
            f"Time: {start.strftime('%I:%M %p')} - "
            f"{end.strftime('%I:%M %p')}\n\n"
            f"Meeting Link:\n{meeting_link}"
        )


if __name__ == "__main__":
    root = tk.Tk()

    app = MeetingSchedulerApp(root)

    root.mainloop()