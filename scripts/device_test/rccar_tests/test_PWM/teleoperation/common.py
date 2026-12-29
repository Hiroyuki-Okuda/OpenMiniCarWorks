"""Shared PWM setup, live display and shutdown for both teleoperation scripts."""

import argparse
import curses
import sys
from pathlib import Path

from evdev import InputDevice, list_devices

# Forward lowers duty on this car. Change -0.40 to +0.40 if forward runs backward.
MOTOR_STEP = -0.40


def find_device(name, matches, selected=None):
    paths = list_devices() if selected is None else [selected]
    for path in paths:
        try:
            device = InputDevice(path)
        except OSError as error:
            if selected is not None:
                raise SystemExit(f"Cannot open {path}: {error}") from error
            continue
        if matches(device.capabilities(absinfo=False)):
            return device
        device.close()
    if selected is not None:
        raise SystemExit(f"{selected} does not support the required {name} controls.")
    raise SystemExit(f"No readable {name} found. Check /dev/input permissions.")


def bar(value):
    position = round(value * 10)
    return "[" + "-" * (10 + position) + "|" + "-" * (10 - position) + "]"


def jog(screen, device, read_controls, title, help_lines, pwm, write):
    screen.timeout(20)
    ready = False
    while True:
        key = screen.getch()
        if key in (ord("q"), ord("Q"), 10, 13, curses.KEY_ENTER):
            return

        drive, turn, reset, centered = read_controls(device)
        # Require centered controls at startup and after a reset.
        if reset or key in (curses.KEY_UP, ord(" "), ord("n"), ord("N")):
            ready = False
        elif centered:
            ready = True
        if not ready:
            drive = turn = 0

        speed = pwm.MOTOR_NEUTRAL + drive * MOTOR_STEP
        angle = pwm.STEERING_CENTER + turn * 0.80
        write(speed, angle)

        status = "Ready" if ready else "Reset: release all controls"
        lines = [
            title,
            device.name,
            status,
            "At startup: switch on the ESC only when ready and centered.",
            "",
            *help_lines,
            "Q / Enter                          Quit",
            "",
            f"Motor     {speed:5.2f}%   REV  {bar(drive)}  FWD",
            f"Steering  {angle:5.2f}%   LEFT {bar(turn)}  RIGHT",
        ]
        screen.erase()
        rows, cols = screen.getmaxyx()
        for row, text in enumerate(lines[:rows]):
            if cols > 1:
                screen.addnstr(row, 0, text, cols - 1)
        screen.refresh()


def run(name, matches, read_controls, help_lines):
    parser = argparse.ArgumentParser(description=f"RC Car {name} Teleoperation")
    parser.add_argument("--backend", choices=["pigpio", "RPiGPIO"], default="pigpio")
    parser.add_argument(
        "--device",
        type=str,
        default=None,
        help="Input device path, e.g. /dev/input/event7",
    )

    args = parser.parse_args()
    driver = args.backend

    # Load the selected driver's calibrated settings without running its demo.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / driver))
    import PWMTest as pwm

    device = find_device(name, matches, args.device)
    title = f"RC Car {name} Teleoperation | {driver} | {pwm.HZ} Hz"
    print(f"{name}: {device.name} ({device.path})")
    input("Raise wheels, release controls and switch off the ESC. Press Enter to start.")
    if driver == "pigpio":
        import pigpio
        pi = pigpio.pi()
        if not pi.connected:
            raise SystemExit("Run sudo systemctl start pigpiod (source build: sudo pigpiod -l)")

        def write(speed, angle):
            # hardware_PWM uses millionths of a cycle: 1% = 10,000.
            pi.hardware_PWM(pwm.MOTOR_PIN, pwm.HZ, round(speed * 10_000))
            pi.hardware_PWM(pwm.STEERING_PIN, pwm.HZ, round(angle * 10_000))
    else:
        import RPi.GPIO as GPIO
        GPIO.setmode(GPIO.BCM)
        GPIO.setup([pwm.MOTOR_PIN, pwm.STEERING_PIN], GPIO.OUT)
        motor = GPIO.PWM(pwm.MOTOR_PIN, pwm.HZ)
        steering = GPIO.PWM(pwm.STEERING_PIN, pwm.HZ)
        motor.start(pwm.MOTOR_NEUTRAL)
        steering.start(pwm.STEERING_CENTER)

        def write(speed, angle):
            motor.ChangeDutyCycle(speed)
            steering.ChangeDutyCycle(angle)

    try:
        write(pwm.MOTOR_NEUTRAL, pwm.STEERING_CENTER)
        try:
            curses.wrapper(jog, device, read_controls, title, help_lines, pwm, write)
        except OSError as error:
            print(f"Input or output unavailable: {error}")
        finally:
            write(pwm.MOTOR_NEUTRAL, pwm.STEERING_CENTER)
        input("Switch off the ESC, then press Enter to finish.")
    finally:
        device.close()
        if driver == "pigpio":
            pi.hardware_PWM(pwm.MOTOR_PIN, 0, 0)
            pi.hardware_PWM(pwm.STEERING_PIN, 0, 0)
            pi.stop()
        else:
            motor.stop()
            steering.stop()
            # Release both PWM objects before rpi-lgpio closes the chip.
            del motor, steering
            GPIO.cleanup()
