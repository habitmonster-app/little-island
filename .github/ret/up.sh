#!/bin/bash
# 강화 동전·글자 전후 (2027-01-03). bash up.sh <이름> : 한 번, 연타(고비), 꾹, x10, 최대, 전체, 대성공
n=$1; P=com.dicemarch.game
A="am start -n $P/.MainActivity --es demo 1 --es hard 1 --es zone 1 --es wx clear --es tab 0 --es sy 250 --es gold 80000"
B=892; BY=1790
cap() { adb exec-out screencap -p > tr/${n}_$1.png; }
adb shell am force-stop $P; adb shell $A --es lv0 22; sleep 9
adb shell screenrecord --time-limit 24 /sdcard/${n}.mp4 &
sleep 1
adb shell input tap $B $BY; sleep 0.35; cap 1tap; sleep 1.2
adb shell input tap $B $BY; sleep 0.25; adb shell input tap $B $BY; sleep 0.5; cap 2ms; sleep 1.0; cap 2ms_b; sleep 1.0
adb shell input swipe $B $BY $B $BY 2600 & sleep 1.9; cap 3hold; wait; sleep 0.3; cap 3hold_end; sleep 1.2
adb shell input tap 625 1658; sleep 0.3; adb shell input tap $B $BY; sleep 0.35; cap 4x10; sleep 1.2
adb shell input tap 755 1658; sleep 0.3; adb shell input tap $B $BY; sleep 0.35; cap 5max; sleep 1.2
adb shell input tap 495 1658; sleep 0.3; adb shell input tap 932 1658; sleep 0.35; cap 6all; sleep 2
wait
adb pull /sdcard/${n}.mp4 tr/${n}.mp4
adb shell am force-stop $P; adb shell $A --es lv0 30 --es big 1; sleep 9
adb shell input tap $B $BY; sleep 0.3; cap 7big; sleep 0.5; cap 7big_b
adb shell am force-stop $P
