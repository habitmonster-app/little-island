# 다이스 원정대 몬스터 도트 그림 (독안개숲, 사막, 서리벌판, 용암바위, 묘지, 구역 보스). 그리는 법은 heropix.py 와 같아요.
# 사용: HERO_K=.72 python3 monpix.py --game <assets/a> 0 <몬스터 id...>     보통 몬스터 .72, 정예 1.06, 보스 1.45
# 모두 오른쪽을 보고 그린 뒤 게임에서 쓰는 왼쪽 줄은 뒤집어서 저장해요. p: run 걷는 중, wave 흔들림, pounce 공격(-.5 움츠림 ~ 1 덮침)
import heropix
from heropix import *
sin, cos, pi = math.sin, math.cos, math.pi
def base(p): return p.get("wave", 0), p.get("pounce", 0), p.get("run")
def eyes(f, x, y, m="14202a", gap=4.6, r=1.5, h=2.2, hot=None):
    """점눈 두 개 + 반짝이"""
    for d in (0, gap):
        f.ball((x + d, y), r, h, m, bias=-.7 if not hot else .5, spec=False, ao=0)
        f.dot(x + d - .6, y - h * .7, hot or "ffffff", 5, 1)
def flame(f, x, y, w, sc=1.0):
    for (dx, a, m, r) in ((-2, 9, "d8402a", 3.4), (1.6, 11, "f08a2e", 3), (0, 7, "ffd84a", 2.2)):
        f.limb((x + dx * sc, y), (x + dx * sc * .6 + sin(w * 2 + dx) * 1.4 * sc, y - a * sc), r * sc, .4, m, bias=.3, ao=0)
def leg6(f, root, foot, m, up=7, r=1.5, bias=0):
    """곤충 다리: 무릎이 몸보다 위로 솟아요"""
    kn = ((root[0] + foot[0]) / 2 + (foot[0] - root[0]) * .12, min(root[1], foot[1]) - up); f.limb(root, kn, r, r * .85, m, bias=bias); f.limb(kn, foot, r * .85, r * .45, m, bias=bias)
def legs(f, xs, y, spread, m, w, run, back=False, up=7, r=1.5):
    for i, x in enumerate(xs):
        ph = w + i * pi * .5 + (pi if back else 0); dx = cos(ph) * 2.6 if run else 0; up_ = max(0, -sin(ph)) * 3 if run else 0
        leg6(f, (CX + x * .55, y), (CX + x * spread + dx, FY - up_ - (1.6 if back else 0)), m, up, r, -.4 if back else .05)
# ---------- 독안개숲 ----------
def shroom(c, p):
    f = Fig(); w, k, run = base(p); j = abs(sin(w)) * 3 if run else 0; x = CX + k * 7; y = FY - j; t = c["skin"]; sq = k * 1.6 + (sin(w) * .7 if not run else 0)
    for d, b in ((4, -.3), (-3.4, 0)): f.ball((x + d + (cos(w) * 2.4 * (1 if d > 0 else -1) if run else 0), FY - 2.4), 4.2, 2.6, "c8a878", bias=b)
    f.limb((x, y - 5), (x + .6, y - 15), 7.4, 6, "f0e2c6", bias=.05); f.poly([(x - 6.4, y - 20), (x + 7.4, y - 20), (x + 6, y - 15.6), (x - 5, y - 15.6)], "c8ac84", np.where(np.floor(X) % 2 == 0, 3, 2))
    f.ball((x + .4, y - 19 - sq), 15.5 - sq * .5, 14 + sq, t, clip=Y < y - 18.6 - sq * .3, bias=.05); f.line((x - 14.6, y - 19), (x + 15, y - 19), t, 1, (t,))
    for (a, b, r) in ((-8, -24, 2.8), (.6, -28.4, 3.2), (8.4, -23.6, 2.6), (3, -21.4, 1.4), (-3.4, -21.6, 1.3)): f.ball((x + a, y + b - sq * .8), r * 1.1, r * .85, c["spot"], bias=.25, spec=False)
    eyes(f, x + 1.4, y - 11.4); f.limb((x + 2.6, y - 6.6), (x + 5, y - 6.8), .6 + max(0, k), .6 + max(0, k), "3a2438", bias=-.4, ao=0)
    if c.get("puff"):
        for i in range(4): f.dot(x - 14 + i * 9, y - 34 - (i % 2) * 3 - sin(w + i) * 2, c["puff"], 4)
    return f
def spider(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; d = c["dark"]; b = sin(w * 2) * .8 if run else sin(w) * .5; O = Loc(f, (CX - 1 + k * 5, FY - 13 + b), -.18 * k)
    legs(f, (-17, -8, 9, 17), FY - 13 + b, 1.28, d, w, run, True, 9, 1.5); O.ball(-10, -5, 12.6, 11, s, -.2, bias=.02); O.limb((-1, 0), (5, 1), 5.6, 4.6, s)
    for (x, y, r) in ((-12, -10, 3), (-6, -9, 2.2), (-16, -5, 2)): O.ball(x, y, r, r * .8, c["mark"], bias=.2, spec=False)
    f.fur = (s,); O.ball(9, 1, 6.8, 6, s, bias=.12)
    for (x, y, n) in ((9.6, -.6, 0), (13, -.2, 0), (7.6, -3, 1), (11.6, -3, 1)): O.dot(x, y, c["eye"], 5, n or None)
    for a in (0, 2.6): O.poly([(10.6 + a, 5), (13 + a, 5), (12.6 + a - k, 10 + k * 2)], "f2ead2", 4)
    legs(f, (-14, -4, 10, 19), FY - 12 + b, 1.2, d, w + .8, run, False, 11, 1.8)
    if c.get("crown"): crown(Loc(f, O.P(8, -7), .1), 0, w=5)
    return f
def frog(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; j = max(0, sin(w)) * 7 if run else max(0, k) * 6; x = CX - 2 + k * 6; y = FY - 9 - j; st = j / 7
    f.limb((x + 7, y + 2), (x + 11 + st * 3, FY - 1.6 - j * .5), 3, 1.8, s, bias=-.35); f.limb((x - 6, y), (x + 8, y - 4), 9, 7.6, s); f.limb((x - 4, y + 4), (x + 8, y + 2), 5, 5, c["belly"], bias=.12)
    f.ball((x - 9, y + 2.6), 6.4, 5, s, .5, bias=.05); f.limb((x - 11, y + 5), (x - 6 - st * 8, FY - 1.6), 2.4, 1.8, s); f.poly([(x - 9 - st * 8, FY), (x - 1 - st * 8, FY), (x - 2.6 - st * 8, FY - 2.6), (x - 7 - st * 8, FY - 3)], s, 3)
    f.limb((x + 5, y + 4), (x + 8 + st * 4, FY - 1.6), 2.6, 1.6, s); f.poly([(x + 5 + st * 4, FY), (x + 13 + st * 4, FY), (x + 11 + st * 4, FY - 2.4), (x + 6 + st * 4, FY - 2.6)], s, 3)
    q = Loc(f, (x + 11, y - 6), 0); q.ball(0, 0, 9, 7, s, bias=.1); 
    for a, b in ((4.6, -.3), (-2, 0)): q.ball(a, -6.4, 3.8, 3.8, s, bias=b); q.ball(a + .8, -6.8, 2.5, 2.6, "ffd24a", bias=.3); q.limb((a + 1.2, -8), (a + 1.2, -5.4), .6, .6, "14100a", ao=0, bias=-.6)
    if k > .4: q.poly([(-1, 1), (9, 0), (8.6, 5), (1, 5)], "8a1a30", 2); q.limb((7, 2), (16, 3), 1.5, 2, "f07a9a", bias=.2)
    else: q.line((-2, 2.6), (8.4, 1.6), s, 0); q.line((-2, 3.4), (8, 2.4), s, 4)
    for (a, b, r) in ((-6, -5, 2.2), (-11, -1, 2), (0, -7, 1.8), (-2, -1, 1.5)): f.ball((x + a, y + b), r, r * .8, c["spot"], bias=.1, spec=False, ao=0)
    return f
def moth(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; y = FY - 25 + sin(w) * 2.4 + max(0, k) * 9; x = CX + 3 + k * 7; fl = sin(w * 2 if run else w * 1.5 + k * 3); a = .55 + .45 * fl
    def wing(dx, m, b, z):
        o = Loc(f, (x - 1 + dx, y), -.25 - fl * .55); lv = np.where(np.sin((X - x) * .9 + (Y - y) * .5) > .55, 2, 3) + b
        o.poly([(0, 2), (-9 * z, 10 * z), (-17 * z, 9 * z), (-19 * z, 3 * z), (-12 * z, -2), (0, -2)], m, lv - 1); o.poly([(0, 0), (-3 * z, -13 * z), (-10 * z, -21 * z), (-20 * z, -23 * z), (-23 * z, -17 * z), (-19 * z, -7 * z), (-10 * z, -1)], m, lv)
        o.limb((-1, -1), (-12 * z, -21 * z), 1.1, .6, c["skin"], bias=b * .3); o.ball(-15 * z, -14 * z, 4.4 * z, 4.4 * z, c["mark"], bias=b * .3 + .1, ao=0, spec=False); o.ball(-15 * z, -14 * z, 1.9 * z, 1.9 * z, "ffd86a", ao=0, bias=.2); o.ball(-13 * z, 5 * z, 2.4 * z, 2 * z, c["mark"], bias=b * .3, ao=0, spec=False)
    wing(6, c["wing"], -1, .84); f.fur = (s,); f.limb((x - 1, y + 2), (x - 6, y + 14), 5, 2.4, s, bias=-.05)
    for i in range(3): f.line((x - 6.4 - i * .8, y + 6 + i * 2.6), (x + 1 - i * 1.4, y + 7.4 + i * 2.6), s, 1, (s,))
    f.ball((x + 1, y), 6, 6.4, c["fluff"], bias=.12); f.ball((x + 6, y - 3), 5, 4.8, s, bias=.1); f.ball((x + 8.4, y - 3), 2.4, 2.8, "b0204a", bias=.25)
    for d in (0, 3): f.limb((x + 6 + d, y - 7), (x + 10 + d, y - 15 + d), .8, .6, "5a3a2a"); [f.limb((x + 7 + d + i * 1.1, y - 9 - i * 2), (x + 10 + d + i * 1.2, y - 9 - i * 2.4), .5, .4, "8a6a4a") for i in range(3)]
    for d in (0, 3): f.limb((x + 2 + d, y + 5), (x + 4 + d + k * 3, y + 10), .7, .6, "5a3a2a")
    wing(0, c["wing"], 0, .96); return f
def flower(c, p):
    f = Fig(); w, k, run = base(p); g = "3f9a42"; x = CX - 5; sw = sin(w) * 2; hx_, hy_ = x + 8 + sw + k * 12, FY - 33 + abs(k) * 6
    for i, (a, b) in enumerate(((-12, -4), (-7, -9), (9, -8), (14, -3))): f.limb((x, FY - 2), (x + a, FY + b + sin(w + i) * 1), 2.8, .7, g, bias=-.15 + (i % 2) * .2)
    for i in range(5): f.limb((x - 7 + i * 3.6, FY - 1.6), (x - 9 + i * 4.6, FY - .8), 1.6, .8, "6a4a30")
    pts = [(x, FY - 3), (x - 6 + sw * .4, FY - 14), (x - 3 + sw, FY - 25), (hx_ - 5, hy_)]
    for i in range(3): f.limb(pts[i], pts[i + 1], 2.8 - i * .3, 2.5 - i * .3, g, ao=int(i == 0))
    for (a, b) in ((x - 6, FY - 13), (x - 4, FY - 22)): f.poly([(a - 1, b), (a - 5, b - 3), (a, b - 3)], "d8f0a0", 4)
    q = Loc(f, (hx_, hy_), .05 + sin(w) * .06); o = .28 + max(0, k) * .34 + (0 if k >= 0 else -.18); m = c["skin"]
    for i in range(6): a = 1.9 + i * .5; q.poly([(0, 0), (cos(a - .2) * 11, sin(a - .2) * 11), (cos(a) * 14.6, sin(a) * 14.6), (cos(a + .2) * 11, sin(a + .2) * 11)], c["petal"], 2 + i % 2)
    q.ball(2, 0, 6, 7, "6a0e22", bias=-.2)
    for sg in (1, -1):
        J = Loc(f, q.P(-3, 0), q.an + sg * o); J.ball(8, sg * 3.6, 11, 5.4, m, sg * .12, bias=.05 if sg < 0 else -.2)
        for i in range(5): J.poly([(5 + i * 2.8, sg * .2), (7.4 + i * 2.8, sg * .4), (6.2 + i * 2.8, -sg * 3.2)], "f8f0da", 5)
        if sg < 0: [J.ball(a, b, 1.7, 1.2, "ffd8a0", bias=.2, spec=False, ao=0) for a, b in ((3, -5), (8, -6.4), (13, -4.8))]
    return f
def treant(c, p):
    f = Fig(); w, k, run = base(p); s = "7a5232"; g = c["leaf"]; x = CX - 2 + k * 5; b = abs(sin(w)) * 1.4 if run else sin(w) * .5; ln = .1 * k; rs = np.random.RandomState(3)
    O = Loc(f, (x, FY - 8 - b), ln)
    for d, bk in ((7, 1), (-6, 0)):
        t = x + d + (cos(w + (pi if bk else 0)) * 4 if run else 0); up = max(0, -sin(w + (pi if bk else 0))) * 3 if run else 0; f.limb(O.P(d * .5, -3), (t, FY - 3 - up), 5, 4, s, bias=-.35 * bk)
        for e in (-5, 0, 6): f.limb((t, FY - 3 - up), (t + e, FY - .8 - up), 2.2, 1, s, bias=-.35 * bk)
    a2 = O.P(17, -20 + sin(w) - k * 6); f.limb(O.P(7, -23), a2, 3.4, 2.2, s, bias=-.35); [f.limb(a2, (a2[0] + u, a2[1] + v), 1.6, .5, s, bias=-.3) for u, v in ((6, -4), (7, 1), (4, 5))]
    O.limb((0, -3), (1, -28), 9.4, 8.4, s, bias=.02)
    for i in range(9): xx = -7 + i * 1.9; O.line((xx, -27), (xx + rs.uniform(-1, 1), -4), s, 1 if i % 2 else 4, (s,))
    for (a, r) in ((2, 2.3), (7, 2)): O.ball(a, -21, r + .8, r + .6, "241408", bias=-.6, spec=False); O.ball(a + .4, -21, r * .6, r * .6, "c8ff5a", bias=.6, ao=0)
    O.poly([(.6, -15), (9, -15.6), (7.6, -11 + k * 2), (4, -13), (2, -10.6 + k * 2)], "241408", 0); O.ball(9, -18, 2.6, 1.8, s, bias=.15)
    for (a, b_) in ((-8, -10), (-6, -16)): O.ball(a, b_, 3, 1.6, "6aa04a", .3, spec=False)
    for (a, e, r) in ((-13, -35, 9), (13, -34, 8.6), (-5, -43, 10), (7, -43, 9.6), (0, -34, 10.5), (-9, -29, 6), (10, -28.6, 5.6)): O.ball(a + sin(w + a) * .5, e, r, r * .82, g, bias=.02)
    f.fur = (g,); [O.ball(a, e, 1.6, 1.6, c["fruit"], bias=.2) for a, e in ((-13, -31), (-2, -39), (9, -33), (3, -47), (14, -37))]
    fs = O.P(-7, -23); fe = O.P(-12 + k * 9, -13 - max(0, -k) * 16); fh = O.P(-4 + k * 20, -7 - max(0, -k) * 26 + max(0, k) * -3); f.limb(fs, fe, 3.8, 2.9, s, bias=.06); f.limb(fe, fh, 2.9, 2.6, s, bias=.06); [f.limb(fh, (fh[0] + u, fh[1] + v), 1.9, .6, s, bias=.1) for u, v in ((6, -2), (6, 3), (2, 6))]; f.ball((fe[0] - 1, fe[1] - 2), 3, 2, g, .4)
    return f
# ---------- 사막 ----------
def scorpion(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; d = c["dark"]; y = FY - 9 + (sin(w * 2) * .7 if run else 0); x = CX - 2 + k * 4
    legs(f, (-14, -5, 5, 13), y, 1.15, d, w, run, True, 5, 1.3)
    P = [(x - 13, y - 2), (x - 21, y - 9), (x - 22, y - 19), (x - 15, y - 28 + sin(w)), (x - 4 + k * 8, y - 30 + sin(w) + max(0, k) * 4)]
    for i in range(4): f.limb(P[i], P[i + 1], 3.8 - i * .5, 3.4 - i * .5, s, bias=.05, ao=1); f.ball(P[i + 1], 3.5 - i * .3, 3.3 - i * .3, s, bias=.1)
    e = P[4]; f.ball((e[0] + 3, e[1] + 2), 4, 3.6, "c8482a", bias=.1); f.poly([(e[0] + 4, e[1] + 2), (e[0] + 13, e[1] + 9), (e[0] + 3, e[1] + 6)], "2a1a20", 3)
    f.limb((x + 8, y - 1), (x + 17 + k * 5, y - 7), 2, 1.8, s, bias=-.35); f.ball((x + 21 + k * 6, y - 9), 5, 3.6, s, -.4, bias=-.3)
    for i in range(5): f.ball((x - 12 + i * 5, y - .5), 5.4 - abs(i - 2) * .4, 5.4 - abs(i - 2) * .3, s, bias=.02)
    f.ball((x + 13, y - .6), 5.6, 4.8, s, bias=.12); f.dot(x + 14.4, y - 2.4, "14100a", 0); f.dot(x + 17, y - 2, "14100a", 0); f.dot(x + 14.4, y - 3.4, "ffb23a", 5, 1)
    legs(f, (-12, -4, 6, 12), y, 1.2, d, w + .8, run, False, 6, 1.5)
    f.limb((x + 9, y + 2), (x + 18 + k * 6, y + 1), 2.3, 2, s); f.ball((x + 23 + k * 7, y - 1), 6, 4.4, s, -.2, bias=.1)
    for sg in (-1, 1): f.poly([(x + 25 + k * 7, y - 1 + sg * 3), (x + 33 + k * 5, y - 1 + sg * (2.6 + max(0, -k) * 4)), (x + 27 + k * 7, y - 1 + sg * .3)], "2a1a20" if sg > 0 else s, 3)
    return f
def snake(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; b = c["belly"]; x = CX - 3; n = 13
    def at(t):
        if t < .55: u = t / .55; return (x - 25 + u * 26, FY - 3.4 - abs(sin(u * 7 + w)) * 3 * (1 - u * .6))
        u = (t - .55) / .45; return (x + 1 + sin(u * 3.0) * -5 + u * u * (8 + k * 13), FY - 4 - u * (24 - max(0, k) * 8) - max(0, -k) * u * 3)
    q = [at(i / n) for i in range(n + 1)]
    for i in range(n): r = 1.2 + 3.4 * min(1, i / 5); f.limb(q[i], q[i + 1], r, r + .3, s, ao=int(i == 0), bias=.04)
    for i in range(1, n): (a, e) = q[i]; f.ball((a - (0 if i < 7 else 1.6), e - (2 if i < 7 else 0)), 1.5, 1.1, c["mark"], ao=0, bias=.1)
    e = q[-1]; f.ball((e[0] - 1.4, e[1] + 5), 7.6, 9.4, s, .15, bias=-.05); f.ball((e[0] + 1.6, e[1] + 6), 4.4, 8, b, .15, bias=.15, spec=False); [f.line((e[0] - 1.6, e[1] + 1 + i * 2.8), (e[0] + 5, e[1] + 1.6 + i * 2.8), b, 1.5, (b,)) for i in range(4)]
    h = Loc(f, (e[0] + 3, e[1] - 3), .1 - k * .1); h.ball(0, 0, 6, 4.8, s, bias=.1); h.ball(5, 1, 4.6, 3.2, s, bias=.1, ao=0); h.dot(4, -1.4, "ffd24a", 5); h.dot(4.8, -1.4, "14100a", 0); h.line((2, -3), (6.4, -2), s, 0)
    if k > .3: h.poly([(3, 2), (10, 2.4), (9, 7), (3, 5)], "8a1a30", 1); h.poly([(7.6, 2), (9, 2), (8.2, 5.6)], "ffffff", 5)
    else: h.line((3, 2.6), (9, 2.4), s, 1); f.limb(h.P(9, 2.6), h.P(14, 2.2 + sin(w * 3)), .6, .5, "e03a5a", bias=.2)
    return f
def ant(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; d = c["dark"]; y = FY - 12 + (sin(w * 2) * .7 if run else 0) - max(0, k) * 2; x = CX - 1 + k * 5
    legs(f, (-13, 0, 11), y, 1.35, d, w, run, True, 7, 1.4); f.ball((x - 14, y - 3), 11, 8, s, .15, bias=.04); [f.line((x - 20 + i * 5, y - 10), (x - 21 + i * 5, y + 4), s, 1, (s,)) for i in range(4)]
    f.ball((x - 2, y - 1), 3, 2.8, d); f.ball((x + 4, y - 1.4), 6, 5.2, s, bias=.08); legs(f, (-9, 2, 13), y, 1.35, d, w + 1, run, False, 8, 1.7)
    q = Loc(f, (x + 14, y - 5), -.1 - k * .15); q.ball(0, 0, 7, 6.2, s, bias=.12); q.ball(2.6, -1.4, 2.2, 2.6, "14100a", .2, bias=-.3); q.dot(2, -2.6, "ffffff", 5, 1)
    for a in (0, 2.6): q.limb((a, -5), (a + 3, -11), .8, .7, d); q.limb((a + 3, -11), (a + 9, -12 + sin(w + a)), .7, .5, d)
    o = 1.4 + max(0, -k) * 5
    for sg in (-1, 1): q.limb((5, 3), (10, 3 + sg * o + 1), 1.5, 1.2, "e8c890", bias=.1); q.limb((10, 3 + sg * o + 1), (13.6, 4), 1.2, .4, "e8c890", bias=.1)
    return f
def rat(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; f.fur = (s,); y = FY - 9 - (abs(sin(w)) * 1.6 if run else 0) - max(0, k) * 3; x = CX - 2 + k * 6
    P = [(x - 12, y), (x - 20, y + 3 + sin(w)), (x - 27, y - 2 + sin(w + 1) * 2), (x - 31, y - 9)]; [f.limb(P[i], P[i + 1], 1.5 - i * .3, 1.2 - i * .3, "e89aa0", bias=.1, ao=int(i == 0)) for i in range(3)]
    for (d, ph, bk) in ((-5, pi, 1), (10, 0, 1), (-8, 0, 0), (7, pi, 0)): t = x + d + (cos(w + ph) * 5 if run else k * (5 if d > 0 else -4)); f.limb((x + d, y + 3), (t, FY - 1.6 - (max(0, -sin(w + ph)) * 3 if run else 0)), 3.4 if d < 0 else 2.4, 1.2, s, bias=-.35 * bk); f.limb((t, FY - 1.2), (t + 2.6, FY - .9), 1, .8, "e89aa0")
    f.limb((x - 7, y - 1), (x + 6, y - .6), 8, 6, s, bias=.03); f.limb((x - 5, y + 4), (x + 5, y + 4), 3, 2.6, c["belly"], bias=.1)
    q = Loc(f, (x + 12, y - 3), .1 - k * .1); q.ball(-4.6, -5.6, 3.6, 4, s, bias=-.2); q.ball(0, 0, 6.4, 5.4, s, bias=.1); q.poly([(2, -3.6), (12, 1), (11, 3), (1, 4.6)], s, 3); q.ball(-1.6, -5.4, 4, 4.4, s, bias=.1); q.ball(-1.4, -5.2, 2.4, 2.8, "e89aa0", bias=.2, spec=False); q.ball(12, 1.6, 1.4, 1.2, "e0607a", bias=.2); q.ball(4.6, -1, 1.4, 1.6, "a01420", bias=.3); q.dot(4, -1.6, "ffffff", 5, 1)
    q.poly([(9, 3), (11, 3), (10.4, 6)], "ffffff", 5); [q.line((9, 2), (14, a), "e8e0f4", 3) for a in (.4, 4)]
    return f
def hd_bull(q, p, c):
    s = c["skin"]; q.limb((-1, 4), (-1, 9), 4, 4.6, s, bias=-.2)
    for (x, b) in ((4.6, -.25), (-2.4, .1)): q.limb((x, -5), (x - 5, -8), 2.6, 2.2, "f0e4c8", bias=b); q.limb((x - 5, -8), (x - 4.6, -15), 2.2, .5, "f0e4c8", bias=b)
    q.ball(0, 0, 7.6, 7.2, s, bias=.08); q.ball(5.6, 4, 5.4, 4.2, "c89a78", bias=.12, spec=False); q.poly([(-4, -1), (-11, 1), (-5, 3)], s, 2); q.dot(9, 3, "2a1410", 0); q.dot(3.8, .4, "ff5a2a", 5); q.dot(4.6, .4, "ffd24a", 5); q.limb((1.6, -1.8), (7, -.4), 1.2, .9, s, bias=-.2); q.limb((8, 5.6), (9, 7.4), .9, .9, "gold", bias=.3); q.line((3.4, 6.6), (9, 6.6), "2a1410", 1)
    q.ball(-2, -4.6, 5.4, 3.6, "4a2a1a", top=-1); q.limb((-5, 0), (-6, 9), 3, 1.4, "4a2a1a")
HEAD["bull"] = hd_bull
def worm(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 8; rs = np.random.RandomState(2)
    for i in range(9): f.ball((x - 16 + i * 5, FY - 1.6), 6, 3.8 + (i % 3), "c89a58", clip=Y < FY, bias=-.1 + (i % 2) * .1, spec=False)
    n = 9; q = []
    for i in range(n + 1): t = i / n; q.append((x + sin(t * 2.6 + w * .5) * 3 - 4 * sin(t * 3.1) + t ** 2 * (13 + k * 14), FY - 3 - t * (46 - max(0, k) * 14) + max(0, t - .75) * 18))
    for i in range(n): r = 11 - i * .35; f.limb(q[i], q[i + 1], r, r - .3, s, bias=.0); a, b = q[i]; a2, b2 = q[i + 1]; d = math.atan2(b2 - b, a2 - a) + pi / 2; f.line((a + cos(d) * -r, b + sin(d) * -r), (a + cos(d) * r, b + sin(d) * r), s, 1, (s,))
    for i in range(1, n): a, b = q[i]; f.poly([(a - 10, b + 2), (a - 16, b - 4), (a - 9, b - 4)], "8a5a30", 3)
    e = q[-1]; h = Loc(f, (e[0] + 5, e[1] + 1), .25 + k * .25); h.ball(0, 0, 11.6, 11.4, s, bias=.08); h.ball(3.6, .6, 8.4, 9.4, "7a1a2a", bias=-.05, spec=False); h.ball(4.6, .8, 5 + k, 6 + k, "2a0610", bias=-.6, spec=False)
    for i in range(12): a = i * .5236; h.poly([(3.6 + cos(a - .2) * 8.2, .6 + sin(a - .2) * 9.2), (3.6 + cos(a + .2) * 8.2, .6 + sin(a + .2) * 9.2), (4 + cos(a) * 4, .7 + sin(a) * 4.8)], "f8f0da", 5 - (i % 2))
    for (a, b) in ((-5, -7), (-8, -3), (-1, -9.6)): h.ball(a, b, 1.5, 1.5, "ffb23a", bias=.5)
    for i in range(8): f.dot(x - 18 + rs.rand() * 42, FY - 6 - rs.rand() * 9 - max(0, k) * 5, "e8c888", 4)
    return f
# ---------- 서리벌판 ----------
def rabbit(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; f.fur = (s,); j = max(0, sin(w)) * 7 if run else max(0, k) * 6; x = CX - 2 + k * 6; y = FY - 9 - j; st = j / 7
    f.ball((x - 13, y - 1), 3.8, 3.6, "ffffff", bias=.2); f.limb((x + 5, y + 3), (x + 8 + st * 4, FY - 1.6 - j * .6), 2.6, 1.6, s, bias=-.35); f.limb((x - 5, y), (x + 5, y - 2), 8.4, 6.6, s, bias=.04)
    f.ball((x - 6, y + 2.6), 6, 5.4, s, .3, bias=.08); f.limb((x - 8 - st * 5, y + 7.2 - st), (x - 1 - st * 6, y + 7.4 + st * .6), 2.2, 1.7, s, bias=.1); f.limb((x + 3, y + 3), (x + 6 + st * 5, FY - 1.6 - j * .6), 2.8, 1.8, s, bias=.05)
    q = Loc(f, (x + 10, y - 8), -.05 - st * .15); lay = st * .8 + max(0, -k) * .6
    for d, b in ((2, -.3), (-2, .05)): e = Loc(f, q.P(d, -4), -.25 - lay + d * .06); e.limb((0, 0), (0, -9), 2.4, 2.9, s, bias=b); e.limb((0, -9), (.4, -15), 2.9, .9, s, bias=b, ao=0); e.limb((.4, -2), (.6, -11), 1, 1.1, "f0a0b0", bias=.1)
    q.ball(0, 0, 7, 6.2, s, bias=.12); q.ball(4.4, 2, 3.6, 3, "ffffff", bias=.2, ao=0); q.ball(3.4, -1.2, 1.7, 2.1, "d8304a", bias=.3); q.dot(2.8, -2.2, "ffffff", 5, 1); q.dot(7.4, 1, "f07a90", 4)
    if k > .3: q.poly([(5, 3), (8, 3), (6.6, 6.4)], "ffffff", 5)
    q.poly([(-1, -5), (2, -10), (3.6, -5)], "8adcff", 4); q.poly([(-4, -4), (-3, -8), (-.6, -5)], "8adcff", 3); return f
def snowman(c, p):
    f = Fig(); w, k, run = base(p); s = "e6eef8"; x = CX - 1 + k * 5; b = abs(sin(w)) * 2.4 if run else sin(w) * .5; r = (sin(w) * .08 if run else 0) + k * .14; O = Loc(f, (x, FY), r)
    a = O.P(8, -23 - b); e = O.P(19 + k * 3, -27 - b - sin(w) * 2); f.limb(a, e, 1.4, 1, "6a4a30", bias=-.3); [f.limb(e, (e[0] + u, e[1] + v), .9, .5, "6a4a30", bias=-.3) for u, v in ((4, -4), (5, 0))]
    O.ball(0, -10.4, 13, 11, s, bias=.02); O.ball(.6, -25 - b * .6, 9.6, 8.4, s, bias=.05); [O.ball(5.4 + (i == 1) * .8, -13 - i * 6 - (b * .5 if i else 0), 1.3, 1.3, "2a3040") for i in range(3)]
    q = Loc(f, O.P(1.6, -38 - b), r); q.ball(0, 0, 8, 7.4, s, bias=.1); q.ball(2.4, -1.4, 1.3, 1.7, "14202a", bias=-.6); q.ball(6, -1.2, 1.2, 1.6, "14202a", bias=-.6); q.dot(1.8, -2.4, "8ae0ff", 5, 1); q.dot(5.4, -2.2, "8ae0ff", 5, 1); q.limb((6.4, 1), (15, 2.6), 1.8, .4, "f08a2e", bias=.15); q.line((2, 4.4), (6, 3.8), "2a3040", 1)
    q.limb((-7, 6.4), (7, 6.6), 2.4, 2.2, "c8322e", bias=.1); q.limb((-5, 7), (-10 + sin(w) * 1.6, 15), 2.2, 1.6, "c8322e", bias=-.05); q.line((-12 + sin(w) * 1.6, 14), (-8 + sin(w) * 1.6, 16), "gold", 4)
    q.limb((-9.6, -5), (9.6, -5), 1.5, 1.4, "343a52", bias=.1); q.poly([(-6, -5.4), (-5.4, -15), (6, -15), (6.4, -5.4)], "343a52", dg(X - q.o[0], [-3.6, 2.6]) * -1 + 3); q.limb((-5.6, -7), (6, -7), 1.2, 1.2, "c8322e", bias=.1)
    fs = O.P(-7, -24 - b); fh = O.P(-10 + k * 26, -31 - b + max(0, k) * 12); f.limb(fs, fh, 1.6, 1.2, "7a5636"); [f.limb(fh, (fh[0] + u, fh[1] + v), 1, .5, "7a5636") for u, v in ((-3, -5), (1, -6), (4, -3))]
    if k < 0 or k > .5: f.ball((fh[0] + 2, fh[1] - 4), 4.6, 4.6, "f4f9ff", bias=.15)
    return f
def pengo(c, p):
    f = Fig(); w, k, run = base(p); n = "2c3856"; r = (sin(w) * .1 if run else 0) + k * .3; x = CX - 1 + k * 5; O = Loc(f, (x, FY - 2), r)
    for d, b in ((4, -.3), (-4, 0)): t = x + d + (cos(w) * 3 * (1 if d > 0 else -1) if run else 0); f.poly([(t - 4, FY), (t + 7, FY), (t + 4, FY - 3), (t - 3, FY - 3.4)], "f0962e", 3 + int(b < 0) * -1)
    O.limb((8, -20), (15 + k * 3, -11 - max(0, k) * 8 + sin(w) * 2), 3, 1.6, n, bias=-.35); O.ball(0, -14, 12.4, 13.4, n, bias=.02); O.ball(4.6, -12.6, 8.4, 11, "f4f6fa", bias=.12, spec=False)
    q = Loc(f, O.P(2, -29), r * .5); q.ball(0, 0, 8.8, 8.2, n, bias=.06); q.ball(4, 1.6, 5, 5, "f4f6fa", bias=.2, spec=False); q.ball(-2.6, 3, 2.6, 2.4, "f8c84a", bias=.1, spec=False, ao=0); q.dot(4, -.6, "14202a", 0); q.dot(4, .3, "14202a", 0); q.dot(3.4, -1, "ffffff", 5, 1); q.line((2, -3), (6.6, -1.6), n, 0)
    q.poly([(7, 0), (16, 2.6), (7, 3)], "f0962e", 4); q.poly([(7, 3), (14, 3.4 + max(0, k) * 3), (7, 5.6)], "f0962e", 2)
    q.limb((-7, 7), (8, 7.4), 2.3, 2.1, "3a8ad0", bias=.1); q.limb((-5, 7.4), (-12 + sin(w) * 1.4, 13), 2.1, 1.3, "3a8ad0", bias=-.05)
    O.limb((-7, -21), (-12 + k * 14, -9 - abs(k) * 8 - sin(w) * 2), 3.6, 1.8, n, bias=.12); return f
# ---------- 용암바위 ----------
def fslime(c, p):
    w, k, run = base(p); f = slime(c, p); top = (np.argwhere(f.a)[:, 0].min() - P) / K; x = CX + k * 8
    g = Fig(); flame(g, x - 1, top + 5, w, 1.1); flame(g, x - 7, top + 8, w + 1, .7); flame(g, x + 6, top + 8, w + 2, .7) if c.get("fire") else None
    if not c.get("fire"): return f
    m = f.a; g.c, e = g.c, m; g.a |= m; g.mat[m] = f.mat[m]; g.lv[m] = f.lv[m]; g.lock[m] = f.lock[m]; g.lock[~m & g.a] = True; return g
def blob(c, p):
    f = slime(c, p); w, k, run = base(p); x = CX + k * 8; ys = np.argwhere(f.a)[:, 0]; t, b = (ys.min() - P) / K, (ys.max() - P) / K; h = b - t
    for (u, v, r) in ((-8, .3, 4), (-1, .14, 4.6), (7, .24, 3.6), (-10, .7, 3.4), (-3, .62, 3), (10, .66, 3)): f.poly([(x + u + cos(a) * r * (1 + .2 * sin(a * 3 + u)), t + h * v + sin(a) * r * .8 + 2) for a in np.arange(0, 6.2, .9)], "4a3230", np.where(Y < t + h * v + 1.6, 3, 2))
    return f
def crab(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; d = "6a2a2a"; y = FY - 13 + (sin(w * 2) * .8 if run else sin(w) * .4); x = CX - 1 + k * 3
    legs(f, (-17, -9, 9, 16), y + 2, 1.25, d, w, run, True, 5, 1.7); f.limb((x + 11, y - 2), (x + 19 + k * 4, y - 10 - max(0, -k) * 5), 2.6, 2.4, s, bias=-.35); f.ball((x + 21 + k * 4, y - 15 - max(0, -k) * 5), 5, 5.4, s, bias=-.3)
    f.ball((x - 1, y), 16.5, 10.4, s, bias=.02); f.ball((x - 1, y + 4), 14, 5.6, "e8a060", bias=0, spec=False); f.ball((x - 2, y - 5), 14.6, 8, "4a2c30", clip=Y < y - 2.4, bias=.05)
    for a, b in (((-12, -5), (-7, -8)), ((-7, -8), (-3, -5)), ((-3, -5), (3, -9)), ((3, -9), (8, -5)), ((-3, -5), (-4, -11))): f.line((x + a[0], y + a[1]), (x + b[0], y + b[1]), "ff8a2a", 4)
    for a, b in ((4, -.2), (9.6, .1)): f.limb((x + a, y - 3), (x + a + 1, y - 13), 1.2, 1, s, bias=b); f.ball((x + a + 1.4, y - 14), 2.6, 2.6, "f8f0da", bias=.2); f.dot(x + a + 1.8, y - 14.6, "14100a", 0)
    f.line((x + 5, y + 2.6), (x + 12, y + 2), "3a0c14", 1); legs(f, (-14, -5, 12), y + 3, 1.3, s, w + .8, run, False, 5, 2)
    e = (x + 17 + k * 9, y - 5 - max(0, -k) * 12 + max(0, k) * 5); f.limb((x + 8, y + 1), e, 3, 2.7, s, bias=.05); f.ball((e[0] + 4, e[1] - 4), 7, 7.6, s, .4, bias=.1)
    f.poly([(e[0] + 1, e[1] - 9), (e[0] + 3, e[1] - 19), (e[0] + 7.4, e[1] - 9)], s, 4); f.poly([(e[0] + 7, e[1] - 8), (e[0] + 13 - k, e[1] - 16), (e[0] + 11, e[1] - 4)], s, 3); f.line((e[0] + 6, e[1] - 9), (e[0] + 7, e[1] - 4), "3a0c14", 0); return f
def lizard(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; y = FY - 8 - max(0, k) * 3 + (sin(w * 2) * .6 if run else 0); x = CX + k * 6
    P = [(x - 9, y), (x - 17, y + 1 + sin(w)), (x - 24, y - 3 + sin(w + 1)), (x - 27, y - 11 + sin(w + 1.6))]; [f.limb(P[i], P[i + 1], 4.4 - i * 1.0, 3.4 - i * .9, s, ao=int(i == 0)) for i in range(3)]; flame(f, P[3][0], P[3][1] + 2, w, .95)
    def lg(d, ph, bk): t = x + d + (cos(w + ph) * 5 if run else k * (4 if d > 0 else -4)); kn = (x + d + (-3 if d < 0 else 3), y + 1); f.limb((x + d, y + 1), kn, 3, 2.4, s, bias=-.35 * bk); f.limb(kn, (t, FY - 1.6 - (max(0, -sin(w + ph)) * 3 if run else 0)), 2.4, 1.6, s, bias=-.35 * bk); [f.dot(t + a, FY - 1 - (max(0, -sin(w + ph)) * 3 if run else 0), "3a1a20", 3) for a in (0, 2, 4)]
    lg(-5, pi, 1); lg(10, 0, 1); f.limb((x - 8, y - 1), (x + 9, y - 1.6), 6, 5.6, s, bias=.05); f.limb((x - 6, y + 3), (x + 9, y + 2.6), 2.8, 3, c["belly"], bias=.12); lg(-8, 0, 0); lg(7, pi, 0)
    for i in range(6): f.poly([(x - 11 + i * 3.8, y - 6), (x - 9.6 + i * 3.8, y - 10.6), (x - 7.4 + i * 3.8, y - 6)], "ffb23a", 4)
    for (a, b) in ((-5, -3), (0, -1), (4, -4)): f.ball((x + a, y + b), 1.6, 1.2, "8a2420", ao=0)
    q = Loc(f, (x + 15, y - 6), .05 - k * .2); q.limb((-6, 4), (0, 1), 5, 5, s); q.ball(0, 0, 6.4, 5.4, s, bias=.1); q.ball(6, 1.4, 5.4, 3.6, s, bias=.1, ao=0); q.ball(1.8, -3, 2.4, 2.4, "ffe04a", bias=.3); q.line((2, -4.4), (2, -2), "14100a", 0); q.dot(10, 0, "3a1a20", 1, 1); q.line((2, 3), (10.6, 2.4), s, 0)
    if k > .3: q.poly([(3, 3), (11, 3), (9.6, 7), (3, 6)], "8a1a20", 1); f.glow.append(q.P(15, 3) + (3 + k * 2, "ff8a2e"))
    return f
def hound(c, p):
    f = wolf(c, p); w, k, run = base(p); m = f.a.copy(); g = Fig(); g.fur = f.fur; hx = p["hip"][0] - 1; by = FY - 19 - k * 5
    for i, (a, b) in enumerate(((-9, -5), (-4, -7), (1, -8), (6, -10), (11, -11))): flame(g, hx + a, by + b, w + i, .85)
    flame(g, hx - 28, by + 3 + sin(w - .8) * 2, w, .9); g.a |= m; g.mat[m] = f.mat[m]; g.lv[m] = f.lv[m]; g.lock[m] = f.lock[m]
    for a, b in (((-10, 0), (-6, 3)), ((-6, 3), (-2, 0)), ((2, 2), (6, -2)), ((6, -2), (9, 1))): g.line((hx + a[0], by + b[1] + 1), (hx + b[0], by + a[1] + 1), "ff8a2a", 4, (c["skin"],))
    return g
def dragon(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; d = c["dark"]; b = c["belly"]; x = CX - 2 + k * 2; y = FY - 19 + (sin(w * 2) * .7 if run else sin(w) * .5); fl = sin(w) * .22
    def wing(ox, bi, z):
        o = (x + ox, y - 7); e = Loc(f, o, fl + (-.25 if k < 0 else .1 * k)); T = [(-6 * z, -22 * z), (-28 * z, -20 * z), (-25 * z, -9 * z), (-22 * z, -11 * z), (-19 * z, -2), (-14 * z, -6), (-10 * z, 3), (0, 1)]
        e.poly([(0, -2)] + T, c["wing"], np.where((X * 1.1 + Y * .4) % 7 < 3.4, 2, 3) + bi); [e.limb((-6 * z, -22 * z), q_, 1.4, .6, d, bias=.1 + bi * .2) for q_ in (T[1], T[2], T[4], T[6])]; e.limb((0, 0), (-6 * z, -22 * z), 2.6, 1.6, d, bias=.12 + bi * .2); e.poly([(-7 * z, -21 * z), (-6 * z, -27 * z), (-4 * z, -21 * z)], "f0e4c8", 4)
    wing(7, -1, .78); P = [(x - 10, y + 3), (x - 18, y + 10), (x - 25, y + 12 + sin(w)), (x - 29, y + 5 + sin(w + 1) * 1.4)]; [f.limb(P[i], P[i + 1], 6 - i * 1.7, 4.3 - i * 1.5, s, ao=int(i == 0)) for i in range(3)]; None if c.get("nofire") else flame(f, P[3][0], P[3][1] + 2, w, .9)
    def lg(dx, ph, bk, hind): t = x + dx + (cos(w + ph) * 4.4 if run else 0) + (k * 4 if not hind else 0); up = max(0, -sin(w + ph)) * 3 if run else max(0, k) * (5 if not hind else 0); kn = (x + dx + (-3 if hind else 2.6), y + 9); f.limb((x + dx, y + 2), kn, 6 if hind else 4.4, 3.4, s, bias=-.35 * bk); f.limb(kn, (t, FY - 2.4 - up), 3.2, 2.6, s, bias=-.35 * bk); f.limb((t - .5, FY - 1.8 - up), (t + 3.6, FY - 1.6 - up), 2, 1.7, s, bias=-.35 * bk); [f.dot(t + a, FY - 1 - up, "f0e4c8", 4 - bk) for a in (1.6, 3.6, 5.6)]
    lg(-6, pi, 1, 1); lg(11, 0, 1, 0); f.limb((x - 9, y + 1), (x + 9, y - 2), 9, 8.6, s, bias=.03); f.limb((x - 6, y + 6), (x + 11, y + 2), 4.4, 5, b, bias=.1); [f.line((x - 8 + i * 3.6, y + 3), (x - 7 + i * 3.6, y + 10), b, 1, (b,)) for i in range(6)]; lg(-9, 0, 0, 1); lg(8, pi, 0, 0)
    hd = (x + 20 + k * 7, y - 22 + max(0, k) * 9 + sin(w) * .8); N = [(x + 9, y - 4), (x + 15, y - 9), (x + 14 + k * 4, y - 18 + max(0, k) * 5), hd]
    for i in range(3): f.limb(N[i], N[i + 1], 7 - i * 1.0, 6 - i * .8, s, ao=int(i == 0), bias=.04); f.limb((N[i][0] + 2.6, N[i][1] + 2), (N[i + 1][0] + 2.4, N[i + 1][1] + 2), 3.4 - i * .5, 3 - i * .5, b, ao=0, bias=.1)
    for i in range(6): t = i / 5; j = min(2, int(t * 3)); u = t * 3 - j; a = (N[j][0] + (N[j + 1][0] - N[j][0]) * u - 5.4 + i * .3, N[j][1] + (N[j + 1][1] - N[j][1]) * u - 2.6); f.poly([(a[0] - 2, a[1] + 2), (a[0] - 4.6, a[1] - 3.4), (a[0] + 2, a[1])], "ffb23a", 4)
    q = Loc(f, hd, .12 + k * .1)
    for (a, bi) in ((2.4, -.2), (-1.6, .1)): q.limb((a - 2, -4), (a - 9, -8), 2, 1.5, "f0e4c8", bias=bi); q.limb((a - 9, -8), (a - 13, -14), 1.5, .4, "f0e4c8", bias=bi)
    o = max(0, k); q.poly([(1, 2), (14, 3 + o * 5), (12, 6 + o * 5), (0, 7)], s, 2); q.poly([(2, 1), (14, 2), (12.6, 3 + o * 4)], "8a1a20", 1); q.ball(0, 0, 7, 6, s, bias=.1); q.poly([(2, -4), (14, -2), (15.6, 0), (15, 2.6), (2, 3)], s, np.where(Y < q.P(8, -.6)[1], 4, 3)); q.poly([(1.6, -2.6), (6.4, -1.4), (5.6, .4), (2, 0)], "1a0a08", 0); q.line((3, -1.4), (5.6, -.6), "ffe04a", 5); q.line((1, -3.4), (7, -2), s, 1); q.dot(13.6, -.8, "3a1010", 0); [q.poly([(a, 2.4), (a + 1.6, 2.4), (a + .8, 5)], "ffffff", 5) for a in (6, 9.4, 12.4)]; [q.poly([(-4, a), (-9, a + 2.4), (-3, a + 3)], d, 3) for a in (-1, 3)]
    if k > .5: f.glow.append(q.P(19, 5) + (4 + k * 3, "ff8a2e"))
    wing(-3, 0, .9); return f
# ---------- 묘지 ----------
def ghost(c, p):
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 9; y = FY - 24 + sin(w) * 2; n = 12; A = []
    for i in range(n + 1): t = i / n; A.append((x - 12 + t * 23 - 4 * (1 - t) * .6 + sin(w) * .8, FY - 6 + sin(w * 1 + i * 1.5) * 2 - (i % 2) * 4 + t * -2))
    body = [(x - 11, y + 2), (x - 9, y - 9), (x - 3, y - 14), (x + 4, y - 14), (x + 10, y - 9), (x + 12, y + 2)]; u = (X - x) / 12; f.poly(body + A[::-1], s, np.clip(dg(-u * .7 - (Y - y) * .012 + .3 + np.sin(X * .6 + w) * .16 * (Y > y + 6), [-.75, -.2, .3, .8]) + .5, 0, 4.5)); f.ball((x + .4, y - 4), 11.4, 11, s, bias=.1)
    if c.get("hood"):
        f.ball((x + 3.6, y - 3), 7.4, 8.4, "0c0a14", spec=False, bias=-.6); [f.ball((x + a, y - 3.6), 1.5, 1.5, c["eye"], bias=.6, ao=0) for a in (3, 7.6)]; f.poly([(x - 9, y - 9), (x - 14, y - 15), (x - 3, y - 14)], s, 3)
        for d, b in ((4, -.3), (-3, .1)): h = (x + 12 + d + k * 7, y + 4 + d * .4 - max(0, -k) * 14); f.limb((x + d, y + 5), h, 3.4, 3, s, bias=b); [f.limb(h, (h[0] + 5, h[1] + a), .9, .5, "c8c0d8", bias=b) for a in (-2.6, .4, 3.4)]
        f.limb((x - 6, y + 9), (x + 9, y + 9), 1.2, 1.2, "8a8298")
    else:
        eyes(f, x + 2.4, y - 5, gap=5, r=1.8, h=3); f.ball((x + 5.4, y + 2), 2 + max(0, k) * 1.4, 2.4 + max(0, k) * 2.4, "2a2a44", bias=-.6, spec=False, ao=0)
        for d, b in ((5, -.2), (-4, .1)): f.limb((x + d, y + 6), (x + d + 8 + k * 4, y + 4 - max(0, -k) * 10 + sin(w + d) * 1.5), 3.2, 1.8, s, bias=b)
    return f
def tomb(c, p):
    f = Fig(); w, k, run = base(p); s = "8c90a4"; b = abs(sin(w)) * 3 if run else 0; O = Loc(f, (CX - 1 + k * 4, FY - 1 - b), (sin(w) * .07 if run else sin(w) * .02) + k * .3)
    f.ball((CX - 1, FY - 1), 17, 4, "5a4636", clip=Y < FY, bias=0, spec=False); n = np.random.RandomState(5).rand(S, S) * .5
    O.poly([(9, 0), (9, -30), (6, -37), (14, -34), (16, -27), (16, -1)], s, 1); O.poly([(-12, 0), (-12, -28), (-9, -35), (-3, -38.6), (5, -38.6), (11, -34), (12.6, -27), (12.6, 0)], s, 2.7 + n - (Y - O.o[1] + 34) * .02); O.line((-11.4, -1), (-11.4, -28), s, 4.5, (s,)); O.line((-9, -34), (-3, -37.6), s, 5, (s,)); O.line((-3, -37.8), (5, -37.8), s, 5, (s,))
    for a, e in (((0, -34), (0, -25)), ((-4, -31), (4, -31))): O.limb(a, e, 1, 1, s, bias=-.6)
    for a, e in (((-9, -20), (-5, -15)), ((-5, -15), (-8, -9)), ((10, -14), (6, -9))): O.line(a, e, s, .5, (s,))
    for a in (1, 7.6): O.ball(a, -20, 2.6, 2.6, "1a1428", bias=-.6, spec=False); O.ball(a + .4, -20, 1.5, 1.5, "b46aff", bias=.6, ao=0)
    O.poly([(-1, -14), (9, -14.4), (8, -9 + k * 2), (0, -9 + k * 2)], "1a1428", 0); [O.poly([(a, -14), (a + 2, -14), (a + 1, -11.4)], s, 4) for a in (0, 3, 6)]
    for (a, r) in ((-10, 4), (-5, 3), (-12, 3)): O.ball(a, -2, r, r * .8, "5a9a4a", bias=0, spec=False)
    h = (CX + 17 + k * 9, FY - 11 - max(0, -k) * 12 + sin(w)); f.limb((CX + 15, FY - 1), h, 2.4, 2, "d8d0bc"); [f.limb(h, (h[0] + a, h[1] + e), 1.1, .6, "d8d0bc") for a, e in ((-3, -5), (0, -6), (3, -5), (5, -2))]; return f
B = dict(beast=1); Hm = dict(make=human)
heropix.MON.update({
 "mushroom": dict(B, make=shroom, skin="d8382e", spot="f8f0da"), "poison_mushroom": dict(B, make=shroom, skin="7a3ab8", spot="a8f04a", puff="b8f06a"),
 "spider": dict(B, make=spider, skin="4a3a4e", dark="3a2c40", mark="d8382e", eye="ff4a3a"), "spider_queen": dict(B, make=spider, skin="6a3a7a", dark="4a2a5a", mark="ff6ab0", eye="ff6ad0", crown=1),
 "toxic_frog": dict(B, make=frog, skin="e8b82a", belly="f8ecc0", spot="6a3ab0"), "moth": dict(B, make=moth, skin="a8845a", wing="c8aa78", mark="8a5aa8", fluff="f0e2c0"),
 "maneater_flower": dict(B, make=flower, skin="d8302e", petal="e86aa0"), "elder_treant": dict(B, make=treant, leaf="4a9a42", fruit="f06a8a"),
 "scorpion": dict(B, make=scorpion, skin="d89a3a", dark="8a5a2a"), "jackal": dict(make=wolf, skin="c89a5e", dark="6a4a34"), "snake": dict(B, make=snake, skin="4aa83e", belly="e8e0a0", mark="1e5a34"),
 "mummy": dict(Hm, head="mummy", wrap="e0d4b0", band="b89a5a", wrapt=1, torso="e0d4b0", arm="e0d4b0", fore="e0d4b0", glove="d0c29a", thigh="e0d4b0", shin="e0d4b0", boot="c0b088", kilt="b89a5a", w=.96, wp=None, reach=1, atk="throw"),
 "soldier_ant": dict(B, make=ant, skin="b8382a", dark="6a2020"), "rat": dict(B, make=rat, skin="8a7a7e", belly="c8b8b4"),
 "minotaur_lord": dict(Hm, head="bull", skin="8a4a2a", torso="8a4a2a", arm="8a4a2a", fore="leather", glove="8a4a2a", thigh="6a3820", shin="6a3820", boot="2a1a18", kilt="5a3a28", strap="leather", belt="gold", pad="steel", cape="7a2420", armw=1.5, legw=1.35, w=1.2, wp="staff", tip="axe", arc=1, heady=-1, holdx=5),
 "sand_worm": dict(B, make=worm, skin="d0a468"),
 "snow_rabbit": dict(B, make=rabbit, skin="e4eaf6"), "snowman": dict(B, make=snowman), "frost_wolf": dict(make=wolf, skin="a8c4e8", dark="5a86c8"), "penguin": dict(B, make=pengo),
 "ice_golem": dict(Hm, head="golem", skin="7ab8ec", torso="7ab8ec", arm="7ab8ec", fore="9ad4f8", glove="b8e8ff", thigh="5a94cc", shin="7ab8ec", boot="5a94cc", crack="e8ffff", kilt="4a80b8", spike="d0f4ff", armw=1.5, legw=1.4, w=1.2, wp=None, atk="throw", ice=1),
 "yeti": dict(Hm, head="yeti", skin="cfdaf0", fuzz=1, torso="cfdaf0", arm="cfdaf0", fore="cfdaf0", glove="7a9ac8", thigh="b8c8e4", shin="cfdaf0", boot="7a9ac8", belly="eef4ff", armw=1.6, legw=1.4, w=1.2, wp=None, crouch=3),
 "frost_giant": dict(Hm, head="paladin", helm="8ac8f0", horn=1, plume="e8f4ff", torso="5a94d8", arm="9ac0e8", fore="8ac8f0", glove="9ac0e8", thigh="mail", shin="8ac8f0", boot="3a6ab0", knee="8ac8f0", pad="8ac8f0", plate=1, tab="e8f4ff", belt="gold", fur="ffffff", cape="2a4a90", capehem="ffffff", armw=1.4, legw=1.25, w=1.16, wp="staff", tip="spear", tipc="a8f0ff", wood="5a86c8", atk="thrust"),
 "frost_empress": dict(Hm, head="hair", hair="e8f4ff", crown=-7, crownm="8adcff", fem=1, eyec="5ac8ff", torso="5aa0e0", arm="d8ecff", fore="8ac8f4", glove="skin", sleeve=1, thigh="mail", shin="6a8ab8", boot="6a8ab8", robe="5aa0e0", robetrim="ffffff", front="e8f8ff", belt="8adcff", collar="8adcff", fur="ffffff", cape="2a5ab0", capehem="ffffff", w=.92, wings=("ice", "8ad8ff"), wp="staff", tip="ice", tipc="6ae0ff", wood="8a9cc0", atk="cast"),
 "fire_slime": dict(B, make=fslime, skin="f0662a", fire=1), "magma_blob": dict(B, make=blob, skin="e8702a"), "lava_crab": dict(B, make=crab, skin="d8482e"), "salamander": dict(B, make=lizard, skin="e8702e", belly="f8d890"),
 "imp": dict(Hm, head="imp", skin="d8403a", torso="8a2a34", arm="d8403a", fore="d8403a", glove="d8403a", thigh="6a2030", shin="4a1826", boot="2a1220", kilt="4a1826", belt="leather", tails=1, tail="d8403a", tailw=1.5, tailtip="2a1220", wings=("bat", "8a2430"), crouch=4, w=.86, wp="staff", tip="spear", tipc="ff8a2e", wood="3a2430", atk="thrust"),
 "hellhound": dict(make=hound, skin="4a3438", dark="2a1c22"), "magma_titan": dict(Hm, head="golem", skin="5a3e3e", torso="5a3e3e", arm="5a3e3e", fore="d8542a", glove="ff8a2a", thigh="4a3234", shin="5a3e3e", boot="3a282c", crack="ffb23a", kilt="3a2428", belt="gold", spike="ff8a2a", armw=1.7, legw=1.5, w=1.26, wp=None, atk="throw", orb="ff9a2a", fire=1),
 "inferno_dragon": dict(B, make=dragon, skin="b8322a", dark="5a1a24", belly="f0b060", wing="7a2430"),
 "skeleton": dict(Hm, head="skull", torso="3a3444", ribs=1, arm="e6dfc8", fore="e6dfc8", glove="e6dfc8", armw=.72, legw=.7, thigh="e6dfc8", shin="e6dfc8", boot="cfc6aa", kilt="4a4458", belt="leather", w=.88, wp="sword", blade="a8a890", arc=1),
 "zombie": dict(Hm, head="hair", style="short", skin="7aa85a", hair="3a4034", eyec="ffe04a", torso="4a4a78", arm="4a4a78", fore="7aa85a", glove="7aa85a", thigh="4a3e38", shin="7aa85a", boot="3a2e2a", kilt="4a3e38", belt="leather", w=.98, wp=None, reach=1, atk="throw"),
 "ghoul": dict(make=gob, skin="9aa89a", wpn="claw", ghoul=1), "ghost": dict(B, make=ghost, skin="dfe6fa"), "wraith": dict(B, make=ghost, skin="4a3a78", hood=1, eye="c87aff"), "tombstone": dict(B, make=tomb),
 "lich_king": dict(Hm, head="skull", crown=-8, crownw=7, torso="4a2e80", arm="4a2e80", fore="5a3a98", glove="e6dfc8", sleeve=1, thigh="mail", shin="mail", boot="2a2240", robe="3e2670", robetrim="gold", front="6ad8ff", robel=19, belt="gold", collar="gold", mantle="2a1c50", cape="2a1c50", capehem="gold", w=1.05, wp="staff", tip="skull", tipc="6ad8ff", wood="4a3a5a", atk="cast"),
 "archlich": dict(Hm, head="skull", crown=-8, crownw=7, torso="262036", arm="262036", fore="362a50", glove="e6dfc8", sleeve=1, thigh="mail", shin="mail", boot="1a1628", robe="221c34", robetrim="b46aff", front="b46aff", robel=19, belt="gold", collar="gold", pad="gold", cape="1c1630", capehem="b46aff", w=1.05, wings=("bat", "5a3a90"), wp="staff", tip="scythe", tipc="c89aff", wood="4a3a5a", atk="cast"),
 "thunder_king": dict(Hm, head="hair", style="fire", hair="f8d04a", hair2="fff0a0", crown=-9, crownw=5, band="gold", torso="gold", arm="mail", fore="gold", glove="gold", thigh="mail", shin="gold", boot="gold", knee="gold", pad="gold", plate=1, tab="2a5ab8", belt="leather", collar="gold", cape="2a4ab8", capehem="gold", w=1.05, wings=("feather", "a8e8ff"), wp="sword", blade="8ae8ff", arc=1),
})
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
