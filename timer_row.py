import customtkinter
import time
import math


class TimerRow(customtkinter.CTkFrame):
    """Frame that holds timer."""

    def __init__(self, master):
        """Initializing the class attributes."""
        super().__init__(master)

        # Entries, labels, buttons
        self.title_entry = customtkinter.CTkEntry(self, placeholder_text="Title")
        self.hours_entry = customtkinter.CTkEntry(self, placeholder_text="Hours")
        self.minutes_entry = customtkinter.CTkEntry(self, placeholder_text="Minutes")
        self.seconds_entry = customtkinter.CTkEntry(self, placeholder_text="Seconds")
        self.label = customtkinter.CTkLabel(
            self, text="", corner_radius=8, border_width=2
        )
        self.button = customtkinter.CTkButton(
            self, text="Start", command=self.start_pause
        )

        # Packing
        self.title_entry.pack()
        self.hours_entry.pack()
        self.minutes_entry.pack()
        self.seconds_entry.pack()
        self.label.pack()
        self.button.pack()

        # Attributes
        self.deadline = 0
        self.time_input = 0
        self.remaining = 0
        self.timer_id = None

        self.update_label()

    def start_pause(self):
        """Configuration for button behaviour."""

        text = self.button.cget("text")
        if text == "Start":
            try:
                self.time_input = self.get_total_seconds()

            except ValueError as error:
                self.show_error(str(error))
                return

            self.start_ticking(self.time_input)

        elif text == "Pause":
            self.remaining = max(0, self.deadline - time.monotonic())
            self.update_label()
            self.button.configure(text="Resume")
            self.after_cancel(self.timer_id)
        elif text == "Resume":
            self.start_ticking(self.remaining)
        elif text == "Restart":
            self.start_ticking(self.time_input)

    def countdown(self):
        """Counts down seconds and saves remaining time"""

        self.remaining = self.deadline - time.monotonic()

        if self.remaining <= 0:
            self.remaining = 0
            self.update_label()
            self.button.configure(text="Restart")
            return

        self.update_label()
        self.timer_id = self.after(200, self.countdown)

    def text_to_time(self, text):
        """Takes time from entry and returns it as int"""
        cleaned = text.strip()
        if cleaned == "":
            return 0

        try:
            number = int(cleaned)
        except ValueError:
            raise ValueError("Use digits only")

        if number < 0:
            raise ValueError("Time can't be negative")
        return number

    def get_total_seconds(self):
        """Converts total time from all entries"""
        hours = self.text_to_time(self.hours_entry.get())
        minutes = self.text_to_time(self.minutes_entry.get())
        seconds = self.text_to_time(self.seconds_entry.get())

        total = hours * 3600 + minutes * 60 + seconds
        if total == 0:
            raise ValueError("No time was set.")

        return total

    def update_label(self):
        """Converts remaining to digital time and then displays it on a label"""
        rounded_remaining = math.ceil(self.remaining)
        hours, remainder = divmod(rounded_remaining, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.label.configure(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")

    def show_error(self, message):
        """Updates label with error text"""
        self.label.configure(text=message)

    def start_ticking(self, seconds):
        """Saves new deadline and starts timer from the last saved remaining"""
        self.deadline = time.monotonic() + seconds
        self.button.configure(text="Pause")
        self.countdown()
