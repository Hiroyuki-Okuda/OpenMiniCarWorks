# pigpio — ハードウェア PWM（推奨）

[English](README.md) | 日本語

[配線を確認](../README_ja.md#1-車体の準備)し、タイヤを浮かせて ESC の電源を切っておきます。
Raspberry Pi OS Trixie では、`dpkg --print-architecture` の結果に合わせてインストール方法を選びます。

## 32 ビット版 OS（`armhf`）

```sh
sudo apt install pigpio python3-pigpio
sudo systemctl start pigpiod
```

## 64 ビット版 OS（`arm64`）

まず、ローカル接続のみを許可してデーモンを起動してみます。再起動後も以下の 2 つのコマンドを実行してください。

```sh
sudo pigpiod -l
pgrep -a pigpiod
# 出力例: 1234 pigpiod -l
```

`pgrep` の出力に `pigpiod -l` が表示されたら、[テストの実行](#テストの実行)に進んでください。

`sudo` で `pigpiod` が見つからない場合（`command not found`）は、Python クライアントをインストールし、デーモンをソースからビルドします。この環境では apt でデーモンをインストールできないため、プロジェクトの外にあるホームディレクトリで以下を実行してください。

```sh
cd ~
# 必要なツールを準備
sudo apt update
sudo apt install -y git build-essential python3-pigpio python3-setuptools

# pigpio のリポジトリをクローンしてビルド
git clone https://github.com/joan2937/pigpio.git
cd pigpio
make -j4
sudo make install
sudo ldconfig
```

インストール後、デーモンを起動し、動作を確認します。

```sh
sudo pigpiod -l
pgrep -a pigpiod
```

手動で起動したデーモンを停止するには、**ESC の電源を切り、すべての PWM スクリプトを終了してから** `sudo pkill -x pigpiod` を実行します。

## テストの実行

**プロジェクトのルート**（`OpenMiniCarWorks/`）でスクリプトを 1 つずつ実行してください。

```sh
python scripts/device_test/rccar_tests/test_PWM/pigpio/PWMTest.py
python scripts/device_test/rccar_tests/test_PWM/pigpio/key_calib.py
```

[手動操作](../README_ja.md#5-手動操作)を行う場合は、`sudo apt install python3-evdev` で `python3-evdev` をインストールし、入力機器を Raspberry Pi に接続して以下のどちらかを実行します。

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
