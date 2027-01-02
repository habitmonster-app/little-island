#!/bin/bash
# 바뀐 흐름 화면 찍기: 새 게임을 빠르게 돌려 첫날 끝(오늘은 여기까지) 화면과 2일째 합류 화면
O=shots; mkdir -p $O
adb install -r dm.apk
adb shell pm clear com.dicemarch.game
adb shell am start -n com.dicemarch.game/.MainActivity --es ff 40 --es nocard 1
for i in $(seq 1 40); do sleep 3; adb exec-out screencap -p > $O/a$(printf %03d $i).png; if [ $((i % 4)) -eq 0 ]; then adb shell input keyevent 4; fi; done
adb logcat -d -s DMPACE:I > $O/logcat.txt
