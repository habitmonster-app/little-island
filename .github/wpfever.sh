#!/bin/bash
# 배경화면 조용하게: 출시 판(before) vs 합친 판(after)
mkdir -p wf
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
A="--es demo 2 --es zone 3 --es wx clear"
for v in before after; do
  adb install -r $v.apk
  adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 $A --es dlg bounty $P
  sleep 2; for k in 1 2 3 4; do adb exec-out screencap -p > wf/${v}_wpbanner$k.png; sleep 0.4; done
  adb shell am force-stop com.dicemarch.game; sleep 1
  adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 $A --es roll 1 --es fever 1 $P
  sleep 3.5; for k in 1 2 3; do adb exec-out screencap -p > wf/${v}_wproll$k.png; sleep 0.7; done
  adb shell am force-stop com.dicemarch.game; sleep 1
done
# 앱 안에서는 그대로: 현상금 글자, 피버, 주사위
adb shell am start -n com.dicemarch.game/.MainActivity $A --es dlg bounty $P
sleep 2; for k in 1 2 3 4 5; do adb exec-out screencap -p > wf/after_app$k.png; sleep 0.8; done
adb shell am force-stop com.dicemarch.game; sleep 1
# 배경화면에서 피버 가득 → 홈(저장) → 앱 새로 열면 바로 피버
adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 $A --es fever 1 $P
sleep 6; adb shell input keyevent KEYCODE_HOME; sleep 2
adb shell am start -S -n com.dicemarch.game/.MainActivity --es open 1
for k in 1 2 3 4; do sleep 2; adb exec-out screencap -p > wf/after_open$k.png; done
adb shell am force-stop com.dicemarch.game
adb logcat -d -s AndroidRuntime:E > wf/crash.txt || true
