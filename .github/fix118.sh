#!/bin/bash
# 118 화면 사진 찍기 (에뮬레이터 안에서 한 번에 돌려요: 줄마다 따로 돌면 변수가 사라져서)
mkdir -p mn
adb install -r dm.apk
P="--es party hoya,peng,m_goblin_shaman,m_ice_golem,m_salamander --es mates 1"
A="-n com.dicemarch.game/.MainActivity --es demo 2 --es zone 11 --es wx clear"
adb shell am start -n com.dicemarch.game/.MainActivity --es splash 1 --es intro 1 --es party hoya,peng; sleep 2; adb exec-out screencap -p > mn/load.png; sleep 3; for k in 1 2 3 4 5 6 7 8; do sleep 2; adb exec-out screencap -p > mn/story_$k.png; adb shell input tap 540 1200; done; adb shell am force-stop com.dicemarch.game
adb shell am start $A $P --es splash 1; sleep 5; adb shell input tap 907 228; sleep 3; adb exec-out screencap -p > mn/title_a.png; sleep 2; adb exec-out screencap -p > mn/title_b.png; adb shell am force-stop com.dicemarch.game
for y in 0 300 600; do adb shell am start $A $P --es tab 1 --es sy $y; sleep 6; adb exec-out screencap -p > mn/hero_y$y.png; adb shell am force-stop com.dicemarch.game; done
adb shell am start $A $P --es tab 1 --es sy 300; sleep 6; adb shell input swipe 800 1500 250 1500 200; sleep 2; adb exec-out screencap -p > mn/hero_swipe.png; adb shell am force-stop com.dicemarch.game
for y in 0 400; do adb shell am start $A $P --es tab 2 --es sy $y; sleep 6; adb exec-out screencap -p > mn/gear_y$y.png; adb shell am force-stop com.dicemarch.game; done
for y in 0 350; do adb shell am start $A $P --es tab 3 --es sy $y; sleep 6; adb exec-out screencap -p > mn/shop_y$y.png; adb shell am force-stop com.dicemarch.game; done
adb shell am start $A $P --es tab 4; sleep 6; adb exec-out screencap -p > mn/dice_tab.png; adb shell am force-stop com.dicemarch.game
adb shell am start $A $P --es tab 1 --es dlg party; sleep 5; adb exec-out screencap -p > mn/form_hero.png; adb shell am force-stop com.dicemarch.game
adb shell am start $A $P --es tab 1 --es dlg party3; sleep 5; adb exec-out screencap -p > mn/form_mon.png; adb shell input swipe 540 1700 540 700 300; sleep 2; adb exec-out screencap -p > mn/form_mon2.png; adb shell am force-stop com.dicemarch.game
adb shell am start $A $P --es roll 1; sleep 7; adb exec-out screencap -p > mn/roll.png; adb shell am force-stop com.dicemarch.game
adb shell am start -n com.dicemarch.game/.MainActivity --es guide 6; sleep 7; adb exec-out screencap -p > mn/guide6.png; adb shell am force-stop com.dicemarch.game
adb shell am start $A $P --es settings 1; sleep 5; adb exec-out screencap -p > mn/settings.png; adb shell input swipe 540 1700 540 800 300; sleep 2; adb exec-out screencap -p > mn/settings2.png; adb shell am force-stop com.dicemarch.game
adb logcat -d -s AndroidRuntime:E > mn/crash.txt || true
