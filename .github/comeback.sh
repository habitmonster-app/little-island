#!/bin/bash
# 역전 기회: 7구역 보스와 계속 싸워 승률 재기 (역전 기회 켬/끔) + 사진
mkdir -p mn
adb install -r dm.apk
B="-n com.dicemarch.game/.MainActivity --es demo 2 --es wx clear --es cbloop 6 --es bhp 100 --es spd 12"
: > mn/sweep.tsv
for A in 40 120 360; do
  for M in on off; do
    X=""; [ "$M" = off ] && X="--es nocb 1"
    adb shell am force-stop com.dicemarch.game
    adb logcat -c
    adb shell am start $B --es batk $A $X
    sleep 300
    adb logcat -d -s DMCB:D > mn/cb_${A}_$M.txt
    W=$(grep -c " win " mn/cb_${A}_$M.txt); L=$(grep -c " lose " mn/cb_${A}_$M.txt); C=$(grep -c " burst " mn/cb_${A}_$M.txt); WC=$(grep " win " mn/cb_${A}_$M.txt | grep -c "cb=true")
    echo -e "$A\t$M\t$W\t$L\t$C\t$WC" | tee -a mn/sweep.tsv
  done
done
adb shell am force-stop com.dicemarch.game
# 사진: 끈 상태 승률이 0%에 가장 가까운 (거의 지는) 세기에서 천천히
BEST=$(awk -F'\t' '$2=="off" && $3+$4>0 {r=$3/($3+$4); d=(r-.35)^2; if (best=="" || d<bd) {bd=d; best=$1}} END {print best}' mn/sweep.tsv)
[ -z "$BEST" ] && BEST=12
echo "shots batk=$BEST" | tee mn/best.txt
adb logcat -c
adb shell am start -n com.dicemarch.game/.MainActivity --es demo 2 --es wx clear --es cbloop 6 --es bhp 100 --es batk $BEST; sleep 4
adb shell screenrecord --time-limit 60 /sdcard/cb.mp4 &
for k in $(seq -w 1 110); do adb exec-out screencap -p > mn/app_$k.png; sleep .3; done
wait; adb pull /sdcard/cb.mp4 mn/ || true
adb logcat -d -s DMCB:D > mn/cb_shots.txt
adb shell am force-stop com.dicemarch.game
adb logcat -c
adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es wx clear --es cbloop 6 --es bhp 100 --es batk $BEST; sleep 4
for k in $(seq -w 1 60); do adb exec-out screencap -p > mn/wp_$k.png; sleep .5; done
adb logcat -d -s DMCB:D > mn/cb_wp.txt
adb shell am force-stop com.dicemarch.game
adb logcat -d -s AndroidRuntime:E > mn/crash.txt || true
