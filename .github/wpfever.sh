#!/bin/bash
# 배경화면 + 피버 전후 사진 (에뮬레이터 안에서 한 번에)
mkdir -p wf
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
for v in before after; do
  adb install -r $v.apk
  adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es zone 20 --es wx clear --es fever 1 $P
  sleep 7; adb exec-out screencap -p > wf/${v}_1.png; sleep 3; adb exec-out screencap -p > wf/${v}_2.png
  adb shell am force-stop com.dicemarch.game
done
adb logcat -d -s AndroidRuntime:E > wf/crash.txt || true
