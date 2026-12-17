#!/bin/bash
# 새로 설치한 사람처럼 처음 켜서 첫 주사위(첫 보스)까지 재기. $1 = calm(손가락 안내만 따라함) | busy(전체 강화도 자주 누름)
M=$1; O=st/$M; mkdir -p $O; T0=$(date +%s.%N)
el() { echo "$(date +%s.%N) $T0" | awk '{printf "%.1f", $1-$2}'; }
log() { echo "$(el)s $*" | tee -a $O/log.txt; }
shot() { adb exec-out screencap -p > $O/$1.png; }
tap() { log "TAP $3 ($1,$2)"; adb shell input tap $1 $2; }
adb install -r dm.apk >/dev/null
adb shell pm clear com.dicemarch.game >/dev/null
adb shell screenrecord --time-limit 180 --bit-rate 4000000 /sdcard/first3min.mp4 &
T0=$(date +%s.%N); log "앱 켜기"
adb shell am start -n com.dicemarch.game/.MainActivity >/dev/null
sleep 1.5; shot a00_loading
sleep 2.0; shot a01_slide1
tap 975 168 "이야기 건너뛰기"; sleep 1.0; shot a05_title
# 제목 화면 시작하기: 그려진 단추 가운데부터 아래로 차례로 눌러 보고 반응한 자리를 기록
for y in 1624 1700 1770; do tap 540 $y "제목 시작하기 시도 y=$y"; sleep 1.2; shot a06_title_$y; done
tap 540 1536 "환영 창 시작하기"; sleep 1.2; shot a07_after_welcome
for i in $(seq 1 6); do sleep 1; shot b$(printf %02d $i)_wait; done
tap 890 1867 "공격력 훈련 (손가락 안내)"; sleep 1; shot c00_trained
for i in 1 2 3; do tap 540 700 "전투 화면 누르기 $i/3"; sleep 0.5; done
sleep 1.5; shot c01_attend
tap 540 1770 "출석 보상 받기"; sleep 2.5; shot c02_after_attend
n=0
while [ $n -lt 160 ]; do n=$((n+1)); sleep 4
  if [ "$M" = busy ] && [ $((n % 2)) -eq 0 ]; then adb shell input tap 930 1745; fi
  shot d$(printf %03d $n)
done
sleep 2; adb pull /sdcard/first3min.mp4 $O/first3min.mp4 >/dev/null 2>&1
log "끝"
