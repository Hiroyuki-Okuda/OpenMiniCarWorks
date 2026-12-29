# Keyboard and controller teleoperation

English | [日本語](README_ja.md)

Drive and steer the car using a keyboard or PlayStation controller. Both
scripts use [common.py](common.py) for PWM output and the live terminal display.

## Setup

1. [Check the wiring and test neutral](../README.md#1-prepare-the-car).
2. Connect the keyboard or controller **directly to the Pi** by USB or Bluetooth.
   A keyboard on an SSH client cannot send key releases.
3. Install the input library: `sudo apt install python3-evdev`.

## Run

Raise the wheels and leave the ESC **off**. From the project root, run one command:

```sh
# Keyboard
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py

# PlayStation controller
python scripts/device_test/rccar_tests/test_PWM/teleoperation/joy_teleop.py
```

The default is [pigpio](../pigpio/README.md). For [RPi.GPIO](../RPiGPIO/README.md),
append `--backend RPiGPIO` to either command.

Both scripts select the first compatible input device by default. To choose a specific keyboard, run `python -m evdev.evtest` on the Pi, note its event path and exit with `Ctrl+C`. Replace `event7` below with your device:

```sh
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py --device /dev/input/event7
```

Check the printed device name and path before starting PWM. If the selected device is unavailable or incompatible, the script exits without trying another device.

1. Release all controls and press Enter to start PWM.
2. Wait for **Ready** and centered bars, then switch on the ESC and let it arm.
3. Check the directions with the wheels raised.

**Forward and reverse swapped?** Switch off the ESC and exit. In [common.py](common.py),
change `MOTOR_STEP = -0.40` to `MOTOR_STEP = +0.40`. Restart and retest with the
wheels raised. This setting applies to both PWM libraries and both input devices.

| Action | [Keyboard](keyboard_teleop.py) | [Controller](joy_teleop.py) |
| --- | --- | --- |
| Forward / reverse | Hold `W` / `S` | Left stick ↑ / ↓ |
| Steer left / right | Hold `A` / `D` | Right stick ← / → |
| Stop and center | Space or `N` | PS, D-pad ↑ or keyboard ↑ |

Release a key or stick to return that control to neutral. After a reset,
release all controls before driving again.

**Exit:** Press `Q` or Enter in the terminal. Switch off the ESC, then press
Enter again to stop PWM.
