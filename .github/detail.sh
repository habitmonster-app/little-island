#!/bin/bash
# 몬스터·스킬 작은 디테일: 고치기 전(before.apk)과 후(after.apk)를 같은 장면으로 찍어요
mkdir -p dt
for V in before after; do
  adb uninstall com.dicemarch.game >/dev/null 2>&1; adb install -r $V.apk
  for S in "1 9" "4 9" "4 0" "2 4" "2 0" "6 0" "0 9" "5 4"; do
    set -- $S; Z=$1; ST=$2
    adb shell am start -n com.dicemarch.game/.MainActivity --es demo 2 --es zone $Z --es step $ST --es wx clear --es cast 3 --es bhp 6 --es mates 1; sleep 5
    for k in $(seq -w 1 16); do adb exec-out screencap -p > dt/${V}_z${Z}s${ST}_$k.png; sleep .3; done
    adb shell am force-stop com.dicemarch.game
  done
  adb shell am start -n com.dicemarch.game/.MainActivity --es demo 2 --es zone 4 --es step 9 --es wx clear --es cast 3 --es bhp 6; sleep 4
  adb shell screenrecord --time-limit 20 /sdcard/${V}.mp4; adb pull /sdcard/${V}.mp4 dt/ || true
  adb shell am force-stop com.dicemarch.game
  adb logcat -d -s AndroidRuntime:E > dt/crash_$V.txt || true; adb logcat -c
done
