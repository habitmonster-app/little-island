#!/bin/bash
# 배경화면 + 피버 전후 사진: 진짜로 배경화면을 걸고 홈 화면에서 찍어요
mkdir -p wf
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
for v in before after; do
  adb install -r $v.apk
  adb shell am start -n com.dicemarch.game/.MainActivity --es demo 2 --es zone 20 --es wx clear $P
  sleep 6; adb shell input keyevent KEYCODE_HOME; sleep 1
  adb shell am start -a android.service.wallpaper.CHANGE_LIVE_WALLPAPER --ecn android.service.wallpaper.extra.LIVE_WALLPAPER_COMPONENT com.dicemarch.game/.MarchWallpaperService
  sleep 5; adb shell input tap 540 2326; sleep 2; adb exec-out screencap -p > wf/${v}_set.png
  adb shell input keyevent KEYCODE_HOME; sleep 3; adb exec-out screencap -p > wf/${v}_home0.png
  # 피버 켜기: 앱에서 켜고 바로 홈으로
  adb shell am start -n com.dicemarch.game/.MainActivity --es fever 1
  sleep 3; adb shell input keyevent KEYCODE_HOME
  for k in 1 2 3 4; do sleep 3; adb exec-out screencap -p > wf/${v}_home$k.png; done
  adb shell am force-stop com.dicemarch.game; sleep 1
done
adb logcat -d -s AndroidRuntime:E > wf/crash.txt || true
