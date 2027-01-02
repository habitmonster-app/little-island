# 다이스 원정대 새 길 3묶음 몬스터 (2027-01-03): 폭포 계곡, 갈대 강 나룻배
# 사용: HERO_K=.72 python3 monpix7.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45
import heropix, monpix, monpix5, monpix6
from heropix import *
from monpix import base, eyes, legs
from monpix5 import mx, chain, leaf, gem, wingf, turtle, bird
sin, cos, pi = math.sin, math.cos, math.pi
# ================= 폭포 계곡 =================
def drop(c, p):
    """물방울 정령: 물방울 몸에 작은 잎 모자. 통통 튀다가 몸을 납작하게 눌렀다 물을 튀겨요"""
    f = Fig(); w, k, run = base(p); j = abs(sin(w)) * 4 if run else 0; sq = (1 - abs(sin(w))) * .12 if run else sin(w) * .03
    sq += max(0, -k) * .25 - max(0, k) * .1; x = CX + k * 8; y = FY - 8 - j; s = c["skin"]
    f.ball((x, y), 7.6 * (1 + sq), 7.4 * (1 - sq), s, bias=.08); f.poly([(x - 5, y - 4), (x + 1 + k * 2, y - 15 * (1 - sq)), (x + 5, y - 4)], s, 3)
    f.ball((x + 1, y + 2), 5, 3.6, c["deep"], bias=.2, spec=False, ao=0); f.ball((x - 3, y - 3), 1.6, 2.6, "ffffff", -.4, bias=.6, ao=0, spec=False)
    leaf(f, x + 1 + k * 2, y - 15 * (1 - sq) - 1, 2.2, c["leaf"], -.6 + sin(w) * .2)
    eyes(f, x + 1.4, y - 1, m="1a3050", gap=4, r=1.1, h=1.7); f.dot(x + 4, y + 2.4, "3a5a8a", 0)
    if k > .4: [f.dot(x + 9 + i * 2.6, y - 3 + i * 2 - (k - .4) * 6, "d8f4ff", 5) for i in range(3)]
    return f
def tortoise(c, p):
    """이끼 거북: 높은 등딱지 위에 고사리와 작은 꽃이 자라요"""
    f = turtle(c, p); w, k, run = base(p); R = c["R"]; x = CX - 3 + k * 4; y = FY - 5 - (abs(sin(w)) * .6 if run else 0); top = y - 4 - R * .72
    f.ball((x, top + 2), R * .8, R * .3, c["moss"], clip=Y < top + 2.4, bias=.12)
    for i, (a, h, lean) in enumerate(((-5, 9, -.5), (-1, 11, -.15), (3, 8, .35))):
        b = (x + a, top + 1); P = [b, (b[0] + lean * 3, b[1] - h * .5), (b[0] + lean * 7 + sin(w + i) * .5, b[1] - h)]; chain(f, P, [1, .8, .5], c["fern"], bias=.1, ao=0)
        for t in (.35, .6, .85): e = mx(P[0], P[2], t); [f.limb(e, (e[0] + d * (2.6 - t * 1.6), e[1] - 1.4), .6, .3, c["fern"], bias=.2, ao=0) for d in (-1, 1)]
    for (a, b, m) in ((6, 0, "ffd0e0"), (-8, 1, "fff0a0"), (1, -1, "ffffff")): f.ball((x + a, top + b), 1.3, 1.2, m, bias=.5, ao=0); f.dot(x + a, top + b, "ffd24a", 5)
    return f
def kingfisher(c, p):
    """물총새: 파란 등, 주황 배, 긴 부리. 물 위로 날아와 쏜살같이 내리꽂아요"""
    f = bird(c, p); w, k, run = base(p); G = c.get("size", 1.0); dv = max(0, k); x = CX + k * 10; y = FY - 30 + sin(w) * 2 + dv * 14 - max(0, -k) * 4
    q = Loc(f, (x + 7.4 * G, y - 2.4 * G), .05 + dv * .4); q.poly([(2.4 * G, -1 * G), (11 * G, .8 * G), (2.4 * G, 1.4 * G)], c["beak"], 4); q.ball(-.6 * G, 1.2 * G, 1.6 * G, 1.2 * G, "ffffff", bias=.3, ao=0, spec=False)
    q.dot(1.6 * G, -1.2 * G, "14100a", 0); q.dot(1.2 * G, -1.8 * G, "ffffff", 5, 1)
    return f
def squirrel(c, p):
    """날다람쥐: 팔다리 사이 막을 펴고 바람을 타고 내려와요. 큰 꼬리, 큰 눈"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; dv = max(0, k); x = CX + k * 9; y = FY - 24 + sin(w) * 2.4 + dv * 12 - max(0, -k) * 3; an = -.15 + dv * .35
    O = Loc(f, (x, y), an)
    P = [O.P(-6, 0)] + [O.P(-9 - i * 3.4, -1 - i * 2.2 + sin(w + i * .6) * 1.2 - i * i * .3) for i in range(1, 5)]
    for i in range(4): f.limb(P[i], P[i + 1], [1.6, 3, 3.6, 3.2][i], [3, 3.6, 3.2, 2][i], c["tail"], bias=.1, ao=int(i == 0))
    fl = sin(w * 2) * .8
    O.poly([(-7, -1), (-9, 7 + fl), (9, 8 + fl), (9, 0), (6, -3), (-4, -3)], c["web"], np.where(Y > O.P(0, 3)[1], 2, 3))
    for e in ((-9, 7 + fl), (9, 8 + fl)): f.ball(O.P(*e), 1.2, 1, s, bias=-.2)
    O.ball(0, 0, 6.6, 4.2, s, bias=.06); O.ball(1.6, 1.8, 4.4, 2.2, c["belly"], bias=.15, spec=False)
    q = Loc(f, O.P(7.4, -2), an * .5); q.ball(0, 0, 3.8, 3.4, s, bias=.12); q.ball(2.4, 1.4, 1.8, 1.4, c["belly"], bias=.2, ao=0); q.dot(4.2, 1, "2a1a20", 4)
    q.poly([(-2.6, -2), (-3, -6), (0, -2.6)], s, 3); q.ball(1.4, -.8, 1.5, 1.6, "14100a", bias=-.5, ao=0, spec=False); q.dot(1, -1.4, "ffffff", 5, 1); q.line((-1, .4), (-3, -1), "14100a", 1)
    return f
def hd_kappa(q, p, c):
    s = c["skin"]; hr = c.get("hairc", "2a5a6a")
    q.limb((-.6, 5), (-.6, 8.6), 2.2, 2.4, s, bias=-.35); q.ball(.6, .6, 6.4, 6.2, s, bias=.12)
    q.poly([(3, 2.4), (9.4, 3.4), (7.6, 5.6), (3, 5)], c.get("beak", "f0c040"), np.where(Y < q.P(0, 4)[1], 4, 3)); q.line((3.6, 4.2), (8.6, 4), "3a2a1a", 1)
    q.ball(3, -.4, 1.8, 2, "ffffff", bias=.3, ao=0); q.ball(3.6, -.2, 1, 1.3, "14100a", bias=-.6, ao=0, spec=False); q.dot(3, -1, "ffffff", 5, 1)
    for i in range(7): a = pi * .9 + i * .33; q.limb((cos(a) * 5.4, sin(a) * 4 - 2.6), (cos(a) * 7.6, sin(a) * 5 - 1.4 + abs(i - 3) * .3), 1.1, .5, hr, bias=.1)
    q.ball(0, -5, 5, 1.6, "e8f0f4", bias=.3); q.ball(0, -5.6, 3.6, .9, "8adcff", bias=.6, ao=0, spec=False); q.f.glow.append(q.P(1, -5.6) + (.8, "bff0ff"))
def hd_frog(q, p, c):
    s = c["skin"]; q.limb((-.6, 4), (-.6, 8), 2.2, 2.6, s, bias=-.35); q.ball(.6, 1, 7.6, 5.6, s, bias=.12); q.ball(2.4, 3.4, 5.6, 2.6, c.get("belly", "e8f0b0"), bias=.2, spec=False, ao=0)
    for d in (-1.8, 3.8): q.ball(d, -4, 3, 3, s, bias=.15); q.ball(d + .6, -4.2, 2.2, 2.2, "f8f4e8", bias=.3, ao=0); q.ball(d + 1.1, -4, 1.3, 1.4, "14100a", bias=-.6, ao=0, spec=False); q.dot(d + .4, -5, "ffffff", 5, 1)
    q.limb((2, 3), (5, 4.4), .5, .5, "2a3a1a", bias=-.5, ao=0); q.limb((5, 4.4), (8, 2.8), .5, .5, "2a3a1a", bias=-.5, ao=0); q.dot(6.6, 1.2, "f09a8a", 3); q.dot(7.6, 1.2, "f09a8a", 3)
    h = c.get("hat", "e8c878"); q.limb((-10, -6), (10, -6.4), 1.2, 1, h, bias=.2); q.ball(0, -7.4, 5.4, 2.6, h, top=-1.4, bias=.15); q.limb((-5, -7.2), (5, -7.4), .6, .6, c.get("band", "c8322e"), ao=0)
    for a in (-9, -6, -3, 0, 3, 6, 9): q.line((a, -6.6), (a * 1.04, -5.6), h, 1)
def wp_pole(q, c, p):
    wd = c.get("wood", "a8904a"); q.limb((-22, 0), (20, 0), .9, .9, wd)
    for x in (-12, -2, 8, 17): q.limb((x, -1), (x, 1), .9, .9, "6a5a2a")
    q.limb((19, 0), (20, 4), .3, .3, "3a2a1a", ao=0); q.poly([(18.4, 4), (21.6, 4), (21.2, 8), (18.8, 8)], "ffd27a", 5); q.limb((18.2, 4), (21.8, 4), .7, .7, "3a2a2a"); q.limb((18.4, 8.2), (21.6, 8.2), .7, .7, "3a2a2a"); q.f.glow.append(q.P(20, 6) + (1.4, "ffd27a"))
heropix.HEAD.update(kappa=hd_kappa, frog=hd_frog); HEAD.update(heropix.HEAD); heropix.WP["pole"] = wp_pole; WP["pole"] = wp_pole
def dragon(c, p):
    """폭포 수호룡: 폭포를 타고 오르는 긴 용. 금빛 갈기와 수염, 발에 물의 구슬"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 3 + k * 4; y = FY - 30 + sin(w) * 1.6
    N = 13; P = []
    for i in range(N):
        t = i / (N - 1); P.append((x + 12 - t * 32 + max(0, k) * 4 * (1 - t), y - 4 + sin(t * 2 * pi * 1.1 + w) * (6 + t * 3) + t * 10 - max(0, k) * 3 * (1 - t)))
    R = [5.2, 5.4, 5.4, 5.2, 5, 4.6, 4.2, 3.8, 3.2, 2.6, 2, 1.4, .8]
    for i in range(1, N - 1, 2): f.poly([(P[i][0] - 2, P[i][1] - R[i] + 1), (P[i][0] - 3.6, P[i][1] - R[i] - 3.6), (P[i][0] + 1.4, P[i][1] - R[i] + .6)], c["mane"], 4)
    for (i, bk) in ((3, 1), (8, 1)): b = P[i]; t = (b[0] + 2 + sin(w + i) * 1.2, b[1] + R[i] + 4); f.limb(b, t, 1.6, 1.1, s, bias=-.4); [f.limb(t, (t[0] + d, t[1] + 1.6), .5, .3, "f0e8c0", ao=0) for d in (-1, 0, 1)]
    chain(f, P, R, s, bias=.06)
    for i in range(N - 1): f.line((P[i][0], P[i][1] + R[i] * .55), (P[i + 1][0], P[i + 1][1] + R[i + 1] * .55), c["belly"], 4, (s,))
    for i in range(1, N - 2, 2): f.dot(P[i][0], P[i][1] - R[i] * .2, s, 5, 1)
    f.poly([(P[-1][0], P[-1][1]), (P[-1][0] - 5, P[-1][1] - 4 + sin(w) * 2), (P[-1][0] - 4, P[-1][1] + 3)], c["mane"], 4)
    for (i, bk) in ((2, 0), (7, 0)): b = P[i]; t = (b[0] + 4 + max(0, k) * 3 * (i == 2), b[1] + R[i] + 3 - max(0, k) * 2 * (i == 2)); f.limb(b, t, 1.8, 1.2, s, bias=.1); [f.limb(t, (t[0] + 1.6, t[1] + d), .5, .3, "f0e8c0", ao=0) for d in (-1, 0, 1)]
    pe = (P[2][0] + 7 + max(0, k) * 4, P[2][1] + R[2] + 2 - max(0, k) * 3); f.ball(pe, 2.6, 2.6, c["pearl"], bias=.5, ao=0); f.glow.append(pe + (1.6 + max(0, k) * 1.4, c["pearl"]))
    hd = (P[0][0] + 5, P[0][1] - 4 - max(0, -k) * 2); q = Loc(f, hd, -.05 + k * .12)
    q.ball(0, 0, 5.4, 4.6, s, bias=.1); q.limb((2, 1.2), (10, 2.2), 3.2, 2.4, s, bias=.1); q.ball(10.4, 1.2, 1.8, 1.4, s, bias=.2); q.dot(11, .6, "14100a", 1)
    mo = max(0, k) * 2.4; q.poly([(3, 3.2), (11, 3.2 + mo * .4), (10, 5 + mo), (3, 4.8)], s, 2); q.line((4, 3.6), (10, 3.6 + mo * .3), "5a1a2a", 0)
    if k > .2: [q.dot(5 + i * 1.6, 3.8, "f8f4e0", 5) for i in range(3)]
    q.ball(3.6, -1.4, 1.6, 1.3, c["eye"], bias=.6, ao=0); q.line((3, -1.4), (4.4, -1.4), "14100a", 0); q.line((1.4, -3), (6, -2.4), "1a2a2a", 1); f.glow.append(q.P(3.6, -1.4) + (.9, c["eye"]))
    for sx, bi in ((-3, -.2), (0, .1)): chain(f, [q.P(sx, -3), q.P(sx - 4, -8), q.P(sx - 9, -10), q.P(sx - 11, -14)], [1.3, 1.1, .8, .4], c["horn"], bias=bi, ao=0); q.limb((sx - 5, -8.6), (sx - 5, -12), .7, .3, c["horn"], bias=bi, ao=0)
    for i in range(5): q.limb((-3, -1 + i * 1.4), (-9 - i * 1.2 + sin(w + i) * .8, -1 + i * 2.6), 1.3, .5, c["mane"], bias=.15)
    for d in (0, 1):
        W = [q.P(10, 2.6 + d * 1.6)]; [W.append(q.P(11 + i * 2.2, 3 + d * 3 + sin(w * 1.5 + i + d) * 1.6 + i * (1.6 if d else .4))) for i in range(1, 5)]; chain(f, W, [.5, .45, .4, .35, .3], c["mane"], bias=.3, ao=0)
    for i in range(4): a = (w * .6 + i / 4) % 1; f.dot(x - 20 + i * 12 + a * 4, y + 18 - a * 22, "d8f4ff", 5 - a * 2)
    return f
# ================= 갈대 강 나룻배 =================
def strider(c, p):
    """소금쟁이: 긴 다리 여섯으로 물 위를 스케이트 타듯 미끄러져요. 발끝마다 작은 물결"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 8 + (sin(w) * 1 if run else 0); y = FY - 8 - max(0, k) * 3
    for i, (sx, fx, bk) in enumerate(((-3, -18, 1), (0, -8, 1), (3, 12, 1), (-3, -15, 0), (0, -4, 0), (3, 16, 0))):
        kn = (x + sx + (fx - sx) * .45, y - 6 - (i % 3 == 1) * 2); ft = (x + fx + (sin(w + i) * 1.4 if run else 0) + (k * 4 if i % 3 == 2 else 0), FY - 1 - (k * 5 if i % 3 == 2 and k > 0 else 0))
        f.limb((x + sx, y), kn, .8, .6, s, bias=-.4 * bk, ao=0); f.limb(kn, ft, .6, .4, s, bias=-.4 * bk, ao=0)
        if i < 3 and not (i % 3 == 2 and k > 0): f.line((ft[0] - 2.4, FY), (ft[0] + 2.4, FY), c["ripple"], 5)
        if i == 2: f.line((x + 1, y - 1), (x + 1, y - 1), s, 1)
    f.limb((x - 6, y + .6), (x + 4, y - .4), 1.6, 2, s, bias=.08); f.line((x - 5, y - .8), (x + 3, y - 1.6), c["stripe"], 4)
    f.ball((x + 6, y - 1), 2, 1.8, s, bias=.12); f.dot(x + 7, y - 2, c["eye"], 5, 1); f.limb((x + 7, y - 2), (x + 12, y - 6), .3, .3, s, ao=0); f.limb((x + 7, y - 2), (x + 11, y - 7.6), .3, .3, s, ao=0)
    return f
def otter(c, p):
    """강 수달 도적: 눈가리개 두건을 쓰고 노를 들었어요. 노로 물을 철썩 쳐서 튀겨요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 1 + k * 6; j = abs(sin(w * 2)) * 1.6 if run else 0; y = FY - 14 - j
    P = [(x - 4, y + 9), (x - 10, FY - 2), (x - 15, FY - 4 + sin(w) * 1.2)]; chain(f, P, [2.6, 2, 1.2], s)
    for d, b in ((-2, -.3), (2, 0)): t = x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 2.4 if run else 0); f.limb((x + d * .7, y + 7), (t, FY - 1.6 - j * .3), 2.2, 1.6, s, bias=b); f.ball((t + 1.2, FY - 1.4 - j * .3), 2, 1.3, c["dark"], bias=b)
    f.limb((x, y + 7), (x + 1 + k * 2, y - 3), 5.4, 4.4, s, bias=.06); f.limb((x + 1.6, y + 6), (x + 3 + k * 2, y - 1), 2.8, 2.4, c["belly"], bias=.15)
    f.limb((x - 3, y - 2), (x + 3, y + 5), .8, .8, c["strap"], ao=0); f.ball((x - 5, y + 2), 2.6, 3, c["bag"], bias=.1)
    hd = (x + 3 + k * 3, y - 8); q = Loc(f, hd, k * .15); q.ball(0, 0, 4.6, 4, s, bias=.12); q.ball(3, 1.4, 2.8, 2, c["belly"], bias=.2, ao=0); q.dot(5.4, .6, "14100a", 1)
    q.ball(-3, -3.2, 1.3, 1.1, s, ao=0); q.limb((-4.6, -1.4), (4.6, -1.2), 1.3, 1.3, c["band"], bias=.1); q.dot(2.4, -1.2, "ffffff", 5); q.dot(2.8, -1.2, "14100a", 0); q.limb((-4.4, -1.4), (-8 + sin(w * 2), 1.4), .9, .4, c["band"])
    for dd in (-1, 1): q.line((4.6, 1.6 + dd * .4), (8, 1.2 + dd * 1.4), "e8e0d0", 4)
    sw = max(0, k); hh = (x + 7 + sw * 6, y - 1 - sw * 4 + max(0, -k) * 0); f.limb((x + 3, y - 2), hh, 1.6, 1.3, s, bias=.1)
    pq = Loc(f, hh, -1.35 + sw * 1.9 - max(0, -k) * .6); pq.limb((-9, 0), (10, 0), .8, .8, c["wood"]); pq.ball(13, 0, 4, 1.8, c["wood"], bias=.15)
    f.ball(hh, 1.5, 1.4, s, bias=.1)
    if k > .5: [f.dot(hh[0] + 12 + i * 2, FY - 4 - i * 2.6 - (k - .5) * 4, "d8f4ff", 5) for i in range(3)]
    return f
def koi(c, p):
    """비단잉어: 흰 몸에 주황 무늬, 긴 수염과 나풀거리는 꼬리. 물 위로 뛰어올라요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; a = (w % (2 * pi)) / (2 * pi) if run else .5; x = CX - 1 + k * 8; y = FY - 12 - sin(a * pi) * 9 * run + max(0, k) * 2
    an = (a - .5) * 1.2 * run + k * .15 - (0 if run else sin(w) * .05); O = Loc(f, (x, y), an)
    for i, (dy, L) in enumerate(((-3, 8), (3, 8), (0, 6))): O.poly([(-9, 0), (-12 - L + sin(w * 2 + i) * 1.6, dy * 2.4 - 1), (-14 - L * .7, dy * 1.4), (-11, dy * .4)], c["fin"], 3 - (i % 2))
    chain(f, [O.P(-11, 0), O.P(-5, -.4), O.P(1, -.6), O.P(7, 0), O.P(11, 1)], [1.6, 4, 5, 4.4, 2.6], s, bias=.06)
    for (a_, b, r, m) in ((-3, -2, 2.6, c["spot"]), (3, -2.4, 2.2, c["spot2"]), (6.6, -1.4, 1.6, c["spot"]), (-7, -.6, 1.4, c["spot2"])): O.ball(a_, b, r, r * .8, m, bias=.15, clip=None, ao=0)
    O.poly([(-1, -4), (-6, -8 - sin(w) * .8), (3, -4.6)], c["fin"], 3); O.poly([(2, 3), (-2, 7 + sin(w) * 1.2), (5, 3.6)], c["fin"], 2)
    O.dot(8.6, -1.2, "14100a", 0, 2); O.dot(8.2, -1.8, "ffffff", 5, 1)
    for dd in (0, 1): chain(f, [O.P(11, 1.6 + dd), O.P(13, 3.4 + dd * 1.6), O.P(14.6 + sin(w) * .6, 5 + dd * 2)], [.4, .35, .3], c["spot"], bias=.2, ao=0)
    if run and (a < .12 or a > .88): [f.dot(x + d, FY - 2 - abs(d) * .3, "d8f0ff", 5) for d in (-6, -3, 3, 6)]
    return f
def dfly(c, p):
    """물잠자리: 긴 꼬리, 큰 눈, 투명한 날개 넷. 제자리에 멈춰 떠 있다가 쏜살같이 날아와요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 10; y = FY - 26 + sin(w * .7) * 2 + max(0, k) * 8; fl = sin(w * 4) * .6
    for sg, d in ((-1, 0), (1, 3)):
        for L, an in ((15, .35), (13, -.15)):
            o = Loc(f, (x + d - 1, y - 1), pi + an + fl * sg * .4 + (.35 if sg < 0 else 0)); o.ball(L * .5, 0, L * .5, 1.8, c["wing"], bias=.5, spec=False, ao=0); o.line((1, 0), (L - 1, 0), c["vein"], 2, (c["wing"],))
    P = [(x - 2, y), (x - 8, y + .4), (x - 14, y + 1), (x - 20, y + 2 + sin(w) * .6)]; chain(f, P, [1.4, 1, .9, .7], s, bias=.2)
    for i in range(1, 4): f.dot(P[i][0], P[i][1] - .4, c["ring"], 5)
    f.ball((x + 1, y), 2.6, 2.2, s, bias=.12); f.ball((x + 4.6, y - .6), 2.2, 2.2, c["eye"], bias=.4, ao=0); f.dot(x + 4, y - 1.6, "ffffff", 5, 1)
    for d in (-1, 1): f.limb((x + 1 + d, y + 1.6), (x + 3 + d * 1.6 + max(0, k) * 2, y + 4.6), .4, .3, "2a2230", ao=0)
    f.glow.append((x + 4.6, y - .6, .7, c["eye"])); return f
def catfish(c, p):
    """강의 주인 메기: 강에서 솟은 큰 메기. 긴 수염 넷, 등에 이끼와 연잎, 작은 종"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 3 + k * 5; y = FY - 14 + sin(w) * 1.2 - max(0, k) * 3; mo = max(0, k) * 4
    f.poly([(x - 18, y + 2), (x - 27, y - 7 + sin(w) * 2), (x - 26, y + 7 + sin(w) * 2)], c["fin"], 2)
    f.poly([(x - 6, y - 9), (x - 14, y - 15 + sin(w + 1)), (x - 1, y - 10)], c["fin"], 3)
    chain(f, [(x - 20, y + 2), (x - 11, y), (x - 1, y - 1), (x + 8, y + 1)], [3, 8.4, 10.4, 10.6], s, bias=.05)
    f.ball((x - 2, y + 6), 13, 4.4, c["belly"], bias=.12, spec=False, ao=0, clip=Y > y + 3)
    for (a, b) in ((-12, -3), (-6, -6), (1, -7), (-9, 2)): f.dot(x + a, y + b, c["spot"], 1); f.dot(x + a + 1, y + b, c["spot"], 1)
    f.ball((x - 4, y - 9), 8, 2.6, c["moss"], clip=Y < y - 8, bias=.1)
    f.ball((x - 10, y - 10), 3.6, 1.2, c["pad"], bias=.2, spec=False); f.line((x - 10, y - 10.4), (x - 8, y - 11), c["fin"], 1); f.ball((x - 9.4, y - 12), 1.4, 1.6, "ffd0e0", bias=.5, ao=0)
    bx = x + 1; f.limb((bx, y - 10), (bx, y - 14), .4, .4, "8a6a4a", ao=0); f.poly([(bx - 1.8, y - 14), (bx, y - 16.6), (bx + 1.8, y - 14)], "c8322e", 3); f.ball((bx, y - 12.4), 1.6, 1.8, "gold", bias=.3); f.glow.append((bx, y - 12.4, 1, "ffd27a"))
    hd = (x + 11, y + 1); f.ball(hd, 9, 8.4 + mo * .2, s, bias=.08); f.ball((hd[0] + 4, hd[1] + 4), 6, 3, c["belly"], bias=.15, spec=False, ao=0)
    f.poly([(hd[0] + 2, hd[1] + 3), (hd[0] + 10.4, hd[1] + 1.6 - mo * .3), (hd[0] + 10.4, hd[1] + 4 + mo), (hd[0] + 3, hd[1] + 5)], "2a1420", 0)
    f.ball((hd[0] + 5, hd[1] - 3.4), 1.7, 1.6, c["eye"], bias=.6, ao=0); f.dot(hd[0] + 5.4, hd[1] - 3.4, "14100a", 0); f.glow.append((hd[0] + 5, hd[1] - 3.4, .9, c["eye"]))
    for (o, L, ph) in ((0, 1, 0), (2.4, .8, 1.3), (3.4, .6, 2.2), (-1.6, 1.15, .7)):
        b = (hd[0] + 7.6 - o * .4, hd[1] + 1.6 + o * .5); W = [b]; [W.append((b[0] + i * 2.5 * L + max(0, k) * i * .8, b[1] + sin(w * 1.2 + ph + i * .7) * 2 + i * 1.6 * (1 if o > 0 else -.6))) for i in range(1, 6)]
        chain(f, W, [1, .85, .7, .55, .45, .35], c["whisk"], bias=.15 if o <= 0 else -.2, ao=0)
    for i in range(3): f.dot(x - 10 + i * 10 + sin(w + i) * 2, y - 18 - ((w * 2 + i * 5) % 8), "d8f0ff", 5)
    return f
B = dict(beast=1); Hm = dict(make=human)
MON.update({
 # ---------- 폭포 계곡 ----------
 "drop_sprite": dict(B, make=drop, skin="6ac8f4", deep="3a98e0", leaf="6ac05a"),
 "moss_tortoise": dict(B, make=tortoise, R=10, skin="8a9a6a", shell="6a5a3a", rim="9a8a5a", moss="6a9a4a", fern="7ac05a"),
 "kingfisher": dict(B, make=kingfisher, mode="fly", skin="2a8ad0", wingc="1a6ab8", belly="f0903a", tailc="1a5aa0", headc="2a9ae8", beak="2a2230", tip="1a4a8a", size=1.0, fast=1),
 "glide_squirrel": dict(B, make=squirrel, skin="b89a7a", belly="f4e8d8", web="d8b890", tail="a88a6a"),
 "kappa": dict(Hm, head="kappa", skin="6ab87a", hairc="2a5a6a", beak="f0c040", torso="4a8a5a", arm="6ab87a", fore="6ab87a", glove="6ab87a", thigh="6ab87a", shin="6ab87a", boot="6ab87a", kilt="3a6a8a", belt="leather", cape="6a7a4a", capehem="c8b86a", capel=18, w=.95, wp="staff", tip="orb", tipc="8adcff", wood="6a8a4a", atk="cast"),
 "fall_dragon": dict(B, make=dragon, skin="3aa888", belly="e8e0b0", mane="ffd27a", horn="f4ecd0", pearl="bff4ff", eye="ffe08a"),
 # ---------- 갈대 강 나룻배 ----------
 "water_strider": dict(B, make=strider, skin="4a4a5a", stripe="c8b88a", eye="ffd24a", ripple="bfe8ff"),
 "otter_bandit": dict(B, make=otter, skin="8a5a3a", dark="4a2a1a", belly="e8d0b0", band="2a4a8a", strap="4a2a1a", bag="c8a06a", wood="b08a5a"),
 "koi": dict(B, make=koi, skin="f8f4ec", spot="f0702a", spot2="e03a2a", fin="ffd8c0"),
 "dragonfly": dict(B, make=dfly, skin="2a7ac8", ring="6ae0ff", eye="6ae08a", wing="e0f4ff", vein="8ab8d8"),
 "frog_boatman": dict(Hm, head="frog", skin="7ac85a", belly="e8f0b0", hat="e8c878", band="c8322e", torso="3a5a8a", arm="7ac85a", fore="7ac85a", glove="7ac85a", thigh="3a5a8a", shin="7ac85a", boot="7ac85a", kilt="6a8a3a", vest="c8322e", belt="leather", pouch="e8c878", w=.98, wp="pole", wood="a8904a", arc=0),
 "river_catfish": dict(B, make=catfish, skin="5a6a5a", belly="c8c8a0", fin="4a5a4a", spot="3a4a3a", moss="6a9a4a", pad="5aa85a", eye="ffe08a", whisk="3a4a3a"),
})
heropix.MON.update(MON)
NEW = "drop_sprite moss_tortoise kingfisher glide_squirrel kappa fall_dragon water_strider otter_bandit koi dragonfly frog_boatman river_catfish".split()
ELITE = ["kappa", "frog_boatman"]; BOSS = ["fall_dragon", "river_catfish"]
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
