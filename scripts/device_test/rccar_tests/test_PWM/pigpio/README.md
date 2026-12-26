# pigpio — hardware PWM (recommended)

English | [日本語](README_ja.md)

[Check the wiring](../README.md#1-prepare-the-car), raise the wheels and leave
the ESC off. Run these commands from the **project root** (`OpenMiniCarWorks/`):

```sh
sudo apt install pigpio python3-pigpio
sudo systemctl start pigpiod
```

Run one script at a time:

```sh
python scripts/device_test/rccar_tests/test_PWM/pigpio/PWMTest.py
python scripts/device_test/rccar_tests/test_PWM/pigpio/key_calib.py
```

For [teleoperation](../README.md#5-teleoperation), install `python3-evdev`,
connect the input device to the Pi and choose one command:

```sh
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py
# or
python scripts/device_test/rccar_tests/test_PWM/teleoperation/joy_teleop.py
```

| Script | Function | Expected result |
| --- | --- | --- |
| [`PWMTest.py`](PWMTest.py) | `main()` uses `pi.hardware_PWM()` | Steering holds 10.15% for 2 seconds, then centers. The optional motor test runs 0.30 percentage points below neutral for 1 second. |
| [`key_calib.py`](key_calib.py) | `calibrate()` adjusts the previous trial | Each `+` adds 0.05 percentage points; `-` subtracts 0.05. |
| [`keyboard_teleop.py`](../teleoperation/keyboard_teleop.py) | `read_controls()` reads held keys | Hold W/S to drive and A/D to steer. Release to return to neutral. |
| [`joy_teleop.py`](../teleoperation/joy_teleop.py) | `read_controls()` reads both sticks | Left stick controls motor, right stick steers. PS or Up resets both. |

In `PWMTest.py`, press Enter to start at **9.65% steering, 10.58% motor**.
Switch on the ESC and check neutral. Press Enter to steer for 2 seconds.
Press Enter to skip the motor or type `yes` to try it for 1 second.
Switch off the ESC before the final Enter stops PWM. Follow the
[first-run steps](../README.md#3-check-neutral-steering-then-motor) before connecting
the motor. [Save calibration values manually](../README.md#4-fine-tune-pwm).

### Adjust PWM in Python

`pi.hardware_PWM(pin, frequency, duty)` takes duty in millionths.
For example, 9.65% is 96,500. Adding 5,000 changes it to 10.15%.

```python
center = round(STEERING_CENTER * 10_000)
pi.hardware_PWM(STEERING_PIN, HZ, center + 5_000)
time.sleep(2)
pi.hardware_PWM(STEERING_PIN, HZ, center)
```
