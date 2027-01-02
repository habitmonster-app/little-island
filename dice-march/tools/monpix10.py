# 다이스 원정대 새 길 6묶음 몬스터 (2027-01-03): 눈 덮인 소나무 숲, 얼어붙은 호수
# 사용: HERO_K=.72 python3 monpix10.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45
import heropix, monpix, monpix5, monpix6, monpix7, monpix8, monpix9
from heropix import *
from monpix import base, eyes, legs
from monpix5 import mx, chain, leaf, gem, wingf, quad, HD4
sin, cos, pi = math.sin, math.cos, math.pi
# ================= 눈 덮인 소나무 숲 =================
def pinecone(c, p):
    """솔방울 정령: 비늘 솔방울 몸에 눈 모자. 통통 뛰고, 공격할 때 비늘을 세워 굴러요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; j = abs(sin(w)) * 3.4 if run else 0; x = CX + k * 7; y = FY - 10 - j; O = Loc(f, (x, y), k * .3 + (sin(w) * .08 if run else 0))
    for d, b in ((-2.6, -.3), (2.6, 0)): f.ball((x + d + (cos(w + (0 if d > 0 else pi)) * 1.6 if run else 0), FY - 1.4 - j * .3), 1.8, 1.4, c["dark"], bias=b)
    O.ball(0, 1, 6.4, 8, s, bias=.05)
    for i in range(5):
        for j_ in range(4 - abs(i - 2) // 2): a = -4.6 + j_ * 3.1 + (i % 2) * 1.5; b = -5 + i * 2.6; O.poly([(a - 1.8, b), (a, b + 2.4 + max(0, k) * 1.2), (a + 1.8, b)], c["scale"], 4 - (i % 2))
    O.ball(0, -7, 5, 2.4, "f4f8ff", top=-.6, bias=.3); O.ball(1.6, -8.6, 2, 1.2, "ffffff", bias=.4, ao=0, spec=False)
    O.ball(1.6, .8, 4.2, 3.4, c["face"], bias=.2, ao=0, spec=False); eyes(f, *O.P(1.6, .2), gap=3.6, r=1, h=1.5); O.dot(-.2, 2.6, "f0a090", 3); O.dot(5.4, 2.6, "f0a090", 3)
    return f
def sparrow(c, p):
    """눈참새: 동글동글 부푼 털. 깡충깡충 뛰다가 작은 부리로 콕 쪼아요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; j = abs(sin(w * 1.4)) * 3 if run else 0; x = CX + k * 7; y = FY - 8 - j; pk = max(0, k)
    for d in (-1.2, 1.4): f.limb((x + d, y + 5), (x + d + .6, FY - 1 - j * .3), .5, .4, c["leg"], ao=0); f.dot(x + d + 1.6, FY - 1 - j * .3, c["leg"], 3)
    f.poly([(x - 6, y), (x - 12, y - 3 + sin(w) * .6), (x - 11, y + 1)], c["wing"], 2)
    f.ball((x, y), 7, 6.4, s, bias=.06); f.ball((x + 1.6, y + 2), 4.6, 3.6, c["belly"], bias=.15, spec=False); f.ball((x - 2, y), 4.4, 3.4, c["wing"], .3, bias=.02)
    q = Loc(f, (x + 3 + pk * 3, y - 4 + pk * 3), .1 + pk * .5); q.ball(0, 0, 4, 3.6, c["cap"], clip=Y < q.P(0, -.4)[1], bias=.15); q.ball(1.4, 1, 3, 2.4, c["face"], bias=.2, ao=0)
    q.poly([(3.6, .2), (6.6, 1), (3.6, 1.8)], c["beak"], 4); q.dot(2.4, -.2, "14100a", 0); q.dot(2, -.8, "ffffff", 5, 1); q.dot(1.4, 1.8, "f0a090", 3)
    f.limb((x - 2, y - 3), (x + 4, y - 2), 1, 1, c["scarf"], bias=.1); f.limb((x - 2, y - 3), (x - 7 + sin(w * 2), y + 1), .9, .5, c["scarf"], bias=.1)
    return f
def ermine(c, p):
    """흰담비: 길고 날렵한 흰 몸, 까만 꼬리 끝. 몸을 쭉 늘였다 튀어 물어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 8; st = max(0, k); y = FY - 6 - (abs(sin(w * 2)) * 2.4 if run else 0) - max(0, -k) * 2
    P = [(x - 7, y), (x - 13, y - 2 + sin(w) * 1.6), (x - 18, y - 5 + sin(w + 1) * 2)]; chain(f, P, [2, 1.8, 1.6], s); f.ball(P[2], 1.8, 1.8, c["tip"], bias=.1)
    for d, ph, bk in ((-5, w + pi, 1), (4, w, 1), (-6, w, 0), (3 + st * 3, w + pi, 0)): t = (x + d + (cos(ph * 2) * 2 if run else 0), FY - 1); f.limb((x + d * .8, y + 1), t, 1.2, .9, s, bias=-.4 * bk)
    ar = sin(w * 2) * 2 if run else 0; f.limb((x - 6, y - ar * .2), (x + 5 + st * 4, y - 1 - ar * .3), 3, 3, s, bias=.06); f.limb((x - 4, y + 1.6), (x + 5 + st * 4, y + 1), 1.4, 1.4, c["belly"], bias=.15)
    hd = (x + 9 + st * 6, y - 3); q = Loc(f, hd, .1 + st * .2); q.ball(0, 0, 3, 2.6, s, bias=.12); q.limb((1, .6), (4.6, 1.2), 1.6, 1, s, bias=.1); q.dot(4.8, .8, "14100a", 0)
    q.ball(-1.4, -2.4, 1.1, 1, s, ao=0); q.dot(1.4, -.6, "14100a", 0, 2); q.dot(1, -1.2, "ffffff", 5, 1)
    return f
def reindeer_extra(f, c, p):
    w, k, run = base(p); bl = c["bl"]; R = c["R"]; lh = c["lh"]; x = CX - 2 + k * 6; y = FY - lh - R * .35 - (abs(sin(w)) * 1.2 if run else sin(w) * .4) + max(0, -k) * 2
    nb = (x + bl + .4, y - R * .35); f.limb((nb[0] - 2, nb[1] - 2), (nb[0] + 1, nb[1] + 2), 1.4, 1.4, c["scarf"], bias=.1); f.limb((nb[0] - 2, nb[1] - 1), (nb[0] - 4 + sin(w * 2) * 1.4, nb[1] + 5), 1, .6, c["scarf"], bias=.1)
    b = (nb[0], nb[1] + 3); f.ball(b, 1.5, 1.5, "gold", bias=.4); f.dot(b[0], b[1] + 1, "8a5a1a", 0)
    for a in (-bl * .5, bl * .3): f.ball((x + a, y - R * .9), 3.6, 1.2, "f4f8ff", clip=Y < y - R * .7, bias=.3)
def hd_reindeer(q, c, w, k):
    s = c["skin"]; br = c["bark"]
    for sx, bi in ((-1.6, -.25), (1.2, .1)):
        P = [(sx, -4), (sx - 1.6, -9), (sx + .6, -13), (sx + 3.6, -15)]; chain(q.f, [q.P(*a) for a in P], [1.4, 1.2, 1, .6], br, bias=bi, ao=0)
        for (i, dx, dy) in ((1, 3, -1.6), (2, -2.6, -2), (1, -1.4, -3.6)): e = P[i]; q.limb(e, (e[0] + dx, e[1] + dy), .8, .4, br, bias=bi, ao=0)
    q.ball(0, 0, 4.4, 4, s, bias=.12); q.limb((1, 1), (8, 3), 3, 2.2, s, bias=.1); q.ball(8.6, 2.8, 1.5, 1.3, c.get("nose", "e03a3a"), bias=.5, ao=0); q.f.glow.append(q.P(8.6, 2.8) + (.8, "ff8a7a"))
    q.poly([(-2.6, -2.4), (-7, -3.6), (-3, .4)], s, 3); q.dot(2.6, -.6, "14100a", 0, 2); q.dot(2.2, -1.2, "ffffff", 5, 1); q.line((-1, 4), (6, 5.4), c.get("belly", s), 4)
HD4.update(reindeer=hd_reindeer)
def reindeer(c, p):
    f = quad(c, p); reindeer_extra(f, c, p); return f
def bison(c, p):
    """눈 들소 왕(보스): 어깨의 큰 털 혹에 눈이 소복, 서리 뿔, 등에 매단 등불 둘. 머리를 숙여 들이받아요"""
    f = quad(c, p); w, k, run = base(p); bl = c["bl"]; R = c["R"]; lh = c["lh"]; x = CX - 2 + k * 6; y = FY - lh - R * .35 - (abs(sin(w)) * 1.2 if run else sin(w) * .4) + max(0, -k) * 2
    f.ball((x + bl * .35, y - R * .8), R * .8, R * .7, c["hump"], bias=.08, clip=Y < y - R * .3)
    for a in (-bl * .4, bl * .35): f.ball((x + a, y - R - (1.6 if a > 0 else .6)), R * .6, R * .2, "f4f8ff", clip=Y < y - R * .8 - (1.6 if a > 0 else .6), bias=.3)
    for i in range(4): a_ = (w * .4 + i / 4) % 1; f.dot(x - 20 + i * 12, y - 24 + a_ * 26, "ffffff", 5 - a_ * 2)
    return f
def hd_bison(q, c, w, k):
    s = c["skin"]; fur = c["hump"]
    q.ball(-1, -1, 6.4, 6, fur, bias=.1); q.ball(1, .6, 5.4, 5, s, bias=.12); q.limb((2, 1.6), (8, 3.4), 3.6, 3, s, bias=.12); q.ball(8.6, 3.2, 1.8, 1.4, "2a2a30", ao=0)
    q.poly([(2, 5), (4, 11), (6.6, 5)], fur, 3); q.ball(3.4, -1, 1.3, 1.2, c["eye"], bias=.6, ao=0); q.line((2, -2.6), (5.4, -2.2), "1a1418", 1); q.f.glow.append(q.P(3.4, -1) + (.9, c["eye"]))
    for sx, bi in ((-3, -.2), (1, .1)): chain(q.f, [q.P(sx, -3), q.P(sx + 1, -8), q.P(sx + 5, -10), q.P(sx + 7, -8)], [1.6, 1.4, 1, .5], c["horn"], bias=bi, ao=0)
    q.dot(5, -10.4, "bff4ff", 5); q.f.glow.append(q.P(6, -9.6) + (.8, "bff4ff"))
HD4.update(bison=hd_bison)
def hd_hunter(q, p, c):
    fu = c.get("furc", "f0ece0"); h = c.get("hoodc", "8a5a3a")
    q.ball(-3.6, 2.4, 3.8, 6.4, h, bias=.05); face(q, bias=-.3, eyec=c.get("eyec", "5a7aa8"))
    q.ball(-.8, -2.2, 7.2, 5.2, h, top=-.2, bias=.12); q.limb((-6.4, -1), (-6, 6), 2.4, 2, h, bias=.05)
    for i in range(8): a = -pi * .98 + i * .3; q.ball(cos(a) * 6.6 - .4, sin(a) * 4.6 - .6 + (1.6 if i in (0, 7) else 0), 1.6, 1.5, fu, bias=.2)
def wp_rod(q, c, p):
    wd = c.get("wood", "8a6a4a"); q.limb((-3.6, 0), (19, 0), 1, .5, wd); q.ball(-2, 0, 1.5, 1.5, "steel"); q.limb((-3.4, 0), (-.6, 0), 1.3, 1.3, "leather")
    t = q.P(19, 0); f = q.f; w = p.get("wave", 0); e = (t[0] + 1 + sin(w) * .6, min(t[1] + 10, FY - 5)); f.line(t, e, "e8e8f0", 4); f.ball(e, 1.2, 1.5, "e03a4a", bias=.3, ao=0); f.dot(e[0], e[1] - .8, "ffffff", 5)
    f.ball((e[0] + 2, e[1] + 3), 2.4, 1.2, "8ab8d8", bias=.3, ao=0); f.dot(e[0] + 3.4, e[1] + 2.6, "14100a", 0)   # 낚은 물고기
heropix.HEAD.update(hunter=hd_hunter); HEAD.update(heropix.HEAD); heropix.WP["rod"] = wp_rod; WP["rod"] = wp_rod
# ================= 얼어붙은 호수 =================
def fairy(c, p):
    """서리 요정: 눈송이 지팡이를 든 작은 요정. 얼음 날개를 파닥이며 떠 있어요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; y = FY - 24 + sin(w) * 2; sk = c["skin"]; fl = sin(w * 3) * .3
    for d, L, an in ((0, 9, 1.0), (1, 7, .4)): o = Loc(f, (x - 1, y - 2), pi + an + fl * (1 - d * 2) * .5); o.ball(L * .5, 0, L * .5, 2.6, c["wing"], bias=.5, spec=False, ao=0); o.line((1, 0), (L - 1, 0), c["vein"], 3, (c["wing"],))
    f.poly([(x - 4, y + 7), (x - 2, y - 1), (x + 2, y - 1), (x + 4, y + 7), (x, y + 8)], c["dress"], np.where(X < x, 4, 3)); f.limb((x - 1, y + 7), (x - 1.6, y + 11), .7, .6, sk, ao=0); f.limb((x + 1.4, y + 7), (x + 2.2, y + 10.4), .7, .6, sk, ao=0)
    q = Loc(f, (x + .4, y - 5), .06); q.ball(0, 0, 3.6, 3.4, sk, bias=.15); q.ball(-.8, -1.4, 4, 2.8, c["hair"], top=-.6, bias=.2); q.limb((-3, -1), (-5 + sin(w) * .6, 4), 1.2, .6, c["hair"], bias=.2)
    q.dot(1.8, .4, c["eyec"], 5, 1); q.dot(2.4, 1.8, "f0a0b0", 3)
    for i in range(5): a = -pi / 2 + (i - 2) * .45; q.dot(cos(a) * 4 - .6, sin(a) * 4 - 1.6, "ffffff", 5)
    hh = (x + 4 + max(0, k) * 3, y + 1 - max(0, k) * 3); f.limb((x + 1, y), hh, .7, .6, sk, ao=0); f.limb((hh[0], hh[1] + 3), (hh[0] + 1, hh[1] - 5), .4, .4, "e8f0ff", ao=0)
    st = (hh[0] + 1, hh[1] - 6); [f.limb(st, (st[0] + cos(a) * 2.4, st[1] + sin(a) * 2.4), .5, .3, "ffffff", ao=0) for a in (0, pi / 3, 2 * pi / 3, pi, 4 * pi / 3, 5 * pi / 3)]; f.glow.append(st + (1 + max(0, k) * 1.2, c["glowc"]))
    return f
def mammoth(c, p):
    """아기 매머드: 복슬복슬 털, 동글 말린 코, 작은 엄니. 코로 눈을 훅 뿜어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 1 + k * 5; y = FY - 11 - (abs(sin(w)) * .8 if run else sin(w) * .3)
    for d, ph, bk in ((-5, w + pi, 1), (4, w, 1), (-6, w, 0), (3, w + pi, 0)): t = (x + d + (cos(ph) * 2 if run else 0), FY - 1); f.limb((x + d * .8, y + 3), t, 2.4, 2.2, s, bias=-.4 * bk); f.ball((t[0] + .4, FY - 1.2), 2.2, 1.2, c["toe"], bias=-.4 * bk)
    f.ball((x - 1, y), 9, 7.4, s, bias=.05)
    for i in range(8): f.line((x - 9 + i * 2.4, y + 5 + (i % 2)), (x - 8.6 + i * 2.4, y + 8), s, 1, (s,))
    f.ball((x - 2, y - 5), 7, 3, "f4f8ff", clip=Y < y - 4.6, bias=.3)
    hd = (x + 7, y - 3); q = Loc(f, hd, k * .15); q.ball(0, 0, 5.6, 5.4, s, bias=.1); q.ball(-3, .6, 2.6, 3.6, c["ear"], bias=.05)
    q.dot(2.6, -1, "14100a", 0, 2); q.dot(2.2, -1.6, "ffffff", 5, 1); q.dot(1.6, 1.2, "f0a0a0", 3)
    up = max(0, k); T = [q.P(4, 1.6), q.P(6 + up * 2, 5 - up * 4), q.P(6 + up * 5, 8 - up * 9), q.P(4 + up * 7, 9 - up * 12)]; chain(f, T, [2, 1.6, 1.3, 1], s, bias=.1); [f.line((T[i][0] - 1, T[i][1]), (T[i][0] + 1, T[i][1]), s, 1, (s,)) for i in (1, 2)]
    q.limb((3, 3.6), (6, 6), .9, .5, c["tusk"], bias=.3, ao=0)
    if up > .4: [f.dot(T[-1][0] + 3 + i * 2.6, T[-1][1] - 2 - i * 1.6, "ffffff", 5) for i in range(4)]
    return f
def pike(c, p):
    """얼음 창꼬치: 길고 뾰족한 은빛 물고기. 얼음 구멍에서 솟아 찔러요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; a = (w % (2 * pi)) / (2 * pi) if run else .5; x = CX + k * 9; y = FY - 10 - sin(a * pi) * 8 * run + max(0, k) * 1; an = (a - .5) * 1.1 * run + k * .1
    O = Loc(f, (x, y), an); O.poly([(-12, 0), (-17, -4), (-15, 0), (-17, 4)], c["fin"], 3); O.poly([(-7, -2.6), (-10, -6), (-4, -2.8)], c["fin"], 3); O.poly([(-7, 2.6), (-10, 5), (-4, 2.6)], c["fin"], 2)
    chain(f, [O.P(-13, 0), O.P(-6, -.4), O.P(2, -.4), O.P(9, .3), O.P(14, .6)], [1.2, 2.8, 3.2, 2.2, .8], s, bias=.08); O.limb((-9, 1.2), (10, 1), 1, 1.2, c["belly"], bias=.2)
    for i in range(5): O.dot(-8 + i * 3.4, -1.4 + (i % 2) * .6, c["spot"], 1)
    O.dot(8, -.9, "14100a", 0); O.dot(7.6, -1.4, "ffffff", 5, 1); O.line((10, 1), (14, .8), "2a2a44", 1)
    if run and (a < .12 or a > .88): [f.dot(x + d, FY - 2, "ffffff", 5) for d in (-5, -2, 2, 5)]
    return f
def skater(c, p):
    """스케이트 생쥐: 목도리를 날리며 얼음을 지쳐 와요. 빙글 돌며 꼬리로 쳐요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 7; y = FY - 11; gl = sin(w) * 2 if run else 0; spn = max(0, k)
    for d, lf, bk in ((-1.6, gl, 1), (1.6, -gl, 0)):
        t = (x + d + lf, FY - 2.6 - (max(0, lf) * .8)); f.limb((x + d * .6, y + 5), t, 1.2, .9, s, bias=-.4 * bk); f.ball((t[0] + .8, t[1] + .2), 2, 1.1, c["boot"], bias=-.3 * bk); f.line((t[0] - 1.4, FY - 1), (t[0] + 3, FY - 1), "e8eef8", 5)
    f.limb((x - 3, y + 5), (x - 10 + spn * 14, y + 3 - spn * 4), .5, .4, c["tail"], ao=0)
    f.ball((x, y), 4.4, 5.6, s, bias=.06); f.ball((x + 1.4, y + 1), 2.6, 3.6, c["belly"], bias=.15, spec=False)
    f.limb((x - 2, y - 2.6), (x + 2, y - 2.2), 1, 1, c["scarf"], bias=.1); f.limb((x - 2, y - 2.6), (x - 9 + sin(w * 2), y - 3 + cos(w * 2)), 1, .5, c["scarf"], bias=.1)
    q = Loc(f, (x + 1.4, y - 6.4), .1); q.ball(0, 0, 3.6, 3.2, s, bias=.12); q.limb((1, 1), (4.6, 1.6), 1.6, .9, s, bias=.1); q.dot(4.8, 1.4, "e88a9a", 4)
    for d in (-2.6, .6): q.ball(d, -3.4, 2, 2, s, bias=.1); q.ball(d, -3.4, 1.2, 1.2, "f0b8c0", bias=.2, ao=0)
    q.dot(1.6, -.4, "14100a", 0, 2); q.dot(1.2, -1, "ffffff", 5, 1)
    for d in (-1, 1): f.limb((x, y - 1), (x + d * 4 + 1, y + 1 - (d > 0) * 2), .7, .6, s, ao=0)
    return f
def whale(c, p):
    """얼음 고래(보스): 얼음을 깨고 솟아올라 큰 꼬리로 물결을 일으켜요. 등에 얼음 조각과 별빛"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 1.6 + k * 3; y = FY - 13 + sin(w) * 1.6 - max(0, k) * 4; an = -.12 - max(0, k) * .12
    O = Loc(f, (x, y), an)
    tl = sin(w) * 3 + max(0, k) * -6; O.poly([(-22, -2), (-27, -8 + tl), (-25, -2), (-27.5, 3 + tl * .5)], c["fin"], 3)
    chain(f, [O.P(-23, -1), O.P(-15, -3), O.P(-4, -5), O.P(8, -4), O.P(15, -1)], [2.4, 6.4, 9.4, 9.6, 8], s, bias=.05)
    O.poly([(-12, 3), (14, 5), (18, 2), (14, 8), (-6, 7)], c["belly"], 3)
    for i in range(6): O.line((-6 + i * 3.4, 4 + i * .2), (-5 + i * 3.4, 7.2), c["groove"], 2, (c["belly"],))
    O.poly([(-2, 4), (-8, 11 + sin(w) * 1.6), (3, 6)], c["fin"], 2)
    for i, (a, h) in enumerate(((-9, 3.6), (-4, 5), (1, 3.4))): gem(f, O.P(a, -11.4 + abs(a) * .1), h, 2, c["ice"], (i - 1) * .3)
    f.glow.append(O.P(-4, -17) + (1, c["ice"]))
    O.ball(10, 0, 1.6, 1.5, "14100a", bias=-.4, ao=0, spec=False); O.dot(9.6, -.6, "ffffff", 5, 1); O.line((13, 2.6), (18, 2), "2a2a44", 1)
    for i in range(3): a = (w * .7 + i / 3) % 1; f.dot(x + 4 + i * 3 - a * 2, y - 18 - a * 12, "e8f4ff", 5 - a * 2)
    for d in (-8, -4, 4, 8): f.poly([(x + d * 2.2 - 2, FY), (x + d * 2.2, FY - 3 - abs(d) * .2), (x + d * 2.2 + 2, FY)], "d8ecf8", 4)
    return f
def hd_fisher(q, p, c):
    face(q, bias=-.3, eyec=c.get("eyec", "5a3a2a")); h = c.get("hatc", "c8322e")
    q.poly([(1, 4), (8, 4.4), (7, 9), (4, 10.4), (1, 8)], c.get("beard", "8a8a94"), np.where(X < q.o[0] + 4, 3, 2))
    q.ball(-.6, -2.4, 6.6, 4.6, h, top=-.4, bias=.15); q.limb((-7, -1), (-7, 5), 2, 1.6, c.get("furc", "f0ece0"), bias=.1); q.limb((-6.8, -1.8), (6.6, -1.6), 1.6, 1.6, c.get("furc", "f0ece0"), bias=.15); q.ball(-1, -7.6, 2, 2, c.get("furc", "f0ece0"), bias=.2)
heropix.HEAD.update(fisher=hd_fisher); HEAD.update(heropix.HEAD)
B = dict(beast=1); Hm = dict(make=human); Q4 = dict(B, make=quad)
MON.update({
 # ---------- 눈 덮인 소나무 숲 ----------
 "pinecone_sprite": dict(B, make=pinecone, face="e8c8a0", skin="8a5a3a", scale="a86a3a", dark="4a2a1a"),
 "snow_sparrow": dict(B, make=sparrow, skin="a88a6a", belly="f4ece0", wing="7a5a3a", cap="8a5a3a", face="f4ece0", beak="3a2a2a", leg="c8905a", scarf="3a8a5a"),
 "ermine": dict(B, make=ermine, skin="f4f4f8", belly="ffffff", tip="1a1a22"),
 "reindeer": dict(Q4, make=reindeer, hd="reindeer", skin="8a6a4a", bark="c8b8a0", belly="e8dcc8", legc="6a4a34", hoof="2a1a20", bl=8, lh=11, R=5.2, lw=1.7, nx=5, ny=9, tail="f4f0e8", mane="f0ece0", eye="ffe08a", scarf="c8322e"),
 "snow_hunter": dict(Hm, head="hunter", hoodc="8a5a3a", furc="f0ece0", scarfc="c8322e", eyec="5a7aa8", torso="8a5a3a", arm="8a5a3a", fore="f0ece0", glove="leather", sleeve=1, thigh="6a4a34", shin="f0ece0", boot="leather", robe="8a5a3a", robetrim="f0ece0", front="c8322e", belt="leather", pouch="f0ece0", w=1.0, wp="staff", tip="spear", tipc="bff4ff", wood="6a4a34", atk="cast"),
 "snow_bison": dict(Q4, make=bison, hd="bison", skin="5a4a44", hump="8a6a54", horn="d8ecf8", belly="6a5a50", legc="4a3a34", hoof="2a1a20", bl=11, lh=11, R=7.6, lw=2.8, nx=5, ny=4, tail="tuft", tuftc="8a6a54", eye="bff4ff", fur=("8a6a54",)),
 # ---------- 얼어붙은 호수 ----------
 "frost_fairy": dict(B, make=fairy, skin="f8e8e8", hair="bfe8ff", dress="8ac8f0", wing="e8f8ff", vein="a8d8f0", eyec="3a6ac8", glowc="bff4ff"),
 "mammoth_calf": dict(B, make=mammoth, skin="a8704a", ear="8a5a3a", toe="e8d8c0", tusk="f8f0e0"),
 "ice_pike": dict(B, make=pike, skin="a8b8c8", belly="e8f0f8", fin="8aa8c8", spot="6a8aa8"),
 "skate_mouse": dict(B, make=skater, skin="b8a898", belly="f4ece0", tail="e8b8b0", boot="3a4a8a", scarf="e8a83a"),
 "ice_fisher": dict(Hm, head="fisher", hatc="c8322e", furc="f0ece0", beard="8a8a94", eyec="5a3a2a", torso="3a5a8a", arm="3a5a8a", fore="3a5a8a", glove="leather", sleeve=1, thigh="5a4a3a", shin="leather", boot="leather", robe="3a5a8a", robetrim="f0ece0", front="e8a83a", belt="leather", pouch="c8a06a", w=1.05, wp="rod", wood="8a6a4a", arc=0),
 "ice_whale": dict(B, make=whale, skin="3a5a8a", belly="d8e8f0", fin="2a4a7a", groove="a8c0d8", ice="bff4ff"),
})
heropix.MON.update(MON)
NEW = "pinecone_sprite snow_sparrow ermine reindeer snow_hunter snow_bison frost_fairy mammoth_calf ice_pike skate_mouse ice_fisher ice_whale".split()
ELITE = ["snow_hunter", "ice_fisher"]; BOSS = ["snow_bison", "ice_whale"]
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
