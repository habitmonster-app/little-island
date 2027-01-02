# 다이스 원정대 새 길 7묶음 몬스터 (2027-01-03): 대나무 숲, 벚꽃 강둑, 반딧불 꽃밭
# 사용: HERO_K=.72 python3 monpix11.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45
import heropix, monpix, monpix5, monpix6, monpix7, monpix8, monpix9, monpix10
from heropix import *
from monpix import base, eyes, legs
from monpix5 import mx, chain, leaf, gem, wingf, quad, HD4
from monpix7 import bird
sin, cos, pi = math.sin, math.cos, math.pi
def petal(f, x, y, r, m, a=0):
    f.ball((x, y), r, r * .6, m, a, bias=.3, spec=False, ao=0)
# ================= 대나무 숲 =================
def tanuki(c, p):
    """너구리 닌자: 머리에 나뭇잎, 눈가 검은 띠가 복면처럼. 연기 속에서 나타나 표창을 던져요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 5; j = abs(sin(w * 2)) * 1.6 if run else 0; y = FY - 12 - j
    P = [(x - 5, y + 6), (x - 11, y + 5 + sin(w) * 1.2), (x - 15, y + 2)]; chain(f, P, [2.6, 3.2, 2.4], s, bias=.05); [f.line((P[i][0] - 1, P[i][1] - 2.6), (P[i][0] + .6, P[i][1] + 2.6), c["dark"], 1) for i in (1, 2)]
    for d, b in ((-2, -.3), (2.4, 0)): t = x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 2.2 if run else 0); f.limb((x + d * .6, y + 6), (t, FY - 1.6 - j * .3), 2, 1.5, c["dark"], bias=b); f.ball((t + .8, FY - 1.3 - j * .3), 1.8, 1.2, c["dark"], bias=b)
    f.ball((x, y + 1), 6.4, 7, s, bias=.06); f.ball((x + 2, y + 3), 3.6, 4.4, c["belly"], bias=.15, spec=False)
    f.limb((x - 5, y - 1), (x + 5, y + 1), .9, .9, c["sash"], bias=.1)
    q = Loc(f, (x + 2, y - 6.4), k * .12); q.ball(0, 0, 5, 4.4, s, bias=.12); q.limb((1.6, 1.4), (6, 2.4), 2, 1.6, c["belly"], bias=.15); q.ball(6.4, 2, 1.2, 1, "14100a", ao=0)
    q.limb((-1, -.6), (5, -.2), 1.6, 1.6, c["dark"], bias=-.2, ao=0); q.dot(3.2, -.6, "ffffff", 5); q.dot(3.6, -.6, "14100a", 0)
    for d in (-3.4, .6): q.ball(d, -4, 1.6, 1.4, c["dark"], bias=.1)
    leaf(f, *q.P(-1, -5.6), 2.4, c["leaf"], -.5)
    sw = max(0, k); hh = (x + 5 + sw * 5, y - 1 - sw * 2); f.limb((x + 2, y - 1), hh, 1.5, 1.3, c["dark"])
    st = (hh[0] + 2 + sw * 8, hh[1] - 1); [f.limb(st, (st[0] + cos(a + w) * 2.2, st[1] + sin(a + w) * 2.2), .6, .3, "steel", ao=0) for a in (0, pi / 2, pi, 3 * pi / 2)]
    if k < -.1 or (not run and sin(w) > .6): [f.ball((x + d, FY - 3 - abs(d) * .2), 2.4, 1.6, "e8e4f0", bias=.3, ao=0, spec=False) for d in (-7, -3, 4)]
    return f
def shoot(c, p):
    """죽순 정령: 껍질 잎을 겹쳐 입은 죽순. 뾰족한 머리로 땅을 뚫고 나와 찔러요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; j = abs(sin(w * 2)) * 1.6 if run else 0; y = FY - 8 - j; s = c["skin"]
    for d, b in ((-2, -.3), (2, 0)): f.ball((x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 1.4 if run else 0), FY - 1.2 - j * .3), 1.6, 1.2, c["root"], bias=b)
    O = Loc(f, (x, y), k * .3)
    for i in range(4): t = i / 3; O.poly([(-6 + t * 2.6, 6 - i * 4.4), (0, -4 - i * 4.4), (6 - t * 2.6, 6 - i * 4.4), (0, 8 - i * 4.4)], c["sheath"] if i % 2 == 0 else c["sheath2"], 3 - (i % 2))
    O.poly([(-2, -12), (0, -19), (2, -12)], c["tip"], 4)
    O.ball(0, 0, 4, 3, c["face"], bias=.2, ao=0, spec=False); eyes(f, *O.P(0, -.6), gap=3.4, r=1, h=1.5); O.dot(-2.6, 1.6, "f0a090", 3); O.dot(2.6, 1.6, "f0a090", 3)
    return f
def redpanda(c, p):
    """레서판다: 줄무늬 큰 꼬리, 하얀 볼. 두 발로 벌떡 서서 양팔을 번쩍 들어 놀래켜요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; up = max(0, k); x = CX + k * 5; y = FY - 8 - up * 5 - (abs(sin(w * 2)) * 1 if run else 0)
    P = [(x - 6, y + 1 + up * 3), (x - 12, y - 1 + up * 4 + sin(w) * 1.2), (x - 17, y - 4 + up * 4 + sin(w + 1) * 1.6)]
    for i in range(2): f.limb(P[i], P[i + 1], [3, 3.4][i], [3.4, 2.6][i], s, bias=.06)
    for i, t in enumerate((.3, .6, .9)): a = mx(P[0], P[2], t); f.line((a[0] - 1, a[1] - 3), (a[0] + 1, a[1] + 3), c["ring"], 2, (s,))
    if up < .3:
        for d, ph, bk in ((-4, w + pi, 1), (3, w, 1), (-5, w, 0), (2, w + pi, 0)): t = (x + d + (cos(ph * 2) * 1.6 if run else 0), FY - 1); f.limb((x + d * .8, y + 2), t, 1.6, 1.3, c["dark"], bias=-.4 * bk)
        f.limb((x - 6, y), (x + 4, y - 1), 4, 3.6, s, bias=.06)
    else:
        for d, bk in ((-2, 1), (1.6, 0)): f.limb((x + d * .6, y + 6), (x + d, FY - 1), 1.8, 1.4, c["dark"], bias=-.4 * bk)
        f.limb((x - 1, y + 6), (x + 1, y - 3), 4, 3.4, s, bias=.06); [f.limb((x + 1, y - 2), (x + d, y - 9), 1.2, 1, c["dark"], bias=.1) for d in (-3, 5)]
    hd = (x + 6 - up * 4, y - 4 - up * 5); q = Loc(f, hd, 0); q.ball(0, 0, 4.6, 4, s, bias=.12); q.ball(2, 1.6, 2.8, 2, c["cheek"], bias=.2, ao=0)
    for d in (-3.2, 1.6): q.poly([(d - 1.6, -2.6), (d, -6.4), (d + 1.8, -2.6)], s, 3); q.dot(d + .1, -3.6, c["cheek"], 5)
    q.ball(1, -1.2, 1.4, 1, c["cheek"], bias=.3, ao=0); q.dot(1.4, -.4, "14100a", 0, 2); q.dot(1, -1, "ffffff", 5, 1); q.dot(4.4, 1.2, "14100a", 0)
    leaf(f, *q.P(-3, 3), 2, c["leaf"], .6)
    return f
def chochin(c, p):
    """종이등 요괴: 둥실 떠다니는 종이 등불. 큰 외눈이 꿈뻑, 혀를 날름. 불씨를 훅 뱉어요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; y = FY - 22 + sin(w) * 2.4; sw = sin(w * .8) * .12 + k * .15; O = Loc(f, (x, y), sw); s = c["skin"]
    O.limb((0, -9.4), (0, -12), .6, .6, "3a2a2a", ao=0); O.limb((-4, -8.4), (4, -8.4), 1.2, 1.2, "3a2a2a", bias=.1); O.limb((-4, 8.4), (4, 8.4), 1.2, 1.2, "3a2a2a", bias=.1)
    O.ball(0, 0, 7, 8.6, s, bias=.2); [O.line((-6.6 + abs(i - 3) * .6, -5.6 + i * 2.6), (6.6 - abs(i - 3) * .6, -5.6 + i * 2.6), c["rib"], 4, (s,)) for i in range(5)]
    bl = abs(sin(w * .6)) > .96
    if bl: O.line((-1.4, -1), (2.6, -1), "2a1a14", 1)
    else: O.ball(.6, -1, 2.6, 2.6, "ffffff", bias=.3, ao=0); O.ball(1.2, -.8, 1.3, 1.4, "14100a", bias=-.6, ao=0, spec=False); O.dot(.4, -2, "ffffff", 5, 1)
    O.poly([(-1, 3), (4, 3), (3, 5)], "8a1a2a", 1); O.limb((2, 4), (3 + sin(w * 2) * .6, 8 + max(0, k) * 2), .9, .7, c["tongue"], bias=.2, ao=0)
    f.glow.append(O.P(0, 1) + (1.4 + max(0, k) * 1.4, c["light"]))
    if k > .3: [f.ball((x + 9 + i * 3, y + 3 - i), 1.4 - i * .3, 1.4 - i * .3, c["light"], bias=.6, ao=0) for i in range(3)]
    return f
def hd_panda(q, p, c):
    s = c.get("fur", "f4f4f0"); d = c.get("dark", "2a2a30")
    for x in (-4, 2.4): q.ball(x, -5.4, 2.2, 2, d, bias=.1)
    q.limb((-1, 4), (-1, 8), 2.6, 2.8, s, bias=-.2); q.ball(.4, .6, 6.8, 6.4, s, bias=.12); q.ball(5.6, 3.4, 2.6, 2, s, bias=.3, ao=0); q.dot(7.4, 2.4, d, 0, 2)
    q.ball(3.2, 0, 2, 2.4, d, .4, bias=.1, ao=0); q.dot(3.4, -.2, "ffffff", 5); q.dot(3.8, 0, "14100a", 0); q.line((4.6, 5), (7, 4.6), d, 1)
    q.limb((-6.6, -2.6), (6.4, -2.4), 1.2, 1.2, c.get("band", "c8322e"), bias=.1); q.limb((-6.4, -2.6), (-10 + sin(p.get("wave", 0)), 1), .9, .5, c.get("band", "c8322e"))
def hd_kasa(q, p, c):
    face(q, bias=-.3, eyec=c.get("eyec", "5a7aa8")); hr = c.get("hair", "2a2a3a"); w = sin(p.get("wave", 0))
    q.ball(-1, -1, 6, 4.6, hr, top=-.6, bias=.1); q.limb((-5, -1), (-11 + w * 1.4, 3), 1.6, .6, hr, bias=.1)
    h = c.get("hat", "d8b86a"); q.poly([(-13, 0), (0, -8), (13, .6), (9, 1.4), (0, -1.6), (-9, 1.2)], h, np.where(X < q.o[0] - 1, 4, np.where(X < q.o[0] + 5, 3, 2)))
    for a in (-8, -4, 0, 4, 8): q.line((a * .9, -7 + abs(a) * .8), (a * 1.25, .4), h, 1)
    q.limb((0, 4.8), (7, 5.2), 1.6, 1.4, c.get("scarfc", "8adcff"), bias=.1)
def wp_katana(q, c, p):
    m = c.get("blade", "e8eef8"); q.poly([(3, -1), (14, -1.5), (20, -.4), (21, .6), (3, 1)], m, 4); q.line((5, -.4), (18, -.8), m, 5, (m,)); q.limb((-4, 0), (2, 0), .9, .9, c.get("grip", "2a2a44")); q.ball(2.6, 0, 1.6, 2, "gold", bias=.2)
heropix.HEAD.update(panda=hd_panda, kasa=hd_kasa); HEAD.update(heropix.HEAD); heropix.WP["katana"] = wp_katana; WP["katana"] = wp_katana
def swordsman(c, p):
    """바람 검객(보스): 삿갓과 긴 목도리, 바람이 도는 칼. 주변에 대나무 잎이 흩날려요"""
    g = human(c, p); r = Fig(); w = p.get("wave", 0); k = p.get("pounce", 0)
    for i in range(6): a = (w * .35 + i / 6) % 1; leaf(r, CX - 26 + i * 10 + a * 8, FY - 46 + a * 36 + sin(i * 2 + w) * 4, 1.6, c["leafc"], a * 5 + i)
    if k > .2: [r.line((CX + 6 + i * 4, FY - 44 + i * 3), (CX + 26 + i * 3, FY - 30 + i * 5), c["wind"], 5 - (i % 2)) for i in range(3)]
    m = r.a & ~g.a; g.a |= m; g.mat[m] = r.mat[m]; g.lv[m] = r.lv[m]; g.glow = r.glow + g.glow
    return g
# ================= 벚꽃 강둑 =================
def crane(c, p):
    """종이학: 접은 종이 날개가 사각사각. 날아와 뾰족한 부리로 콕"""
    f = Fig(); w, k, run = base(p); x = CX + k * 9; y = FY - 26 + sin(w) * 2 + max(0, k) * 8; fl = sin(w * 1.6) * 5; s = c["skin"]
    f.poly([(x - 2, y), (x - 6, y - 10 - fl), (x + 4, y - 2)], c["paper2"], 2)
    f.poly([(x - 9, y - 1), (x - 4, y + 3), (x + 5, y + 3), (x + 8, y)], s, 3); f.poly([(x - 9, y - 1), (x - 16, y - 7), (x - 6, y + 1)], s, 2)
    f.poly([(x + 5, y + 1), (x + 10, y - 8), (x + 8, y)], s, 3); f.poly([(x + 10, y - 8), (x + 14, y - 6 + max(0, k) * 3), (x + 10.4, y - 7)], s, 4)
    f.poly([(x - 3, y + 1), (x + 2, y - 12 + fl * 1.2), (x + 6, y + 1)], s, np.where(X < x + 1, 4, 3)); f.line((x - 2, y + 1), (x + 2, y - 12 + fl * 1.2), c["fold"], 2)
    f.dot(x + 10, y - 6.4, c["eye"], 1); f.dot(x + 1, y - 2, c["mark"], 5, 2)
    return f
def petalsprite(c, p):
    """꽃잎 정령: 꽃잎이 소용돌이처럼 모인 작은 몸. 꽃잎 폭풍을 날려요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; y = FY - 20 + sin(w) * 2.4
    for i in range(10): a = w * .9 + i * .63; r = 4.6 + (i % 3) * 1.6; petal(f, x + cos(a) * r, y + sin(a) * r * .8, 2.4, c["pet"] if i % 2 else c["pet2"], a + 1.2)
    f.ball((x, y), 4.2, 4, c["core"], bias=.3); eyes(f, x + .6, y - .4, m="6a2a4a", gap=3, r=.8, h=1.2); f.dot(x - .8, y + 1.6, "f08aa8", 3); f.dot(x + 3.6, y + 1.6, "f08aa8", 3)
    for i in range(4): a = (w * .5 + i / 4) % 1; petal(f, x - 8 - a * 14, y + 6 - a * 4 + sin(a * 6 + i) * 3, 1.3, c["pet"], a * 6)
    if k > .3: [petal(f, x + 8 + i * 3.6, y - 2 + sin(i * 2) * 3, 1.6, c["pet2"], i) for i in range(4)]
    f.glow.append((x, y, .9, c["pet"])); return f
def kasa(c, p):
    """우산 요괴: 외발로 깡충, 큰 외눈과 혀. 빙글 돌며 부딪쳐요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; j = abs(sin(w * 1.4)) * 4 if run else 0; y = FY - 14 - j; sp = max(0, k) * 2.6 + (w * .3 if not run else 0); s = c["skin"]
    f.limb((x, y + 2), (x, FY - 2.4 - j * .3), .8, .8, "8a6a4a", ao=0); f.ball((x + 1, FY - 1.6 - j * .3), 2.2, 1.4, c["foot"], bias=.1)
    f.ball((x, y), 11, 8.6, s, clip=Y < y + 1.6, bias=.08)
    for i in range(5): a = pi * (1.08 + i * .21) + sin(sp) * .2; f.line((x, y - 8), (x + cos(a) * 11, y + 1.4 + sin(a) * 0), c["rib"], 2, (s,))
    f.limb((x - 11, y + 1.6), (x + 11, y + 1.6), .8, .8, c["rib"], bias=.1); f.limb((x, y - 8.6), (x, y - 11), .6, .6, "8a6a4a", ao=0)
    f.ball((x + 2, y - 3), 2.8, 2.8, "ffffff", bias=.3, ao=0); f.ball((x + 2.8, y - 2.6), 1.4, 1.5, "14100a", bias=-.6, ao=0, spec=False); f.dot(x + 1.6, y - 4, "ffffff", 5, 1)
    f.limb((x + 4, y + 1.6), (x + 6 + sin(w * 2) * .6, y + 6 + max(0, k) * 2), 1, .8, c["tongue"], bias=.2, ao=0)
    for a in (-6, 6): petal(f, x + a, y - 5 + abs(a) * .3, 1.4, c["pet"], a)
    return f
def rabbit(c, p):
    """북치는 토끼: 작은 북을 메고 둥둥. 북소리가 꽃잎을 흩날려요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 5; j = abs(sin(w * 2)) * 2.4 if run else 0; y = FY - 12 - j
    for d, b in ((-2, -.3), (2.4, 0)): t = x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 2 if run else 0); f.ball((t + 1.2, FY - 1.4 - j * .3), 2.6, 1.4, s, bias=b)
    f.ball((x - 5, y + 5), 2, 2, "ffffff", bias=.3)
    f.ball((x, y + 2), 5.4, 6.6, s, bias=.06); f.ball((x + 1.6, y + 3), 3, 4.4, c["belly"], bias=.15, spec=False)
    f.limb((x - 4, y - 2), (x + 4, y + 5), .7, .7, c["strap"], ao=0)
    dr = (x + 5, y + 4); f.ball(dr, 3.4, 3, c["drum"], bias=.15); f.ball((dr[0] + 1.6, dr[1]), 1.6, 2.8, c["skin2"], bias=.3, ao=0); f.line((dr[0] - 3, dr[1] - 1.6), (dr[0] + 2, dr[1] - 2.6), "gold", 4)
    hit = abs(sin(w * 2)) if not run else abs(sin(w * 4)); st = (dr[0] + 3 + hit * 2, dr[1] - 3 - hit * 3); f.limb((x + 2, y), (st[0] - 1, st[1] + 1), 1, .9, s, ao=0); f.limb(st, (st[0] + 1.6, st[1] - 3), .4, .4, "8a6a4a", ao=0); f.ball((st[0] + 1.8, st[1] - 3.4), .8, .8, "c8322e", ao=0)
    q = Loc(f, (x + 1.6, y - 6.4), k * .1); q.ball(0, 0, 4.6, 4.2, s, bias=.12)
    for d, an in ((-2.6, -.3), (.6, .15)): o = Loc(f, q.P(d, -3), an + sin(w + d) * .08); o.ball(0, -5, 1.6, 5, s, bias=.1); o.ball(.3, -5, .8, 3.6, c["ear"], bias=.2, ao=0)
    q.dot(2, -.4, "14100a", 0, 2); q.dot(1.6, -1, "ffffff", 5, 1); q.dot(1.4, 1.6, "f0a0b0", 3); q.dot(4.4, .8, "e88a9a", 4)
    if k > .3: [petal(f, x + 10 + i * 3, y - 6 - i * 2.4, 1.3, c["pet"], i) for i in range(3)]
    return f
def blossom(c, p):
    """벚꽃 정령(보스): 꽃잎 구름 같은 큰 몸, 머리에 벚나무 가지 왕관, 잔잔한 미소. 꽃잎 폭풍을 일으켜요"""
    f = Fig(); w, k, run = base(p); x = CX - 2 + k * 4; y = FY - 24 + sin(w) * 2; s = c["skin"]; G = 1 + max(0, -k) * .06
    for i in range(14): a = i / 14 * 2 * pi; f.ball((x + cos(a) * 12 * G, y + sin(a) * 11 * G), 4.6, 4.2, s if i % 3 else c["skin2"], bias=.12 - sin(a) * .1)
    f.ball((x, y), 13 * G, 12 * G, s, bias=.06); f.ball((x + 3, y + 3), 8, 6, c["skin2"], bias=.15, spec=False)
    for sx, L in ((-5, 14), (2, 16), (7, 11)):
        P = [(x + sx, y - 11), (x + sx * 1.4 + 1, y - 11 - L * .5), (x + sx * 1.9 + 3 + sin(w + sx) * .6, y - 11 - L)]; chain(f, P, [1.3, 1, .6], c["branch"], bias=.1, ao=0)
        for t in (.55, 1): e = mx(P[0], P[2], t); [f.ball((e[0] + cos(a) * 2, e[1] + sin(a) * 1.6), 1.4, 1.2, c["flower"], bias=.35, ao=0) for a in (0, 2.1, 4.2)]; f.dot(*e, "ffe0a0", 5)
    for d in (2, 7): f.limb((x + d, y - 2), (x + d + 2.4, y - 2), .6, .6, "4a2a3a", bias=-.5, ao=0)
    f.limb((x + 3, y + 3), (x + 6.6, y + 3.6), .5, .5, "4a2a3a", bias=-.5, ao=0); f.dot(x, y + 1, "f08aa8", 3); f.dot(x + 10, y + 1, "f08aa8", 3)
    for i in range(8): a = (w * .3 + i / 8) % 1; ang = i * .8 + w * .3; petal(f, x + cos(ang) * (18 + a * 6), y + sin(ang) * (15 + a * 5), 1.5, c["flower"] if i % 2 else "ffffff", ang)
    if k > .3: [petal(f, x + 16 + i * 4, y - 6 + i * 3 + sin(i) * 2, 2, c["flower"], i) for i in range(4)]
    f.glow.append((x + 4, y - 24, 1.2, c["flower"])); return f
# ================= 반딧불 꽃밭 =================
def bee(c, p):
    """꽃벌: 복슬복슬 동그란 몸, 다리에 꽃가루 주머니. 붕붕 날아와 침으로 콕"""
    f = Fig(); w, k, run = base(p); x = CX + k * 9; y = FY - 22 + sin(w * 1.3) * 2 + max(0, k) * 6; fl = sin(w * 5)
    for d, a in ((0, .6), (2, .1)): f.ball((x - 1 + d, y - 6 - fl * 1.4), 4.4, 2.4, c["wing"], -.9 + a - fl * .3, bias=.5, spec=False, ao=0)
    f.ball((x - 4, y + 1), 5, 4.4, c["skin"], bias=.08); [f.line((x - 6 + i * 2.6, y - 3), (x - 5 + i * 2.6, y + 5), c["stripe"], 2, (c["skin"],)) for i in range(3)]
    f.poly([(x - 9, y + 1), (x - 12 - max(0, k) * 2, y + 2), (x - 9, y + 3)], "2a2a30", 1)
    f.ball((x + 3, y - 1), 3.6, 3.4, c["stripe"], bias=.1); f.dot(x + 4.6, y - 1.6, "ffffff", 5, 1); f.dot(x + 5, y - 1.2, "14100a", 0)
    for d in (-1, 1): f.limb((x + 3, y - 4), (x + 5 + d, y - 8), .3, .3, "2a2a30", ao=0); f.dot(x + 5 + d, y - 8.4, "2a2a30", 1)
    f.ball((x - 2, y + 6), 1.6, 1.4, c["pollen"], bias=.3, ao=0); f.ball((x + 1, y + 5.6), 1.4, 1.2, c["pollen"], bias=.3, ao=0)
    return f
def ladybug(c, p):
    """무당벌레: 빨간 등딱지가 열리며 날개가 파닥. 점 무늬가 반짝여요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 8; fly = run or k > 0; y = FY - (16 + sin(w) * 2 if fly else 6)
    op = .8 if fly else 0; fl = sin(w * 5)
    if op: [f.ball((x - 3 + d, y - 5 - fl), 5, 1.8, c["wing"], -1 + d * .2 - fl * .3, bias=.5, spec=False, ao=0) for d in (0, 2)]
    if not fly: legs(f, (-3, 0, 3), y + 3, 1.35, "2a2230", w, False, True, 2, .8)
    f.ball((x + 4, y), 2.6, 2.4, "2a2a30", bias=.1); f.dot(x + 5, y - .6, "ffffff", 5, 1)
    f.ball((x - 3 - op * 2, y - 1 - op), 5.4, 4.4, c["shell"], -.2 - op * .5, clip=Y < y + 2, bias=.1); f.ball((x + 1 + op, y - 1 - op * .4), 4.6, 4.2, c["shell"], .1 + op * .4, clip=Y < y + 2, bias=.12)
    for (a, b) in ((-4, -2), (-1, -3.4), (2, -2), (-2, 0)): f.dot(x + a, y + b, "1a1418", 0, 2)
    if not fly: legs(f, (-2, 1, 4), y + 3, 1.35, "2a2230", w + .8, False, False, 2, .8)
    else: [f.limb((x + d, y + 2.6), (x + d + .6, y + 4), .4, .3, "2a2230", ao=0) for d in (-2, 1, 3)]
    return f
def tulip(c, p):
    """튤립 정령: 꽃봉오리 머리, 잎 팔. 꽃잎을 활짝 열고 꿀빛을 쏴요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 5; j = abs(sin(w * 2)) * 1.4 if run else 0; y = FY - 14 - j; op = max(0, k)
    for d, b in ((-2, -.3), (2, 0)): f.limb((x + d * .3, y + 7), (x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 2 if run else 0), FY - 1 - j * .3), .8, .6, c["stem"], bias=b, ao=0)
    f.limb((x, y + 8), (x, y - 1), 1.3, 1.1, c["stem"], bias=.1)
    for d, an in ((-1, -.7 - sin(w) * .2), (1, .7 + sin(w) * .2)): o = Loc(f, (x + d, y + 4), an - d * op * .4); o.ball(d * 4, -2, 4.4, 1.8, c["leafc"], d * .3, bias=.15)
    for i, d in enumerate((-1, 1, 0)): o = Loc(f, (x, y - 3), d * (.25 + op * .5)); o.ball(d * 2, -3, 3, 5, c["pet"] if i < 2 else c["pet2"], bias=.12 + i * .05)
    f.ball((x + .4, y - 3), 3.2, 2.8, c["face"], bias=.2, ao=0); eyes(f, x + .8, y - 3.4, m="4a2a2a", gap=2.6, r=.7, h=1.1)
    if op > .3: f.glow.append((x + .4, y - 7, 1.2 + op, c["nectar"]))
    return f
def dandelion(c, p):
    """민들레 솜털: 솜털 공에 작은 얼굴. 바람 타고 둥실, 솜털 씨앗을 날려 보내요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; y = FY - 20 + sin(w * .8) * 3
    f.limb((x, y + 3), (x - 1 + sin(w) * .6, y + 10), .4, .3, c["stem"], ao=0)
    for i in range(18): a = i / 18 * 2 * pi + w * .05; e = (x + cos(a) * 7, y + sin(a) * 7); f.line((x + cos(a) * 2, y + sin(a) * 2), e, c["fluff"], 4, (c["fluff"],)); f.dot(*e, "ffffff", 5)
    f.ball((x, y), 3, 3, c["core"], bias=.3); eyes(f, x + .4, y - .3, m="6a5a3a", gap=2.4, r=.6, h=1)
    for i in range(3): a = ((w * .4 + i / 3) % 1) + max(0, k) * .6; sx = x + 6 + a * 18; sy = y - 2 - a * 8 + sin(a * 8 + i) * 2; f.line((sx, sy), (sx - 1, sy + 2.4), c["stem"], 3); f.dot(sx, sy - .4, "ffffff", 5)
    f.glow.append((x, y, .7, "fff8d8")); return f
def hd_keeper(q, p, c):
    face(q, bias=-.3, eyec=c.get("eyec", "5a3a2a")); h = c.get("hat", "e8dcb0")
    q.ball(-.4, -2.4, 6, 4.4, h, top=-.6, bias=.15); q.limb((-10, -1.6), (10, -1.4), 1.2, 1, h, bias=.2)
    q.poly([(-9.6, -1), (-6.6, -1), (-6, 8), (-9, 7)], c.get("veil", "e8e4d8"), 2); q.limb((-9.6, -.6), (9.6, -.4), .5, .5, c.get("veil", "e8e4d8"), ao=0)
def hd_kabuto(q, p, c):
    face(q, bias=-.3, eyec=c.get("eyec", "5a3a2a")); h = c.get("helmc", "f0c8d8")
    q.ball(-.6, -2.4, 6.8, 5, h, top=-.6, bias=.15); q.poly([(-7, -1), (-10, 6), (-3, 7), (-2, 0)], c.get("guard", "c87a98"), np.where(np.floor(Y) % 2 == 0, 3, 2))
    q.limb((-6.8, -1.4), (6.6, -1.2), 1, 1, "gold", bias=.2)
    for sx in (-1, 1): q.limb((1, -7), (1 + sx * 5, -12), .9, .4, "gold", bias=.3, ao=0)
    q.ball(1, -7, 1.4, 1.2, c.get("gem", "f8a8c8"), bias=.4, ao=0)
def wp_smoker(q, c, p):
    m = c.get("tin", "steel"); q.limb((-2, 0), (4, 0), 1, 1, "8a6a4a"); q.ball(7, 0, 3, 3.6, m, bias=.15); q.limb((7, -3.6), (9.6, -6), .9, .6, m)
    w = p.get("wave", 0); [q.f.ball(q.P(10 + i * 2.4, -7 - i * 2.2 + sin(w + i) * .8), 1.6 + i * .4, 1.4 + i * .4, "e8e4f0", bias=.3, spec=False, ao=0) for i in range(3)]
heropix.HEAD.update(keeper=hd_keeper, kabuto=hd_kabuto); HEAD.update(heropix.HEAD); heropix.WP["smoker"] = wp_smoker; WP["smoker"] = wp_smoker
def queen(c, p):
    """꽃의 여왕(보스): 꽃잎 드레스, 큰 꽃 왕관, 등 뒤에 활짝 핀 큰 꽃과 반딧불"""
    g = human(c, p); r = Fig(); w = p.get("wave", 0); cx, cy = CX - 8, FY - 34
    for i in range(8): a = i / 8 * 2 * pi + w * .05; r.ball((cx + cos(a) * 10, cy + sin(a) * 10), 7, 4, c["pet"] if i % 2 else c["pet2"], a, bias=.15)
    r.ball((cx, cy), 5, 5, c["core"], bias=.3)
    for i in range(5): a = (w * .3 + i / 5) % 1; r.glow.append((cx - 14 + i * 9 + sin(i * 3 + w) * 3, cy - 12 + a * 30, .9, "e8ff8a"))
    m = r.a & ~g.a; g.a |= m; g.mat[m] = r.mat[m]; g.lv[m] = r.lv[m]; g.glow = r.glow + g.glow
    return g
def hd_queen(q, p, c):
    heropix.HEAD["hair"](q, p, dict(c, style="long"))
    for i in range(5): a = -pi / 2 + (i - 2) * .42; e = (cos(a) * 7 - .6, sin(a) * 7 - 2); [q.ball(e[0] + cos(b) * 1.6, e[1] + sin(b) * 1.4, 1.3, 1.1, c["pet"] if i % 2 else c["pet2"], bias=.3, ao=0) for b in (0, 2.1, 4.2)]; q.dot(*e, "ffe08a", 5)
heropix.HEAD.update(queen=hd_queen); HEAD.update(heropix.HEAD)
B = dict(beast=1); Hm = dict(make=human)
MON.update({
 # ---------- 대나무 숲 ----------
 "tanuki_ninja": dict(B, make=tanuki, skin="a8845a", belly="e8d8b8", dark="3a2a24", sash="3a5a8a", leaf="6ab84a"),
 "bamboo_shoot": dict(B, make=shoot, skin="a8884a", sheath="a8884a", sheath2="c8a860", tip="8ac85a", face="f0e0b8", root="8a6a4a"),
 "red_panda": dict(B, make=redpanda, skin="c8582a", ring="8a3a1a", dark="3a2220", cheek="f8f0e8", leaf="6ab84a"),
 "chochin": dict(B, make=chochin, skin="f0d8a0", rib="c8a870", tongue="e85a6a", light="ffd27a"),
 "panda_warrior": dict(Hm, head="panda", fur="f4f4f0", dark="2a2a30", band="c8322e", torso="2a2a30", arm="2a2a30", fore="f4f4f0", glove="2a2a30", sleeve=1, thigh="2a2a30", shin="2a2a30", boot="2a2a30", robe="3a6a4a", robetrim="gold", front="c8322e", belt="gold", w=1.12, wp="staff", tip="axe", tipc="steel", wood="8ab85a", atk="slash"),
 "wind_swordsman": dict(Hm, make=swordsman, head="kasa", hat="d8b86a", hair="2a2a3a", scarfc="8adcff", eyec="5a9ad8", torso="3a4a6a", arm="3a4a6a", fore="e8e4d8", glove="leather", sleeve=1, thigh="3a4a6a", shin="e8e4d8", boot="leather", robe="3a4a6a", robetrim="8adcff", front="e8e4d8", belt="8adcff", cape="8adcff", capehem="e8f8ff", capel=30, w=1.05, wp="katana", blade="e8f8ff", arc=1, leafc="8ac85a", wind="c8f0ff"),
 # ---------- 벚꽃 강둑 ----------
 "paper_crane": dict(B, make=crane, skin="f8f4f0", paper2="e8d8d8", fold="c8b8c0", eye="2a2a30", mark="e03a4a"),
 "petal_sprite": dict(B, make=petalsprite, pet="f8b8d0", pet2="fff0f4", core="fff8f8"),
 "kasa_obake": dict(B, make=kasa, skin="c84a5a", rib="8a2a3a", foot="f0d8c0", tongue="f08a9a", pet="f8b8d0"),
 "drum_rabbit": dict(B, make=rabbit, skin="f4f0ec", belly="ffffff", ear="f8c0d0", strap="c8322e", drum="c8322e", skin2="f8ecd8", pet="f8b8d0"),
 "sakura_knight": dict(Hm, head="kabuto", helmc="f0c8d8", guard="c87a98", gem="f8a8c8", torso="f0c8d8", arm="mail", fore="f0c8d8", glove="gold", thigh="mail", shin="f0c8d8", boot="gold", knee="gold", pad="gold", plate=1, belt="gold", collar="gold", cape="f8e0ea", capehem="f8b8d0", capel=26, w=1.0, wp="katana", blade="fff0f4", grip="c87a98", arc=1),
 "blossom_spirit": dict(B, make=blossom, skin="f8d0dc", skin2="fff0f4", branch="6a4a3a", flower="f8a8c8"),
 # ---------- 반딧불 꽃밭 ----------
 "flower_bee": dict(B, make=bee, skin="f8c83a", stripe="3a2a24", wing="e8f8ff", pollen="f8a83a"),
 "ladybug": dict(B, make=ladybug, shell="e0302a", wing="e8e8f4"),
 "tulip_sprite": dict(B, make=tulip, stem="5aa84a", leafc="6ac05a", pet="f06a8a", pet2="f8a0b8", face="fff0d8", nectar="fff0a0"),
 "dandelion_puff": dict(B, make=dandelion, stem="8ab85a", fluff="f4f4f0", core="f8d84a"),
 "beekeeper": dict(Hm, head="keeper", hat="e8dcb0", veil="d8d4c8", torso="f4f0e0", arm="f4f0e0", fore="f4f0e0", glove="e8c86a", sleeve=1, thigh="f4f0e0", shin="f4f0e0", boot="leather", belt="leather", pouch="f8c83a", w=1.0, wp="smoker", tin="steel", arc=0),
 "flower_queen": dict(Hm, make=queen, head="queen", hair="f8e0a0", fem=1, eyec="8ac85a", pet="f8a8c8", pet2="fff0a0", core="ffe08a", torso="f8a8c8", arm="skin", fore="gold", glove="skin", thigh="f8a8c8", shin="gold", boot="gold", robe="f8c8d8", robetrim="8ac85a", front="fff0a0", belt="gold", collar="gold", w=.92, wp="staff", tip="flower", tipc="f8a8c8", wood="6a9a4a", atk="cast"),
})
heropix.MON.update(MON)
NEW = "tanuki_ninja bamboo_shoot red_panda chochin panda_warrior wind_swordsman paper_crane petal_sprite kasa_obake drum_rabbit sakura_knight blossom_spirit flower_bee ladybug tulip_sprite dandelion_puff beekeeper flower_queen".split()
ELITE = ["panda_warrior", "sakura_knight", "beekeeper"]; BOSS = ["wind_swordsman", "blossom_spirit", "flower_queen"]
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
