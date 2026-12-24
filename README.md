# deadline_countdown

[![test](https://github.com/mei36/deadline_countdown/actions/workflows/test.yml/badge.svg)](https://github.com/mei36/deadline_countdown/actions/workflows/test.yml)

YAMLファイルに書いた締め切りのうち、いちばん近いものまでの残りの日数を配信する ROS 2 パッケージです。
画面表示ノードで `/deadline/next` を受け取れば、締め切りを知らせることができます。


## インストール

ROS 2 と rosdep、colcon が使える状態で実行してください。Humble の場合は、コマンド中の `jazzy` を `humble` に置き換えてください。

```bash
$ source /opt/ros/jazzy/setup.bash
$ mkdir -p ~/ros2_ws/src
$ cd ~/ros2_ws/src
$ git clone https://github.com/mei36/deadline_countdown.git
$ cd ~/ros2_ws
$ rosdep install -y --from-paths src --ignore-src
$ colcon build --packages-select deadline_countdown
$ source install/setup.bash
```

## 使い方

### 締め切りを書く

好きな場所に YAML ファイルを作ります。日付は `YYYY-MM-DD` の形式です。

```yaml
deadlines:
  - name: レポート提出
    date: 2027-01-15
  - name: 発表会
    date: 2027-02-10
```

### 起動する

```bash
$ ros2 launch deadline_countdown countdown.launch.py deadlines_file:=$HOME/deadlines.yaml
```

`deadlines_file` を省略すると、付属の例 [config/deadlines.yaml](config/deadlines.yaml) を読みます。

別の端末で結果を確認します（先に `source ~/ros2_ws/install/setup.bash` を実行してください）。

```bash
$ ros2 topic echo /deadline/next
```

出力の例（日数は実行する日で変わります）:

```
data: 'レポート提出: あと23日'
---
```

## ノード `deadline_countdown`（実行ファイル `countdown`）

### 配信するトピック

| トピック | 型 | 内容 |
|---|---|---|
| `/deadline/next` | `std_msgs/msg/String` | いちばん近い締め切りの名前と残り日数。`warn_days` 日以内なら先頭に `[注意]` が付く |
| `/deadline/days_left` | `std_msgs/msg/Int32` | 残り日数。残っている締め切りがないときは配信しない |

### パラメータ

| 名前 | 型 | 初期値 | 内容 |
|---|---|---|---|
| `deadlines_file` | string | なし（必須） | 締め切りを書いた YAML ファイル |
| `period` | double | `5.0` | 配信する間隔（秒） |
| `warn_days` | int | `7` | `[注意]` を付ける残り日数 |
| `today` | string | 空 | 今日の日付を `YYYY-MM-DD` で固定する（テスト用）。空ならPCの日付 |

パラメータは起動時にだけ読みます。値を変えて起動する例:

```bash
$ ros2 run deadline_countdown countdown --ros-args -p deadlines_file:=$HOME/deadlines.yaml -p warn_days:=3
```

## 仕様

- YAML ファイルは配信のたびに読み直すため、編集は再起動なしで反映されます。
- 当日の締め切りは `今日が締め切りです` と表示します。過ぎた締め切りは無視します。
- ファイルを読めない、または書式が違うときは、エラーを表示して配信を止めます。直すと再開します。
- 日付は PC のタイムゾーンで判断します。Docker コンテナは UTC のことが多いので注意してください。

## 必要なソフトウエア

- ROS 2(Humble または Jazzy)
- Python 3 
- PyYAML ('python3-yaml')
- pytest (テストを実行する場合)


## テスト環境

GitHub Actionsの次の環境でテストします。

- Ubuntu 22.04 + ROS 2 Humble
- Ubuntu 24.04 + ROS 2 Jazzy


## テスト

```bash
$ cd ~/ros2_ws
$ colcon test --packages-select deadline_countdown
$ colcon test-result --verbose
$ bash src/deadline_countdown/test/test.bash
```

## 著作権とLICENSE

- このソフトウェアパッケージは、 [3条項BSDライセンス] の下、再頒布および使用が許可されます。

© 2026 Meina Fukazawa

