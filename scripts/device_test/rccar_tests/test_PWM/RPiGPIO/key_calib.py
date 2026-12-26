# Copyright (c) 2023 MODECO
# Released under the MIT license. See https://opensource.org/licenses/MIT
import time
import RPi.GPIO as GPIO

# Reuse the pins, frequency and neutral settings from the first example.
from PWMTest import HZ, MOTOR_PIN, MOTOR_NEUTRAL, STEERING_PIN, STEERING_CENTER


def calibrate(pwm, neutral):
    # Start at neutral and keep each trial within 0.50 percentage points of it.
    duty = neutral
    while True:
        key = input("+ or - to adjust by 0.02, Enter to finish: ").strip()
        if not key:
            return
        if key == "+":
            duty = min(duty + 0.02, neutral + 0.50)
        elif key == "-":
            duty = max(duty - 0.02, neutral - 0.50)
        else:
            continue

        # Return to neutral after each trial, but remember the last value for +/-.
        print(f"Trying {duty:.2f}% for half a second")
        pwm.ChangeDutyCycle(duty)
        time.sleep(0.5)
        pwm.ChangeDutyCycle(neutral)


if __name__ == "__main__":
    input("Raise the wheels and switch off the ESC. Press Enter to start.")
    # Use GPIO numbers and configure both pins to send signals.
    GPIO.setmode(GPIO.BCM)
    GPIO.setup([MOTOR_PIN, STEERING_PIN], GPIO.OUT)

    # Create one software PWM channel per pin.
    motor = GPIO.PWM(MOTOR_PIN, HZ)
    steering = GPIO.PWM(STEERING_PIN, HZ)
    try:
        # 1. Start both outputs at neutral. RPi.GPIO takes duty cycle in percent.
        motor.start(MOTOR_NEUTRAL)
        steering.start(STEERING_CENTER)

        # 2. Adjust steering while the motor stays at neutral.
        print("Switch on the ESC and check neutral. Adjust steering first.")
        calibrate(steering, STEERING_CENTER)

        # 3. Adjust the motor only when requested.
        if input("Type yes to adjust the motor, or press Enter to skip: ") == "yes":
            calibrate(motor, MOTOR_NEUTRAL)
        input("Switch off the ESC, then press Enter to finish.")
    except (KeyboardInterrupt, EOFError):
        print("\nSwitch off the ESC.")
    finally:
        # Stop both PWM channels and release the GPIO pins.
        motor.stop()
        steering.stop()
        # Release both PWM objects while rpi-lgpio still has an open chip.
        del motor, steering
        GPIO.cleanup()
