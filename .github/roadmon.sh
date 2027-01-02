#!/bin/bash
# 새 길 몬스터 화면 (에뮬레이터 안에서): 장소마다 보통 몬스터 · 정예 · 보스, 동료 3마리
mkdir -p mn
adb install -r dm.apk
declare -A MT=( [autumn]="m_acorn_sprite,m_maple_fox,m_moon_owl" [mount]="m_goat_warrior,m_cloud_sheep,m_rock_eagle" [reed]="m_lotus_bud,m_firefly,m_heron" [beach]="m_hermit_crab,m_starfish,m_baby_seal" [boat]="m_lamp_angler,m_dolphin,m_flying_fish" [cave]="m_crystal_newt,m_glow_worm,m_lamp_snail" [ice]="m_penguin_bandit,m_frost_seal,m_narwhal" [dune]="m_frill_lizard,m_star_camel,m_meerkat" [fall]="m_drop_sprite,m_kingfisher,m_moss_tortoise" [ferry]="m_otter_bandit,m_koi,m_dragonfly" [mush]="m_root_sprite,m_spore_puff,m_cave_cricket" [lake]="m_blind_fish,m_glow_squid,m_pufferfish" [city]="m_lamp_keeper,m_jar_imp,m_stone_lion" [mine]="m_mole_miner,m_coal_sprite,m_pangolin" [pine]="m_pinecone_sprite,m_reindeer,m_snow_sparrow" [frozen]="m_frost_fairy,m_mammoth_calf,m_skate_mouse" [bamboo]="m_tanuki_ninja,m_red_panda,m_chochin" [cherry]="m_paper_crane,m_kasa_obake,m_drum_rabbit" [flower]="m_flower_bee,m_tulip_sprite,m_ladybug" )
for R in autumn mount reed beach boat cave ice dune fall ferry mush lake city mine pine frozen bamboo cherry flower; do
  for ST in 1 4 9; do
    A="-n com.dicemarch.game/.MainActivity --es demo 2 --es zone 3 --es road $R --es step $ST --es wx clear --es bhp 4 --es party bolt,serin,${MT[$R]}"
    adb logcat -c
    adb shell am start $A; sleep 3
    adb shell screenrecord --time-limit 14 /sdcard/${R}_$ST.mp4 &
    for k in $(seq -w 1 14); do adb exec-out screencap -p > mn/${R}_${ST}_$k.png; sleep .8; done
    wait; adb pull /sdcard/${R}_$ST.mp4 mn/ || true
    adb logcat -d -s AndroidRuntime:E > mn/crash_${R}_$ST.txt || true
    adb shell am force-stop com.dicemarch.game
  done
done
adb shell am start -n com.dicemarch.game/.MainActivity --es wp 1 --es demo 2 --es zone 3 --es road boat --es step 9 --es wx clear --es party bolt,serin,${MT[boat]}; sleep 6
for k in 1 2 3 4 5 6; do adb exec-out screencap -p > mn/wp_$k.png; sleep 1.5; done
adb shell am force-stop com.dicemarch.game
adb logcat -d -s AndroidRuntime:E > mn/crash.txt || true
