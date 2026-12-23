import customtkinter
from timer_row import TimerRow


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

        row = TimerRow(self.timer_frame, self.remove_timer)
        row.pack()
        self.timer_count += 1

    def remove_timer(self):
        self.timer_count -= 1
