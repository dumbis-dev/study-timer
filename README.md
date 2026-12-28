# Study Timer

A small, always-on-top desktop timer for study sessions, written in Python with [CustomTkinter](https://customtkinter.tomschimansky.com/). Run several timers side by side, for example a 25-minute study block followed by a 5-minute break, and get an alarm when one finishes.

<p align="center">
  <img src="screenshots/dark.png" alt="Study Timer in dark mode" width="45%">
  <img src="screenshots/light.png" alt="Study Timer in light mode" width="45%">
</p>

## Download

Windows users can get the latest build from the [Releases page](https://github.com/dumbis-dev/study-timer/releases/latest). Download the zip, unzip the whole folder and run `StudyTimer.exe`. No Python needed.

Windows may show a "Windows protected your PC" warning because the app isn't code-signed. Choose "More info" and then "Run anyway" if you trust it.

## Features

- **Always on top**, so the timer stays visible while you work.
- **Multiple timers** (up to 5), each with its own title. Add one with the **+** button and remove one with the **X** in its corner.
- **Start, pause, resume and restart** from a single button that changes with the timer's state.
- **Flexible time input**: type `25`, `1h20m` or `10 min 30 s` (see below).
- **Alarm when time is up**: a looping sound plays and the time flashes red until you stop it.
- **Friendly error messages** for invalid input, shown right in the time field.
- **Light and dark mode.**

## Run from source (Windows)

The alarm uses Python's `winsound` module, so the app currently runs on **Windows only**.

You need Python 3 installed. The project was developed and tested with Python 3.14.

```powershell
git clone https://github.com/dumbis-dev/study-timer.git
cd study-timer
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

The `venv` step creates an isolated environment, so the project's packages don't mix with the rest of your system. If PowerShell refuses to run the activation script, allow scripts for your user with `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### Fonts

The design uses the **Noto Sans JP** font (Black and SemiBold). If it isn't installed on your computer, the app still works, but Tk falls back to a default font and the look will differ slightly.

## Usage

1. Click **+** to add a timer.
2. Optionally type a title above the time.
3. Click the time field, type a duration and press **START**.
4. Use **PAUSE** and **RESUME** while it runs. When it finishes, the alarm sounds, and the button becomes **RESTART**.

### Time formats

| You type | Result |
| --- | --- |
| `25` | 25 minutes (a bare number means minutes) |
| `1h20m` | 1 hour 20 minutes |
| `10 min 30 s` | 10 minutes 30 seconds |
| `90s` | 90 seconds |

Units can be written as `h`, `hr`, `hours`, `m`, `min`, `minutes`, `s`, `sec` or `seconds`. Each unit can be used once per timer, and the maximum is 99:59:59.

### Editing a timer

- Click the time field to clear it and type a new time. While a timer is running, the field is locked.
- If you leave the field empty and click away, the previous time comes back.
- Press **Esc** while editing to restore the previous time.

### Stopping the alarm

Click the time field, or press **RESTART**, delete the timer, or close the window. If several timers ring at once, the sound keeps playing until the last one is stopped.

## Project structure

```
study-timer/
├── main.py          # starts the app
├── app.py           # main window, adding and removing timers
├── timer_row.py     # one timer: its state, countdown, alarm and layout
├── sounds/          # alarm sound
├── icons/           # + and X icons
├── screenshots/     # images used in this README
├── requirements.txt
└── StudyTimer.spec  # PyInstaller build settings
```

## Known issues

- A brief black flash can appear for a split second when the window grows after adding a timer. It's cosmetic only.
