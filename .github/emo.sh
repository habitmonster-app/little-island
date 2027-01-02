#!/bin/bash
# 등불 단추 + 감정 몸짓 화면 찍기
mkdir -p em
B="-n com.dicemarch.game/.MainActivity --es demo 1 --es hard 1 --es zone 1 --es wx clear --es tab 0"
S="adb shell am force-stop com.dicemarch.game"
adb install -r old.apk
adb shell am start $B --es sy 250; sleep 8; adb exec-out screencap -p > em/before_up.png; $S
adb uninstall com.dicemarch.game
adb install -r dm.apk
adb logcat -c
adb shell am start $B --es sy 250 --es gold 50000; sleep 8; adb exec-out screencap -p > em/after_up.png
adb shell input tap 892 1790; sleep 0.12; adb exec-out screencap -p > em/press1.png; sleep 0.35; adb exec-out screencap -p > em/press2.png
adb shell input swipe 892 1790 892 1790 3200 & sleep 2.2; adb exec-out screencap -p > em/hold.png; sleep 1.6
adb shell screenrecord --time-limit 8 /sdcard/press.mp4 & sleep 1; adb shell input tap 892 1790; sleep .5; adb shell input tap 892 1790; sleep .5; adb shell input swipe 892 1790 892 1790 2500; sleep 2; wait; adb pull /sdcard/press.mp4 em/ || true
$S
# 별똥별: 6초마다 (파티가 멈춰 올려다봐요)
adb shell am start $B --es star 6 --es calm 1 --es party bolt,rumi,serin; sleep 7
adb shell screenrecord --time-limit 16 /sdcard/star.mp4 &
for k in $(seq -w 1 30); do adb exec-out screencap -p > em/star_$k.png; sleep .35; done
wait; adb pull /sdcard/star.mp4 em/ || true
$S
# 환호 / 어깨 처짐 (시험용으로 30초 동안)
adb shell am start $B --es emo 2 --es calm 1 --es party bolt,rumi,serin; sleep 4; for k in $(seq -w 1 14); do adb exec-out screencap -p > em/cheer_$k.png; sleep .3; done; $S
adb shell am start $B --es emo 3 --es calm 1 --es party bolt,rumi,serin; sleep 4; for k in $(seq -w 1 14); do adb exec-out screencap -p > em/droop_$k.png; sleep .4; done; $S
# 몬스터가 나오는 보통 싸움 중 별똥별 (싸움 틈에 올려다봐요)
adb shell am start $B --es star 8 --es party bolt,rumi,serin; sleep 6; for k in $(seq -w 1 30); do adb exec-out screencap -p > em/fight_$k.png; sleep .5; done; $S
# 배경화면 + 변신·스킨·사람 아닌 영웅
adb shell am start $B --es wp 1 --es star 5 --es calm 1 --es party hoya,peng,volt,serin,kai --es tf 1; sleep 6; for k in $(seq -w 1 16); do adb exec-out screencap -p > em/wp_$k.png; sleep .4; done; $S
adb logcat -d -s AndroidRuntime:E > em/crash.txt || true
