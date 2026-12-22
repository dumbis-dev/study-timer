# Study Timer

A small always-on-top desktop timer for study sessions, built with Python and
[CustomTkinter](https://customtkinter.tomschimansky.com/). Run several timers
at once, type times the way you would say them (`25`, `1h 20m`), and pause,
resume or restart each one.

> **Status:** work in progress.

## Features

- Floating window that stays on top of other windows
- Several independent timers: the **+** button adds a row, up to a fixed
  maximum (`App.MAX_TIMERS`)
- Start, pause, resume and restart for every timer
- Optional title for each timer
- Flexible time input (see [Usage](#usage))
- Accurate countdown based on the system clock, so pausing, rapid clicking or
  a busy window do not make it drift
- The time field is both the input and the display: it shows the remaining
  time while a timer runs, and can be edited while paused or finished
- Invalid input is reported in the time field itself, in red

## Requirements

- Python 3 (developed on Windows 11 with Python 3.14)
- The packages listed in `requirements.txt` (CustomTkinter and its
  dependencies)

## Installation

Windows, PowerShell:

```powershell
git clone https://github.com/dumbis-dev/study-timer.git
cd study-timer
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If PowerShell refuses to run the activation script, allow local scripts for
your user once with
`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.

## Usage

1. Click **+** to add a timer row.
2. Type a time in the time field and click **Start**.
3. Use **Pause** / **Resume** while it runs. When it reaches `0s`, the button
   becomes **Restart**, which runs the same duration again.

### Accepted time formats

| Input             | Meaning                |
| ----------------- | ---------------------- |
| `25`              | 25 minutes             |
| `1h20m`           | 1 hour 20 minutes      |
| `1 Hour 20 MIN`   | 1 hour 20 minutes      |
| `10min 30s`       | 10 minutes 30 seconds  |
| `30s1h`           | 1 hour 30 seconds      |

- A bare number means minutes.
- Units can be written as `h`, `hr`, `hrs`, `hour(s)`, `m`, `min`, `mins`,
  `minute(s)`, `s`, `sec`, `secs`, `second(s)`, in any letter case and any
  order. Spaces are optional.
- Each unit can be used once, and only whole numbers are accepted.
- The total must be at least 1 second and at most 99:59:59.

### Editing a timer

- While a timer is **paused or finished**, click into the time field to
  clear it and type a new time. The button changes to **Start**, which starts
  a new run with the typed time.
- Click away without typing, and the previous text comes back.
- Press **Esc** to cancel an edit and restore the previous text.
- While a timer is running, its time field is locked.

## How it works

- **States:** each timer is a small state machine (`idle`, `running`,
  `paused`, `finished`). The button text is derived from the state and from
  whether the time field has been edited, so it always says what a click will
  do.
- **Countdown:** while running, the timer stores a *deadline* taken from
  `time.monotonic()` and recomputes the remaining time every 200 ms with
  Tkinter's `after()`. While paused, it stores the remaining duration instead.
  Nothing counts ticks, so a delayed callback cannot change the result.
- **Input parsing:** the time field is parsed with regular expressions into a
  number of seconds. The same field displays the remaining time in the format
  `1h 5s`, with zero units left out.
