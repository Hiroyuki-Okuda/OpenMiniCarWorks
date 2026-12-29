# Raspberry Pi PWM Setup and Testing

English | [日本語](README_ja.md)

The Raspberry Pi uses [pulse width modulation (PWM)](#appendix-how-pwm-works)
to control the steering servo and electronic speed controller (ESC).
Test steering first, then connect the motor and check the throttle.

For Raspberry Pi 4, we recommend **pigpio**. Hardware PWM keeps pulse timing
steady when the CPU is busy. Small changes in timing are called *jitter*.

> **RPi.GPIO:** During `PWMTest.py`, you may notice the front wheels twitch
> slightly after switching on the ESC, even before you press Enter to steer.
> This can be a sign of software PWM jitter.

| Method | Pulse generation | Jitter under CPU load | Setup |
| --- | --- | --- | --- |
| [pigpio (recommended)](pigpio/README.md) | Hardware PWM | Low | Start `pigpiod` first (Trixie: apt on 32-bit, source build on 64-bit) |
| [RPi.GPIO](RPiGPIO/README.md) | Software PWM | Can be high | Run the script directly |

Neither library supports Raspberry Pi 5.

## 1. Prepare the car

1. Raise **all wheels** off the ground. Keep the ESC switch within reach.
2. Switch off the ESC. Disconnect the battery and Pi power.
3. Leave the motor disconnected for the first steering test.

| Car parts | Jumper wires and ground splitter |
| --- | --- |
| ![Labeled RC car parts](media/parts_with_label.png) | ![Male-to-female jumpers and Y-connector](media/jumper_with_label.png) |

### Full wiring setup

[![Raspberry Pi 4B, ESC, battery, receiver, steering servo and shared ground wiring for the first steering test](media/full_setup_with_label.png)](media/full_setup_with_label.png)

The photo shows the first steering test setup with the **motor disconnected**.
Keep the battery unplugged while wiring. Connect it in [section 2](#2-choose-one-library)
to power the ESC, receiver and servo. Power the Pi separately.

### ESC and servo wiring

**Reference:** [Standard RC wiring (YouTube)](https://www.youtube.com/watch?v=x1pjUpL54BM).
In a standard setup, the handheld controller sends commands wirelessly to the
receiver. Both three-pin plugs connect to the receiver, which sends PWM to
the ESC and steering servo.

**For this setup, the Raspberry Pi generates PWM.** Use male-to-female
jumpers to separate the signal wires from power and ground:

1. Connect only VCC and GND to the receiver. Leave its signal pins unused.
2. Connect each PWM wire to the Pi using the table below. GPIO numbers use
   BCM numbering; the numbers in parentheses are physical header pins.
3. Connect the [shared ground](#y-connector-shared-ground) using the Y-connector.

| Typical wire | ESC | Steering servo |
| --- | --- | --- |
| White (PWM) | GPIO 12 (pin 32) | GPIO 13 (pin 33) |
| Red (VCC) | Receiver CH2 `+` | Receiver CH1 `+` |
| Black (GND) | Y-connector → receiver CH2 `−` and Pi pin 34 | Receiver CH1 `−` |

Check wire colors and channel labels against your hardware. **Never connect
receiver VCC or motor leads to the Pi.** The ESC supplies power to the motor.

#### Y-connector (shared ground)

The supplied Y-connector has **1 male pin and 3 female sockets**. Use the
male pin and two sockets to give the Pi and receiver a common ground:

1. **Male pin** → GND on the ESC’s three-pin plug (black wire).
2. **One female socket** → receiver CH2 `−` (GND).
3. **Another female socket** → Raspberry Pi GND (physical pin **34**).

Leave the third female socket unused.

| Wiring diagram | GPIO chart |
| --- | --- |
| [<img src="media/GPIO_connection.png" alt="Receiver, ESC and servo wiring" height="340">](media/GPIO_connection.png) | [<img src="media/GPIO.png" alt="Raspberry Pi GPIO pin numbers" height="340">](media/GPIO.png) |

### ESC-to-motor wiring

**Leave the motor disconnected for the first steering test.** Before connecting
it, switch off the ESC, disconnect the battery and check the ESC motor mode.

- **Brushed motor:** Two power leads (+/−). Brushes inside the motor switch the current.
- **Brushless motor:** Three phase leads. The ESC switches the current electronically.
  Some motors also have a sensor cable.

The Pi sends the same type of throttle signal to the ESC for either motor.
The table below applies only to the **Tamiya TBLE-04S in brushed mode**.
For other models, check the manufacturer's wiring diagram.

| ESC motor output | Brushed motor lead |
| --- | --- |
| Yellow | Red (+) |
| Blue | Black (−) |
| Orange | Leave disconnected and insulate the connector. |

Reference: [Tamiya TBLE-04S manual (PDF)](https://www.tamiyausa.com/media/files/45069ml-1207-ad8e.pdf), “Connection (Brushed motors)”.

## 2. Choose one library

1. With the ESC off, reconnect the battery and power on the Pi.
2. Follow the [pigpio setup](pigpio/README.md) or [RPi.GPIO setup](RPiGPIO/README.md).
3. Check `MOTOR_NEUTRAL` and `STEERING_CENTER` in that library's `PWMTest.py` against your hardware.

**Neutral** means the motor is stopped and the wheels point straight ahead.
Both examples use 70 Hz. Verify neutral separately for each library, even
when the configured percentages match.

Run **one command at a time** from the project root (`OpenMiniCarWorks/`).
The commands assume `python` runs Python 3.

> [!IMPORTANT]
> - **Start PWM first**, then switch on the ESC so it receives neutral.
> - **Switch off the ESC first**, then stop PWM to avoid signal-loss alarms.
> - If interrupted or disconnected, switch off the ESC immediately. PWM may continue.

## 3. Check neutral, steering, then motor

```sh
python scripts/device_test/rccar_tests/test_PWM/pigpio/PWMTest.py
# or
python scripts/device_test/rccar_tests/test_PWM/RPiGPIO/PWMTest.py
```

1. **Neutral:** Press Enter to start PWM. Switch on the ESC and wait for it to arm.
   If the wheels spin or the servo strains, switch off the ESC immediately
   and check the neutral settings before retrying.
2. **Steering:** Press Enter. The wheels should hold a turn for 2 seconds, then center.
3. **First run:** Press Enter to skip the motor. Switch off the ESC, then press Enter to exit.
4. **Connect the motor:** Keep the ESC off, **disconnect the battery**, then
   follow the [ESC-to-motor wiring instructions](#esc-to-motor-wiring).
5. **Second run:** Reconnect the battery with the ESC off and wheels raised.
   Run the script again and repeat steps 1–2. Type `yes` and press Enter for a 1-second motor test.
6. Switch off the ESC, then press Enter to exit.

**Expected result:** The wheels turn briefly and recenter. The motor should
return to neutral after the test. If it never moves, check that the ESC has
armed. A small change can fall within its neutral range.

## 4. Fine-tune PWM

```sh
python scripts/device_test/rccar_tests/test_PWM/pigpio/key_calib.py
# or
python scripts/device_test/rccar_tests/test_PWM/RPiGPIO/key_calib.py
```

1. Start PWM, then switch on the ESC.
2. Type `+` or `-` and press Enter. Each trial adjusts the previous value for 0.5 seconds, then returns to neutral.
3. Press Enter to finish steering. Type `yes` to adjust the motor or press Enter to skip.
4. Record the values that center the wheels and stop the motor. Switch off the ESC and exit.
5. Update `STEERING_CENTER` and `MOTOR_NEUTRAL` in the selected `PWMTest.py`.
   All scripts reuse these settings. Calibration does not save them automatically.

**Example:** Starting at 9.65% steering, two `+` trials with pigpio give
9.70% and 9.75%. RPi.GPIO uses smaller steps.

| Library | Step per trial | Maximum change from neutral |
| --- | --- | --- |
| pigpio | 0.05 percentage points | ±0.50 percentage points |
| RPi.GPIO | 0.02 percentage points | ±0.50 percentage points |

## 5. Teleoperation

[Teleoperation quick start](teleoperation/README.md)

1. Connect a keyboard or PlayStation controller **directly to the Pi**. SSH cannot report key releases.
2. Install the input library once: `sudo apt install python3-evdev`.
3. Run one command below. For RPi.GPIO, append `--backend RPiGPIO`. The default is pigpio.
   To select a specific input device, append `--device /dev/input/event7` using the event path shown by `python -m evdev.evtest`.

   ```sh
   python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py
   # or
   python scripts/device_test/rccar_tests/test_PWM/teleoperation/joy_teleop.py
   ```

4. Check the detected device name and release all controls. Press Enter to start PWM.
5. Wait for **Ready** and centered bars. Switch on the ESC and wait for it to arm.
6. Check movement with the wheels raised. The bars show commands; actual direction depends on your setup.

| Action | Keyboard | Controller |
| --- | --- | --- |
| Forward / reverse | `W` / `S` | Left stick ↑ / ↓ |
| Left / right | `A` / `D` | Right stick ← / → |
| Stop and center | Space or `N` | PS, D-pad ↑ or keyboard ↑ |

- **Keyboard:** Hold `W` + `A` to drive forward and turn left. Release `A` to straighten while driving.
- **Controller:** Move a stick farther for a stronger command. The first 12% of travel in either direction ignores small stick drift.
- **Release:** Each control returns to neutral when released. After a reset, release all controls to resume.
- **Limits:** Full input changes motor duty by ±0.40 percentage points and steering by ±0.80.
- **Motor direction:** Forward lowers duty for both libraries. If `W` or left stick ↑ drives backward, switch off the ESC and change `MOTOR_STEP` from `-0.40` to `+0.40` in [common.py](teleoperation/common.py). Restart and test with the wheels raised.
- **Disconnect:** The script requests neutral when Linux reports a disconnect. Wireless detection can lag, so keep the ESC switch within reach.
- **Exit:** Press `Q` or Enter in the terminal. Switch off the ESC, then press Enter again.

## Appendix: How PWM works

| PWM timing | Duty cycle and average voltage |
| :---: | :---: |
| [<img src="media/pwm_label.png" alt="PWM high time, low time and period" height="175">](media/pwm_label.png) | [<img src="media/pwm_avg.png" alt="Average voltage at different duty cycles" height="175">](media/pwm_avg.png) |

- **Pulse width:** `t_on` is the time the signal stays high. `t_off` is the time it stays low.
- **Period:** `T = t_on + t_off` (one cycle).
- **Frequency:** `F = 1 / T` (cycles per second).
- **Duty cycle:** `t_on / T × 100%` ← **Adjust this in the code.**

To convert a pulse width from your hardware manual, use
`duty (%) = pulse width (ms) × frequency (Hz) / 10`.
At 70 Hz, one cycle lasts 14.29 ms. A 1.5 ms pulse gives `1.5 × 70 / 10 = 10.5%` duty.

At a fixed frequency, increasing duty widens the pulse. The servo and ESC read this width as
steering and throttle commands. Their supply voltage stays the same.

The right diagram uses 5 V at 500 Hz. The Pi uses 3.3 V signals at 70 Hz here.
