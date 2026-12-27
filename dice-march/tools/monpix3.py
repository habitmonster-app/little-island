# 다이스 원정대 1~6구역 정예·보스 다시 그림 (2026-12-27): 7~12구역 보스처럼 날개·망토·갑옷·빛을 더해 크고 멋지게
# 사용: HERO_K=1.06 python3 monpix3.py --game <assets/a> 0 <정예 id...>   /   HERO_K=1.45 ... <보스 id...>
# (고블린왕·거미여왕은 정예지만 1.2) monpix.py 다음에 돌려요: 같은 id 를 이 파일의 모습으로 덮어써요
import heropix, monpix
from heropix import *
from monpix import base, eyes, flame, spider, treant, worm, dragon
sin, cos, pi = math.sin, math.cos, math.pi
# ---------- 몸을 새로 그린 보스 ----------
def queen(c, p):
    """거미여왕: 거미 몸 위에 왕관 쓴 여왕의 상반신 (아라크네). 두 손에 독빛 구슬"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; d = c["dark"]; b = sin(w * 2) * .8 if run else sin(w) * .5; ox = CX - 4 + k * 5; oy = FY - 12 + b; O = Loc(f, (ox, oy), -.12 * k)
    monpix.legs(f, (-19, -9, 8, 17), oy, 1.3, d, w, run, True, 10, 1.6)
    O.ball(-12, -4, 13, 11, s, -.2, bias=.02); O.limb((-2, 0), (5, 0), 6, 5.2, s); f.fur = (s,)
    for (x, y, r) in ((-14, -9, 3.4), (-8, -10, 2.6), (-18, -4, 2.4), (-12, -3, 1.8)): O.ball(x, y, r, r * .8, c["mark"], bias=.3, spec=False)
    for x in (-20, -15, -10, -5): O.poly([(x - 2, -10 + abs(x + 12) * .3), (x - 1, -16 + abs(x + 12) * .3), (x + 2, -10 + abs(x + 12) * .3)], d, 3)
    monpix.legs(f, (-15, -5, 9, 19), oy + 1, 1.22, d, w + .8, run, False, 12, 1.9)
    # 여왕 상반신
    ch = O.P(7, -14 - k * 1.5); ln = .1 + k * .25; Q = Loc(f, ch, ln); T = c["torso"]
    f.limb(O.P(5, -3), ch, 5, 5.4, T, bias=-.05); Q.ball(.6, 1, 5.8, 6.4, T, bias=.12); Q.limb((-4.4, -3.6), (5, -3.2), 1.4, 1.4, "gold", bias=.1); Q.dot(2, -1, "gem", 4); Q.limb((-4, 4), (5, 4.4), 1.1, 1.1, c["mark"], bias=.1)
    bs = Q.P(4.4, -2); bh = Q.P(10 + k * 6, -6 - k * 3); f.limb(bs, bh, 1.9, 1.5, "skin", bias=-.3); f.ball(bh, 1.6, 1.6, "skin", bias=-.3)
    q = Loc(f, Q.P(1.4, -11.6), ln * .5); HEAD["hair"](q, p, dict(c, head="hair")); crown(q, -8, c.get("crownm", "gold"), w=6)
    fs = Q.P(-3.6, -2); fh = Q.P(9 + k * 9, 1 - k * 6); fe = ik(fs, fh, 6.4, 6.4, 1); f.limb(fs, fe, 2.2, 1.9, "skin", bias=.05); f.limb(fe, fh, 1.9, 1.6, "skin", bias=.05)
    f.ball((fh[0] + 2.4, fh[1] - 1.6), 2.8, 2.8, c["orb"], bias=.35); f.glow.append((fh[0] + 2.4, fh[1] - 1.6, 3 + max(0, k) * 3, c["orb"]))
    return f
def treant2(c, p):
    """고대나무정령: 머리 위로 솟은 사슴뿔 가지, 빛나는 눈과 가슴의 씨앗, 가지마다 반딧불"""
    f = treant(c, p); w, k, run = base(p); x = CX - 2 + k * 5; b = abs(sin(w)) * 1.4 if run else sin(w) * .5; O = Loc(f, (x, FY - 8 - b), .1 * k)
    br = c["bark"]
    for sx in (-1, 1):
        a = O.P(sx * 5, -46); m = O.P(sx * 11, -55); e = O.P(sx * 13, -63); f.limb(a, m, 2.4, 1.6, br, bias=.05); f.limb(m, e, 1.6, .7, br, bias=.1); f.limb(m, O.P(sx * 18, -58), 1.2, .5, br, bias=.1); f.limb(O.P(sx * 8, -50), O.P(sx * 4, -60), 1.2, .5, br, bias=.1)
    O.ball(4, -17, 3, 3, "241408", bias=-.6, spec=False); O.ball(4.4, -17, 1.8, 1.8, c["core"], bias=.6, ao=0)
    for i, (a, e) in enumerate(((-17, -40), (16, -48), (-10, -56), (20, -30))): f.glow.append(O.P(a + sin(w + i) * 1.5, e + cos(w * 1.3 + i)) + (1.8, "e8ff8a"))
    return f
def worm2(c, p):
    """모래지렁이 왕: 황금 등껍질 판, 머리 둘레 뿔 왕관, 빛나는 눈"""
    f = worm(c, p); w, k, run = base(p); x = CX - 8; n = 9; q = []
    for i in range(n + 1): t = i / n; q.append((x + sin(t * 2.6 + w * .5) * 3 - 4 * sin(t * 3.1) + t ** 2 * (13 + k * 14), FY - 3 - t * (46 - max(0, k) * 14) + max(0, t - .75) * 18))
    for i in range(1, n - 1):
        a, b = q[i]; r = 11 - i * .35; f.ball((a - r * .62, b), r * .34, 2.2, c["plate"], -.5, bias=.05)
    e = q[-1]; h = Loc(f, (e[0] + 5, e[1] + 1), .25 + k * .25)
    for i, a in enumerate((-2.4, -1.9, -1.4, -.9)): h.poly([(cos(a - .18) * 10.6, sin(a - .18) * 10.6), (cos(a) * (17 + (i % 2) * 3), sin(a) * (17 + (i % 2) * 3)), (cos(a + .18) * 10.6, sin(a + .18) * 10.6)], c["plate"], 4)
    for (a, b) in ((-5, -7), (-8, -3), (-1, -9.6)): f.glow.append(h.P(a, b) + (1.8, "ffb23a"))
    return f
def dragon2(c, p):
    """홍염룡: 황금 뿔 왕관과 등 위 불꽃 갈기, 입가에 늘 불씨"""
    f = dragon(c, p); w, k, run = base(p); x = CX - 2 + k * 2; y = FY - 19 + (sin(w * 2) * .7 if run else sin(w) * .5); hd = (x + 20 + k * 7, y - 22 + max(0, k) * 9 + sin(w) * .8)
    q = Loc(f, hd, .12 + k * .1); crown(q, -7, w=4.6)
    for (a, b) in ((x - 4, y - 9), (x + 3, y - 10), (x + 10, y - 13)): flame(f, a, b, w + a, .55)
    f.glow.append(q.P(15, 4) + (2.2 + max(0, k) * 4, "ffb23a")); return f
def motes(c, p):
    """사람 모양 보스 둘레에 떠도는 빛 조각 (번개 불씨, 얼음 결정, 넋)"""
    f = human(c, p); w = p.get("wave", 0); m, n = c["motes"]
    for i in range(n):
        a = i / n * 2 * pi + w * .5; f.glow.append((CX - 2 + cos(a) * (22 + (i % 2) * 3), FY - 30 + sin(a) * 19 + sin(w * 2 + i) * 1.5, 1.4 + (i % 3) * .5, m))
    return f
B = dict(beast=1); Hm = dict(make=human); Mo = dict(make=motes)
MON.update({
 # ---------- 정예 ----------
 "goblin_king": dict(Hm, head="goblin", skin="a3c23c", band="gold", crown=-8, crownw=6.4, torso="steel", arm="mail", fore="steel", glove="gold", thigh="mail", shin="steel", boot="steel", knee="gold", pad="gold", plate=1, tab="2a5ab8", belt="leather", collar="gold", fur="f0e4c8", cape="2a5ab8", capehem="gold", crouch=2, w=1.05, wp="sword", blade="ffd86a", arc=1),
 "spider_queen": dict(B, make=queen, skin="5a2e6e", dark="3a1e4a", mark="ff6ab0", torso="6a2e80", hair="f0d8ff", fem=1, eyec="ff6ad0", orb="c86aff"),
 "minotaur_lord": dict(Hm, head="bull", skin="7a3e22", torso="2a2230", arm="7a3e22", fore="2a2230", glove="7a3e22", thigh="mail", shin="2a2230", boot="1a1418", knee="gold", pad="gold", plate=1, tab="8a1e1e", belt="gold", collar="gold", fur="4a2a1a", cape="7a1e1e", capehem="gold", armw=1.5, legw=1.35, w=1.2, wp="staff", tip="axe", tipc="ff8a2e", wood="2a1a18", arc=1, heady=-1, holdx=5, fire=1),
 "frost_giant": dict(Hm, head="paladin", helm="8ac8f0", horn=1, plume="e8f4ff", torso="5a94d8", arm="9ac0e8", fore="8ac8f0", glove="9ac0e8", thigh="mail", shin="8ac8f0", boot="3a6ab0", knee="d0f4ff", pad="d0f4ff", plate=1, tab="e8f4ff", belt="gold", fur="ffffff", cape="2a4a90", capehem="ffffff", spike="d0f4ff", armw=1.4, legw=1.25, w=1.16, wings=("ice", "a8e8ff"), wp="staff", tip="spear", tipc="a8f0ff", wood="5a86c8", atk="thrust"),
 "magma_titan": dict(Hm, head="golem", skin="4a3434", torso="4a3434", arm="4a3434", fore="d8542a", glove="ff8a2a", thigh="3a2a2c", shin="4a3434", boot="2a1e22", crack="ffb23a", kilt="3a2428", belt="gold", pad="5a3e3e", spike="ff8a2a", armw=1.7, legw=1.5, w=1.26, wings=("flame", "ff7a2a"), wp=None, atk="throw", orb="ffd24a", fire=1),
 "lich_king": dict(Mo, motes=("6ad8ff", 4), head="skull", crown=-8, crownw=7, torso="4a2e80", arm="4a2e80", fore="5a3a98", glove="e6dfc8", sleeve=1, thigh="mail", shin="mail", boot="2a2240", robe="3e2670", robetrim="gold", front="6ad8ff", robel=19, belt="gold", collar="gold", pad="gold", cape="2a1c50", capehem="6ad8ff", w=1.08, wings=("bat", "2a3a7a"), wp="staff", tip="skull", tipc="6ad8ff", wood="4a3a5a", atk="cast"),
 # ---------- 보스 ----------
 "thunder_king": dict(Mo, motes=("ffe24a", 6), head="hair", style="fire", hair="f8d04a", hair2="fff0a0", crown=-9, crownw=5, band="gold", torso="2a3a7a", arm="mail", fore="gold", glove="gold", thigh="mail", shin="2a3a7a", boot="gold", knee="gold", pad="gold", plate=1, tab="ffe24a", belt="gold", collar="gold", fur="ffffff", cape="1e2a6a", capehem="ffe24a", w=1.12, wings=("feather", "ffe8a0"), wp="sword", blade="8ae8ff", arc=1),
 "elder_treant": dict(B, make=treant2, leaf="3a8a3a", fruit="ffd24a", bark="6a4428", core="aaff5a"),
 "sand_worm": dict(B, make=worm2, skin="c89458", plate="b8843a"),
 "frost_empress": dict(Mo, motes=("8ae8ff", 6), head="hair", hair="e8f4ff", crown=-8, crownw=6.4, crownm="8adcff", fem=1, eyec="5ac8ff", torso="5aa0e0", arm="d8ecff", fore="8ac8f4", glove="skin", sleeve=1, thigh="mail", shin="6a8ab8", boot="6a8ab8", robe="5aa0e0", robetrim="ffffff", front="e8f8ff", robel=19, belt="8adcff", collar="8adcff", fur="ffffff", pad="d0f4ff", cape="2a5ab0", capehem="ffffff", w=1.02, wings=("ice", "8ad8ff"), wp="staff", tip="ice", tipc="6ae0ff", wood="8a9cc0", atk="cast"),
 "inferno_dragon": dict(B, make=dragon2, skin="b8322a", dark="5a1a24", belly="f0b060", wing="7a2430"),
 "archlich": dict(Mo, motes=("c89aff", 5), head="skull", crown=-8, crownw=7, torso="262036", arm="262036", fore="362a50", glove="e6dfc8", sleeve=1, thigh="mail", shin="mail", boot="1a1628", robe="221c34", robetrim="b46aff", front="b46aff", robel=19, belt="gold", collar="gold", pad="gold", cape="1c1630", capehem="b46aff", w=1.1, wings=("bat", "5a3a90"), wp="staff", tip="scythe", tipc="c89aff", wood="4a3a5a", atk="cast"),
})
heropix.MON.update(MON)
NEW = "goblin_king spider_queen minotaur_lord frost_giant magma_titan lich_king thunder_king elder_treant sand_worm frost_empress inferno_dragon archlich".split()
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
