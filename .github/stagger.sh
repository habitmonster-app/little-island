#!/bin/bash
# 보스 휘청임·타격 느낌 사진/영상 (에뮬레이터 안에서 한 번에)
mkdir -p mn
adb install -r dm.apk
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
for Z in 2 7; do
  A="-n com.dicemarch.game/.MainActivity --es demo 2 --es zone $Z --es step 9 --es wx clear --es cast 3 --es bhp 10"
  adb logcat -c
  adb shell am start $A $P; sleep 4
  adb shell screenrecord --time-limit 25 /sdcard/boss_z$Z.mp4 &
  for k in $(seq -w 1 45); do adb exec-out screencap -p > mn/z${Z}_$k.png; sleep .25; done
  wait; adb pull /sdcard/boss_z$Z.mp4 mn/ || true
  adb logcat -d -s DMSTG:D > mn/stg_z$Z.txt || true
  adb shell am force-stop com.dicemarch.game
done
A="-n com.dicemarch.game/.MainActivity --es demo 2 --es zone 4 --es step 4 --es wx clear --es cast 3 --es bhp 10"
adb logcat -c; adb shell am start $A $P; sleep 4
for k in $(seq -w 1 30); do adb exec-out screencap -p > mn/elite_$k.png; sleep .25; done
adb logcat -d -s DMSTG:D > mn/stg_elite.txt || true
adb shell am force-stop com.dicemarch.game
adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es zone 2 --es step 9 --es wx clear $P; sleep 6
for k in 1 2 3 4 5 6; do adb exec-out screencap -p > mn/wp_$k.png; sleep 1.5; done
adb shell am force-stop com.dicemarch.game
# 새 게임 그대로 첫 보스 (시험 배수 없음)
adb shell pm clear com.dicemarch.game
adb logcat -c; adb shell am start -n com.dicemarch.game/.MainActivity --es step 9 --es wx clear; sleep 4
for k in $(seq -w 1 30); do adb exec-out screencap -p > mn/fresh_$k.png; sleep .4; done
adb logcat -d -s DMSTG:D > mn/stg_fresh.txt || true
adb shell am force-stop com.dicemarch.game
adb logcat -d -s AndroidRuntime:E > mn/crash.txt || true
