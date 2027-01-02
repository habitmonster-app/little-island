#!/bin/bash
# 창고 꽉 참 소동: 배경화면(전투 멈추고 손 들고 뛰기) + 앱(짐 더미 톡 → 금화 → 다시 출발 → 자리를 비운 동안 창)
mkdir -p mn
adb install -r dm.apk
S="adb shell am force-stop com.dicemarch.game"
B="-n com.dicemarch.game/.MainActivity --es demo 2 --es wx clear --es zone 1"
# 1) 배경화면: 영웅 2 + 몬스터 동료 3, 9시간 지나 꽉 참
P1="--es party bolt,rumi,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
adb logcat -c
adb shell am start $B --es wp 1 --es idle 9 $P1; sleep 6
adb shell screenrecord --time-limit 14 /sdcard/wp_fuss.mp4 &
for k in $(seq -w 1 20); do adb exec-out screencap -p > mn/wp_$k.png; sleep .6; done
wait; adb pull /sdcard/wp_fuss.mp4 mn/ || true
$S
# 2) 배경화면: 사람 아닌 영웅 + 스킨 + 변신
adb shell am start $B --es wp 1 --es idle 9 --es party hoya,peng,volt,serin,kai --es tf 1; sleep 6
for k in 1 2 3 4 5 6; do adb exec-out screencap -p > mn/wp2_$k.png; sleep .8; done
$S
# 3) 앱: 꽉 찬 채로 열기 → 소동 → 톡 → 금화 → 다시 출발 → 창
adb shell am start $B --es idle 9 $P1; sleep 8
adb shell screenrecord --time-limit 16 /sdcard/app_fuss.mp4 &
for k in 1 2 3 4; do adb exec-out screencap -p > mn/app_0$k.png; sleep .7; done
adb shell input tap 700 760
for k in $(seq -w 10 24); do adb exec-out screencap -p > mn/app_$k.png; sleep .25; done
sleep 2; adb exec-out screencap -p > mn/app_30.png; sleep 3; adb exec-out screencap -p > mn/app_31.png
wait; adb pull /sdcard/app_fuss.mp4 mn/ || true
$S
# 4) 꽉 안 찬 보통 시작 (전처럼 싸우는지)
adb shell am start $B $P1; sleep 8; adb exec-out screencap -p > mn/normal_1.png; sleep 3; adb exec-out screencap -p > mn/normal_2.png
$S
adb logcat -d -s AndroidRuntime:E > mn/crash.txt || true
