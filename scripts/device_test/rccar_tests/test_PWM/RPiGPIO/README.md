# RPi.GPIO — software PWM

English | [日本語](README_ja.md)

[Check the wiring](../README.md#1-prepare-the-car), raise the wheels and leave
the ESC off. Run these commands from the **project root** (`OpenMiniCarWorks/`):

```sh
sudo apt install python3-rpi.gpio
```

Run one script at a time:

```sh
python scripts/device_test/rccar_tests/test_PWM/RPiGPIO/PWMTest.py
python scripts/device_test/rccar_tests/test_PWM/RPiGPIO/key_calib.py
```

For [teleoperation](../README.md#5-teleoperation), install `python3-evdev` using `sudo apt install python3-evdev`,
connect the input device to the Pi and choose one command:

```sh
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py --backend RPiGPIO
# or
python scripts/device_test/rccar_tests/test_PWM/teleoperation/joy_teleop.py --backend RPiGPIO
```

| Script | Function | Expected result |
| --- | --- | --- |
| [`PWMTest.py`](PWMTest.py) | `main()` uses `ChangeDutyCycle()` | Steering holds 10.15% for 2 seconds, then centers. The optional motor test runs 0.30 percentage points below neutral for 1 second. |
| [`key_calib.py`](key_calib.py) | `calibrate()` adjusts the previous trial | Each `+` adds 0.02 percentage points; `-` subtracts 0.02. |
| [`keyboard_teleop.py`](../teleoperation/keyboard_teleop.py) | `read_controls()` reads held keys | Hold W/S to drive and A/D to steer. Release to return to neutral. |
| [`joy_teleop.py`](../teleoperation/joy_teleop.py) | `read_controls()` reads both sticks | Left stick controls motor, right stick steers. PS or Up resets both. |

For the first steering test, **disconnect the battery before unplugging the motor**.
Reconnect the battery with the ESC off. `PWMTest.py` sends `MOTOR_NEUTRAL`
throughout steering, even if you skip the motor trial. Verify neutral separately
for RPi.GPIO before driving. If the wheels spin at neutral, switch off the ESC immediately.
Switch on the ESC and check neutral. Press Enter to steer for 2 seconds.
Press Enter to skip the motor or type `yes` to try it for 1 second.
Switch off the ESC before the final Enter stops PWM. Follow the
[first-run steps](../README.md#3-check-neutral-steering-then-motor) before connecting
the motor. [Save calibration values manually](../README.md#4-fine-tune-pwm).

> **Checking for jitter:** With the ESC on, pause before pressing Enter to
> steer. If the front wheels twitch slightly while `PWMTest.py` holds the
> steering command at center, software PWM timing may be varying. Try
> [pigpio](../pigpio/README.md) for steadier pulses.

### Adjust PWM in Python

`ChangeDutyCycle()` takes a percentage. After initialization, use:

```python
steering.ChangeDutyCycle(STEERING_CENTER + 0.50)
time.sleep(2)
steering.ChangeDutyCycle(STEERING_CENTER)
motor.ChangeDutyCycle(MOTOR_NEUTRAL)
```
