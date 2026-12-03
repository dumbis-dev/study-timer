import customtkinter

# customtkinter.set_appearance_mode("system")


class App(customtkinter.CTk):
    """Window for the app"""

    MAX_TIMERS = 3

    def __init__(self):
        super().__init__()

        self.title("Study Timer")
        self.minsize(360, 0)
        self.attributes(topmost=True)
        self.timer_frame = customtkinter.CTkFrame(
            self, width=0, height=0, fg_color="transparent"
        )
        self.timer_frame.pack()

        self.button = customtkinter.CTkButton(self, text="+", command=self.add_timer)
        self.button.pack()

        self.timer_count = 0

    def add_timer(self):

        if self.timer_count >= App.MAX_TIMERS:
            return

        row = TimerRow(self.timer_frame)
        row.pack()
        self.timer_count += 1


class TimerRow(customtkinter.CTkFrame):
    """Frame that holds timer."""

    def __init__(self, master):
        """Initializing the class attributes."""
        super().__init__(master)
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
        self.title_entry.pack()
        self.hours_entry.pack()
        self.minutes_entry.pack()
        self.seconds_entry.pack()
        self.label.pack()
        self.button.pack()

        self.time_input = 0
        self.remaining = self.time_input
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

            self.remaining = self.time_input
            self.update_label()
            self.start_ticking()

        elif text == "Pause":
            self.button.configure(text="Resume")
            self.after_cancel(self.timer_id)
        elif text == "Resume":
            self.start_ticking()
        elif text == "Restart":
            self.remaining = self.time_input
            self.update_label()
            self.start_ticking()

    def countdown(self):
        """Counts down ticks."""
        self.remaining -= 1
        self.update_label()

        if self.remaining == 0:
            self.button.configure(text="Restart")
            return

        self.timer_id = self.after(1000, self.countdown)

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
        minutes, seconds = divmod(self.remaining, 60)
        self.label.configure(text=f"{minutes:02d}:{seconds:02d}")

    def show_error(self, message):
        """Updates label with error text"""
        self.label.configure(text=message)

    def start_ticking(self):
        """Starts timer from the last saved tick"""
        self.button.configure(text="Pause")
        self.timer_id = self.after(1000, self.countdown)


app = App()
app.mainloop()
