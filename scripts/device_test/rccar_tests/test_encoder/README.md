# Raspberry Pi Encoder Setup and Testing

**English** | [日本語](doc/README_ja.md)

This guide shows how to connect a wheel encoder to a Raspberry Pi 4B, check its signals, and use them to estimate wheel speed.

## 1. Prepare the Equipment
Prepare the following equipment:

- **Encoder module, holder, and encoder wheel**
- **Female-to-female jumper wires** to connect the module to the Raspberry Pi GPIO pins

<div style="width: 100%; max-width: 1200px; margin: 0 auto;">
  <table style="border-collapse: collapse; width: 100%;">
    <tr>
      <td style="width: 50%; padding: 10px;">
        <img src="media/tools_label.png" alt="Encoder, holder, and wheel" style="width: 100%; height: auto; border: none;">
        <p style="text-align: center;"><strong>Encoder, Holder, and Wheel</strong></p>
      </td>
      <td style="width: 50%; padding: 10px;">
        <img src="media/female_jumper.jpg" alt="Female-to-Female Jumper Wires" style="width: 100%; height: auto; border: none;">
        <p style="text-align: center;"><strong>Female-to-Female Jumper Wires</strong></p>
      </td>
    </tr>
  </table>
</div>

## 2. Install the Encoder Module
Before connecting any wires, **shut down the Raspberry Pi and disconnect its power supply**.

1. Attach the encoder to its holder so the edge of the wheel passes through the sensor slot.
2. Check the module’s supply voltage rating. If it supports **3.3V**, start with the wiring below. For a **5V-only** module, use the [5V instructions](#encoder-power-supply-33v-or-5v) instead.
3. Use the wire colors to trace each connection, and **check the label on each pin**. The pin order on the module may differ from the diagram.
4. Check all connections before switching on the Raspberry Pi.
5. Power on the Raspberry Pi and follow the [test instructions in Section 3](#3-python-api-test) to run [`show_encoder_state.py`](show_encoder_state.py). Turn the wheel slowly and check that both A and B switch between `0` and `1`.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="media/GPIO_encoder.png" alt="GPIO Encoder Wiring Diagram" width="100%">
      <br><strong>GPIO Wire Connection</strong>
    </td>
    <td align="center" width="50%">
      <img src="media/GPIO_table.png" alt="Raspberry Pi GPIO Pin Table" width="100%">
      <br><strong>GPIO Table</strong>
    </td>
  </tr>
</table>

| Encoder signal | BCM GPIO | Physical pin |
| -------------- | -------- | ------------ |
| Encoder A | GPIO 22 | Pin 15 |
| Encoder B | GPIO 27 | Pin 13 |
| GND | GND | Pin 14 |
| VCC | 3.3V (if supported by the module) | Pin 17 |

**Note:** Physical **Pin 6** is another ground pin and can be used in place of Pin 14.

<figure>
  <img src="media/complete_setup.jpg" alt="Completed Encoder Setup">
  <figcaption><strong>Completed Setup</strong></figcaption>
</figure>

### Encoder Power Supply (3.3V or 5V)

The supplied encoder needed **5V** to detect wheel rotation in testing. If both channels respond to the wheel at **3.3V** in Section 3.1, keep the 3.3V connection.

**If the wheel does not register at 3.3V:**

1. Check the module’s specifications. **Try 5V only if the module is rated for it.** If 5V support is unknown or the module is rated for 3.3V only, skip the 5V connection and troubleshoot at 3.3V.
2. Shut down the Raspberry Pi and unplug its power supply. Disconnect A and B from the GPIO pins. Connect VCC to **physical Pin 2 (5V)** and GND to **physical Pin 14**.
3. Check the output ratings at a **5V supply**. Connect A and B directly as shown below only if both outputs stay at **3.3V or lower**. If either can exceed 3.3V, use a suitable level shifter or voltage divider. If the output ratings are unknown, leave A and B disconnected until you verify them. **Never connect a 5V signal directly to a GPIO pin.**
4. Once both signals are safe for GPIO and connected, power on the Pi and run `show_encoder_state.py` as described in Section 3.1. If both channels switch between `0` and `1` as the wheel turns, no multimeter check is needed.

<table>
  <tr>
    <td align="center" valign="bottom" width="50%">
      <img src="media/GPIO_encoder_5v.png" alt="Encoder wiring diagram with VCC connected to physical Pin 2" width="100%">
      <br><strong>5V Wiring Diagram</strong>
    </td>
    <td align="center" valign="bottom" width="50%">
      <img src="media/5v_complete.jpg" alt="Encoder connected to the Raspberry Pi using the 5V supply" width="100%">
      <br><strong>Completed 5V Setup</strong>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">Direct GPIO connections require both A and B outputs to stay at <strong>3.3V or lower</strong>.</td>
  </tr>
</table>

**If either channel still does not change, use a multimeter:**

1. Set the meter to DC voltage. With the encoder powered, place the black probe on the encoder’s GND and the red probe on VCC. If the reading is not close to the selected supply voltage (**3.3V or 5V**), switch off power and check the power wiring.
2. If the supply is correct, shut down and unplug the Pi. Disconnect A and B from the GPIO pins and fit any pull-up resistors required by the module. Restore power and measure each output relative to GND. Turn the wheel slowly, pausing with a tooth and then a gap in the sensor slot.
3. If an output stays fixed, check the wiring and wheel alignment. If both are correct and the output still does not change, the encoder may be faulty.

## 3. Python API Test
Both test scripts use the `RPi.GPIO` Python library to read the encoder. If the library is not installed on Raspberry Pi OS, run the following commands:

```bash
sudo apt update
sudo apt install python3-rpi.gpio
```

Run the following Python commands from the repository root (`OpenMiniCarWorks/`) on the Raspberry Pi. Press **Ctrl+C** to stop each script.

### 3.1. `show_encoder_state.py` — Basic Encoder Signal Test

```bash
python scripts/device_test/rccar_tests/test_encoder/show_encoder_state.py
```

Turn the wheel slowly. As the teeth block the light and the gaps let it through, **each channel** should switch between `0` and `1`. Example output:

```text
A:1 B:1
A:1 B:0
A:0 B:0
A:0 B:1
```

**What we observed at 3.3V with the supplied encoder:**

| Action | Output |
| ------ | ------ |
| Turn the wheel through several teeth and gaps | Stays at `A:0 B:0` |
| Expose the sensor to external light | Changes to `A:1 B:0` |

In this example, channel A responded to external light, but neither channel detected wheel rotation. If either channel stays fixed as the wheel turns, stop the script and follow [Encoder Power Supply (3.3V or 5V)](#encoder-power-supply-33v-or-5v).

![How the Optical Encoder Detects the Wheel](media/encoder_idea.png)

### 3.2. `speed_observer_mp.py` — Wheel Speed Calculation

Once both channels respond to the wheel, stop the first script and run:

```bash
python scripts/device_test/rccar_tests/test_encoder/speed_observer_mp.py
```

The script uses pulses from channel A to estimate wheel speed and reads channel B to determine direction. It prints `count : speed` and overwrites `latest_speedlog.csv` in the current directory on each run.

**Distance per tooth**

To calculate the distance traveled per tooth, divide the wheel circumference by the number of encoder teeth:

$$
d_{pt} = \frac{2\pi r_w}{n_{teeth}} = \frac{\pi D_w}{n_{teeth}}
$$

where:
- $d_{pt}$ is the distance traveled per tooth (m).
- $r_w$ is the wheel radius (m), and $D_w$ is the wheel diameter (m).
- $n_{teeth}$ is the number of teeth on the encoder wheel.

**Speed estimation**

A **rising edge** occurs when channel A changes from `0` to `1`. To estimate speed, divide the distance per tooth by the time between rising edges recorded for the same direction of rotation:

$$
|v| = \frac{d_{pt}}{\Delta t}
$$

Here, $\Delta t$ is the time between those edges in seconds. The result is in meters per second. The script reports a positive speed for forward motion and a negative speed for backward motion.

**Rotation direction**

At each **rising edge of channel A**, read channel B:

- If **B = 0**, count forward (`+1`).
- If **B = 1**, count backward (`-1`).

If forward motion produces a negative count change, reverse the signs of both the count change and the reported speed.

![Encoder Speed Calculation](media/speed_calc.png)

**Note:** The script counts one edge per tooth. Check that the wheel diameter and tooth count in the script match the hardware. If the script counts more than one edge per tooth, calculate the distance per count by dividing the wheel circumference by the total number of counts per revolution.
