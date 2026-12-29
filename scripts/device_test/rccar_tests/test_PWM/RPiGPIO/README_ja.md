# RPi.GPIO — ソフトウェア PWM

[English](README.md) | 日本語

[配線を確認](../README_ja.md#1-車体の準備)し、タイヤを浮かせて ESC の電源を切っておきます。
**プロジェクトのルート**（`OpenMiniCarWorks/`）で以下を実行します。

```sh
sudo apt install python3-rpi.gpio
```

動作確認と調整は、スクリプトを 1 つずつ実行してください。

```sh
python scripts/device_test/rccar_tests/test_PWM/RPiGPIO/PWMTest.py
python scripts/device_test/rccar_tests/test_PWM/RPiGPIO/key_calib.py
```

[手動操作](../README_ja.md#5-手動操作)を行う場合は、`sudo apt install python3-evdev` で `python3-evdev` をインストールし、入力機器を Raspberry Pi に接続して以下のどちらかを実行します。

```sh
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py --backend RPiGPIO
# または
python scripts/device_test/rccar_tests/test_PWM/teleoperation/joy_teleop.py --backend RPiGPIO
```

| スクリプト | 主な関数 | 動作 |
| --- | --- | --- |
| [`PWMTest.py`](PWMTest.py) | `main()` で `ChangeDutyCycle()` を呼び出す | ステアリングを 10.15% で 2 秒間保持して中央に戻します。モーターテストを選ぶと、ニュートラルより 0.30 ポイント低い値を 1 秒間出力します。 |
| [`key_calib.py`](key_calib.py) | `calibrate()` で前回の試行値を調整 | `+` で 0.02 ポイント増加、`-` で 0.02 ポイント減少します。 |
| [`keyboard_teleop.py`](../teleoperation/keyboard_teleop.py) | `read_controls()` で押されているキーを取得 | W/S で前進・後退、A/D で左右に操舵します。離すとニュートラルに戻ります。 |
| [`joy_teleop.py`](../teleoperation/joy_teleop.py) | `read_controls()` で左右のスティックを読み取る | 左スティックで前進・後退、右スティックで操舵します。PS ボタンまたは方向キー ↑ でリセットします。 |

### 初回の動作確認

1. **バッテリーを外してからモーターを取り外します。** ESC の電源を切ったままバッテリーを再接続します。
2. `PWMTest.py` を実行し、Enter キーで PWM 出力を開始します。モーターテストをスキップする場合も、ステアリングのテスト中は `MOTOR_NEUTRAL` の信号が出ています。
3. ESC の電源を入れ、RPi.GPIO でのニュートラルを確認します。タイヤが回り始めたら、すぐに ESC の電源を切ってください。
4. Enter キーでステアリングを 2 秒間動かします。初回は Enter キーでモーターテストをスキップします。
5. ESC の電源を切り、Enter キーで PWM 出力を停止します。
6. [初回テストの手順](../README_ja.md#3-動作確認)に従ってモーターを接続し、再度テストします。モーターの確認時に `yes` と入力すると 1 秒間動作します。[調整値は手動で保存](../README_ja.md#4-pwm-の微調整)してください。

> **ジッターの確認：** ESC の電源を入れた後、ステアリング操作の Enter キーを押す前に前輪を観察します。
> 中央を指令しているのに前輪が小刻みに動く場合、ソフトウェア PWM のタイミングが揺らいでいる可能性があります。
> より安定したパルスを出力するには [pigpio](../pigpio/README_ja.md) を試してください。

### Python で PWM を調整する

`ChangeDutyCycle()` はデューティ比をパーセントで指定します。初期化後の使用例です。

```python
steering.ChangeDutyCycle(STEERING_CENTER + 0.50)
time.sleep(2)
steering.ChangeDutyCycle(STEERING_CENTER)
motor.ChangeDutyCycle(MOTOR_NEUTRAL)
```
