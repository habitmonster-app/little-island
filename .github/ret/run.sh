#!/bin/bash
# 새로 설치한 사람처럼 처음 켜서 첫 주사위(첫 보스)까지 재기. $1 = calm(안내만 따라함) | busy(훈련 자주 누름)
M=$1; O=st/$M; mkdir -p $O; T0=$(date +%s.%N)
el() { echo "$(date +%s.%N) $T0" | awk '{printf "%.1f", $1-$2}'; }
log() { echo "$(el)s $*" | tee -a $O/log.txt; }
shot() { adb exec-out screencap -p > $O/$1.png; }
tap() { log "TAP $3 ($1,$2)"; adb shell input tap $1 $2; }
ui() { adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb pull /sdcard/u.xml $O/u.xml >/dev/null 2>&1; }
# 글자가 "$1" 인 단추를 찾아 누르기
tapt() { for k in 1 2 3; do ui; B=$(grep -o "text=\"$1\"[^>]*bounds=\"[^\"]*\"" $O/u.xml | head -1 | sed -E 's/.*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"/\1 \2 \3 \4/')
  if [ -n "$B" ]; then set -- "$1" "$2" $B; tap $(( ($3+$5)/2 )) $(( ($4+$6)/2 )) "$2"; return; fi; sleep 1; done; log "못 찾음: $1"; }
adb install -r dm.apk >/dev/null
adb shell pm clear com.dicemarch.game >/dev/null
adb shell screenrecord --time-limit 180 --bit-rate 4000000 /sdcard/first3min.mp4 &
REC=$!
T0=$(date +%s.%N); log "앱 켜기 (아이콘 누름 = 1번)"
adb shell am start -n com.dicemarch.game/.MainActivity >/dev/null
sleep 1.5; shot a00_loading
sleep 2.0; shot a01_slide1
for i in 1 2 3; do sleep 2.5; tap 540 1200 "이야기 넘기기"; sleep 0.6; shot a0$((i+1))_slide; done
sleep 2.5; tap 540 1200 "이야기 마지막 장 넘기기"; sleep 1.2; shot a05_title
tap 540 1624 "제목 화면 시작하기"; sleep 1.5; shot a06_welcome
tapt "시작하기" "환영 창 시작하기"; sleep 1.2; shot a07_after_welcome
# 훈련 단추 찾기
TY=""
for k in 1 2 3; do adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb pull /sdcard/u.xml $O/u.xml >/dev/null 2>&1
  TY=$(grep -o 'text="공격력 훈련[^"]*"[^>]*bounds="\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]"' $O/u.xml | head -1 | sed -E 's/.*bounds="\[[0-9]+,([0-9]+)\]\[[0-9]+,([0-9]+)\]"/\1 \2/' | awk '{print int(($1+$2)/2)}')
  [ -n "$TY" ] && break; sleep 1; done
log "훈련 줄 y=$TY"; [ -z "$TY" ] && TY=1560
for i in $(seq 1 20); do sleep 1; shot b$(printf %02d $i)_wait; done
tap 960 $TY "공격력 훈련 (손가락 안내)"; sleep 1; shot c00_trained
for i in 1 2 3; do tap 540 700 "전투 화면 누르기 $i/3"; sleep 0.5; done
sleep 1.5; shot c01_attend
tap 540 1770 "출석 보상 받기"; sleep 2.5; shot c02_after_attend
n=0
while [ $n -lt 150 ]; do n=$((n+1)); sleep 4
  if [ "$M" = busy ] && [ $((n % 2)) -eq 0 ]; then adb shell input tap 960 $TY; adb shell input tap 960 $((TY+140)); fi
  shot d$(printf %03d $n)
done
kill $REC 2>/dev/null; sleep 2; adb pull /sdcard/first3min.mp4 $O/first3min.mp4 >/dev/null 2>&1
log "끝"
