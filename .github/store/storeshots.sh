#!/bin/bash
# 스토어 사진·영상 찍기 (CI 에뮬레이터 pixel_6 1080x2400). 결과: st/
set -x
MODE=$(cat /tmp/store-mode 2>/dev/null)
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

if [ "$MODE" = full ]; then
# 2) 첫 이야기 + 시작 화면 (탑으로 가는 이야기)
recbg intro 50; run --es splash 1 --es intro 1; for k in 0 1 2 3 4 5 6 7; do sleep 4.8; cap story_$k; done; sleep 5; cap title; recpull intro; stop

# 2b) 신화책 이야기 장마다 + 영웅 만나기 (버전 119)
S2="--es splash 1 --es intro 1"
run $S2; sleep 4.5; cap myth_0; for k in 1 2 3 4 5 6 7 8 9; do adb shell input tap 540 1500; sleep 2.8; cap myth_$k; done; stop
MA="--es demo 2 --es hard 1 --es wx clear"
run $MA --es zone 1 --es own bolt,rumi --es mjoin pori; sleep 4; cap meet_banner; sleep 3; cap meet_dialog; stop
run $MA --es zone 1 --es own bolt,rumi; sleep 8; cap meet_road; sleep 3; cap meet_road2; stop
# 3) 배경화면 모드 전체 화면: 구역마다
MP=--es; 
shotwp(){ n=$1; shift; run --es wp 1 --es demo 2 --es hard 1 --es mates 1 "$@"; sleep 7; cap wp_${n}_0; sleep 1.5; cap wp_${n}_1; sleep 1.5; cap wp_${n}_2; }
shotwp z0 --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 0; stop
shotwp z3 --es party frost,aria,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx snow --es zone 3; stop
shotwp z4b --es party phoenix,magma,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx ash --es zone 4 --es step 9; stop
shotwp z7 --es party lilia,serin,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 7; stop
shotwp z9 --es party mor,orin,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 9; stop
shotwp t13 --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 13 --es step 2; stop
shotwp t14b --es party kai,volt,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es cast 2 --es wx clear --es zone 14 --es step 9; stop
# 변신(승급) 순간
run --es wp 1 --es demo 2 --es hard 1 --es party bolt,rumi,serin --es wx clear --es zone 1 --es promo 3; sleep 2.5; for i in 0 1 2 3 4 5 6 7 8 9; do sleep .4; cap promo_$i; done; stop

# 3b) 매끄러운 영상 조각: 한 화면 = 게임 1/30초 (fixdt), 나중에 30fps 로 다시 맞춰요
FX="--es fixdt 0.0333"
clip(){ n=$1; t=$2; shift 2; run $FX "$@"; sleep 6; rec $n $t; stop; }
WPA="--es wp 1 --es demo 2 --es hard 1 --es mates 1 --es tf 1 --es cast 2"
clip c_z0 45 $WPA --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 0
clip c_z3 40 $WPA --es party frost,aria,m_wolf,m_goblin_shaman,m_slime --es wx snow --es zone 3
clip c_boss 50 $WPA --es party phoenix,magma,m_wolf,m_goblin_shaman,m_slime --es wx ash --es zone 4 --es step 9
clip c_z7 40 $WPA --es party lilia,serin,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 7
clip c_z9 40 $WPA --es party mor,orin,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 9
clip c_tower 40 $WPA --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 13 --es step 2
clip c_towerboss 50 $WPA --es party kai,volt,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 14 --es step 9
run $FX --es wp 1 --es demo 2 --es hard 1 --es party bolt,rumi,serin --es wx clear --es zone 1 --es promo 3; sleep 1; rec c_promo 30; stop
run $FX --es guide 99 --es demo 2 --es hard 1 --es mates 1 --es wx clear --es tab 4 --es roll 4 --es zone 3; sleep 1.5; rec c_jackpot 45; stop

# 4) 앱 화면
app(){ n=$1; d=$2; shift 2; run --es guide 99 --es demo 2 --es hard 1 --es mates 1 --es wx clear "$@"; sleep $d; cap app_$n; }
app upg 25 --es tab 0 --es zone 13 --es step 1; dump app_upg; stop
app roll0 9 --es tab 4 --es roll 4 --es zone 3; sleep .8; cap app_roll1; sleep .8; cap app_roll2; stop
app hero 7 --es tab 1 --es zone 3; stop
app gear 7 --es tab 2 --es zone 3; stop
app tree 7 --es tab 5 --es zone 3; stop
app shop 7 --es tab 3 --es zone 3; stop
app book 9 --es tab 0 --es zone 13 --es dlg book; stop
app away 9 --es tab 0 --es zone 3 --es dlg away; stop
app party 9 --es tab 0 --es zone 3 --es dlg party; stop
app detail 9 --es tab 1 --es zone 3 --es dlg hero; stop

fi
if [ "$MODE" = boss ]; then
# 보스 장면 (party 를 주면 step 이 1로 돌아가서, demo 2 기본 부대 그대로)
FX="--es fixdt 0.0333"
WPB="--es wp 1 --es demo 2 --es hard 1 --es mates 1 --es cast 2"
run $WPB --es wx ash --es zone 4 --es step 9; sleep 9; cap wp_z4b_0; sleep 1.5; cap wp_z4b_1; sleep 1.5; cap wp_z4b_2; stop
run $WPB --es wx clear --es zone 14 --es step 9; sleep 9; cap wp_t14b_0; sleep 1.5; cap wp_t14b_1; sleep 1.5; cap wp_t14b_2; stop
run $WPB --es wx clear --es zone 11 --es step 9; sleep 9; cap wp_z11b_0; sleep 1.5; cap wp_z11b_1; stop
run $FX $WPB --es wx ash --es zone 4 --es step 9; sleep 6; rec c_boss 60; stop
run $FX $WPB --es wx clear --es zone 14 --es step 9; sleep 6; rec c_towerboss 60; stop
run $FX $WPB --es wx clear --es zone 11 --es step 9; sleep 6; rec c_z11boss 60; stop
fi
if [ "$MODE" = v2 ]; then
# 영상 2판: 게임 글씨 숨김(clean), 기술 자주, 한 화면 = 1/30초
V="--es wp 1 --es demo 2 --es hard 1 --es mates 1 --es tf 1 --es cast 1.1 --es clean 1 --es fixdt 0.0333"
vc(){ n=$1; shift; run $V "$@"; sleep 5; rec $n 40; stop; }
vc v_a --es party rumi,kai,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 0
vc v_b --es party bolt,orin,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 1
vc v_c --es party lilia,phoenix,m_wolf,m_goblin_shaman,m_slime --es wx ash --es zone 4
vc v_d --es party frost,yeti,m_wolf,m_goblin_shaman,m_slime --es wx snow --es zone 3
vc v_e --es party mor,aria,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 5
vc v_f --es party volt,rumi,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 7
vc v_g --es party jar,echo,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 9
vc v_h --es party magma,serin,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 11
vc v_t1 --es party bolt,phoenix,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 12
vc v_t2 --es party rumi,volt,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 13
vc v_t3 --es party kai,lilia,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 14
vc v_boss --es wx clear --es zone 2 --es step 9
vc v_boss2 --es wx clear --es zone 8 --es step 9
vc v_roll --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es wx clear --es zone 6 --es roll 4
run --es wp 1 --es demo 2 --es hard 1 --es party bolt,rumi,serin --es wx clear --es zone 1 --es promo 2 --es clean 1 --es fixdt 0.0333; sleep 1; rec v_promo 30; stop
# 앱 사용 영상 2판: 파일로 fixdt 를 켜 두고 아이콘으로 열기 (배경화면도 같은 값)
run --es guide 99 --es demo 2 --es hard 1 --es mates 1 --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es zone 3 --es tab 0; sleep 40; stop
run --es splash 1 --es intro 1; sleep 5; adb shell input tap 907 205; sleep 3; stop
adb shell "mkdir -p /sdcard/Android/data/com.dicemarch.game/files; echo 0.0333 > /sdcard/Android/data/com.dicemarch.game/files/fixdt"
adb shell settings put system show_touches 1
tp(){ adb shell input swipe $1 $2 $1 $2 350; }
adb shell input keyevent HOME; sleep 2
recbg use2 178
sleep 6; cap w00_home
adb shell input swipe 540 1900 540 700 900; sleep 6; cap w01_drawer
tp 336 400; sleep 12; cap w02_title
tp 540 1764; sleep 8; cap w03_attend
tp 540 1710; sleep 9; cap w04_claimed
tp 540 1710; sleep 7; cap w05_main
for k in 1 2 3 4; do tp 888 1480; sleep 4; done; cap w06_upg
for k in 1 2 3 4 5 6; do adb shell input swipe 540 1750 540 1150 700; sleep 2.5; done; sleep 4; cap w07_bottom
tp 892 1852; sleep 14; cap w08_picker
tp 540 2184; sleep 7; cap w09_dialog
tp 540 1290; sleep 7; cap w10_after
adb shell input keyevent HOME; sleep 10; cap w11_home
recpull use2
adb shell settings put system show_touches 0
adb shell input keyevent HOME; sleep 3; rec v_home 60; cap w12_home
adb shell rm -f /sdcard/Android/data/com.dicemarch.game/files/fixdt
fi
if [ "$MODE" = full ] || [ "$MODE" = flow ]; then
# 5) 앱 사용 영상 (홈 → 앱 서랍 → 아이콘 → 시작 → 출석 → 강화 → 배경화면 설정 → 홈 화면)
run --es guide 99 --es demo 2 --es hard 1 --es mates 1 --es party bolt,rumi,m_wolf,m_goblin_shaman,m_slime --es tf 1 --es zone 3 --es tab 0; sleep 50; stop
run --es splash 1 --es intro 1; sleep 5; adb shell input tap 907 205; sleep 3; stop
adb shell settings put system show_touches 1
adb shell input keyevent HOME; sleep 2
recbg use 110
sleep 2; cap u00_home
adb shell input swipe 540 1900 540 700 350; sleep 2; cap u01_drawer
adb shell input tap 336 400; sleep 1.2; cap u02_splash; sleep 2.6; cap u03_story
adb shell input tap 907 205; sleep 1.8; cap u04_title
adb shell input tap 540 1764; sleep 1.8; cap u05_attend
adb shell input tap 540 1710; sleep 2.5; cap u06_claimed
adb shell input tap 540 1710; sleep 2; cap u07_main
for k in 1 2 3 4 5 6; do adb shell input tap 888 1480; sleep .9; done; cap u08_upg
for k in 1 2 3 4 5 6; do adb shell input swipe 540 1750 540 1150 450; sleep 1.2; done; sleep 1; cap u09_bottom
adb shell input tap 892 1852
sleep 6; cap u10_picker
tapt "배경화면 설정" 540 2184; sleep 2.5; cap u11_set
tapt "홈 화면 및 잠금 화면" 540 1290; sleep 3; cap u12_after
adb shell input keyevent HOME; sleep 6; cap u13_home; sleep 6; cap u14_home
recpull use
adb shell settings put system show_touches 0
fi
adb logcat -d -s AndroidRuntime:E > st/crash.txt || true
ls -la st
