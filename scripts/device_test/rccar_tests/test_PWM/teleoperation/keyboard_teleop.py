# Copyright (c) 2023 MODECO
# Released under the MIT license. See https://opensource.org/licenses/MIT
"""Hold keys on a keyboard connected to the Pi to drive and steer."""

from evdev import ecodes as ec
from common import run

HELP = [
    "    W       W/S       Forward / Reverse",
    "  A S D     A/D       Left / Right",
    "            Space/N   Stop and center",
    "Release a key to return its control to neutral.",
]


def matches(controls):
    keys = controls.get(ec.EV_KEY, [])
    return all(key in keys for key in (ec.KEY_W, ec.KEY_S, ec.KEY_A, ec.KEY_D))


def read_controls(keyboard):
    # Read the keys held together, independently of keyboard auto-repeat.
    keys = keyboard.active_keys()
    drive = int(ec.KEY_W in keys) - int(ec.KEY_S in keys)
    turn = int(ec.KEY_D in keys) - int(ec.KEY_A in keys)
    reset = ec.KEY_SPACE in keys or ec.KEY_N in keys
    # Opposing keys cancel motion, but both must be released after a reset.
    centered = not any(key in keys for key in (ec.KEY_W, ec.KEY_S, ec.KEY_A, ec.KEY_D))
    return drive, turn, reset, centered


if __name__ == "__main__":
    run("Keyboard", matches, read_controls, HELP)
