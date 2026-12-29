# Copyright (c) 2023 MODECO
# Released under the MIT license. See https://opensource.org/licenses/MIT
import time
import pigpio

# BCM GPIO numbers: GPIO 12 drives the ESC signal, GPIO 13 the steering servo.
MOTOR_PIN = 12
STEERING_PIN = 13
HZ = 70  # Send 70 pulses per second on each pin.
MOTOR_NEUTRAL = 10.58  # duty cycle in percent
STEERING_CENTER = 9.65


def main():
    input("Raise the wheels and switch off the ESC. Press Enter to start.")
    # Connect to pigpiod, the service that controls the Pi's GPIO pins.
    pi = pigpio.pi()
    if not pi.connected:
        raise SystemExit("Run sudo systemctl start pigpiod (source build: sudo pigpiod -l)")

    # hardware_PWM uses millionths of a cycle: 1% = 10,000.
    # To get percent: raw duty cycle * 100 / 1,000,000.
    # To get the raw value: percent * 10,000. For example, 9.65% becomes 96,500.
    neutral = round(MOTOR_NEUTRAL * 10_000)
    center = round(STEERING_CENTER * 10_000)
    try:
        # 1. Start with the motor stopped and steering centered.
        # hardware_PWM(pin, frequency, duty) starts PWM on the first call.
        pi.hardware_PWM(MOTOR_PIN, HZ, neutral)
        pi.hardware_PWM(STEERING_PIN, HZ, center)
        input("Switch on the ESC. If the wheels are still, press Enter to steer.")

        # 2. Turn briefly (+0.50 percentage points), then center the wheels.
        print("--- Test Steering ---", flush=True)
        pi.hardware_PWM(STEERING_PIN, HZ, center + 5_000)
        time.sleep(2)
        pi.hardware_PWM(STEERING_PIN, HZ, center)

        # 3. Only try the motor when requested (-0.30 percentage points).
        if input("Type yes to try the motor, or press Enter to skip: ") == "yes":
            print("--- Test Motor ---", flush=True)
            pi.hardware_PWM(MOTOR_PIN, HZ, neutral - 3_000)
            time.sleep(1)
            pi.hardware_PWM(MOTOR_PIN, HZ, neutral)

        input("Switch off the ESC, then press Enter to finish.")
    finally:
        # Set frequency to zero to stop both outputs before disconnecting.
        pi.hardware_PWM(MOTOR_PIN, 0, 0)
        pi.hardware_PWM(STEERING_PIN, 0, 0)
        pi.stop()


if __name__ == "__main__":
    main()
