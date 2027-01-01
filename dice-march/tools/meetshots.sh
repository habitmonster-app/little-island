#!/bin/sh
mkdir -p mn
adb install -r dm.apk
S="adb shell am force-stop com.dicemarch.game"
C="adb shell pm clear com.dicemarch.game"
A="-n com.dicemarch.game/.MainActivity --es demo 2 --es wx clear"
$C; adb shell am start $A --es zone 1 --es own bolt,rumi; sleep 7; adb exec-out screencap -p > mn/road_banner.png; sleep 3; adb exec-out screencap -p > mn/road_follow.png; $S
$C; adb shell am start $A --es zone 1 --es own bolt,rumi --es mprog 2; sleep 12; adb exec-out screencap -p > mn/road_follow2.png; $S
$C; adb shell am start $A --es zone 1 --es own bolt,rumi --es mjoin pori; sleep 4; adb exec-out screencap -p > mn/join_banner.png; sleep 3; adb exec-out screencap -p > mn/join_dialog.png; $S
$C; adb shell am start $A --es zone 3 --es own bolt,rumi,pori,jar --es calls atk:3,hp:4,crit:1; sleep 7; adb shell input tap 447 1330; sleep 3; adb exec-out screencap -p > mn/hero_list_0.png; for k in 1 2 3 4 5 6 7 8 9 10 11 12; do adb shell input swipe 540 1900 540 1420 600; sleep 1; adb exec-out screencap -p > mn/hero_list_$k.png; done; adb shell input tap 400 1700; sleep 2; adb exec-out screencap -p > mn/meet_info.png; $S
$C; adb shell am start $A --es zone 3 --es own bolt,rumi,pori,jar --es party bolt,rumi,pori --es roll 1; sleep 10; adb exec-out screencap -p > mn/roll.png; sleep 3; adb exec-out screencap -p > mn/roll2.png; $S
# 새 게임 첫 시작: 제목 → 이야기 → 첫 영웅(루미) 그림자까지
adb shell pm clear com.dicemarch.game
adb shell am start -n com.dicemarch.game/.MainActivity; sleep 8; adb exec-out screencap -p > mn/fresh_0.png
for k in 1 2 3 4 5 6 7 8 9 10 11 12; do adb shell input tap 540 1500; sleep 2.5; adb exec-out screencap -p > mn/fresh_$k.png; done
sleep 8; adb exec-out screencap -p > mn/fresh_13.png; sleep 15; adb exec-out screencap -p > mn/fresh_14.png; sleep 30; adb exec-out screencap -p > mn/fresh_15.png
