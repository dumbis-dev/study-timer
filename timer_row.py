import customtkinter
import time
import math
import re
import winsound
from pathlib import Path
from PIL import Image

BARE_NUMBER = r"\d+"
FULL_INPUT = (
    r"(?:\s*\d+\s*" r"(?:h|hr|hrs|hours?|m|min|mins|minutes?|s|sec|secs|seconds?))+\s*"
)
ONE_PIECE = r"(\d+)\s*([a-z]+)"
SECONDS_PER_UNIT = {"h": 3600, "m": 60, "s": 1}
MAX_SECONDS = 99 * 3600 + 59 * 60 + 59

STATE_DICT = {
    "idle": "START",
    "running": "PAUSE",
    "paused": "RESUME",
    "finished": "RESTART",
}

ERROR_COLOR = "red"

HERE = Path(__file__).parent
ALARM_PATH = HERE / "sounds" / "alarm.wav"
DELETE_ICON = HERE / "icons" / "delete.png"


TIME_ENTRY_HEIGHT = 36

TIME_FONT = ("Noto Sans JP Black", 28)
TITLE_FONT = ("Noto Sans JP SemiBold", 13)
BUTTON_FONT = ("Segoe UI", 14, "bold")
BUTTON_COLOR = "#2E9E4F"
BUTTON_HOVER_COLOR = "#1F6A34"
ROW_COLOR = ("#FFFFFF", "#2B2B2B")
TITLE_COLOR = ("#4A5A6A", "#A9B7C4")
FLASH_COLOR = ("#D32F2F", "#FF6B6B")


def format_time(rounded_remaining):
    """Formats remaining seconds to a text"""
    parts = []
    hours, remainder = divmod(rounded_remaining, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    if seconds:
        parts.append(f"{seconds}s")

    if parts:
        text = " ".join(parts)
    else:
        text = "0s"

    return text


class TimerRow(customtkinter.CTkFrame):
    """Frame that holds timer."""

    ring_count = 0

    def __init__(self, master, remove_timer):
        """Initializing the class attributes."""
        super().__init__(master, fg_color=ROW_COLOR, corner_radius=0)

        # Attributes
        self.deadline = 0
        self.time_input = 0
        self.remaining = 0
        self.timer_id = None
        self.timer_state = None
        self.last_input = ""
        self.error_shown = False
        self.ringing = False
        self.on_destroy = remove_timer
        self.flash_id = None

        # Icons
        self.delete_icon = customtkinter.CTkImage(
            light_image=Image.open(DELETE_ICON),
            size=(20, 20),
        )

        # Entries, labels, buttons
        self.title_entry = customtkinter.CTkEntry(
            self,
            placeholder_text="Title",
            justify="center",
            font=TITLE_FONT,
            fg_color="transparent",
            border_width=0,
            text_color=TITLE_COLOR,
        )
        self.time_entry = customtkinter.CTkEntry(
            self,
            placeholder_text="Set your time here",
            justify="center",
            font=TIME_FONT,
            height=TIME_ENTRY_HEIGHT,
            fg_color="transparent",
            border_width=0,
        )
        self.normal_text_color = self.time_entry.cget("text_color")
        self.button = customtkinter.CTkButton(
            self,
            text="",
            command=self.on_button_click,
            font=BUTTON_FONT,
            fg_color=BUTTON_COLOR,
            hover_color=BUTTON_HOVER_COLOR,
            width=85,
            height=20,
            corner_radius=20,
        )
        self.set_timer_state("idle")

        self.delete_button = customtkinter.CTkButton(
            self,
            text="",
            image=self.delete_icon,
            fg_color="transparent",
            hover=False,
            width=20,
            height=20,
            command=self.delete_row,
        )

        # Grid Layout
        self.grid_columnconfigure(0, weight=1)
        self.title_entry.grid(
            row=0, column=0, padx=20, pady=(20, 5), sticky="ew", columnspan=2
        )
        self.delete_button.grid(row=0, column=1, padx=5, pady=10)
        self.time_entry.grid(
            row=1, column=0, padx=20, pady=5, sticky="ew", columnspan=2
        )
        self.button.grid(row=2, column=0, padx=20, pady=(5, 20), columnspan=2)

        # Bindings
        # self.time_entry.bind("<FocusIn>", self.on_focus_in)
        self.time_entry.bind("<FocusOut>", self.on_focus_out)
        self.time_entry.bind("<KeyRelease>", self.on_key_release)
        self.time_entry.bind("<Escape>", self.on_escape_press)
        self.time_entry.bind("<Button-1>", self.on_click)

    def set_timer_state(self, new_state):
        """Decides if entry is editable or not and changes button accordingly"""
        if new_state == "running":
            self.time_entry.configure(state="disabled")
        elif new_state == "finished":
            self.time_entry.configure(state="disabled")
            self.start_alarm()
        else:
            self.time_entry.configure(state="normal")
        self.timer_state = new_state
        self.refresh_button()

    def on_button_click(self):
        """Configuration for button behaviour."""

        if self.is_entry_edited():
            self.start()
        else:
            if self.timer_state == "idle":
                self.start()

            elif self.timer_state == "running":
                self.pause()

            elif self.timer_state == "paused":
                self.resume()

            elif self.timer_state == "finished":
                self.restart()

    def start(self):
        """Checks input and starts timer"""
        try:
            self.time_input = self.get_total_seconds()

        except ValueError as error:
            self.show_error(str(error))
            return

        self.start_ticking(self.time_input)

    def pause(self):
        """Pauses timer and saves time left"""
        self.remaining = max(0, self.deadline - time.monotonic())
        self.update_entry()
        self.after_cancel(self.timer_id)
        self.set_timer_state("paused")

    def resume(self):
        """Resumes timer"""
        self.start_ticking(self.remaining)

    def restart(self):
        """Restarts timer"""
        self.start_ticking(self.time_input)

    def countdown(self):
        """Counts down seconds and saves remaining time"""

        self.remaining = self.deadline - time.monotonic()

        if self.remaining <= 0:
            self.remaining = 0
            self.update_entry()
            self.set_timer_state("finished")
            return

        self.update_entry()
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
                raise ValueError("Try 25 or 1h20m")

            total = 0
            seen = set()
            for number, unit_word in re.findall(ONE_PIECE, text, re.IGNORECASE):
                unit = unit_word[0].lower()
                if unit in seen:
                    raise ValueError("Each unit once")
                seen.add(unit)
                total += int(number) * SECONDS_PER_UNIT[unit]

        if total == 0:
            raise ValueError("No time set")
        if total > MAX_SECONDS:
            raise ValueError("Max 99:59:59")
        return total

    def update_entry(self):
        """Displays entry time and saves last entry text tick"""
        rounded_remaining = math.ceil(self.remaining)
        text = format_time(rounded_remaining)

        entry_state = self.time_entry.cget("state")
        self.time_entry.configure(state="normal")
        self.last_input = text
        self.time_entry.set(text)
        self.time_entry.configure(state=entry_state)

    def show_error(self, message):
        """Updates entry with error text"""
        self.error_shown = True
        self.time_entry.configure(text_color=ERROR_COLOR)
        self.time_entry.set(message)
        self.refresh_button()

    def clear_error(self):
        """Clears shown error"""
        self.error_shown = False
        self.time_entry.configure(text_color=self.normal_text_color)
        self.refresh_button()

    def start_ticking(self, seconds):
        """Saves new deadline and starts timer from the last saved remaining"""
        self.deadline = time.monotonic() + seconds
        self.clear_error()
        self.stop_alarm()
        self.set_timer_state("running")
        self.countdown()

    def clear_for_editing(self):
        """On focus in deletes entry text if conditions are met"""
        if self.timer_state != "running":
            if self.time_entry.get() == self.last_input or self.error_shown:
                self.clear_error()
                self.time_entry.delete(0, "end")

    def on_focus_out(self, event):
        """On focus out restores entry text"""
        if (
            self.timer_state != "running"
            and not self.time_entry.get()
            and self.last_input
        ):
            self.time_entry.set(self.last_input)
            self.refresh_button()

    def is_entry_edited(self):
        """Checks if entry has been edited or not"""
        text = self.time_entry.get()
        if self.error_shown:
            return False
        elif self.timer_state != "running" and text and text != self.last_input:
            return True
        else:
            return False

    def refresh_button(self):
        """Refreshes button if the entry has been edited"""
        if self.is_entry_edited():
            self.button.configure(text=STATE_DICT["idle"])
        else:
            self.button.configure(text=STATE_DICT[self.timer_state])

    def on_key_release(self, event):
        """Refreshes button as user types"""
        self.refresh_button()

    def on_escape_press(self, event):
        """Shortcut for restoring original last input when editing"""
        if self.timer_state != "running":
            self.clear_error()
            self.time_entry.set(self.last_input)
            self.refresh_button()

    def on_click(self, event):
        """Decides if clicking on entry should count"""
        if self.timer_state == "running":
            return "break"
        if self.ringing:
            self.stop_alarm()
            return "break"
        else:
            self.clear_for_editing()

    def start_alarm(self):
        """Starts alarm"""
        TimerRow.ring_count += 1
        self.ringing = True
        self.flash_alarm()
        if TimerRow.ring_count == 1:
            winsound.PlaySound(
                str(ALARM_PATH),
                winsound.SND_FILENAME
                | winsound.SND_LOOP
                | winsound.SND_ASYNC
                | winsound.SND_NODEFAULT,
            )

    def stop_alarm(self):
        """Stops the alarm"""
        if not self.ringing:
            return
        TimerRow.ring_count -= 1
        self.ringing = False
        self.after_cancel(self.flash_id)
        self.time_entry.configure(text_color=self.normal_text_color)
        self.time_entry.configure(state="normal")
        if TimerRow.ring_count == 0:
            winsound.PlaySound(None, 0)

    def delete_row(self):
        """Deletes row"""
        if self.timer_id:
            self.after_cancel(self.timer_id)
        self.stop_alarm()
        self.destroy()
        self.on_destroy()

    def flash_alarm(self):
        """Makes entry flash red and white during alarm"""
        if self.time_entry.cget("text_color") == self.normal_text_color:
            self.time_entry.configure(text_color=FLASH_COLOR)
        else:
            self.time_entry.configure(text_color=self.normal_text_color)

        self.flash_id = self.after(500, self.flash_alarm)
