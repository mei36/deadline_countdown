#!/bin/bash
# SPDX-FileCopyrightText: 2026 Meina Fukazawa
# SPDX-License-Identifier: BSD-3-Clause
# ビルド済みのワークスペースを source してから実行する
log=$(mktemp)
timeout -s INT 15 ros2 launch deadline_countdown countdown.launch.py > "$log" 2>&1
cat "$log"
grep -Eq 'あと[0-9]+日|今日が締め切り|残っている締め切りはありません' "$log"
