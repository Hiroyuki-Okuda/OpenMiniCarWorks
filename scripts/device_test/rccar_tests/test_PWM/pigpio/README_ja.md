# pigpio — ハードウェア PWM（推奨）

[English](README.md) | 日本語

[配線を確認](../README_ja.md#1-車体の準備)し、タイヤを浮かせて ESC の電源を切っておきます。
**プロジェクトのルート**（`OpenMiniCarWorks/`）で以下を実行します。

```sh
sudo apt install pigpio python3-pigpio
sudo systemctl start pigpiod
```

動作確認と調整は、スクリプトを 1 つずつ実行してください。

```sh
python scripts/device_test/rccar_tests/test_PWM/pigpio/PWMTest.py
python scripts/device_test/rccar_tests/test_PWM/pigpio/key_calib.py
```

[手動操作](../README_ja.md#5-手動操作)を行う場合は `python3-evdev` をインストールし、入力機器を Raspberry Pi に接続して以下のどちらかを実行します。

```sh
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py
# または
python scripts/device_test/rccar_tests/test_PWM/teleoperation/joy_teleop.py
```

| スクリプト | 主な関数 | 動作 |
| --- | --- | --- |
| [`PWMTest.py`](PWMTest.py) | `main()` で `pi.hardware_PWM()` を呼び出す | ステアリングを 10.15% で 2 秒間保持して中央に戻します。モーターテストを選ぶと、ニュートラルより 0.30 ポイント低い値を 1 秒間出力します。 |
| [`key_calib.py`](key_calib.py) | `calibrate()` で前回の試行値を調整 | `+` で 0.05 ポイント増加、`-` で 0.05 ポイント減少します。 |
| [`keyboard_teleop.py`](../teleoperation/keyboard_teleop.py) | `read_controls()` で押されているキーを取得 | W/S で前進・後退、A/D で左右に操舵します。離すとニュートラルに戻ります。 |
| [`joy_teleop.py`](../teleoperation/joy_teleop.py) | `read_controls()` で左右のスティックを読み取る | 左スティックで前進・後退、右スティックで操舵します。PS ボタンまたは方向キー ↑ でリセットします。 |

### 初回の動作確認

1. [初回テストの手順](../README_ja.md#3-動作確認)に従い、モーターを外した状態で `PWMTest.py` を実行します。
2. Enter キーを押すと、**ステアリング 9.65%、モーター 10.58%** で PWM 出力が始まります。
3. ESC の電源を入れてニュートラルを確認します。Enter キーでステアリングを 2 秒間動かします。
4. 初回は Enter キーでモーターテストをスキップします。モーター接続後のテストでは `yes` と入力すると 1 秒間動作します。
5. ESC の電源を切り、Enter キーで PWM 出力を停止します。[調整値は手動で保存](../README_ja.md#4-pwm-の微調整)してください。

### Python で PWM を調整する

`pi.hardware_PWM(pin, frequency, duty)` はデューティ比を 100 万分の 1 単位で指定します。
例：9.65% は 96,500 です。5,000 を加えると 10.15% になります。

```python
center = round(STEERING_CENTER * 10_000)
pi.hardware_PWM(STEERING_PIN, HZ, center + 5_000)
time.sleep(2)
pi.hardware_PWM(STEERING_PIN, HZ, center)
```
