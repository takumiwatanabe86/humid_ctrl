# humid_ctrl

湿度の変化から5分後の湿度を予測し、加湿器のON/OFFを判断するROS 2パッケージです。

## 概要

本パッケージは、現在の湿度と直近の湿度変化速度をもとに、5分後の湿度を線形予測します。

予測湿度が40%未満になる場合は加湿ON、それ以外の場合は加湿OFFの指令を出します。

※ 本パッケージは動作確認用のシミュレーションであり、実際のセンサーや加湿器は制御しません。

## 予測の仕組み

直近2回の湿度データと、その測定間隔から湿度の変化速度（%/分）を計算します。

その変化速度が今後5分間続くと仮定し、5分後の湿度を予測します。

予測湿度が40%未満の場合は加湿ON、それ以外の場合は加湿OFFを出力します。

## 動作環境

- ROS 2 Jazzy
- Ubuntu 24.04
- Python 3

## ノード

| ノード名 | 機能 |
|---|---|
| humidity_predictor | 湿度の変化速度と5分後の湿度を予測し、加湿指令を出力 |

## トピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| /humidity | std_msgs/msg/Float32 | 現在の湿度（%） |
| /humidifier_command | std_msgs/msg/Bool | 加湿指令（true: ON、false: OFF） |

## インストールとビルド

```bash
cd ~/ros2_ws
colcon build --packages-select humid_ctrl
source install/setup.bash
```

## 使用方法

### 1. ノードの起動

```bash
ros2 run humid_ctrl humidity_predictor
```

### 2. 湿度データの送信

別のターミナルで以下を実行します。

```bash
source ~/ros2_ws/install/setup.bash
ros2 topic pub /humidity std_msgs/msg/Float32 "{data: 45.0}" -r 1
```

この例では、湿度45%を1秒間隔で送信します。

### 3. 加湿指令の確認

さらに別のターミナルで以下を実行します。

```bash
source ~/ros2_ws/install/setup.bash
ros2 topic echo /humidifier_command
```

予測湿度が40%未満になる場合は `true`、それ以外の場合は `false` が出力されます。

### 4. 加湿ONの動作確認

湿度が低下している場合の動作を確認できます。

別のターミナルで、以下のコマンドを順番に実行します。

```bash
ros2 topic pub /humidity std_msgs/msg/Float32 "{data: 40.5}" --once
sleep 5
ros2 topic pub /humidity std_msgs/msg/Float32 "{data: 40.4}" --once
```

## ライセンス

BSD 3-Clause License
