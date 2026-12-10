import customtkinter
import time
import math
import re

BARE_NUMBER = r"\d+"
FULL_INPUT = (
    r"(?:\s*\d+\s*" r"(?:h|hr|hrs|hours?|m|min|mins|minutes?|s|sec|secs|seconds?))+\s*"
)
ONE_PIECE = r"(\d+)\s*([a-z]+)"
SECONDS_PER_UNIT = {"h": 3600, "m": 60, "s": 1}
MAX_SECONDS = 99 * 3600 + 59 * 60 + 59


class TimerRow(customtkinter.CTkFrame):
    """Frame that holds timer."""

    def __init__(self, master):
        """Initializing the class attributes."""
        super().__init__(master)

        # Entries, labels, buttons
        self.title_entry = customtkinter.CTkEntry(self, placeholder_text="Title")
        self.time_entry = customtkinter.CTkEntry(self, placeholder_text="Minutes")
        self.label = customtkinter.CTkLabel(
            self, text="", corner_radius=8, border_width=2
        )
        self.button = customtkinter.CTkButton(
            self, text="Start", command=self.start_pause
        )

        # Packing
        self.title_entry.pack()
        self.time_entry.pack()
        self.label.pack()
        self.button.pack()

        # Attributes
        self.deadline = 0
        self.time_input = 0
        self.remaining = 0
        self.timer_id = None
        self.timer_state = None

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

    def get_total_seconds(self):
        """Parses the time entry ('25', '1h20m', '10 min 30 s') into seconds."""
        text = self.time_entry.get().strip()
        if text == "":
            raise ValueError("No time was set.")

        if re.fullmatch(BARE_NUMBER, text):
            total = int(text) * 60
        else:
            if not re.fullmatch(FULL_INPUT, text, re.IGNORECASE):
                raise ValueError("Try 25, 1h20m or 10min 30s")

            total = 0
            seen = set()
            for number, unit_word in re.findall(ONE_PIECE, text, re.IGNORECASE):
                unit = unit_word[0].lower()
                if unit in seen:
                    raise ValueError("Use each unit only once")
                seen.add(unit)
                total += int(number) * SECONDS_PER_UNIT[unit]

        if total == 0:
            raise ValueError("No time was set.")
        if total > MAX_SECONDS:
            raise ValueError("Maximum time is 99:59:59")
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
