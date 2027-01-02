#!/bin/bash
# 배경화면 모드(wp=1) + 피버 전후 사진: 피버가 켜지고 주사위가 뜨기 전 순간을 여러 장 찍어요
mkdir -p wf
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
for v in before after; do
  adb install -r $v.apk
  adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es zone 20 --es wx clear --es fever 1 $P
  sleep 1.5; for k in 1 2 3 4 5 6 7 8 9 10; do adb exec-out screencap -p > wf/${v}_$k.png; done
  sleep 8; adb exec-out screencap -p > wf/${v}_late.png
  adb shell am force-stop com.dicemarch.game; sleep 1
done
adb logcat -d -s AndroidRuntime:E > wf/crash.txt || true
