# Copyright (c) 2023 MODECO
# Released under the MIT license. See https://opensource.org/licenses/MIT
import time
import RPi.GPIO as GPIO

# BCM GPIO numbers: GPIO 12 drives the ESC signal, GPIO 13 the steering servo.
MOTOR_PIN = 12
STEERING_PIN = 13
HZ = 70  # Send 70 pulses per second on each pin.
MOTOR_NEUTRAL = 10.58  # duty cycle in percent
STEERING_CENTER = 9.65


def main():
    input("Raise the wheels and switch off the ESC. Press Enter to start.")
    # Use GPIO numbers and configure both pins to send signals.
    GPIO.setmode(GPIO.BCM)
    GPIO.setup([MOTOR_PIN, STEERING_PIN], GPIO.OUT)

    # Create one software PWM channel per pin. Pulses begin at start().
    motor = GPIO.PWM(MOTOR_PIN, HZ)
    steering = GPIO.PWM(STEERING_PIN, HZ)

    try:
        # 1. Start with the motor stopped and steering centered.
        # RPi.GPIO takes duty cycle directly in percent, from 0 to 100.
        motor.start(MOTOR_NEUTRAL)
        steering.start(STEERING_CENTER)
        input("Switch on the ESC. If the wheels are still, press Enter to steer.")

        # 2. Turn briefly, then center the wheels.
        print("--- Test Steering ---", flush=True)
        steering.ChangeDutyCycle(STEERING_CENTER + 0.30)
        time.sleep(0.5)
        steering.ChangeDutyCycle(STEERING_CENTER)

        # 3. Only try the motor when requested.
        if input("Type yes to try the motor, or press Enter to skip: ") == "yes":
            print("--- Test Motor ---", flush=True)
            motor.ChangeDutyCycle(MOTOR_NEUTRAL - 0.30)
            time.sleep(0.5)
            motor.ChangeDutyCycle(MOTOR_NEUTRAL)

        input("Switch off the ESC, then press Enter to finish.")
    finally:
        # Stop both PWM channels and release the GPIO pins.
        motor.stop()
        steering.stop()
        # rpi-lgpio calls stop() again when each PWM object is released.
        del motor, steering
        GPIO.cleanup()


if __name__ == "__main__":
    main()
