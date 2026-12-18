#!/bin/bash
# $1 = new (새로 설치한 사람처럼 첫 주사위까지 재기, 손가락이 보일 때 따라 누름) | shots (새 화면들 찍기)
M=$1; O=st/$M; mkdir -p $O; T0=$(date +%s.%N)
el() { echo "$(date +%s.%N) $T0" | awk '{printf "%.1f", $1-$2}'; }
log() { echo "$(el)s $*" | tee -a $O/log.txt; }
shot() { adb exec-out screencap -p > $O/$1.png; }
tap() { log "TAP $3 ($1,$2)"; adb shell input tap $1 $2; }
P=com.dicemarch.game/.MainActivity
adb install -r dm.apk >/dev/null
cp dm.apk $O/dice-march-debug.apk
adb shell pm clear com.dicemarch.game >/dev/null
if [ "$M" = new ]; then
  adb shell screenrecord --time-limit 180 --bit-rate 4000000 /sdcard/first3min.mp4 &
  T0=$(date +%s.%N); log "앱 켜기"
  adb shell am start -n $P >/dev/null
  sleep 1.5; shot a00_loading
  sleep 2.0; shot a01_slide1
  tap 908 228 "이야기 건너뛰기"; sleep 1.5; shot a02_after_skip
  sleep 2; shot a03_game
  n=0
  while [ $n -lt 110 ]; do n=$((n+1)); sleep 3
    if [ $((n % 2)) -eq 0 ]; then adb shell input tap 885 1833; fi   # 손가락이 가리키면 따라 누르는 사람 (골드가 모자라면 눌러도 아무 일 없음)
    shot d$(printf %03d $n)
  done
  sleep 2; adb pull /sdcard/first3min.mp4 $O/first3min.mp4 >/dev/null 2>&1
  log "끝"
else
  go() { adb shell am force-stop com.dicemarch.game; adb shell am start -n $P "$@" >/dev/null; }
  go --es demo 1 --es dlg tmr; sleep 6; shot tmr_card
  go --es demo 1 --es dlg tmrx; sleep 6; shot tmr_card_exit
  go --es demo 1 --es dlg journal; sleep 6; shot journal
  go --es demo 1 --es tab 0; sleep 6; shot up_tab
  go --es demo 1 --es settings 1; sleep 6; adb shell input swipe 540 1700 540 900 400; sleep 1; shot settings
  go --es demo 1 --es offline 420; sleep 7; shot offline_7h
  go --es demo 1 --es offline 900; sleep 7; shot offline_full
  go --es demo 1 --es notif 0; sleep 5; adb shell cmd statusbar expand-notifications; sleep 2; shot notif_day2; adb shell cmd statusbar collapse
  go --es demo 1 --es notif 9; sleep 5; adb shell cmd statusbar expand-notifications; sleep 2; shot notif_idle; adb shell cmd statusbar collapse
  go --es demo 1 --es notif 2; sleep 5; adb shell cmd statusbar expand-notifications; sleep 2; shot notif_day7; adb shell cmd statusbar collapse
  # 새로 설치: 이야기 끝까지 보기 → 제목 화면 없이 바로 게임
  adb shell pm clear com.dicemarch.game >/dev/null; adb shell am start -n $P >/dev/null
  sleep 3.5; for i in 1 2 3 4; do adb shell input tap 540 1200; sleep 1.2; done; sleep 2; shot first_open
  # 두 번째로 켜기: 제목 화면이 나와야 해요
  adb shell am force-stop com.dicemarch.game; adb shell am start -n $P >/dev/null; sleep 4; shot second_open_title
fi
