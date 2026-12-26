# 다이스 원정대 7~12구역 몬스터 (2026-12-27): 수정협곡, 폭풍해안, 구름다리, 역병늪, 그림자성, 탑의 문턱
# 사용: HERO_K=.72 python3 monpix2.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45 (monpix.py 와 같아요)
# 대부분 1~6구역 몬스터의 뼈대를 새 색으로 다시 쓰고, 박쥐·해파리·외눈거인 머리만 새로 그렸어요
import heropix, monpix
from heropix import *
from monpix import base, eyes, flame, shroom, spider, frog, moth, treant, scorpion, snake, ant, rat, worm, rabbit, crab, lizard, hound, dragon, ghost, tomb
sin, cos, pi = math.sin, math.cos, math.pi
# ---------- 새로 그린 몸 ----------
def bat(c, p):
    """박쥐: 큰 귀, 막 날개 두 장을 퍼덕이며 떠 있어요. 공격할 때 앞으로 내리꽂아요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; m = c["wing"]; fl = sin(w * 2.4 if run else w * 1.8 + k * 3); G = 1.4; y = FY - 30 + sin(w) * 2.2 + max(0, k) * 10; x = CX + 2 + k * 8
    def wing(z, bi, ph):
        z = z * G; a = -.15 - fl * .7 * z / G - ph; o = Loc(f, (x - 1, y - 1), a)
        T = [(0, 0), (-6 * z, -9 * z), (-15 * z, -12 * z), (-22 * z, -8 * z), (-19 * z, -4 * z), (-16 * z, -.4 * z), (-12 * z, -3 * z), (-9 * z, 2 * z), (-5 * z, -.6 * z), (0, 4)]
        o.poly(T, m, np.where(np.sin((X - x) * .7) > .6, 2, 3) + bi)
        for q_ in (T[2], T[3], T[5], T[7]): o.limb((-6 * z, -9 * z), q_, 1.2, .6, s, bias=.1 + bi * .2, ao=0)
        o.limb((0, 0), (-6 * z, -9 * z), 2, 1.3, s, bias=.12 + bi * .2); o.poly([(-6 * z, -9 * z), (-5 * z, -12 * z), (-4 * z, -9 * z)], "f0e4c8", 4)
    wing(.82, -1, -.2); f.fur = (s,)
    f.ball((x, y), 6.4 * G, 7 * G, s, bias=.06); f.ball((x + 1.6 * G, y + 1.6 * G), 3.6 * G, 4.6 * G, c.get("belly", s), bias=.15, spec=False)
    for d, b in ((2.6, .1), (-1.8, -.2)):
        d *= G; f.poly([(x + d - 2.6 * G, y - 7 * G), (x + d - 1 * G, y - 15 * G), (x + d + 2 * G, y - 7.4 * G)], s, 3 + b * 4); f.poly([(x + d - 1.4 * G, y - 7.6 * G), (x + d - .8 * G, y - 12 * G), (x + d + .8 * G, y - 7.8 * G)], "c86a7a", 2)
    q = Loc(f, (x + 4 * G, y - 4 * G), .1 + k * .2); q.ball(0, 0, 4.6 * G, 4 * G, s, bias=.12); q.ball(3 * G, 1 * G, 2.6 * G, 2 * G, s, bias=.2, ao=0)
    e = c.get("eye", "ff4a3a"); q.ball(4.4, -.8, 1.3, 1.3, e, bias=.5, ao=0, spec=False); q.ball(1.6, -1, 1.2, 1.2, e, bias=.3, ao=0, spec=False); q.dot(6.6, .8, "2a1418", 1)
    q.poly([(2.6, 3.2), (4, 3.2), (3.2, 6)], "ffffff", 5); q.poly([(5.4, 3), (6.8, 3), (6.2, 5.6)], "ffffff", 5)
    for d in (-1.6, 1.6): f.limb((x + d * G, y + 6 * G), (x + d * G + 1, y + 6 * G + 4), .9, .8, s)
    wing(1.0, 0, .15); return f
def jelly(c, p):
    """해파리: 반쯤 비치는 우산, 아래로 흔들리는 긴 촉수. 빛이 속에서 나요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; y = FY - 28 + sin(w * 1.2) * 2.4 - max(0, k) * 2; x = CX + k * 8; pu = sin(w * 2) * .1 + k * .12; rx, ry = 12 * (1 + pu), 10 * (1 - pu)
    for i in range(6):       # 촉수 (뒤 → 앞)
        a = -9 + i * 3.6; P = [(x + a, y)]
        for j in range(1, 6): P.append((x + a + sin(w * 2 + i + j * .9) * 2.2 - j * k * 1.4, y + j * 4.4))
        for j in range(5): f.limb(P[j], P[j + 1], 1.3 - j * .18, 1.1 - j * .18, c["tent"], bias=-.1 + (i % 2) * .2, ao=0)
    for i in range(4): a = -5 + i * 3.4; f.limb((x + a, y + 1), (x + a + sin(w + i) * 1.4, y + 9), 2, 1.2, c["frill"], bias=.1, ao=0)
    f.ball((x, y), rx, ry, s, clip=Y < y + 2, bias=.1); f.limb((x - rx + 1, y + 1.4), (x + rx - 1, y + 1.4), 1.6, 1.6, c["frill"], bias=.05, ao=0)
    e = ((X - x) / (rx * .55)) ** 2 + ((Y - y + ry * .2) / (ry * .5)) ** 2 < 1; f.lv[e & f.a] = np.minimum(5, f.lv[e & f.a] + .8)
    for (a, b) in ((-4, -3), (4, -4), (0, -6)): f.ball((x + a, y + b), 1.4, 1.2, c["frill"], bias=.5, ao=0, spec=False)
    eyes(f, x + 2, y - 2, gap=4, r=1.2, h=1.8); f.glow.append((x, y - 2, 6 + max(0, k) * 3, c.get("light", "8af0ff")))
    return f
def hd_cyclops(q, p, c):
    """외눈거인 머리: 큰 눈 하나, 뿔 하나, 아래로 나온 송곳니"""
    s = c["skin"]; q.limb((-1, 4), (-1, 9), 3.6, 4.2, s, bias=-.2); q.ball(1, .4, 7.8, 7.6, s, bias=.12); q.ball(3.6, 4.8, 5.2, 3.8, s, bias=.05)
    q.limb((-1, -6), (-2, -12), 2.2, 1.4, c.get("horn", "e8dcc0"), bias=.2); q.limb((-2, -12), (0, -15), 1.4, .4, c.get("horn", "e8dcc0"), bias=.3)
    q.ball(4, .2, 3.6, 3.4, "f8f4e8", bias=.3, spec=False); q.ball(5, .4, 2.2, 2.4, c.get("eyec", "ffb23a"), bias=.2); q.ball(5.4, .4, 1.1, 1.5, "140c08", bias=-.6, spec=False, ao=0); q.dot(4.4, -.8, "ffffff", 5, 1)
    q.limb((.6, -3.6), (7.6, -2.4), 1.3, 1, s, bias=-.25); q.line((2.4, 6.4), (8, 6), "1a120e", 1)
    q.poly([(3.4, 6.2), (4, 9), (5, 6.2)], "f2ead2", 4); q.poly([(6.4, 6), (7, 8.4), (7.8, 6)], "f2ead2", 4)
    if c.get("hair"): h = c["hair"]; q.ball(-2.6, -3, 6, 4.6, h, top=-1); q.limb((-5, -1), (-8 + sin(p.get("wave", 0)), 6), 2.6, 1.4, h)
HEAD["cyclops"] = hd_cyclops
heropix.HEAD["cyclops"] = hd_cyclops
B = dict(beast=1); Hm = dict(make=human)
MON.update({
 # ---------- 7구역 수정협곡 ----------
 "crystal_slime": dict(make=slime, skin="b87af0"),
 "cave_bat": dict(B, make=bat, skin="5a4a78", wing="7a5aa8", belly="8a7aa8", eye="ffd24a"),
 "kobold": dict(make=gob, skin="b88a5a", band="5ad8f0", wpn="staff", tip="axe", tipc="8adcff", atk="slash"),
 "gem_spider": dict(B, make=spider, skin="2a5a7a", dark="1e3a58", mark="6af0ff", eye="b8f8ff"),
 "crystal_ant": dict(B, make=ant, skin="6a4ab8", dark="3a2a7a"),
 "crystal_golem": dict(Hm, head="golem", ice=1, skin="a87ae8", torso="a87ae8", arm="a87ae8", fore="c8a0f8", glove="e0c8ff", thigh="8a5ad0", shin="a87ae8", boot="6a3ab0", crack="f8e8ff", kilt="5a3a9a", spike="f0dcff", armw=1.5, legw=1.4, w=1.2, wp=None, atk="throw"),
 "kobold_chief": dict(make=gob, skin="c8945a", crown=1, cape="5a3ab0", wpn="staff", tip="axe", tipc="c8a0ff", atk="slash"),
 "cyclops": dict(Hm, head="cyclops", skin="8a9aa8", eyec="ffb23a", hair="4a3a5a", torso="8a9aa8", arm="8a9aa8", fore="leather", glove="8a9aa8", thigh="6a7a88", shin="8a9aa8", boot="2a2230", kilt="6a4a3a", strap="leather", belt="leather", pad="a87ae8", armw=1.6, legw=1.45, w=1.24, wp="staff", tip="axe", tipc="c8a0ff", wood="5a3a2a", arc=1, holdx=5),
 # ---------- 8구역 폭풍해안 ----------
 "sea_slime": dict(make=slime, skin="3ac0c8"),
 "sea_crab": dict(B, make=crab, skin="3a8ab8"),
 "jellyfish": dict(B, make=jelly, skin="e89ad8", tent="c87ad0", frill="f8c8f0", light="ffb0f0"),
 "fishman": dict(make=gob, skin="4a9a9a", band="e8c84a", wpn="staff", tip="spear", tipc="e8f0f4", atk="thrust"),
 "sea_snake": dict(B, make=snake, skin="2a7ab8", belly="c8f0e8", mark="1a3a6a"),
 "pirate_skeleton": dict(Hm, head="skull", band="c8322e", torso="2a3a5a", ribs=1, arm="e6dfc8", fore="e6dfc8", glove="e6dfc8", armw=.72, legw=.7, thigh="2a3a5a", shin="e6dfc8", boot="3a2a22", kilt="2a3a5a", belt="c8322e", w=.88, wp="sword", blade="d8dce8", arc=1),
 "fishman_king": dict(make=gob, skin="3a8aa8", crown=1, cape="1e5a7a", wpn="staff", tip="spear", tipc="ffd86a", atk="thrust"),
 "dragon_king": dict(B, make=dragon, skin="2a7ab8", dark="143a6a", belly="b8f0e8", wing="1e5a8a", nofire=1),
 # ---------- 9구역 구름다리 ----------
 "cloud_slime": dict(make=slime, skin="e8eef8"),
 "harpy": dict(Hm, head="hair", hair="8a5a3a", fem=1, eyec="ffd24a", torso="c89a5a", arm="c89a5a", fore="e8d0a0", glove="skin", sleeve=1, thigh="mail", shin="c89a5a", boot="e8b84a", kilt="8a5a3a", belt="leather", w=.9, wings=("feather", "c89a5a"), wp="claw", atk="slash"),
 "wind_spirit": dict(B, make=ghost, skin="a8e8f0"),
 "storm_moth": dict(B, make=moth, skin="4a5a8a", wing="6a8ad8", mark="ffe24a", fluff="d8e8ff"),
 "sky_wolf": dict(make=wolf, skin="d8e4f4", dark="7a9ad0"),
 "storm_imp": dict(Hm, head="imp", skin="4a7ad8", torso="2a3a7a", arm="4a7ad8", fore="4a7ad8", glove="4a7ad8", thigh="2a2a6a", shin="1e2a58", boot="1a1a3a", kilt="1e2a58", belt="gold", tails=1, tail="4a7ad8", tailw=1.5, tailtip="ffe24a", wings=("bat", "2a4a9a"), crouch=4, w=.86, wp="staff", tip="spear", tipc="ffe24a", wood="2a2a4a", atk="thrust"),
 "harpy_queen": dict(Hm, head="hair", hair="e8e0d0", crown=-8, fem=1, eyec="ffd24a", torso="f0e4c8", arm="f0e4c8", fore="gold", glove="skin", sleeve=1, thigh="mail", shin="gold", boot="gold", robe="e8dcc0", robetrim="gold", front="a8d8f8", belt="gold", w=.96, wings=("feather", "f4f0e8"), wp="staff", tip="ice", tipc="ffe8a0", wood="b8a070", atk="cast"),
 "titan": dict(Hm, head="golem", skin="b8b0a0", torso="b8b0a0", arm="b8b0a0", fore="d8c890", glove="e8dcb0", thigh="988f80", shin="b8b0a0", boot="6a6458", crack="ffe27a", kilt="5a7ab8", belt="gold", spike="fff0b0", armw=1.7, legw=1.5, w=1.26, wp=None, atk="throw", orb="ffe27a"),
 # ---------- 10구역 역병늪 ----------
 "bog_slime": dict(make=slime, skin="7a8a3a"),
 "leech": dict(B, make=snake, skin="5a2a3a", belly="a85a5a", mark="2a1420"),
 "bog_frog": dict(B, make=frog, skin="5a7a3a", belly="c8c890", spot="2a3a1a"),
 "plague_rat": dict(B, make=rat, skin="6a6a4a", belly="9a9a6a"),
 "swamp_ghoul": dict(make=gob, skin="6a8a5a", wpn="claw", ghoul=1),
 "will_wisp": dict(B, make=ghost, skin="9af06a"),
 "venom_wyrm": dict(B, make=worm, skin="6a9a3a"),
 "plague_lord": dict(Hm, head="plague", hat="1e2a1e", coat="3a4a2a", lens="c8f04a", torso="3a4a2a", arm="3a4a2a", fore="4a5a34", glove="2a2230", sleeve=1, thigh="mail", shin="mail", boot="1e1a1e", robe="2e3a22", robetrim="c8f04a", robel=19, belt="gold", collar="gold", cape="1e2a1a", capehem="8ab83a", w=1.05, wp="staff", tip="skull", tipc="b8f04a", wood="3a3a2a", atk="cast"),
 # ---------- 11구역 그림자성 ----------
 "shadow_goblin": dict(make=gob, skin="5a5a7a", band="c8322e"),
 "shadow_wolf": dict(make=wolf, skin="3a3048", dark="1e1828"),
 "dark_knight": dict(Hm, head="paladin", helm="3a3444", horn=1, plume="c8322e", torso="2a2634", arm="mail", fore="3a3444", glove="3a3444", thigh="mail", shin="3a3444", boot="1e1a24", knee="8a2a2a", pad="3a3444", plate=1, tab="8a1e24", belt="leather", collar="8a2a2a", cape="5a1a22", capehem="8a2a2a", w=1.02, wp="sword", blade="b8b0c8", arc=1),
 "gargoyle": dict(Hm, head="imp", skin="7a7a84", torso="6a6a74", arm="7a7a84", fore="7a7a84", glove="7a7a84", thigh="5a5a64", shin="6a6a74", boot="4a4a54", kilt="4a4a54", belt="4a4a54", tails=1, tail="7a7a84", tailw=1.5, tailtip="4a4a54", wings=("bat", "5a5a64"), crouch=5, w=.96, wp="claw", atk="slash"),
 "shade": dict(B, make=ghost, skin="3a2a4a", hood=1, eye="ff4a4a"),
 "vampire_bat": dict(B, make=bat, skin="3a2028", wing="6a1e2a", belly="5a3038", eye="ff3a3a"),
 "demon_overlord": dict(Hm, head="imp", skin="a8282e", torso="2a1a24", arm="a8282e", fore="3a2430", glove="a8282e", thigh="2a1a24", shin="3a2430", boot="1a1018", kilt="3a1a24", belt="gold", pad="3a2430", tails=1, tail="a8282e", tailw=1.8, tailtip="1a1018", wings=("bat", "4a1420"), cape="3a1018", capehem="gold", armw=1.4, legw=1.3, w=1.16, wp="staff", tip="axe", tipc="ff6a3a", wood="2a1a1e", arc=1, holdx=4),
 "dark_emperor": dict(Hm, head="paladin", helm="1e1a2a", horn=1, plume="8a3ad0", crown=-9, torso="1e1a2a", arm="mail", fore="2a2438", glove="gold", thigh="mail", shin="2a2438", boot="gold", knee="gold", pad="gold", plate=1, tab="5a1e8a", belt="gold", collar="gold", cape="3a1660", capehem="gold", w=1.08, wings=("bat", "3a1e5a"), wp="sword", blade="c89aff", arc=1),
 # ---------- 12구역 탑의 문턱 ----------
 "stone_guard": dict(Hm, head="golem", skin="8a8a96", torso="8a8a96", arm="8a8a96", fore="a0a0ac", glove="b8b8c4", thigh="6a6a78", shin="8a8a96", boot="4a4a58", crack="8adcff", kilt="3a4a7a", spike="c8d8f0", armw=1.45, legw=1.35, w=1.14, wp="sword", blade="a8a8b8", arc=1),
 "living_armor": dict(Hm, head="paladin", helm="steel", torso="steel", arm="mail", fore="steel", glove="steel", thigh="mail", shin="steel", boot="steel", knee="steel", pad="steel", plate=1, tab="2a4a9a", belt="leather", collar="steel", eyec="6ad8ff", w=1.0, wp="staff", tip="spear", tipc="steel", wood="5a4a3a", atk="thrust"),
 "tower_mage": dict(Hm, head="wizard", hat="2a3a7a", band="gold", hair="c8c8d8", torso="2a3a7a", arm="2a3a7a", fore="34489a", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="2a3a7a", robetrim="gold", front="5a78d8", belt="gold", w=.92, wp="staff", tip="ice", tipc="ffe27a", wood="6a5a3a", atk="cast"),
 "gold_slime": dict(make=slime, skin="e8b83a"),
 "star_wisp": dict(B, make=ghost, skin="f8e8a8"),
 "rune_bat": dict(B, make=bat, skin="2a3a6a", wing="3a5ab0", belly="5a6a9a", eye="8af0ff"),
 "bone_dragon": dict(B, make=dragon, skin="d8d0bc", dark="6a6458", belly="a89a84", wing="5a5468", nofire=1),
 "tower_keeper": dict(Hm, head="paladin", helm="gold", horn=1, plume="f4f0e8", crown=-10, torso="gold", arm="mail", fore="gold", glove="gold", thigh="mail", shin="gold", boot="gold", knee="gold", pad="gold", plate=1, tab="2a3a8a", belt="leather", collar="gold", cape="1e2a6a", capehem="gold", w=1.1, wings=("feather", "f4f0e8"), wp="sword", blade="fff0b0", arc=1),
})
heropix.MON.update(MON)
NEW = [k for k in ("crystal_slime cave_bat kobold gem_spider crystal_ant crystal_golem kobold_chief cyclops sea_slime sea_crab jellyfish fishman sea_snake pirate_skeleton fishman_king dragon_king "
                   "cloud_slime harpy wind_spirit storm_moth sky_wolf storm_imp harpy_queen titan bog_slime leech bog_frog plague_rat swamp_ghoul will_wisp venom_wyrm plague_lord "
                   "shadow_goblin shadow_wolf dark_knight gargoyle shade vampire_bat demon_overlord dark_emperor stone_guard living_armor tower_mage gold_slime star_wisp rune_bat bone_dragon tower_keeper").split()]
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
