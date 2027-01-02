# 다이스 원정대 새 길 5묶음 몬스터 (2027-01-03): 잊힌 지하 도시, 깊은 광산
# 사용: HERO_K=.72 python3 monpix9.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45
import heropix, monpix, monpix5, monpix6, monpix7, monpix8
from heropix import *
from monpix import base, eyes, legs
from monpix5 import mx, chain, leaf, gem, wingf, quad, HD4
from monpix7 import bird
sin, cos, pi = math.sin, math.cos, math.pi
# ================= 잊힌 지하 도시 =================
def keeper(c, p):
    """등불지기: 두건 속은 어둠, 눈만 반짝. 자기보다 큰 등불을 들고 종종걸음"""
    f = Fig(); w, k, run = base(p); m = c["cloak"]; x = CX + k * 5; j = abs(sin(w * 2)) * 1.2 if run else 0; y = FY - 10 - j
    for d, b in ((-2, -.3), (2, 0)): t = x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 1.6 if run else 0); f.ball((t + .6, FY - 1.4 - j * .3), 1.8, 1.4, c["boot"], bias=b)
    f.poly([(x - 6, y + 8), (x - 4, y - 4), (x + 4, y - 4), (x + 6, y + 8), (x + 3, y + 7), (x, y + 8.6), (x - 3, y + 7)], m, np.where(X < x - 1, 3, 2))
    f.ball((x, y - 6), 6, 5.6, m, bias=.12); f.poly([(x - 4, y - 9), (x - 9 + sin(w) * .6, y - 15), (x - 2, y - 10)], m, 3)
    f.ball((x + 1.6, y - 5.4), 3.8, 3.6, "0c0a14", bias=-.6, spec=False, ao=0); f.dot(x + 1, y - 5.4, c["eye"], 5, 1); f.dot(x + 3.6, y - 5.4, c["eye"], 5, 1); f.glow.append((x + 2.3, y - 5.4, .7, c["eye"]))
    f.limb((x - 6, y - 1), (x + 6, y - 1.4), .8, .8, c["trim"], bias=.2)
    sw = max(0, k); hh = (x + 6 + sw * 3, y - 1 - sw * 5); f.limb((x + 2, y - 2), hh, 1.3, 1.1, m)
    lt = (hh[0] + 2 + sw * 2, hh[1] + 1); pole = [(hh[0] - 2, hh[1] + 6), (hh[0] + 2, hh[1] - 8)]; f.limb(*pole, .6, .6, "6a4a34", ao=0)
    la = (pole[1][0] + 2, pole[1][1]); f.limb(pole[1], la, .5, .5, "6a4a34", ao=0); L = (la[0] + .4, la[1] + 4 + sin(w * 1.5) * .6)
    f.limb(la, (L[0], L[1] - 3), .3, .3, "3a2a1a", ao=0); f.poly([(L[0] - 2.6, L[1] - 3), (L[0] + 2.6, L[1] - 3), (L[0] + 2.2, L[1] + 3), (L[0] - 2.2, L[1] + 3)], c["lamp"], 5); f.limb((L[0] - 3, L[1] - 3.2), (L[0] + 3, L[1] - 3.2), .8, .8, "3a2a2a"); f.limb((L[0] - 2.6, L[1] + 3.2), (L[0] + 2.6, L[1] + 3.2), .8, .8, "3a2a2a")
    f.glow.append((L[0], L[1], 1.6 + sw * 1.2, c["lamp"])); return f
def hd_lion(q, c, w, k):
    s = c["skin"]; mn = c["mane"]
    for i in range(9): a = pi * .55 + i * .36; q.ball(cos(a) * 5.6 - 1, sin(a) * 5.2, 2.6, 2.4, mn, bias=.1 - sin(a) * .1)
    for i in range(5): a = pi * .7 + i * .35; q.limb((cos(a) * 6.6 - 1, sin(a) * 6.2), (cos(a) * 8.6 - 2, sin(a) * 8 + 1), 1.2, .6, mn, bias=.15)
    q.ball(1, .4, 5, 4.8, s, bias=.12); q.limb((2, 1.6), (5.4, 2.4), 3, 2.8, s, bias=.12); q.ball(7, 1.6, 1.4, 1.1, c.get("nose", "2a2a34"), ao=0)
    mo = max(0, k) * 1.6; q.poly([(3.6, 4), (7.4, 4 + mo * .4), (7, 5.6 + mo), (3.6, 5.2)], s, 2); q.line((4, 4.4), (7, 4.4), "2a2a34", 0)
    q.ball(3.4, -1, 1.2, 1.1, c.get("eye", "8adcff"), bias=.6, ao=0); q.line((2, -2.4), (5, -2), "2a2a34", 1); q.f.glow.append(q.P(3.4, -1) + (.8, c.get("eye", "8adcff")))
    q.ball(-1.6, -5, 1.6, 1.4, s, bias=.1)
HD4.update(lion=hd_lion)
def jar(c, p):
    """항아리 요괴: 뚜껑을 들썩이며 통통 뛰어요. 틈으로 눈이 빼꼼. 공격할 때 뚜껑이 열리며 보물 빛"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; j = abs(sin(w)) * 4 if run else 0; x = CX + k * 7; y = FY - 9 - j; tl = sin(w) * .12 if run else 0; op = max(0, k) * 4 + (abs(sin(w * 2)) * 1.2 if run else abs(sin(w)) * .6)
    O = Loc(f, (x, y), tl + k * .15); O.ball(0, 1, 7.4, 7.6, s, bias=.06); O.limb((-4, -6), (4, -6), 2.6, 2.6, s, bias=.1); O.limb((-5.6, -7.6), (5.6, -7.6), 1.2, 1.2, c["rim"], bias=.2)
    O.line((-7, 1), (7, 1), c["band"], 4); O.line((-6.4, 4), (6.4, 4), c["band"], 4)
    for a in (-4, 0, 4): O.dot(a, 2.6, c["band"], 5)
    O.ball(0, -9.6 - op, 5, 1.8, c["rim"], bias=.15); O.ball(0, -11.4 - op, 1.4, 1.2, c["band"], bias=.3)
    O.poly([(-4.6, -8.2), (4.6, -8.2), (4.6, -8.2 - op), (-4.6, -8.2 - op)], "0c0a14", 0)
    if op > .6: O.dot(-1.4, -8.6 - op * .5, c["eye"], 5, 1); O.dot(1.8, -8.6 - op * .5, c["eye"], 5, 1)
    if k > .4: f.glow.append(O.P(0, -9 - op * .5) + (1.4 + k, "ffd86a")); [f.dot(*O.P(-3 + i * 2, -12 - op - i % 2 * 2), "ffd86a", 5) for i in range(4)]
    for d in (-3.6, 3.6): f.ball((x + d, FY - 1 - j * .3), 1.6, 1.2, s, bias=-.2)
    return f
def bell(c, p):
    """종 정령: 청동 종이 둥실 떠서 흔들려요. 울리면 소리 고리가 퍼져요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 8; y = FY - 24 + sin(w) * 2; sw = sin(w * 1.5) * .25 + k * .3; O = Loc(f, (x, y), sw)
    O.limb((0, -9), (0, -12), .8, .8, c["rope"], ao=0); O.ball(0, -12.6, 1.8, 1.4, c["rope"], bias=.2, ao=0)
    O.poly([(-3, -9), (3, -9), (5, -2), (8, 5), (-8, 5), (-5, -2)], s, np.where(X < O.P(0, 0)[0] - 2, 4, np.where(X < O.P(0, 0)[0] + 3, 3, 2)))
    O.limb((-8.4, 5), (8.4, 5), 1.2, 1.2, s, bias=-.1); O.line((-6.6, 1.4), (6.6, 1.4), c["band"], 4)
    O.ball(0, 7.6, 1.8, 1.8, c["band"], bias=.2)
    O.dot(-1.6, -2.6, c["eye"], 5, 1); O.dot(1.8, -2.6, c["eye"], 5, 1); O.line((-1, -.4), (1.4, -.4), "2a1a14", 1)
    f.glow.append(O.P(0, -2.6) + (.7, c["eye"]))
    if k > .2 or not run:
        t = ((w * .5) % 1) if k <= .2 else k; r = 6 + t * 8
        for d in (0, 1): f.line((x + 9 + d * 3 + t * 6, y - 4 - r * .3), (x + 10 + d * 3 + t * 6, y + 4 + r * .3), c["ring"], 5 if d == 0 else 4)
    return f
def hd_mask(q, p, c):
    face(q, bias=-.3, mouth=False, eyec=c.get("eyec", "8adcff")); m = c.get("maskc", "gold"); hr = c.get("hair", "2a2a3a"); w = sin(p.get("wave", 0))
    q.ball(-.6, -1.6, 6.4, 5, hr, top=-.4, bias=.1); q.limb((-5, -2), (-10 + w, 7), 1.8, 1.2, hr, bias=.1); q.limb((-4, 0), (-8 + w * .6, 10), 1.6, .8, hr, bias=.1)
    q.poly([(0, -1.6), (7.6, -1.4), (7.4, 3.4), (4.6, 5), (1, 4.2)], m, np.where(X < q.o[0] + 4, 4, 3)); q.dot(3.6, 1, "0c0a14", 0); q.dot(6.2, 1, "0c0a14", 0); q.dot(3.6, 1, c.get("eyec", "8adcff"), 5); q.f.glow.append(q.P(4.9, 1) + (.7, c.get("eyec", "8adcff")))
    q.line((1.6, 3), (6.4, 3), c.get("mask2", "c8322e"), 4)
    for i in range(5): a = -pi / 2 + (i - 2) * .42; q.limb((cos(a) * 6 + 1, sin(a) * 6 - 2), (cos(a) * 10 + 1, sin(a) * 10 - 2.6), .9, .4, m, bias=.3, ao=0)
    q.dot(1, -8, c.get("mask2", "c8322e"), 4, 2)
def hd_king(q, p, c):
    face(q, bias=-.3, mouth=False, eyec=c.get("eyec", "8adcff")); bd = c.get("hair", "e8e8f0"); w = sin(p.get("wave", 0))
    q.ball(-.6, -1.6, 6.4, 5, bd, top=-.4, bias=.1); q.limb((-5, -2), (-9 + w * .6, 8), 2, 1.2, bd, bias=.1)
    q.poly([(0, 3.2), (8, 3.4), (7.6, 9), (5.4, 15 + w * .4), (3, 14), (0, 8)], bd, np.where(X < q.o[0] + 4, 4, 3)); [q.line((2 + i * 1.6, 5), (2.8 + i * 1.6, 13), bd, 2, (bd,)) for i in range(3)]
    q.ball(6, 3.2, 2.2, 1.2, bd, bias=.2); q.line((1.6, -1.4), (5.6, -.6), "6a6a7a", 1)
    for d in (3.4, 5.6): q.dot(d, 1, c.get("eyec", "8adcff"), 5)
    q.f.glow.append(q.P(4.5, 1) + (.8, c.get("eyec", "8adcff"))); heropix.crown(q, -6.4, "gold", w=5.6, gem="8adcff")
def king(c, p):
    """잊힌 왕(보스): 금 해 가면, 흰 금빛 옷, 큰 망토. 등 뒤에 룬이 새겨진 빛 고리가 천천히 돌아요"""
    g = human(c, p); r = Fig(); w = p.get("wave", 0); k = p.get("pounce", 0)
    cx, cy, R = CX - 6 + k * 3, FY - 38, 15
    for i in range(32): a = i / 32 * 2 * pi + w * .15; r.dot(cx + cos(a) * R, cy + sin(a) * R, c["ring"], 5 if i % 4 == 0 else 2, 2 if i % 4 == 0 else None)
    for i in range(4): a = i / 4 * 2 * pi + w * .15 + .4; r.glow.append((cx + cos(a) * R, cy + sin(a) * R, .8, c["ring"]))
    for i in range(3): a = w * .4 + i * 2.1; r.ball((cx + cos(a) * 21, cy + 8 + sin(a) * 6), 1.8, 1.4, "8a8a94", a, bias=.2)
    m = r.a & ~g.a; g.a |= m; g.mat[m] = r.mat[m]; g.lv[m] = r.lv[m]; g.glow = r.glow + g.glow
    return g
B = dict(beast=1); Hm = dict(make=human); Q4 = dict(B, make=quad)
heropix.HEAD.update(mask=hd_mask, king=hd_king); HEAD.update(heropix.HEAD)
# ================= 깊은 광산 =================
def mole(c, p):
    """두더지 광부(보스는 두더지 왕): 헬멧 등불, 큰 앞발 발톱, 곡괭이. 왕은 보석 왕관과 금 발톱"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; G = c.get("G", 1.0); x = CX - 1 + k * 5; j = abs(sin(w * 2)) * 1.2 if run else 0; y = FY - 11 * G - j
    for d, b in ((-3 * G, -.3), (3 * G, 0)): t = x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 2 if run else 0); f.ball((t + 1, FY - 1.6 * G - j * .3), 2.6 * G, 1.6 * G, c["paw"], bias=b)
    f.limb((x - 7 * G, y + 4 * G), (x - 10 * G, y + 6 * G + sin(w) * .6), 1.2 * G, .6 * G, c["paw"])
    if c.get("cape"): f.poly([(x - 5 * G, y - 6 * G), (x - 12 * G, y + 9 * G), (x - 2 * G, y + 9 * G), (x + 1, y - 5 * G)], c["cape"], np.where((X + Y) % 5 < 2, 3, 2))
    f.ball((x, y), 8 * G, 9 * G, s, bias=.06); f.ball((x + 2.6 * G, y + 2 * G), 4.6 * G, 6 * G, c["belly"], bias=.12, spec=False)
    q = Loc(f, (x + 4 * G, y - 6 * G), k * .12); q.ball(0, 0, 5 * G, 4.4 * G, s, bias=.1); q.limb((2 * G, 1.4 * G), (8 * G, 2.6 * G), 2.4 * G, 1.6 * G, s, bias=.1); q.ball(8.6 * G, 2.4 * G, 1.6 * G, 1.4 * G, c["nose"], bias=.3, ao=0)
    q.line((3 * G, -.4 * G), (5 * G, -.2 * G), "14100a", 1 if G < 1.2 else 0); q.dot(6 * G, 4 * G, "f4ecd8", 5)
    for dd in (-1, 1): q.line((8 * G, 2.4 * G + dd * .6), (11 * G, 2 * G + dd * 1.6), "e8e0d0", 4)
    if c.get("crown"): heropix.crown(q, -4 * G, "gold", w=4.4 * G, gem=c.get("gem", "e03a4a"))
    else:
        q.ball(-.4, -2 * G, 5.4 * G, 3 * G, c["helm"], top=-.6, bias=.15); q.limb((-5.6 * G, -1.4 * G), (5 * G, -1.2 * G), .9 * G, .9 * G, c["helm"], bias=-.1)
        q.ball(3.4 * G, -3.4 * G, 1.6 * G, 1.4 * G, c["lamp"], bias=.6, ao=0); f.glow.append(q.P(3.4 * G, -3.4 * G) + (1.2, c["lamp"]))
    sw = max(0, k); hh = (x + 8 * G + sw * 5, y - 1 * G - sw * 3 + max(0, -k) * -6); f.limb((x + 3 * G, y - 1 * G), hh, 2 * G, 2 * G, s, bias=.1)
    for i in range(3): a = -.5 + i * .5 + sw * .3; f.limb(hh, (hh[0] + cos(a) * 4 * G, hh[1] + sin(a) * 4 * G), .9 * G, .4 * G, c["claw"], bias=.3)
    if c.get("pick"): pq = Loc(f, hh, -2.5 + sw * 2.9 + max(0, -k) * -.3); pq.limb((-2, 0), (13, 0), .8, .8, "8a6a4a"); pq.poly([(11, -1), (14, -6), (15, -5.4), (13, 0), (15, 5.4), (14, 6), (11, 1)], "steel", 4)
    if c.get("gems"): [gem(f, (x + a * G, y + b * G), 3 * G, 1.4 * G, m) for a, b, m in ((-3, -6, "e03a4a"), (-6, -2, "4ad0ff"), (-1, -8, "8af07a"))]
    if k > .5 and not c.get("pick"): [f.dot(hh[0] + d, FY - 1 - abs(d) * .4, "c8b8a0", 4) for d in (-6, -3, 3, 6)]
    return f
def coal(c, p):
    """석탄 불씨 정령: 석탄 덩이 틈 사이로 불빛이 새어요. 불씨를 튀겨요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; j = abs(sin(w)) * 3 if run else 0; y = FY - 8 - j; s = c["skin"]
    for d, b in ((-3, -.3), (3, 0)): f.ball((x + d + (cos(w + (0 if d > 0 else pi)) * 1.6 if run else 0), FY - 1.4 - j * .3), 1.8, 1.4, s, bias=b)
    f.poly([(x - 7, y + 4), (x - 8, y - 3), (x - 3, y - 8), (x + 4, y - 7.6), (x + 8, y - 2), (x + 7, y + 5), (x, y + 7)], s, np.where(Y < y - 3, 3, np.where(X < x, 2, 1)))
    for P in (((x - 5, y - 4), (x - 1, y - 1), (x - 2, y + 4)), ((x + 2, y - 6), (x + 4, y - 2), (x + 7, y)), ((x - 1, y - 1), (x + 4, y - 2))): f.line(P[0], P[1], c["fire"], 5, (s,)); len(P) > 2 and f.line(P[1], P[2], c["fire"], 5, (s,))
    f.ball((x + 2, y + 1), 3, 2.4, c["fire"], bias=.5, ao=0, spec=False); eyes(f, x + 1, y + .6, m="4a1a0a", gap=3, r=.8, h=1.2)
    f.glow.append((x + 2, y + 1, 1.2 + max(0, k), c["fire"]))
    for i in range(3): a = (w * .6 + i / 3) % 1; f.dot(x - 3 + i * 4 + sin(a * 6 + i) * 1.6, y - 8 - a * 10, c["spark"], 5 - a * 2)
    return f
def pangolin(c, p):
    """천산갑: 솔방울 같은 비늘 갑옷. 길게 걸어오다 몸을 말아 굴러 부딪쳐요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; sc = c["scale"]; x = CX - 2 + k * 8; rl = max(0, k)
    if rl > .35:
        r = 7.4; cy = FY - r; rot = rl * 5 + w; f.ball((x, cy), r, r, sc, bias=.05)
        for i in range(3):
            for j_ in range(6): a = rot + j_ * 1.05 + i * .5; rr = r * (.9 - i * .28); f.poly([(x + cos(a) * rr, cy + sin(a) * rr), (x + cos(a + .35) * (rr - 2), cy + sin(a + .35) * (rr - 2)), (x + cos(a - .35) * (rr - 2), cy + sin(a - .35) * (rr - 2))], sc, 4 - i)
        return f
    y = FY - 8 - (abs(sin(w)) * .6 if run else 0)
    for d, ph, bk in ((-5, w + pi, 1), (4, w, 1), (-6, w, 0), (3, w + pi, 0)): t = (x + d + (cos(ph) * 2 if run else 0), FY - 1); f.limb((x + d * .8, y + 2), t, 1.5, 1.2, s, bias=-.4 * bk); f.limb(t, (t[0] + 2, t[1]), .6, .4, c["claw"], bias=-.4 * bk, ao=0)
    T = [(x - 8, y), (x - 13, y + 2), (x - 18, y + 5), (x - 21, y + 7)]; chain(f, T, [4, 3.4, 2.4, 1.2], sc, bias=.05)
    f.ball((x - 1, y - 1), 9, 6, sc, bias=.06)
    for i in range(4):
        for j_ in range(5 - i // 2): a = x - 9 + j_ * 4 + i * 1.6; b = y - 5 + i * 2.4 - abs(j_ - 2) * .6 + (i == 0) * -.6; f.poly([(a - 2, b), (a, b + 2.6), (a + 2, b)], sc, 4 - (i % 2))
    for t_ in T[1:3]: f.line((t_[0] - 1, t_[1] - 1.4), (t_[0] + 1, t_[1] + 1.4), sc, 1)
    hd = (x + 9, y); q = Loc(f, hd, .1); q.ball(0, 0, 2.6, 2.4, s, bias=.12); q.limb((1, .6), (6, 1.6), 1.8, .9, s, bias=.1); q.dot(1, -.8, "14100a", 0); q.dot(.6, -1.2, "ffffff", 5, 1)
    return f
def hd_dwarf(q, p, c):
    face(q, bias=-.3, eyec=c.get("eyec", "5a3a2a")); bd = c.get("beard", "c8622a"); h = c.get("helmc", "steel")
    q.poly([(0, 3.4), (8, 3.6), (7.4, 9), (5, 13), (2, 12), (0, 8)], bd, np.where(X < q.o[0] + 4, 3, 2)); [q.line((2 + i * 1.6, 5), (2.6 + i * 1.6, 11), bd, 1, (bd,)) for i in range(3)]
    q.ball(6, 3.4, 2, 1.2, bd, bias=.2); q.ball(-.4, -2, 6.6, 4.6, h, top=-.6, bias=.15); q.limb((-6.8, -1.2), (6.8, -1.2), 1.2, 1.2, h, bias=-.1)
    q.ball(4.4, -4, 1.8, 1.6, c.get("lamp", "ffd27a"), bias=.6, ao=0); q.limb((3, -4), (5.8, -4), 2.2, 2.2, "3a3a44", bias=0, ao=0); q.ball(4.6, -4, 1.4, 1.4, c.get("lamp", "ffd27a"), bias=.6, ao=0); q.f.glow.append(q.P(4.6, -4) + (1.3, c.get("lamp", "ffd27a")))
heropix.HEAD.update(dwarf=hd_dwarf); HEAD.update(heropix.HEAD)
MON.update({
 # ---------- 잊힌 지하 도시 ----------
 "lamp_keeper": dict(B, make=keeper, cloak="4a4a7a", trim="c8a86a", boot="2a2a3a", eye="ffe08a", lamp="ffd27a"),
 "stone_lion": dict(Q4, hd="lion", skin="a8a098", mane="8a8478", nose="4a4a54", legc="9a9288", hoof="6a6a70", bl=7, lh=9, R=4.8, lw=1.8, nx=4, ny=7, tail="tuft", tuftc="8a8478", eye="8adcff", runes="8adcff"),
 "jar_imp": dict(B, make=jar, skin="c8784a", rim="a85a3a", band="2a4a6a", eye="ffe08a"),
 "bell_spirit": dict(B, make=bell, skin="c8904a", band="8a5a2a", rope="c8322e", eye="ffe08a", ring="ffe8b0"),
 "mask_dancer": dict(Hm, head="mask", maskc="gold", mask2="c8322e", hair="2a2a4a", eyec="8adcff", fem=1, torso="c8322e", arm="skin", fore="gold", glove="skin", thigh="2a2a4a", shin="gold", boot="gold", kilt="2a4a8a", belt="gold", collar="gold", cape="2a4a8a", capehem="gold", capel=22, w=.86, wp="fan", atk="slash"),
 "lost_king": dict(Hm, make=king, ring="8adcff", head="king", maskc="gold", mask2="8adcff", hair="e8e8f0", eyec="8adcff", torso="e8e4d8", arm="e8e4d8", fore="gold", glove="gold", thigh="e8e4d8", shin="gold", boot="gold", robe="e8e4d8", robetrim="gold", front="2a4a8a", belt="gold", collar="gold", pad="gold", cape="2a4a8a", capehem="gold", capel=30, w=1.05, wp="staff", tip="orb", tipc="8adcff", wood="gold", atk="cast"),
 # ---------- 깊은 광산 ----------
 "mole_miner": dict(B, make=mole, skin="6a5a6a", belly="b8a098", paw="e8b0a0", nose="e88a9a", claw="f4ecd8", helm="e8b83a", lamp="ffe08a", pick=1),
 "coal_sprite": dict(B, make=coal, skin="3a3438", fire="ff8a2e", spark="ffd27a"),
 "mine_canary": dict(B, make=bird, mode="fly", skin="f8d83a", wingc="e8c02a", belly="fff0a0", tailc="e8b02a", beak="f0902e", tip="c8902a", size=.78, fast=1),
 "pangolin": dict(B, make=pangolin, skin="c8a888", scale="8a6a4a", claw="3a2a2a"),
 "dwarf_smith": dict(Hm, head="dwarf", beard="c8622a", helmc="steel", lamp="ffd27a", torso="8a4a2a", arm="8a4a2a", fore="skin", glove="leather", sleeve=1, thigh="5a4a3a", shin="leather", boot="leather", apron="6a4a34", kilt="5a4a3a", belt="gold", pouch="8a6a4a", w=1.08, wp="staff", tip="axe", tipc="steel", wood="8a6a4a", atk="slash"),
 "mole_king": dict(B, make=mole, G=1.6, skin="5a4a5a", belly="b8a098", paw="f0c0a8", nose="e88a9a", claw="gold", crown=1, gem="e03a4a", cape="a8322e", gems=1),
})
heropix.MON.update(MON)
NEW = "lamp_keeper stone_lion jar_imp bell_spirit mask_dancer lost_king mole_miner coal_sprite mine_canary pangolin dwarf_smith mole_king".split()
ELITE = ["mask_dancer", "dwarf_smith"]; BOSS = ["lost_king", "mole_king"]
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
