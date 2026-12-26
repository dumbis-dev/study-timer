import customtkinter
from timer_row import TimerRow
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
PLUS_ICON = HERE / "icons" / "plus.png"

WINDOW_COLOR = ("#EBEBEB", "#242424")


class App(customtkinter.CTk):
    """Window for the app"""

    MAX_TIMERS = 2

    def __init__(self):
        super().__init__(fg_color=WINDOW_COLOR)

        # Icons
        self.plus_icon = customtkinter.CTkImage(
            light_image=Image.open(PLUS_ICON),
            size=(20, 20),
        )

        self.title("Study Timer")
        self.minsize(360, 0)
        self.attributes(topmost=True)
        self.timer_frame = customtkinter.CTkFrame(
            self, width=0, height=0, fg_color="transparent"
        )

        # Buttons
        self.plus_button = customtkinter.CTkButton(
            self,
            text="",
            image=self.plus_icon,
            fg_color=WINDOW_COLOR,
            hover=False,
            width=20,
            height=20,
            command=self.add_timer,
        )
        self.plus_button.pack(pady=5)

        self.timer_count = 0

    def add_timer(self):

        if self.timer_count >= App.MAX_TIMERS:
            return

        row = TimerRow(self.timer_frame, self.remove_timer)
        row.pack(pady=10, fill="x")
        self.timer_count += 1
        if self.timer_count == 1:
            self.timer_frame.pack(padx=10, pady=10, fill="x", before=self.plus_button)
        self.update_idletasks()

    def remove_timer(self):
        self.timer_count -= 1
        if self.timer_count == 0:
            self.timer_frame.pack_forget()
