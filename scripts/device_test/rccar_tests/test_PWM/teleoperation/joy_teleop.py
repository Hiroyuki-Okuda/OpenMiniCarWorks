"""Drive with the left stick and steer with the right stick."""

from evdev import ecodes as ec
from common import run

HELP = [
    "Left stick up/down     Forward / Reverse",
    "Right stick left/right Left / Right",
    "PS / D-pad Up / Up arrow / Space   Reset",
]


def matches(controls):
    # Linux can expose the touchpad and motion sensor as separate devices.
    axes = controls.get(ec.EV_ABS, [])
    buttons = controls.get(ec.EV_KEY, [])
    return ec.BTN_SOUTH in buttons and ec.ABS_Y in axes and ec.ABS_RX in axes


def stick(axis):
    # Scale the controller's range to -1..1 and ignore drift near center.
    value = 2 * (axis.value - axis.min) / (axis.max - axis.min) - 1
    dead_zone = 0.12
    if abs(value) <= dead_zone:
        return 0
    amount = min(1, (abs(value) - dead_zone) / (1 - dead_zone))
    return amount if value > 0 else -amount


def read_controls(pad):
    # Pushing the left stick forward gives a negative Y reading.
    drive = -stick(pad.absinfo(ec.ABS_Y))
    turn = stick(pad.absinfo(ec.ABS_RX))

    # Catch quick reset taps between screen updates as well as held buttons.
    buttons = (ec.BTN_MODE, ec.BTN_DPAD_UP)
    reset = any(key in buttons for key in pad.active_keys())
    if ec.ABS_HAT0Y in pad.capabilities(absinfo=False)[ec.EV_ABS]:
        reset = reset or pad.absinfo(ec.ABS_HAT0Y).value < 0
    try:
        for event in pad.read():
            if event.type == ec.EV_KEY and event.code in buttons and event.value:
                reset = True
            if event.type == ec.EV_ABS and event.code == ec.ABS_HAT0Y and event.value < 0:
                reset = True
    except BlockingIOError:
        pass  # No new events since the last update.
    return drive, turn, reset, drive == 0 and turn == 0


if __name__ == "__main__":
    run("Controller", matches, read_controls, HELP)
