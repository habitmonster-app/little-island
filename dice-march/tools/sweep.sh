#!/bin/bash
# 에뮬레이터에서 캐릭터 전부 돌려 보기 (Sweep.kt). 사용: tools/sweep.sh <apk> <결과폴더>
APK=$1; OUT=$2; mkdir -p "$OUT"
PKG=com.dicemarch.game; D=/sdcard/Android/data/$PKG/files/sweep
adb install -r "$APK"
adb shell pm grant $PKG android.permission.POST_NOTIFICATIONS 2>/dev/null
run() { # $1 이름, 나머지 = am start 추가 인자
  local name=$1; shift
  adb logcat -c
  adb shell am force-stop $PKG; sleep 1
  adb shell am start -n $PKG/.MainActivity --es demo 2 --es sweep 1 "$@"
  local t0=$(date +%s) died=0
  while true; do
    sleep 10
    if adb shell ls $D/done.txt >/dev/null 2>&1; then break; fi
    if [ -z "$(adb shell pidof $PKG)" ]; then echo "앱이 꺼졌어요 ($name)"; died=1; break; fi
    if [ $(( $(date +%s) - t0 )) -gt 2400 ]; then echo "시간 초과 ($name)"; break; fi
  done
  mkdir -p "$OUT/$name"
  adb shell dumpsys gfxinfo $PKG > "$OUT/$name/gfxinfo.txt"
  adb shell dumpsys meminfo $PKG > "$OUT/$name/meminfo.txt"
  adb logcat -d > "$OUT/$name/logcat_all.txt"
  grep -E "DMSWEEP|AndroidRuntime|FATAL|ANR|Choreographer|OutOfMemory|StrictMode|W/System.err" "$OUT/$name/logcat_all.txt" > "$OUT/$name/logcat.txt"
  adb pull $D "$OUT/$name/files" >/dev/null 2>&1
  adb exec-out screencap -p > "$OUT/$name/last.png"
  echo "$name died=$died sec=$(( $(date +%s) - t0 ))" >> "$OUT/summary.txt"
}
run app --es seg 10
run wallpaper --es wp 1 --es seg 6
