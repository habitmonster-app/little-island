#!/bin/bash
# 배경화면 조용하게 전후 사진 + 피버 빈도 재기
mkdir -p wf
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
A="--es demo 2 --es zone 20 --es wx clear"
for v in before after; do
  adb install -r $v.apk
  # 배경화면 모드에서 주사위 굴림
  adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 $A --es roll 1 $P
  sleep 4; adb exec-out screencap -p > wf/${v}_wproll1.png; sleep 1.5; adb exec-out screencap -p > wf/${v}_wproll2.png
  adb shell am force-stop com.dicemarch.game; sleep 1
  # 앱 안에서 주사위 굴림 + 피버 (그대로 나와야 해요)
  adb shell am start -n com.dicemarch.game/.MainActivity $A --es fever 1 $P
  sleep 4.5; adb exec-out screencap -p > wf/${v}_appfever.png
  adb shell am force-stop com.dicemarch.game; sleep 1
done
# 고친 뒤: 배경화면에서 피버 게이지 가득 → 홈으로(저장) → 앱을 새로 열면 바로 피버
adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es zone 3 --es wx clear --es fever 1 $P
sleep 6; adb exec-out screencap -p > wf/after_wpfull.png
adb shell input keyevent KEYCODE_HOME; sleep 2
adb shell am start -S -n com.dicemarch.game/.MainActivity
for k in 1 2 3 4; do sleep 2; adb exec-out screencap -p > wf/after_open$k.png; done
adb shell am force-stop com.dicemarch.game; sleep 1
# 피버 빈도: 배경화면 모드로 8분, 게이지가 100 모일 때마다 한 줄
adb logcat -c; adb shell date +%H:%M:%S > wf/fev_start.txt
adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es zone 3 --es wx clear $P
sleep 480
adb logcat -d -v time -s DMFEV:I > wf/fev_after.txt
adb logcat -d -s AndroidRuntime:E > wf/crash.txt || true
