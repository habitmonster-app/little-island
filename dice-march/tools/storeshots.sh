#!/bin/bash
# 스토어 사진·영상 찍기 (CI 에뮬레이터 pixel_6 1080x2400). 결과: st/
set -x
A=com.dicemarch.game/.MainActivity; P=com.dicemarch.game
mkdir -p st
run(){ adb shell am start -n $A "$@" >/dev/null; }
stop(){ adb shell am force-stop $P; sleep 1; }
cap(){ adb exec-out screencap -p > st/$1.png; }
rec(){ adb shell screenrecord --time-limit $2 --size 1080x2400 --bit-rate 14000000 /sdcard/r.mp4; adb pull /sdcard/r.mp4 st/$1.mp4; adb shell rm -f /sdcard/r.mp4; }
recbg(){ adb shell screenrecord --time-limit $2 --size 1080x2400 --bit-rate 14000000 /sdcard/$1.mp4 & RECPID=$!; }
recpull(){ wait $RECPID; sleep 1; adb pull /sdcard/$1.mp4 st/$1.mp4; adb shell rm -f /sdcard/$1.mp4; }
dump(){ timeout 15 adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1 && adb pull /sdcard/u.xml st/$1.xml >/dev/null 2>&1; }
# 텍스트로 찾아 누르기 (uiautomator). 못 찾으면 좌표 $2 $3
tapt(){ if timeout 15 adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; then adb pull /sdcard/u.xml /tmp/u.xml >/dev/null 2>&1; b=$(python3 - "$1" <<'PY'
import sys,re
s=open('/tmp/u.xml',encoding='utf-8').read(); t=sys.argv[1]
for m in re.finditer(r'<node [^>]*>',s):
    n=m.group(0); tx=re.search(r' text="([^"]*)"',n); cd=re.search(r'content-desc="([^"]*)"',n)
    if (tx and t in tx.group(1)) or (cd and t in cd.group(1)):
        x1,y1,x2,y2=map(int,re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',n).groups()); print((x1+x2)//2,(y1+y2)//2); break
PY
); fi; if [ -n "$b" ]; then echo "tap $1 at $b"; adb shell input tap $b; else echo "tap $1 fallback $2 $3"; [ -n "$2" ] && adb shell input tap $2 $3; fi; b=""; }

# 0) 한국어, 인터넷 끔(광고 안 뜨게), 상태줄 깔끔하게
adb root; sleep 3
adb shell "setprop persist.sys.locale ko-KR; setprop ctl.restart zygote"; sleep 10; adb wait-for-device
for i in $(seq 1 60); do [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break; sleep 2; done; sleep 8
adb shell svc wifi disable; adb shell svc data disable
adb shell settings put global sysui_demo_allowed 1
demo(){ adb shell am broadcast -a com.android.systemui.demo -e command "$@" >/dev/null; }
demo enter; demo clock -e hhmm 1000; demo battery -e level 100 -e plugged false; demo network -e wifi show -e level 4 -e mobile show -e level 4 -e datatype none; demo notifications -e visible false
adb shell input keyevent HOME; sleep 2; cap home_default
adb install -r dm.apk

# 1) 판 깔기: 영웅 셋 + 몬스터 동료, 탑까지 온 모습
run --es guide 99 --es demo 2 --es hard 1 --es mates 1 --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es zone 3; sleep 14; stop

# 2) 첫 이야기 + 시작 화면 (탑으로 가는 이야기)
recbg intro 50; run --es splash 1 --es intro 1; for k in 0 1 2 3 4 5 6 7; do sleep 4.8; cap story_$k; done; sleep 5; cap title; recpull intro; stop

# 3) 배경화면 모드 전체 화면: 구역마다
MP=--es; 
shotwp(){ n=$1; shift; run --es wp 1 --es demo 2 --es hard 1 --es mates 1 "$@"; sleep 7; cap wp_${n}_0; sleep 1.5; cap wp_${n}_1; sleep 1.5; cap wp_${n}_2; }
shotwp z0 --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 0; rec clip_z0 12; stop
shotwp z3 --es party frost,aria,m_wolf,m_slime,m_bat --es tf 1 --es cast 2 --es wx snow --es zone 3; rec clip_z3 10; stop
shotwp z4b --es party phoenix,magma,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx ash --es zone 4 --es step 9; rec clip_boss 14; stop
shotwp z7 --es party lilia,serin,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 7; rec clip_z7 10; stop
shotwp z9 --es party mor,orin,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 9; rec clip_z9 10; stop
shotwp t13 --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 13 --es step 2; rec clip_tower 10; stop
shotwp t14b --es party kai,volt,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 14 --es step 9; rec clip_towerboss 12; stop
# 변신(승급) 순간
run --es wp 1 --es demo 2 --es hard 1 --es party bolt,rumi,serin --es wx clear --es zone 1 --es promo 3; sleep 2.5; recbg clip_promo 8; for i in 0 1 2 3 4 5 6 7 8 9; do sleep .4; cap promo_$i; done; recpull clip_promo; stop

# 4) 앱 화면
app(){ n=$1; d=$2; shift 2; run --es guide 99 --es demo 2 --es hard 1 --es mates 1 --es wx clear "$@"; sleep $d; cap app_$n; }
app upg 8 --es tab 0 --es zone 13 --es step 1; dump app_upg; stop
recbg clip_jackpot 16; app roll0 9 --es tab 4 --es roll 4 --es zone 3; sleep .8; cap app_roll1; sleep .8; cap app_roll2; recpull clip_jackpot; stop
app hero 7 --es tab 1 --es zone 3; stop
app gear 7 --es tab 2 --es zone 3; stop
app tree 7 --es tab 5 --es zone 3; stop
app shop 7 --es tab 3 --es zone 3; stop
app book 9 --es tab 0 --es zone 13 --es dlg book; stop
app away 9 --es tab 0 --es zone 3 --es dlg away; stop
app party 9 --es tab 0 --es zone 3 --es dlg party; stop
app detail 9 --es tab 1 --es zone 3 --es dlg hero; stop

# 5) 앱 사용 영상 (홈 → 앱 열기 → 강화 → 배경화면 설정 → 홈 화면)
adb shell settings put system show_touches 1
adb shell input keyevent HOME; sleep 2
recbg use 120
sleep 3; run; sleep 1.5; cap u01_splash; sleep 4; cap u02_title
adb shell input tap 540 1848; sleep 3; cap u03_main; dump u03_main
sleep 2; cap u04_main2; dump u04_main2
adb shell input keyevent BACK; sleep 2; cap u05_afterback; dump u05_afterback
tapt "강화" 900 900; sleep 1; tapt "강화" 900 900; sleep 1; cap u06_upg; dump u06_upg
adb shell input swipe 540 1900 540 700 400; sleep 1.5; adb shell input swipe 540 1900 540 700 400; sleep 1.5; cap u07_scroll; dump u07_scroll
tapt "배경화면으로 쓰기" 540 1700; sleep 5; cap u08_picker; dump u08_picker
tapt "배경화면 설정" 540 2200; sleep 3; cap u09_after_set; dump u09_after_set
tapt "홈 화면 및 잠금 화면" 540 1300; sleep 3; cap u10_after_dialog; dump u10_after_dialog
adb shell input keyevent HOME; sleep 6; cap u11_home; sleep 6; cap u12_home2
recpull use
adb shell settings put system show_touches 0
adb shell input keyevent HOME; sleep 4; cap home_wp_0; sleep 3; cap home_wp_1
adb logcat -d -s AndroidRuntime:E > st/crash.txt || true
ls -la st
