# キーボードとコントローラーによる手動操作

[English](README.md) | 日本語

キーボードまたは PlayStation コントローラーで車を操作します。
どちらのスクリプトも、PWM 出力と端末へのリアルタイム表示に [common.py](common.py) を使います。

## 準備

1. [配線を確認](../README_ja.md#1-車体の準備)し、[ニュートラルをテスト](../README_ja.md#3-動作確認)します。
2. キーボードまたはコントローラーを USB または Bluetooth で **Raspberry Pi に直接**接続します。
   SSH クライアント側のキーボードでは、キーを離したことを検出できません。
3. `sudo apt install python3-evdev` で入力用ライブラリをインストールします。

## 実行

タイヤを浮かせ、**ESC の電源を切った状態**で、プロジェクトのルートから以下のどちらかを実行します。

```sh
# キーボード
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py

# PlayStation コントローラー
python scripts/device_test/rccar_tests/test_PWM/teleoperation/joy_teleop.py
```

既定は [pigpio](../pigpio/README_ja.md) です。[RPi.GPIO](../RPiGPIO/README_ja.md) を使う場合は、コマンドの末尾に `--backend RPiGPIO` を追加します。

どちらのスクリプトも、既定では最初に見つかった対応機器を使います。キーボードを指定する場合は、Raspberry Pi で `python -m evdev.evtest` を実行し、機器のパスを確認して `Ctrl+C` で終了します。以下の `event7` を実際の機器に合わせて変更してください。

```sh
python scripts/device_test/rccar_tests/test_PWM/teleoperation/keyboard_teleop.py --device /dev/input/event7
```

PWM 出力を開始する前に、表示された機器名とパスを確認してください。指定した機器が使用できない場合や必要な操作に対応していない場合は、別の機器に切り替えずに終了します。

1. すべてのキーとスティックから手を離し、Enter キーで PWM 出力を開始します。
2. **Ready** と表示され、両方のバーが中央にあることを確認します。ESC の電源を入れて起動完了を待ちます。
3. タイヤを浮かせたまま、前進・後退と左右の動作を確認します。

**前進と後退が逆の場合：** ESC の電源を切り、スクリプトを終了します。
[common.py](common.py) の `MOTOR_STEP = -0.40` を `MOTOR_STEP = +0.40` に変更します。
再起動し、タイヤを浮かせたまま再確認してください。この設定は両方の PWM ライブラリと入力機器に共通です。

| 操作 | [キーボード](keyboard_teleop.py) | [コントローラー](joy_teleop.py) |
| --- | --- | --- |
| 前進／後退 | `W` / `S` を押し続ける | 左スティック ↑ / ↓ |
| 左折／右折 | `A` / `D` を押し続ける | 右スティック ← / → |
| 停止して前輪を正面に戻す | スペースまたは `N` | PS ボタン、方向キー ↑、キーボードの ↑ |

キーやスティックを離すと、その操作がニュートラルに戻ります。リセット後はすべての操作を解除してから再開してください。

**終了：** 端末で `Q` または Enter キーを押します。ESC の電源を切ってから、もう一度 Enter キーを押して PWM 出力を停止します。
