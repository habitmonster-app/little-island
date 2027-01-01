#!/bin/bash
# 신화책 이야기 찍기 (CI dice-myth.yml): 장마다 사진 + 처음부터 끝까지 영상
mkdir -p mn
S="-n com.dicemarch.game/.MainActivity --es splash 1 --es intro 1 --es party bolt,rumi,serin,m_goblin_shaman,m_ice_golem"
adb shell am start $S; sleep 6; adb shell am force-stop com.dicemarch.game
adb shell am start $S; sleep 4.5; adb exec-out screencap -p > mn/page_0.png
for k in 1 2 3 4 5 6 7 8 9; do adb shell input tap 540 1500; sleep 2.8; adb exec-out screencap -p > mn/page_$k.png; done
adb shell am force-stop com.dicemarch.game
(adb shell screenrecord --time-limit 58 --bit-rate 8000000 /sdcard/story.mp4 &); sleep 1; adb shell am start $S; sleep 60
adb pull /sdcard/story.mp4 mn/story.mp4 || true; adb shell am force-stop com.dicemarch.game
adb logcat -d -s AndroidRuntime:E > mn/crash.txt || true
