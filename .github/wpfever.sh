#!/bin/bash
# 배경화면 큰 글자 전후 사진 (현상금 보스 글자, 전투 n 글자)
mkdir -p wf
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
for v in after; do
  adb install -r $v.apk
  adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es zone 3 --es wx clear --es dlg bounty $P
  sleep 2; for k in 1 2 3 4 5 6; do adb exec-out screencap -p > wf/${v}_wp$k.png; sleep .4; done
  adb shell am force-stop com.dicemarch.game; sleep 1
  adb shell am start -n com.dicemarch.game/.MainActivity --es demo 2 --es zone 3 --es wx clear --es dlg bounty $P
  sleep 2; for k in 1 2 3 4 5 6; do adb exec-out screencap -p > wf/${v}_app$k.png; sleep .8; done
  adb shell am force-stop com.dicemarch.game; sleep 1
done
adb logcat -d -s AndroidRuntime:E > wf/crash.txt || true
