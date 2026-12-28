# 다이스 원정대 끝없는 탑 안 몬스터 (2026-12-28): 12구역 다음 탑 1~30층의 세 장소
#   ruin 무너진 회랑 (1~10층) · library 잠든 서고 (11~20층) · clock 태엽 시계탑 (21~30층). 30층 다음은 세 장소가 더 센 몬스터로 되풀이돼요
# 사용: HERO_K=.72 python3 monpix4.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45 (monpix.py 와 같아요)
# monpix2 의 뼈대(박쥐 등)를 새 색으로 다시 써요. monpix2, monpix3 다음에 돌려도 되고 따로 돌려도 돼요
import heropix, monpix, monpix2, monpix3
from heropix import *
from monpix2 import bat
from monpix3 import motes
B = dict(beast=1); Hm = dict(make=human); Mo = dict(make=motes)
MON.update({
 # ---------- 탑 1~10층 무너진 회랑 ----------
 "dust_slime": dict(make=slime, skin="a09a8c"),
 "ruin_rat": dict(B, make=monpix.rat, skin="7a6a5a", belly="a89a84"),
 "stone_bat": dict(B, make=bat, skin="6a6a72", wing="8a8a94", belly="9a9aa4", eye="ffb23a"),
 "skel_guard": dict(Hm, head="skull", band="8a6a3a", torso="6a5a4a", ribs=1, arm="e6dfc8", fore="7a6a58", glove="e6dfc8", armw=.72, legw=.7, thigh="mail", shin="7a6a58", boot="3a2e26", kilt="5a4a3a", belt="leather", pad="7a6a58", w=.9, wp="staff", tip="spear", tipc="b8b0a0", wood="5a4636", atk="thrust"),
 "rubble_golem": dict(Hm, head="golem", skin="8a8478", torso="8a8478", arm="8a8478", fore="9a9488", glove="aaa498", thigh="6a6458", shin="8a8478", boot="4a463e", crack="ffb23a", kilt="4a5a3a", spike="b8b2a4", armw=1.4, legw=1.3, w=1.1, wp=None, atk="throw"),
 "chain_ghost": dict(B, make=monpix.ghost, skin="a8b4cc", hood=1, eye="8adcff"),
 "ruin_knight": dict(Hm, head="paladin", helm="7a6a5a", horn=1, plume="8a2a22", torso="6a5a4a", arm="mail", fore="7a6a5a", glove="7a6a5a", thigh="mail", shin="7a6a5a", boot="3a2e26", knee="a8783a", pad="7a6a5a", plate=1, tab="5a2a22", belt="leather", collar="a8783a", cape="5a2622", capehem="a8783a", w=1.04, wp="sword", blade="c8c0b0", arc=1),
 "colossus": dict(Mo, motes=("ffb23a", 6), head="golem", skin="8a8a80", torso="8a8a80", arm="8a8a80", fore="a8a498", glove="b8b4a8", thigh="6a6a62", shin="8a8a80", boot="4a4a44", crack="ffcc5a", kilt="3a5a34", belt="gold", pad="5a7a3a", spike="d8d0b8", crown=-10, crownw=6, cape="3a4a2a", capehem="gold", armw=1.75, legw=1.55, w=1.28, wp=None, atk="throw", orb="ffcc5a"),
 # ---------- 탑 11~20층 잠든 서고 ----------
 "ink_slime": dict(make=slime, skin="3a3a6a"),
 "page_moth": dict(B, make=monpix.moth, skin="8a7a5a", wing="f0e4c4", mark="5a4ab0", fluff="fff4dc"),
 "scroll_snake": dict(B, make=monpix.snake, skin="d8c8a0", belly="f4ead0", mark="8a3a2a"),
 "lib_ghost": dict(B, make=monpix.ghost, skin="b89ae8", hood=1, eye="ffe27a"),
 "candle_imp": dict(Hm, head="imp", skin="d8a85a", torso="5a2a6a", arm="d8a85a", fore="d8a85a", glove="d8a85a", thigh="4a2258", shin="3a1a48", boot="2a1438", kilt="3a1a48", belt="gold", tails=1, tail="d8a85a", tailw=1.3, tailtip="ffd86a", crouch=4, w=.84, wp="staff", tip="flame", tipc="ffb84a", wood="5a3a2a", atk="cast"),
 "rune_spider": dict(B, make=monpix.spider, skin="2a3a5a", dark="1a243e", mark="6af0c8", eye="b8fff0"),
 "grand_librarian": dict(Hm, head="wizard", hat="4a2a7a", band="gold", hair="d8d0e8", torso="4a2a7a", arm="4a2a7a", fore="5a3a90", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="3e2268", robetrim="gold", front="8a6ad8", belt="gold", mantle="2e1a50", cape="2a1848", capehem="gold", w=.98, wp="staff", tip="crystal", tipc="ffe27a", wood="6a4a2a", atk="cast"),
 "forbidden_sage": dict(Mo, motes=("c89aff", 6), head="hood", hood="2a1a48", trim="gold", hair="e8e0f8", crown=-8, crownw=6, torso="3a2468", arm="3a2468", fore="4a2e80", glove="skin", sleeve=1, thigh="mail", shin="gold", boot="gold", robe="2e1c54", robetrim="c89aff", front="e8d8ff", robel=19, belt="gold", collar="gold", pad="gold", cape="1e1440", capehem="c89aff", w=1.08, wings=("butterfly", "8a5ae0"), wp="staff", tip="crystal", tipc="c89aff", wood="c89038", atk="cast"),
 # ---------- 탑 21~30층 태엽 시계탑 ----------
 "oil_slime": dict(make=slime, skin="4a4a3a"),
 "brass_crab": dict(B, make=monpix.crab, skin="c8943a"),
 "clock_spider": dict(B, make=monpix.spider, skin="a8783a", dark="5a3e1e", mark="5af0e0", eye="aaffff"),
 "steam_hound": dict(make=wolf, skin="8a8a90", dark="a8783a"),
 "tin_soldier": dict(Hm, head="paladin", helm="b8c0c8", plume="c8322e", torso="2a4a8a", arm="mail", fore="b8c0c8", glove="b8c0c8", thigh="mail", shin="b8c0c8", boot="2a2a34", knee="gold", pad="gold", plate=1, tab="c8322e", belt="gold", collar="gold", w=.94, wp="staff", tip="spear", tipc="d8e0e8", wood="8a5a2a", atk="thrust"),
 "spark_wisp": dict(B, make=monpix.ghost, skin="ffb84a"),
 "clock_knight": dict(Hm, head="golem", skin="b8843a", torso="b8843a", arm="b8843a", fore="d8a44a", glove="e8c46a", thigh="8a5e2a", shin="b8843a", boot="4a3418", crack="5af0e0", kilt="2a5a6a", belt="gold", pad="2a5a6a", spike="f0d890", cape="1e4a5a", capehem="gold", armw=1.45, legw=1.35, w=1.14, wp="sword", blade="aaf0f0", arc=1),
 "clock_king": dict(Mo, motes=("5af0e0", 6), head="paladin", helm="gold", horn=1, plume="5af0e0", crown=-10, torso="2a5a6a", arm="mail", fore="gold", glove="gold", thigh="mail", shin="2a5a6a", boot="gold", knee="gold", pad="gold", plate=1, tab="5af0e0", belt="gold", collar="gold", cape="1a3a4a", capehem="gold", w=1.12, wings=("feather", "e8c46a"), wp="sword", blade="aaf8f0", arc=1),
})
heropix.MON.update(MON)
NORMAL = "dust_slime ruin_rat stone_bat skel_guard rubble_golem chain_ghost ink_slime page_moth scroll_snake lib_ghost candle_imp rune_spider oil_slime brass_crab clock_spider steam_hound tin_soldier spark_wisp".split()
ELITE = "ruin_knight grand_librarian clock_knight".split(); BOSS = "colossus forbidden_sage clock_king".split()
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
