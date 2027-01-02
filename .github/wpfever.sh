#!/bin/bash
# 배경화면 + 피버 전후 사진 (에뮬레이터 안에서 한 번에)
# 앱에서 피버를 켜고 홈으로 나가서(저장), 곧바로 진짜 배경화면 미리보기를 띄워 찍어요
mkdir -p wf
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
for v in before after; do
  adb install -r $v.apk
  adb shell am start -n com.dicemarch.game/.MainActivity --es demo 2 --es zone 20 --es wx clear --es fever 1 $P
  sleep 9; adb exec-out screencap -p > wf/${v}_app.png
  adb shell input keyevent KEYCODE_HOME; sleep 2
  adb shell am start -a android.service.wallpaper.CHANGE_LIVE_WALLPAPER --ecn android.service.wallpaper.extra.LIVE_WALLPAPER_COMPONENT com.dicemarch.game/.MarchWallpaperService
  sleep 6; adb exec-out screencap -p > wf/${v}_1.png; sleep 3; adb exec-out screencap -p > wf/${v}_2.png
  adb shell input keyevent KEYCODE_BACK; adb shell am force-stop com.dicemarch.game; sleep 1
done
adb logcat -d -s AndroidRuntime:E > wf/crash.txt || true
