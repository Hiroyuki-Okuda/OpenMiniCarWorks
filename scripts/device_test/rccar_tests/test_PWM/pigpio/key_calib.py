# Copyright (c) 2023 MODECO
# Released under the MIT license. See https://opensource.org/licenses/MIT
import time
import pigpio

# Reuse the pins, frequency and neutral settings from the first example.
from PWMTest import HZ, MOTOR_PIN, MOTOR_NEUTRAL, STEERING_PIN, STEERING_CENTER


def calibrate(pi, pin, neutral):
    # Start at neutral and keep each trial within 0.50 percentage points of it.
    duty = neutral
    while True:
        key = input("+ or - to adjust by 0.05, Enter to finish: ").strip()
        if not key:
            return
        if key == "+":
            duty = min(duty + 0.05, neutral + 0.50)
        elif key == "-":
            duty = max(duty - 0.05, neutral - 0.50)
        else:
            continue

        # Return to neutral after each trial, but remember the last value for +/-.
        print(f"Trying {duty:.2f}% for half a second")
        pi.hardware_PWM(pin, HZ, round(duty * 10_000))
        time.sleep(0.5)
        pi.hardware_PWM(pin, HZ, round(neutral * 10_000))


if __name__ == "__main__":
    input("Raise the wheels and switch off the ESC. Press Enter to start.")
    # Connect to the pigpiod service before sending any signals.
    pi = pigpio.pi()
    if not pi.connected:
        raise SystemExit("Run sudo systemctl start pigpiod (source build: sudo pigpiod -l)")
    try:
        # 1. Start both outputs at neutral. hardware_PWM uses 10,000 units per 1%.
        # Percent = raw duty cycle * 100 / 1,000,000. Multiply percent by 10,000 to reverse it.
        pi.hardware_PWM(MOTOR_PIN, HZ, round(MOTOR_NEUTRAL * 10_000))
        pi.hardware_PWM(STEERING_PIN, HZ, round(STEERING_CENTER * 10_000))

        # 2. Adjust steering while the motor stays at neutral.
        print("Switch on the ESC and check neutral. Adjust steering first.")
        calibrate(pi, STEERING_PIN, STEERING_CENTER)

        # 3. Adjust the motor only when requested.
        if input("Type yes to adjust the motor, or press Enter to skip: ") == "yes":
            calibrate(pi, MOTOR_PIN, MOTOR_NEUTRAL)
        input("Switch off the ESC, then press Enter to finish.")
    finally:
        # Set frequency to zero to stop both outputs before disconnecting.
        pi.hardware_PWM(MOTOR_PIN, 0, 0)
        pi.hardware_PWM(STEERING_PIN, 0, 0)
        pi.stop()
