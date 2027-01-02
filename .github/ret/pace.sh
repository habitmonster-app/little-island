#!/bin/bash
# 새 게임을 30배로 빠르게 돌리면서 자동 플레이어가 전체 강화를 눌러요. 구역·메뉴·합류 기록을 모아요.
O=pace; mkdir -p $O
FF=${1:-30}; MIN=${2:-40}; PDAY=${3:-1800}
adb install -r dm.apk
adb shell pm clear com.dicemarch.game
adb shell am start -n com.dicemarch.game/.MainActivity --es ff $FF --es pday $PDAY
for i in $(seq 1 24); do sleep 10; adb exec-out screencap -p > $O/f$(printf %03d $i).png; done
for i in $(seq 5 $MIN); do
  sleep 60
  adb exec-out screencap -p > $O/m$(printf %03d $i).png
  adb shell cat /sdcard/Android/data/com.dicemarch.game/files/pace/pace.tsv > $O/pace.tsv 2>/dev/null
  tail -1 $O/pace.tsv
done
adb logcat -d -s DMPACE:I > $O/logcat.txt
adb logcat -d | grep -A30 -E 'FATAL|AndroidRuntime' | head -200 > $O/crash.txt || true
