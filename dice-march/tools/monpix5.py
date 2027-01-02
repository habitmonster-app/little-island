# 다이스 원정대 새 길 1묶음 몬스터 (2027-01-03): 단풍 숲길, 구름 위 산길, 반딧불 갈대늪, 달빛 바닷가, 밤바다 뱃길, 등불 동굴
# 사용: HERO_K=.72 python3 monpix5.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45 (monpix.py 와 같아요)
# 전부 새 뼈대예요 (예전 몬스터 색만 바꾼 것 없음). 네 발 짐승(quad)·새(bird)·물고기(fish)는 한 뼈대에 모양 값을 달리 줘서 윤곽이 달라요
import heropix, monpix
from heropix import *
from monpix import base, eyes, legs
sin, cos, pi = math.sin, math.cos, math.pi
def mx(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def chain(f, P, R, m, bias=0, ao=1):
    for i in range(len(P) - 1): f.limb(P[i], P[i + 1], R[i], R[i + 1], m, bias=bias, ao=ao if i == 0 else 0)
def leaf(f, x, y, r, m, a=0, bias=.15):
    """단풍잎 한 장: 가운데 둥근 잎 + 세 갈래 끝"""
    f.ball((x, y), r, r * .8, m, a, bias=bias, spec=False, ao=0)
    for d in (-1.2, 0, 1.2): f.poly([(x + cos(a + d - .3) * r * .6, y + sin(a + d - .3) * r * .6), (x + cos(a + d) * r * 1.5, y + sin(a + d) * r * 1.5), (x + cos(a + d + .3) * r * .6, y + sin(a + d + .3) * r * .6)], m, 3, ao=0)
def gem(f, b, h, wd, m, lean=0):
    """빛나는 수정 한 개: 밑이 넓은 마름모 기둥"""
    x, y = b; f.poly([(x - wd, y), (x - wd * .8 + lean * .5, y - h * .7), (x + lean, y - h), (x + wd * .8 + lean * .5, y - h * .7), (x + wd, y)], m, np.where(X < x + lean * .6 - wd * .1, 4, 3)); f.line((x + lean * .4, y - 1), (x + lean, y - h + 1), m, 5)
def wingf(f, root, span, an, m, bi=0, tip=None):
    """깃털 날개: 뒤쪽(-x)으로 뻗은 날개를 an 만큼 돌려요 (+ 가 위로)"""
    o = Loc(f, root, an); s = span
    T = [(0, -1.6), (-s * .3, -s * .26), (-s * .7, -s * .3), (-s, -s * .16), (-s * .86, -s * .02), (-s * .74, -s * .06), (-s * .62, s * .07), (-s * .48, s * .02), (-s * .36, s * .13), (-s * .2, s * .05), (-s * .1, s * .12), (0, 2)]
    o.poly(T, m, np.where(np.sin((X - root[0]) * 1.1 + (Y - root[1]) * .3) > .5, 2, 3) + bi)
    o.limb((0, 0), (-s * .68, -s * .28), 1.6, 1, m, bias=.2 + bi * .2)
    if tip: o.poly([(-s * .62, -s * .3), (-s, -s * .16), (-s * .86, -s * .02), (-s * .7, -s * .12)], tip, 3 + bi)
# ================= 네 발 짐승 =================
def hd_fox(q, c, w, k):
    s = c["skin"]; q.poly([(-3, -2), (-3.4, -12), (2, -3)], s, 3); q.poly([(-2.2, -3), (-2.6, -9), (.6, -3.4)], "2a1a22", 2)
    q.poly([(0, -2.6), (1.4, -11), (4, -2.4)], s, 4); q.poly([(1, -3), (1.6, -8), (3, -3)], "2a1a22", 2)
    q.ball(0, 0, 5, 4.4, s, bias=.12); q.poly([(2, -1.6), (10.6, 1.4), (10, 2.8), (2, 3.6)], s, np.where(Y < q.P(6, .6)[1], 4, 3)); q.ball(2.6, 2.4, 3.6, 2.2, "f8ecd8", bias=.2, spec=False)
    q.dot(10.2, 1.4, "1a1018", 1); q.line((2.2, -.8), (4.6, -.2), "1a1018", 1); q.dot(3.4, -1.4, c.get("eye", "ffd24a"), 5, 1)
def hd_stag(q, c, w, k):
    s = c["skin"]; br = c["bark"]
    for sx, bi, fw in ((-1, -.25, -1), (1.4, .1, 1)):     # 사슴뿔: 뒤로 뻗는 줄기와 앞으로 뻗는 줄기가 V 모양 왕관을 이뤄요. 가지마다 단풍잎
        P = [(sx - 1, -4), (sx - 2 + fw * 2, -11), (sx - 3 + fw * 5, -18), (sx - 4 + fw * 6, -25), (sx - 4 + fw * 9, -31)] if fw > 0 else [(sx - 1, -4), (sx - 5, -10), (sx - 10, -15), (sx - 13, -22), (sx - 17, -27)]; chain(q.f, [q.P(*a) for a in P], [2.7, 2.3, 1.9, 1.5, .8], br, bias=bi)
        for (a, b) in ((1, 6), (2, 8), (3, 6)):
            e = P[a]; t = (e[0] + b * (.35 if fw > 0 else -.1) - 1, e[1] - b); q.limb(e, t, 1.5, .6, br, bias=bi)
            if c.get("leaves"): [leaf(q.f, *q.P(t[0] + dx, t[1] + dy), 1.7, m, a * .7 + dx, bias=bi + .1) for dx, dy, m in ((0, 0, c["leaves"][a % 3]), (-2, 2, c["leaves"][(a + 1) % 3]))]
        if c.get("leaves"): [leaf(q.f, *q.P(P[4][0] + dx, P[4][1] + dy), 1.9, c["leaves"][(i + 2) % 3], i, bias=bi + .1) for i, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2)))]
    q.poly([(-3, -1), (-9, -3), (-3, 2)], s, 3); q.ball(0, 0, 4.6, 4.2, s, bias=.12); q.limb((1, 1), (9, 3.4), 3.3, 2.2, s, bias=.1); q.ball(9.6, 3.2, 1.4, 1.2, "1a1018", ao=0)
    q.ball(3, -.6, 1.2, 1.5, c.get("eye", "14100a"), bias=.6 if c.get("eye") else -.6, ao=0); q.line((-2, 4), (6, 5.6), c.get("belly", s), 4)
    if c.get("eye"): q.f.glow.append(q.P(3.2, -.8) + (.9, c["eye"]))
def hd_sheep(q, c, w, k):
    fl = c["fleece"]; q.ball(1, 1, 4.4, 4, c["face"], bias=.1); q.limb((1, 2), (7, 4), 3, 2.4, c["face"], bias=.1); q.dot(7.6, 4, "1a1018", 1)
    q.limb((-2, 0), (-5, 4), 1.6, 1.2, c["face"], bias=-.2); q.dot(3, .6, "f8f8ff", 5, 1); q.dot(3.6, .6, "14100a", 0)
    for (a, b, r) in ((-3, -4, 3.4), (1, -5, 3.2), (-5, -1, 2.8), (3, -3, 2.2)): q.ball(a, b, r, r * .9, fl, bias=.2)
    q.limb((-1, -2), (-4, 1), 1.3, 1.3, c.get("horn", "e8d8b0"), bias=.2); q.limb((-4, 1), (-2, 4), 1.2, .8, c.get("horn", "e8d8b0"), bias=.2)
def hd_bear(q, c, w, k):
    s = c["skin"]; g = c.get("hs", 1); [q.ball(a * g, -6.4 * g, 2.8 * g, 2.6 * g, s, bias=.1) for a in (-4.4, 1)]; q.ball(0, 0, 7.4 * g, 6.6 * g, s, bias=.1); q.ball(6.4 * g, 2.6 * g, 4.6 * g, 3.4 * g, c.get("muzzle", "b8a890"), bias=.15)
    q.ball(10 * g, 1.2 * g, 1.7 * g, 1.3 * g, "14100a", ao=0); q.ball(3 * g, -2 * g, 1.3 * g, 1.3 * g, c.get("eye", "ffd24a"), bias=.6, ao=0); q.line((.8 * g, -3.8 * g), (4.8 * g, -3.2 * g), "2a2230", 1); q.line((5.6 * g, 5.4 * g), (10 * g, 4.8 * g), "2a1a20", 1)
    q.poly([(6 * g, 5.2 * g), (6.8 * g, 7.4 * g), (7.6 * g, 5.2 * g)], "f2ead2", 4)
    if c.get("eye"): q.f.glow.append(q.P(2.6, -1.6) + (1, c["eye"]))
def hd_griffin(q, c, w, k):
    s = c["head"]; g = c.get("beak", "gold")
    for i in range(4): q.poly([(-3, -3 + i * 2), (-11 - i * 1.6 + sin(w + i) * .6, -6 + i * 3), (-3, 1 + i * 2)], s, 3 - (i % 2))
    q.ball(0, 0, 5.6, 5, s, bias=.12); q.poly([(3, -2.6), (9, -1.6), (11.4, 1.4), (9.6, 4.6), (8.4, 2.2), (3, 2.4)], g, np.where(Y < q.P(7, .4)[1], 4, 3)); q.line((4, .8), (9.4, 1.6), "3a2a1a", 1)
    q.ball(2.4, -1.4, 1.5, 1.4, c.get("eye", "8adcff"), bias=.6, ao=0); q.line((.6, -3.4), (4.4, -2.6), "2a2230", 1); q.f.glow.append(q.P(2.4, -1.4) + (1, c.get("eye", "8adcff")))
HD4 = dict(fox=hd_fox, stag=hd_stag, sheep=hd_sheep, bear=hd_bear, griffin=hd_griffin)
def quad(c, p):
    """네 발 짐승 뼈대: 몸 길이(bl)·다리 길이(lh)·몸 굵기(R)·머리·꼬리·등 장식을 바꿔 여우, 구름 양, 사슴왕, 돌곰, 그리핀을 만들어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; lc = c.get("legc", s); bl = c.get("bl", 9); lh = c.get("lh", 11); R = c.get("R", 6)
    x = CX - 2 + k * 6; y = FY - lh - R * .35 - (abs(sin(w)) * 1.2 if run else sin(w) * .4) + max(0, -k) * 2; an = -.06 * k
    f.fur = tuple(c.get("fur", ()))
    if c.get("wing"): wingf(f, (x + bl * .3, y - R * .6), c["wing"][0], 1.05 + sin(w * (1 if run else .5)) * .35 - max(0, k) * .4, c["wing"][1], -1, c["wing"][2])
    tl = c.get("tail")
    if tl == "bush":      # 여우: 크게 치켜든 단풍 꼬리
        P = [(x - bl, y - 1)]; [P.append((x - bl - 4 - i * 3.4, y - 2 - i * 2.6 + sin(w + i * .7) * 1.2 - i * i * .5)) for i in range(5)]
        for i in range(5): f.limb(P[i], P[i + 1], [2, 4, 5.4, 5.6, 4.4][i], [4, 5.4, 5.6, 4.4, 2][i], c["tailc"][min(2, i // 2)], bias=.08, ao=int(i == 0))
        f.ball(P[5], 2.6, 2.4, c["tailc"][3], bias=.3, ao=0)
    elif tl == "tuft": P = [(x - bl, y - 1), (x - bl - 6, y + 2 + sin(w) * 1.5), (x - bl - 11, y - 3 + sin(w + 1) * 2)]; chain(f, P, [1.6, 1.2, 1], s); f.ball(P[2], 2.6, 2.6, c.get("tuftc", s), bias=.1)
    elif tl: f.ball((x - bl - 1.6, y - R * .5), R * .45, R * .4, tl, bias=.15)
    def lg(sx, ph, bk, hind):
        r = (x + sx, y + R * .3)
        if run: t = (x + sx + cos(ph) * lh * .42, FY - max(0, -sin(ph)) * lh * .32)
        else: t = (x + sx + (k * 5 if not hind else -max(0, k) * 2), FY - (max(0, k) * 4 if not hind else 0))
        kn = ik(r, (t[0], t[1] - 1.4), lh * .58, lh * .58, 1 if hind else -1); wd = c.get("lw", 2.4)
        f.limb(r, kn, wd * (1.5 if hind else 1.2), wd, lc, bias=-.4 * bk); f.limb(kn, (t[0], t[1] - 1.4), wd, wd * .8, lc, bias=-.4 * bk)
        f.ball((t[0] + .6, t[1] - 1), wd * .95, 1.3, c.get("hoof", "2a2230"), bias=-.4 * bk, spec=False)
    lg(-bl + 1, w + pi, 1, 1); lg(bl - 1, w, 1, 0)
    O = Loc(f, (x, y), an); O.limb((-bl, 0), (bl, -1), R * 1.05, R, s, bias=.03)
    if c.get("belly"): O.limb((-bl + 2, R * .5), (bl - 1, R * .4), R * .42, R * .45, c["belly"], bias=.12)
    if c.get("fleece"):
        for (a, b, r) in ((-bl, -1, 4), (-bl * .4, -R * .7, 4.6), (bl * .3, -R * .8, 4.4), (bl * .9, -R * .3, 3.8), (-bl * .7, R * .5, 3.6), (0, R * .45, 4), (bl * .6, R * .5, 3.4)): O.ball(a, b, r * R / 5, r * R / 5 * .86, c["fleece"], bias=.15)
    if c.get("plates"):         # 돌곰: 등 위 바위 판, 빛나는 수정, 이끼
        for i, a in enumerate((-bl, -bl * .45, bl * .1, bl * .6)): O.poly([(a - 3.4, -R * .6), (a - 1.6, -R - 3.4 - (i % 2) * 1.6), (a + 2.6, -R - 2.6), (a + 3.6, -R * .5)], c["plates"], 3 + (i % 2) * .5)
        for (a, h, sg) in ((-bl * .7, 7, -.3), (-bl * .2, 10, 0), (bl * .3, 8, .25), (-bl * .45, 5, -.1)): gem(f, O.P(a, -R), h, 2.6, c["crystal"], sg * h * .5)
        f.glow.append(O.P(-bl * .2, -R - 7) + (1.1, c["crystal"]))
        for a in (-bl * .9, -bl * .1, bl * .8): O.ball(a, -R * .8, 2.6, 1.3, c.get("moss", "5a8a4a"), bias=.1, spec=False)
    if c.get("runes"): [O.line((a, -1), (a + 2, 2), c["runes"], 5) for a in (-bl * .6, -bl * .1, bl * .4)]; [f.glow.append(O.P(a + 1, .5) + (1, c["runes"])) for a in (-bl * .6, bl * .4)]
    lg(-bl - .6, w, 0, 1); lg(bl - 2, w + pi, 0, 0)
    nb = O.P(bl + .4, -R * .35); hd = (x + bl + c.get("nx", 5) + k * 6, y - c.get("ny", 8) + max(0, k) * 4 + (sin(w * 2) * .6 if run else sin(w) * .4))
    f.limb(nb, hd, R * .85, R * .6, c.get("neck", s), bias=.06)
    if c.get("mane"): [f.ball(mx(nb, hd, t), 3.4 - t, 3, c["mane"], bias=.1 + t * .1) for t in (.1, .45, .8)]
    HD4[c["hd"]](Loc(f, hd, .08 + k * .18), c, w, k)
    if c.get("wing"): wingf(f, (x + bl * .2, y - R * .7), c["wing"][0] * 1.08, .8 + sin(w * (1 if run else .5) + .4) * .4 - max(0, k) * .4, c["wing"][1], 0, c["wing"][2])
    if c.get("lamp"): a = mx(nb, hd, .5); f.limb(a, (a[0] + 1, a[1] + 6), .5, .5, "gold", ao=0); f.ball((a[0] + 1, a[1] + 8.4), 2.2, 2.6, c["lamp"], bias=.5, ao=0); f.glow.append((a[0] + 1, a[1] + 8.4, 1.5, c["lamp"]))
    for i, g in enumerate(c.get("flies", ())): f.glow.append((x + cos(w * .5 + i * 2.1) * (bl + 8), y - 18 - i * 4 + sin(w + i) * 3, 1.2, g))
    return f
# ================= 작은 숲 친구들 =================
def acorn(c, p):
    """도토리 정령: 모자 쓴 도토리. 통통 뛰어다니고 머리로 들이받아요"""
    f = Fig(); w, k, run = base(p); j = abs(sin(w)) * 4 if run else 0; x = CX + k * 8; y = FY - 13 - j; s = c["skin"]; cp = c["cap"]; O = Loc(f, (x, y), k * .35)
    for d, b in ((3.4, -.3), (-3, 0)): fx = x + d + (cos(w + (0 if d > 0 else pi)) * 2.4 if run else 0); f.ball((fx, FY - 1.6 - j * .4), 2.8, 1.8, "5a3a22", bias=b)
    O.ball(0, 1, 8.6, 10, s, bias=.05); O.poly([(-3, 9), (0, 13.6), (3, 9)], s, 2); O.ball(-3, 3, 2, 3.4, s, bias=.5, ao=0, spec=False)
    O.ball(0, -5, 10.2, 6.4, cp, top=-3.6, bias=.05); O.limb((-9.6, -3.6), (9.6, -3.6), 1.5, 1.5, cp, bias=-.1)
    for i in range(6):
        for j2 in range(2): O.dot(-7 + i * 2.8 + j2 * 1.4, -6.4 - j2 * 2 + abs(i - 2.5) * .5, cp, 1 if (i + j2) % 2 else 4, 1)
    O.limb((0, -11), (-2, -15), 1.3, .9, "5a3a22"); leaf(f, *O.P(1.6, -16.4), 2, c["leaf"], -.5)
    eyes(f, *O.P(1.6, -1), gap=4, r=1.2, h=1.8); O.dot(.6, 3, "f08a6a", 3); O.dot(6, 3, "f08a6a", 3); O.limb((2.4, 4.4), (4.2, 4.6), .6, .6, "3a2418", bias=-.5, ao=0)
    return f
def hog(c, p):
    """낙엽 고슴도치: 가시마다 단풍잎이 꽂혀 있어요. 공격할 때 몸을 말아 굴러요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 7; y = FY - 8 - (abs(sin(w * 2)) * .8 if run else 0); s = c["skin"]; sp = c["spine"]; rl = max(0, k); rot = rl * 2.4
    if rl < .5:
        for d, ph in ((-5, pi), (5, 0), (-3, 0), (6.6, pi)): t = x + d + (cos(w + ph) * 2 if run else 0); f.ball((t, FY - 1.4), 1.8, 1.4, "3a2a22", bias=-.2)
    for i in range(15):
        a = pi * 1.02 + i / 14 * pi * .98 + rot * (1 if i % 2 else .7); bx, by = x - 1 + cos(a) * 8.6, y - 1 + sin(a) * 7; tx, ty = x - 1 + cos(a - .35) * 14, y - 1 + sin(a - .35) * 11.5
        f.poly([(bx + cos(a + 1.6) * 2, by + sin(a + 1.6) * 2), (tx, ty), (bx - cos(a + 1.6) * 2, by - sin(a + 1.6) * 2)], sp, 3 if i % 2 else 2)
        if i in (2, 6, 9, 12): leaf(f, tx, ty, 1.6, c["leaves"][i % 3], a)
    f.ball((x - 1, y - 1), 10, 8, sp, bias=.02)
    if rl < .5:
        f.ball((x + 7, y + 1), 5, 4.4, s, bias=.12); f.poly([(x + 9, y - 1), (x + 15, y + 2.4), (x + 9, y + 4)], s, 3); f.dot(x + 14.6, y + 2, "14100a", 1)
        f.dot(x + 9, y - .6, "14100a", 0, 2); f.dot(x + 8.6, y - 1.2, "ffffff", 5, 1); f.dot(x + 7.6, y + 2.6, "f08a6a", 3)
    else: f.ball((x + 2, y + 1), 4, 3.4, s, bias=-.1)
    return f
def bird(c, p):
    """새 뼈대: 부엉이(앉아서 통통), 독수리·갈매기(날며 덮침), 왜가리(긴 다리로 걷고 부리로 찌름)"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; m = c.get("wingc", s); md = c["mode"]; B_ = c.get("beak", "f0b83a")
    if md == "owl":
        j = abs(sin(w)) * 3 if run else 0; x = CX + k * 5; y = FY - 13 - j; sp = max(0, k)
        if sp > .1: wingf(f, (x - 3, y - 4), 15, .2 + sp * 1.2, m, -1, c.get("tip"))
        f.ball((x - 7, y + 7), 3, 5, m, .6, bias=-.1)
        for d in (-2, 2.6): f.limb((x + d, y + 9), (x + d + 1, FY - 1 - j * .3), 1, .8, B_); f.dot(x + d + 2, FY - 1 - j * .3, B_, 3)
        f.ball((x, y), 9, 11, s, bias=.06); f.ball((x + 2.6, y + 3), 5.4, 6.6, c["belly"], bias=.15, spec=False)
        for (a, b) in ((1, 1), (4, 2), (2, 5), (5, 6), (3, 9)): f.poly([(x + a - 1, y + b), (x + a, y + b + 1.4), (x + a + 1, y + b)], s, 1, ao=0)
        for d in (-4.6, 2.6): f.poly([(x + d - 2, y - 7), (x + d - 1 + (d > 0) * 2, y - 14), (x + d + 2.6, y - 8)], s, 3)
        f.ball((x + 3, y - 4), 6.6, 5.2, c["face"], bias=.2, spec=False)
        for d in (0, 5.2): f.ball((x + d, y - 4.6), 2.5, 2.5, c.get("eye", "ffc83a"), bias=.4, ao=0); f.ball((x + d + .6, y - 4.4), 1.2, 1.4, "14100a", bias=-.6, ao=0, spec=False); f.dot(x + d - .4, y - 5.8, "ffffff", 5, 1)
        f.poly([(x + 1.8, y - 2.4), (x + 3.4, y - 2.4), (x + 2.6, y + .4)], B_, 4); f.ball((x - 4, y + 1), 5, 7.6, m, .35, bias=-.02)
        return f
    if md == "heron":
        x = CX - 2 + k * 3; hy = FY - 22 - (abs(sin(w)) * 1 if run else 0); st = k
        for ph, bk in ((w + pi, 1), (w, 0)):
            t = (x + (cos(ph) * 6 if run else (3 if bk else -2)), FY - (max(0, -sin(ph)) * 3 if run else 0)); kn = ik((x, hy + 3), t, 10, 10, 1); f.limb((x, hy + 3), kn, .9, .8, B_, bias=-.4 * bk); f.limb(kn, t, .8, .7, B_, bias=-.4 * bk); f.limb(t, (t[0] + 3, t[1]), .6, .6, B_, bias=-.4 * bk)
        f.poly([(x - 6, hy - 2), (x - 15, hy + 5), (x - 13, hy + 1), (x - 5, hy + 3)], m, 2)
        f.ball((x, hy), 8, 5.4, s, -.25, bias=.06); f.ball((x - 2, hy - 1), 6, 3.6, m, -.2, bias=.04)
        n0 = (x + 6, hy - 2); hd = (x + 10 + st * 12, hy - 15 + max(0, st) * 9); P = [n0, (x + 5 + st * 4, hy - 7), (x + 9 + st * 8, hy - 11 + st * 4), hd]; chain(f, P, [2.4, 1.7, 1.6, 2], s, bias=.1)
        q = Loc(f, hd, .1 + st * .3); q.ball(0, 0, 2.8, 2.4, s, bias=.15); q.poly([(1.6, -1), (12, .6), (1.6, 1.4)], B_, 4); q.line((1.6, .2), (11, .6), B_, 2); q.dot(.6, -.8, "14100a", 0, 2)
        q.limb((-1, -1.6), (-7, -1.4 + sin(w) * .6), .8, .4, c.get("crest", "2a2a44"), ao=0); return f
    # 나는 새 (독수리·갈매기)
    G = c.get("size", 1.0); dv = max(0, k); x = CX + k * 10; y = FY - 30 + sin(w) * 2 + dv * 14 - max(0, -k) * 4; fl = sin(w * 2 if c.get("fast") else w) * .9 * (1 - dv * .6)
    wingf(f, (x - 2 * G, y - 2), 16 * G, .45 + fl - dv * .5, m, -1, c.get("tip"))
    f.poly([(x - 7 * G, y - 1), (x - 15 * G, y - 3 + fl), (x - 15 * G, y + 3 + fl), (x - 7 * G, y + 2)], c.get("tailc", m), 2)
    if dv > .2 or not run:
        for d in (-1.6, 1.6): f.limb((x + d * G, y + 3 * G), (x + d * G + 2 + dv * 4, y + 7 * G + dv * 2), .9 * G, .8 * G, B_); f.dot(x + d * G + 3 + dv * 4, y + 7.6 * G + dv * 2, "2a2230", 4)
    f.ball((x, y), 8.2 * G, 4.6 * G, s, -.12 - dv * .3, bias=.06); f.ball((x + 1, y + 1.6 * G), 5 * G, 2.6 * G, c.get("belly", s), -.12, bias=.15, spec=False)
    q = Loc(f, (x + 7.4 * G, y - 2.4 * G), .05 + dv * .4); q.ball(0, 0, 3.8 * G, 3.4 * G, c.get("headc", s), bias=.15)
    if c.get("hook"): q.poly([(2.4 * G, -1.6 * G), (6.6 * G, -.6 * G), (7.8 * G, 1.8 * G), (6.4 * G, 3 * G), (5.6 * G, 1.2 * G), (2.4 * G, 1.6 * G)], B_, 4)
    else: q.poly([(2.4 * G, -1.2 * G), (8 * G, .6 * G), (2.4 * G, 1.6 * G)], B_, 4); q.dot(7 * G, 1 * G, "e0402e", 3)
    q.dot(1.6 * G, -1.2 * G, "14100a", 0, 2 if G > 1.1 else None); q.dot(1.2 * G, -1.8 * G, c.get("eyec", "ffffff"), 5, 1)
    if c.get("brow"): q.line((-.6 * G, -2.6 * G), (3 * G, -2 * G), c["brow"], 1)
    wingf(f, (x - 1 * G, y - 2.4), 17 * G, .25 + fl * 1.1 - dv * .6, m, 0, c.get("tip")); return f
def rocky(c, p):
    """돌멩이 정령: 이끼 낀 돌 세 개가 쌓인 몸, 갈라진 틈에서 빛나는 눈, 떠 있는 조약돌 손"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 6; j = abs(sin(w)) * 3 if run else 0
    for i, (dx, dy, rx, ry, ph) in enumerate(((0, -6, 9.6, 6.4, 0), (1.4, -16, 7.6, 5.8, .8), (2.6, -25, 5.6, 4.8, 1.6))):
        o = (x + dx + (sin(w + ph) * .8 if run else 0) + k * i * 1.5, FY + dy - j * (1 + i * .25)); f.ball(o, rx, ry, s, .1 * (i - 1), bias=.06 - i * .02)
        f.ball((o[0] - rx * .3, o[1] - ry * .6), rx * .6, ry * .35, c["moss"], bias=.2, spec=False, clip=Y < o[1] - ry * .45)
        f.line((o[0] - rx * .5, o[1] + 1), (o[0] + rx * .2, o[1] + ry * .5), s, 1)
    h = (x + 2.6 + k * 3, FY - 25 - j * 1.5); f.line((h[0] + 1, h[1] + .4), (h[0] + 5, h[1]), "1a1620", 0)
    for d in (1.6, 4): f.dot(h[0] + d, h[1] + .2, c["eye"], 5); f.glow.append((h[0] + d, h[1] + .2, .9, c["eye"]))
    for d, b in ((7, .1), (-6, -.3)):
        hx = x + d + k * 8 * (d > 0) + sin(w + d) * .6; hy = FY - 15 - j + sin(w * 1.4 + d) * 1.6 - max(0, -k) * 6 * (d > 0); f.ball((hx, hy), 2.6, 2.2, s, bias=b)
    return f
def wisp(c, p):
    """푸른 도깨비불: 꼬리가 말려 올라가는 불꽃 몸, 작은 얼굴, 뒤로 흩날리는 불씨"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 9; y = FY - 20 + sin(w) * 2.6; fl = sin(w * 2) * 1.4
    for i in range(6): a = (w * .6 + i / 6) % 1; f.dot(x - 6 - a * 14, y + 4 - a * 10 + sin(i * 2 + w) * 2, s if i % 2 else c["core"], 5 - a * 2)
    f.poly([(x - 8, y + 2), (x - 6, y - 6), (x - 9 + fl, y - 13), (x - 4, y - 10), (x - 1, y - 18 + fl), (x + 2, y - 10), (x + 6, y - 14 - fl), (x + 7.6, y - 4), (x + 8, y + 2)], s, 4)
    f.ball((x, y + 1), 8.2, 7.4, s, bias=.2); f.ball((x + 1, y - 1), 4.6, 5, c["core"], bias=.6, ao=0, spec=False)
    eyes(f, x + 1.6, y - 1, m="1a2a5a", gap=3.6, r=1.1, h=1.7); f.limb((x + 2.6, y + 2.6), (x + 4, y + 2.8), .6 + max(0, k) * .6, .6, "1a2a5a", bias=-.5, ao=0)
    f.glow.append((x, y - 1, 2.4 + max(0, k) * 1.4, c["core"])); return f
def lotus(c, p):
    """수련 봉오리: 연잎 배를 타고 미끄러져요. 공격할 때 꽃잎이 열리며 빛 구슬을 쏘아요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 5; o = .15 + max(0, k) * .85; sw = sin(w) * .08; pd = c["pad"]; pt = c["petal"]
    f.ball((x, FY - 2), 13, 2.8, pd, bias=.1); f.poly([(x + 6, FY - 2), (x + 13, FY - 3.4), (x + 13, FY - 1)], "000000", 0); f.a[(f.mat == "000000")] = False
    f.limb((x - 8, FY - 2.6), (x - 11 + sin(w) * 1.4, FY - 8), 1.4, .8, pd, bias=.1); leaf_ = Loc(f, (x - 11 + sin(w) * 1.4, FY - 9), -.6); leaf_.ball(0, 0, 3, 1.6, pd, bias=.2)
    b = (x, FY - 11); O = Loc(f, b, sw)
    for i, a in enumerate((-1.1, 1.1, -.6, .6, 0)):
        A = a * (1 + o * .9); O.poly([(0, 3), (sin(A) * 7 - cos(A) * 3, -cos(A) * 7 - sin(A) * 3 + 3), (sin(A) * 12, -cos(A) * 12 + 3), (sin(A) * 7 + cos(A) * 3, -cos(A) * 7 + sin(A) * 3 + 3)], pt, 2 + (i > 1) + (i == 4) * .5)
    if o > .4: O.ball(0, -3, 3.4 * o, 3.4 * o, c["core"], bias=.6, ao=0); f.glow.append(O.P(0, -3) + (1 + o * 1.8, c["core"]))
    eyes(f, *O.P(-1.6, 0), m="3a1430", gap=3.6, r=1, h=1.4)
    return f
def firefly(c, p):
    """반딧불 벌레: 통통한 몸, 꽁무니가 밝게 빛나요. 날개가 빠르게 파닥여요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 8; y = FY - 24 + sin(w) * 3 + max(0, k) * 5; s = c["skin"]; fl = (1 if int(w * 2.55) % 2 else -1)
    f.ball((x - 3, y - 6 - fl), 6, 3, c["wingc"], -.6 - fl * .4, bias=.3, spec=False)
    f.ball((x - 7, y + 1), 6.4, 5, c["glow"], .3, bias=.5); f.glow.append((x - 8, y + 2, 1.8 + (sin(w * 3) + 1) * .6, c["glow"]))
    f.ball((x, y - 1), 4.4, 4, s, bias=.06)
    for d in (-1, 1.6): f.limb((x + d, y + 3), (x + d - 1, y + 7), .6, .5, s, ao=0)
    f.ball((x + 5, y - 2.6), 3.8, 3.6, s, bias=.12); f.ball((x + 6.6, y - 3), 1.6, 1.8, "ffffff", bias=.2, ao=0); f.dot(x + 7.2, y - 2.8, "14100a", 0, 2)
    for d in (0, 2): f.limb((x + 5 + d, y - 5.6), (x + 7 + d * 1.6, y - 11 + d), .5, .5, s, ao=0); f.dot(x + 7 + d * 1.6, y - 11 + d, c["glow"], 5)
    f.ball((x - 4, y - 6 + fl), 7.4, 3.4, c["wingc"], -.3 + fl * .4, bias=.35, spec=False); return f
def turtle(c, p):
    """거북: 등딱지 위에 장식 (연잎, 또는 보스는 버드나무 작은 섬 + 석등)"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; sh = c["shell"]; R = c.get("R", 12); x = CX - 3 + k * 4; y = FY - 5 - (abs(sin(w)) * .6 if run else 0)
    for d, ph, bk in ((-R * .6, w + pi, 1), (R * .55, w, 1), (-R * .7, w, 0), (R * .5, w + pi, 0)):
        t = x + d + (cos(ph) * 2.4 if run else k * 2 * (d > 0)); f.limb((x + d * .8, y - 2), (t, FY - 2), R * .24, R * .22, s, bias=-.4 * bk); f.ball((t + .6, FY - 1.6), R * .25, 1.4, s, bias=-.4 * bk)
    f.limb((x - R, y - 2), (x - R - 3, y), 1.6, .8, s)
    hd = (x + R + 4 + k * 5, y - R * .45 - max(0, -k) * 2 + sin(w) * .5); f.limb((x + R * .6, y - 3), hd, R * .26, R * .22, s, bias=.05)
    q = Loc(f, hd, k * .2); q.ball(0, 0, R * .34, R * .3, s, bias=.12); q.ball(R * .2, R * .06, R * .24, R * .18, s, bias=.15, ao=0)
    q.ball(.6, -R * .08, R * .07 + .4, R * .08 + .6, c.get("eye", "14100a"), bias=.6 if c.get("eye") else -.6, ao=0); q.dot(0, -R * .14, "ffffff", 5, 1); q.line((R * .1, R * .16), (R * .34, R * .12), "2a2230", 1)
    if c.get("eye"): f.glow.append(q.P(.6, -R * .08) + (1.4, c["eye"]))
    f.ball((x, y - 4), R, R * .72, sh, clip=Y < y - 1, bias=.05); f.limb((x - R + 1, y - 1.6), (x + R - 1, y - 1.6), 1.6, 1.6, c.get("rim", s), bias=-.05)
    for (a, b, r) in ((-.5, -.42, .3), (0, -.58, .32), (.5, -.42, .3), (-.25, -.2, .24), (.25, -.2, .24)): f.ball((x + a * R, y - 4 + b * R), r * R, r * R * .7, sh, bias=.2, spec=False, ao=0); f.line((x + a * R - r * R * .8, y - 4 + b * R + r * R * .6), (x + a * R + r * R * .8, y - 4 + b * R + r * R * .6), sh, 1)
    if c.get("isle"):       # 늪거북 왕: 이끼 언덕 + 버드나무 + 석등 + 반딧불
        f.ball((x - 1, y - R * .7 - 2), R * .75, R * .28, c["moss"], clip=Y < y - R * .7, bias=.1)
        tr = (x - 3, y - R * .7 - 3); top = (x - 5, y - R * 1.9); chain(f, [tr, (x - 2, y - R * 1.3), top], [2.4, 1.8, 1.2], "6a4a34", bias=.05)
        for (a, b, r) in ((-6, 0, 6.4), (3, -1, 5.6), (-1, -4, 6), (-10, 3, 4.4), (7, 3, 4)): f.ball((top[0] + a, top[1] + b), r, r * .7, c["leaf"], bias=.08)
        for i in range(9): a = top[0] - 13 + i * 3.2; f.line((a, top[1] + 2), (a + sin(w + i) * .8, top[1] + 9 + (i * 7) % 5), c["leaf"], 2 + i % 2)
        lx = x + R * .45; ly = y - R * .78; f.poly([(lx - 2.6, ly), (lx - 2, ly - 4), (lx + 2, ly - 4), (lx + 2.6, ly)], "8a8a94", 3); f.poly([(lx - 3.4, ly - 4), (lx, ly - 7), (lx + 3.4, ly - 4)], "6a6a78", 3); f.ball((lx, ly - 2.2), 1.2, 1.2, "ffd27a", bias=.6, ao=0); f.glow.append((lx, ly - 2.2, 1.6, "ffd27a"))
        for i in range(4): f.glow.append((x - 14 + i * 9 + sin(w + i) * 2, y - R * 2 + cos(w * 1.3 + i) * 3 - i * 2, 1.2, "c8ff8a"))
    return f
# ================= 바닷가 =================
def hermit(c, p):
    """소라게: 큰 소라 껍데기를 지고, 한쪽 집게만 커요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 2 + k * 4; y = FY - 9 + (sin(w * 2) * .6 if run else 0)
    legs(f, (-4, 2, 8), y + 1, 1.2, s, w, run, True, 2.4, 1.2)
    o = (x - 4, y - 7); f.ball(o, 10, 9, c["shell"], bias=.06); f.poly([(o[0] - 7, o[1] - 5), (o[0] - 14, o[1] - 12), (o[0] - 4, o[1] - 9)], c["shell"], 3)
    for i in range(34): t = i / 33; r = 8.6 * (1 - t * .9); a = t * 9.5; f.dot(o[0] + cos(a) * r, o[1] + sin(a) * r * .9, c["line"], 1 + (i % 3 == 0) * 3)
    f.ball((x + 6, y - 2), 5.4, 4.4, s, bias=.1)
    for d in (0, 2.6): f.limb((x + 7 + d, y - 5), (x + 8 + d, y - 11), .6, .6, s, ao=0); f.ball((x + 8 + d, y - 11.6), 1.5, 1.5, "f8f0da", bias=.3, ao=0); f.dot(x + 8.4 + d, y - 11.8, "14100a", 0)
    legs(f, (-2, 4, 10), y + 2, 1.2, s, w + .8, run, False, 2.4, 1.4)
    e = (x + 13 + k * 8, y - 3 - max(0, -k) * 8 + max(0, k) * 2); f.limb((x + 9, y), e, 1.8, 1.6, s); f.ball((e[0] + 2.6, e[1] - 1.6), 4.6, 4, c.get("claw", s), .4, bias=.1)
    op = .4 + max(0, -k) * .6; f.poly([(e[0] + 4, e[1] - 4), (e[0] + 10, e[1] - 6 - op * 3), (e[0] + 6, e[1] - 1.6)], c.get("claw", s), 4); f.poly([(e[0] + 4, e[1]), (e[0] + 9, e[1] + 1 + op * 2), (e[0] + 6, e[1] - 1)], c.get("claw", s), 2)
    return f
def starfish(c, p):
    """불가사리: 다섯 팔로 바퀴처럼 굴러와요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 9; y = FY - 11; r = -w * .8 if run else sin(w) * .1 + k * 2.4
    for i in range(5):
        a = r + i * 2 * pi / 5 - pi / 2; t = (x + cos(a) * 11, y + sin(a) * 11); f.limb((x, y), t, 4.4, 1.6, s, bias=.1 - .25 * (sin(a) > .3))
        for j in (.35, .6, .82): f.dot(x + cos(a) * 11 * j, y + sin(a) * 11 * j, c["dot"], 4)
    f.ball((x, y), 5, 5, s, bias=.15); eyes(f, x - 1.4, y - 1.6, m="3a1420", gap=3.6, r=1, h=1.5); f.limb((x + .2, y + 2), (x + 2, y + 2.2), .6 + max(0, k) * .6, .6, "3a1420", bias=-.5, ao=0); return f
def clam(c, p):
    """진주 조개: 입을 여닫으며 폴짝 뛰어요. 속의 진주가 빛나요"""
    f = Fig(); w, k, run = base(p); sh = c["shell"]; o = (.28 + .28 * sin(w * 2) if run else .2 + sin(w) * .05) + max(0, k) * .7; j = max(0, sin(w * 2)) * 3 if run else 0; x = CX + k * 5; hy = FY - 6 - j
    f.ball((x + 1, hy + .4), 11, 5.4, sh, clip=Y > hy, bias=.02)
    f.ball((x + 1, hy), 9.6, 2.6 + o * 4, "3a1a2a", bias=-.6, spec=False, ao=0, clip=Y < hy + 1.2); f.ball((x + 2, hy - 1 - o * 2), 2.4, 2.4, c["pearl"], bias=.6, ao=0)
    if o > .35: f.glow.append((x + 2, hy - 1 - o * 2, .8 + o * 1.4, c["pearl"]))
    for d in (-1.6, 1.8): f.ball((x + 5 + d, hy - .4 - o * 3), 1.2, 1.3, "f8f0e0", bias=.3, ao=0); f.dot(x + 5.4 + d, hy - .4 - o * 3, "14100a", 0)
    T = Loc(f, (x - 9.6, hy), -o); T.ball(10.6, 0, 11, 6.4, sh, top=.2, bias=.1)
    for a in (-.8, -.4, 0, .4, .8): T.line((10.6 + sin(a) * 2, -1), (10.6 + sin(a) * 10, -cos(a) * 6 + .4), sh, 1)
    f.limb((x - 10, hy - .6), (x - 8, hy + .6), 1.6, 1.6, c.get("hinge", sh), bias=-.1); return f
def seal(c, p):
    """아기 물개: 배로 통통 밀고 와요. 큰 눈과 수염"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; sq = sin(w * 2) * .14 if run else sin(w) * .04; x = CX - 1 + k * 8; hy = FY - 15 - sq * 10 + max(0, k) * 4
    f.poly([(x - 12, FY - 4), (x - 19, FY - 8 + sin(w) * 1.6), (x - 18, FY - 1), (x - 12, FY - 2)], s, 2)
    f.limb((x - 11, FY - 4), (x + 4, FY - 8 - sq * 5), 3.6, 8 * (1 + sq * .5), s, bias=.05); f.limb((x - 8, FY - 2.4), (x + 4, FY - 4), 2.6, 5, c["belly"], bias=.15)
    for (a, b) in ((-6, -8), (-2, -11), (-9, -6)): f.dot(x + a, FY + b, s, 1, 2 if K > 1 else 1)
    f.limb((x + 3, FY - 6), (x + 7 + k * 3, FY - 1.6), 2.2, 1.6, s, bias=-.1)
    f.ball((x + 6, hy), 6.4, 5.8, s, bias=.12); f.ball((x + 10.4, hy + 2), 3.4, 2.6, c["belly"], bias=.2)
    f.dot(x + 12.4, hy + .6, "14100a", 1); f.ball((x + 7.6, hy - 1.6), 1.8, 2, "14100a", bias=-.5, spec=False, ao=0); f.dot(x + 7, hy - 2.6, "ffffff", 5, 1)
    for d in (-1, 1): f.line((x + 11, hy + 2 + d * .6), (x + 15.6, hy + 1.4 + d * 1.8), "e8e8f0", 4)
    return f
def mer(c, p):
    """인어 파수꾼: 꼬리를 말아 모래 위에 서고, 산호 삼지창을 들어요"""
    f = Fig(); w, k, run = base(p); x = CX - 3 + k * 6; hy = FY - 17 - (abs(sin(w)) * 2 if run else sin(w) * .6); tl = c["tail"]
    P = [(x, hy), (x - 3, hy + 6), (x - 5, FY - 5), (x - 1, FY - 2), (x + 6, FY - 2.4), (x + 11, FY - 5 + sin(w) * 1.6)]; chain(f, P, [5.6, 5, 4, 3, 2, 1.2], tl, bias=.05)
    e = P[-1]; f.poly([(e[0], e[1]), (e[0] + 6, e[1] - 6 + sin(w) * 1.4), (e[0] + 4, e[1]), (e[0] + 7, e[1] + 4)], c["fin"], 3)
    for i in range(12): t = i / 11; a = mx(P[int(t * 4)], P[int(t * 4) + 1], t * 4 % 1); f.dot(a[0] + (i % 2), a[1] - 1, tl, 4, 1)
    ch = (x + 1 + k * 2, hy - 10); Q = Loc(f, ch, .06 + k * .15)
    bh = Q.P(7 + k * 4, 2); f.limb(Q.P(3, -2), bh, 1.8, 1.5, "skin", bias=-.3)
    f.ball(mx((x, hy), ch, .45), 5, 5.6, "skin", bias=.08); Q.ball(.6, .6, 5.4, 5.6, "skin", bias=.12); Q.ball(2, -.4, 3.6, 3, c["armor"], bias=.2); Q.limb((-4, 5), (5, 5.6), 1.2, 1.2, c["pearl"], bias=.3)
    q = Loc(f, Q.P(1.2, -10.4), 0); heropix.HEAD["hair"](q, p, dict(c, fem=1, style="long", eyec=c.get("eyec", "gem"))); q.ball(-6, -1, 2.2, 3, c["fin"], -.4, bias=.2)
    hd = Q.P(8 + k * 6, -1 - k * 2); wq = Loc(f, hd, -.9 + k * .9); heropix.wp_staff(wq, dict(tip="spear", tipc=c["coral"], wood=c["coral"]), dict(cast=0))
    fs = Q.P(-3, -2); fe = ik(fs, hd, 6, 6, 1); f.limb(fs, fe, 2, 1.8, "skin"); f.limb(fe, hd, 1.8, 1.6, "skin"); f.ball(hd, 1.8, 1.8, "skin", bias=.1); return f
def seahorse(c, p):
    """해마 기사: 금 투구와 깃, 산호 창. 둥실 떠서 창으로 찔러요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 2 + k * 5; y = FY - 24 + sin(w) * 2.4; fl = sin(w * 3) * .3
    P = [(x + 4, y - 12), (x + 6, y - 4), (x + 4, y + 4), (x, y + 11), (x - 5, y + 15), (x - 9, y + 12), (x - 7, y + 8), (x - 4, y + 9)]
    f.poly([(x + 1, y - 8), (x - 8, y - 6 + fl * 8), (x - 9, y + 2 - fl * 6), (x - 1, y + 3)], c["fin"], np.where(np.sin(Y * 1.4) > 0, 3, 2))
    chain(f, P, [6, 7.4, 6.8, 5.2, 3.6, 2.4, 1.6, 1], s, bias=.06)
    for i in range(7): a = mx(P[1], P[3], i / 6); f.line((a[0] + 1, a[1]), (a[0] + 6 - i * .5, a[1] + .8), c["belly"], 4)
    f.ball(mx(P[1], P[2], .5), 5, 5.4, c["armor"], bias=.15); f.line(mx(P[1], P[2], .2), mx(P[1], P[2], .9), c["armor"], 5)
    hd = (x + 7 + k * 2, y - 19); q = Loc(f, hd, .25 + k * .1)
    for i in range(3): q.poly([(-3, -1 + i * 3), (-9 - i, -3 + i * 4.4 + sin(w + i)), (-3, 2 + i * 3)], c["plume"], 3)
    q.ball(0, 0, 5, 4.6, s, bias=.12); q.limb((3, 1.6), (12, 3.6), 2.2, 1.8, s, bias=.1); q.ball(12, 3.6, 1.6, 1.8, s, bias=.2)
    q.ball(1.8, -.4, 1.8, 1.8, "f8f4e8", bias=.3, ao=0); q.dot(2.4, -.4, "14100a", 0, 2); q.ball(-.4, -2.4, 5.6, 3.8, c["armor"], top=-.8, bias=.15); q.poly([(1, -3), (7, -1.6), (1, -.6)], c["armor"], 4); crown(q, -6.6, c["armor"], w=3.6)
    hh = (x + 13 + max(0, k) * 8, y - max(0, k) * 6); wq = Loc(f, hh, -1.45 + max(0, k) * 1.35); heropix.wp_staff(wq, dict(tip="spear", tipc=c["coral"], wood=c["coral"]), dict(cast=0))
    f.limb((x + 6, y - 5), hh, 1.6, 1.4, s, bias=.1); f.ball(hh, 1.8, 1.8, s, bias=.1)
    for i in range(3): f.glow.append((x - 12 + i * 5 + sin(w + i) * 2, y - 14 - ((w * 3 + i * 8) % 20), .8, "bfe8ff"))
    return f
# ================= 바다 =================
def fish(c, p):
    """물고기 뼈대: 날치(지느러미 날개로 물 위를 날아요), 등불 아귀(이마의 등불), 돌고래(물 위로 뛰어올라요)"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; md = c["mode"]
    if md == "angler":
        x = CX + k * 8; y = FY - 16 + sin(w) * 2; o = max(0, k) * 4
        f.poly([(x - 8, y), (x - 15, y - 6 + sin(w) * 2), (x - 14, y + 6 + sin(w) * 2)], c["fin"], 2)
        f.ball((x, y), 9.6, 8.6 + o * .2, s, bias=.05); f.ball((x + 1, y + 3), 6.6, 4.4, c["belly"], bias=.1, spec=False)
        f.poly([(x + 2, y + 1), (x + 10, y - 1 - o), (x + 10, y + 5 + o), (x + 3, y + 5)], "1a0a18", 0)
        for i in range(4): f.poly([(x + 4 + i * 1.6, y - .6 - o * .3), (x + 4.8 + i * 1.6, y + 2), (x + 5.6 + i * 1.6, y - .4 - o * .3)], "f8f0e0", 5); f.poly([(x + 4.6 + i * 1.6, y + 4.6 + o * .3), (x + 5.4 + i * 1.6, y + 2.6), (x + 6.2 + i * 1.6, y + 4.6 + o * .3)], "f8f0e0", 4)
        f.ball((x + 3, y - 4), 2.6, 2.6, "f8f4e8", bias=.3, ao=0); f.ball((x + 3.6, y - 4), 1.4, 1.6, "14100a", bias=-.6, spec=False, ao=0); f.dot(x + 2.6, y - 5, "ffffff", 5, 1)
        P = [(x + 1, y - 8), (x + 5, y - 15), (x + 11 + sin(w) * 1.4, y - 16), (x + 14 + sin(w) * 2, y - 11)]; chain(f, P, [.9, .8, .7, .6], s, ao=0)
        f.ball(P[-1], 2.2, 2.6, c["lamp"], bias=.6, ao=0); f.glow.append(P[-1] + (1.8 + sin(w * 2) * .4, c["lamp"]))
        f.poly([(x - 2, y + 2), (x - 7, y + 8), (x + 1, y + 6)], c["fin"], 3); return f
    if md == "dolphin":
        a = (w % (2 * pi)) / (2 * pi) if run else .5; x = CX - 1 + k * 8; y = FY - 14 - sin(a * pi) * 8 * run + max(0, k) * 2; an = (a - .5) * 1.1 * run + k * .2; O = Loc(f, (x, y), an)
        P = [(-14, -1), (-8, -1.6), (0, -2.4), (8, -1.2), (13, 1)]; O.poly([(-14, -1), (-19, -6), (-17, -1), (-19, 4)], s, 3)
        chain(f, [O.P(*q_) for q_ in P], [1.4, 3.6, 5.6, 4.8, 2.6], s, bias=.06); O.limb((-6, 1.6), (9, 1.6), 2, 2.6, c["belly"], bias=.15)
        O.poly([(-2, -7), (-6, -13), (3, -7)], s, 3); O.poly([(3, 2), (-1, 7 + sin(w) * 1.5), (6, 3)], s, 2); O.limb((12, 1.4), (17, 2.6), 1.6, 1.2, s, bias=.1)
        O.dot(9.6, -1.6, "14100a", 0, 2); O.dot(9.2, -2.2, "ffffff", 5, 1); O.line((11, 2.6), (15, 2.8), "2a2240", 1)
        if run and (a < .12 or a > .88): [f.dot(x + d, FY - 2 - abs(d) * .3, "d8f0ff", 5) for d in (-6, -3, 3, 6)]
        return f
    # 날치
    x = CX + k * 10; y = FY - 20 - abs(sin(w)) * 6 * run + max(0, k) * 4; an = cos(w) * .25 * run + k * .15; O = Loc(f, (x, y), an); fl = sin(w * 2) * .5
    O.poly([(-9, 0), (-15, -5), (-13, 0), (-15, 5)], c["fin"], 3)
    for sg, bi in ((-1, -1), (1, 0)):
        o = Loc(f, O.P(0, -1), an - .2 * sg - fl); o.poly([(0, 0), (-5, -9 * sg * -1 if sg < 0 else 0), (-12, -8), (-14, -2), (-8, 0)] if sg < 0 else [(0, 0), (-4, -7), (-11, -10), (-14, -3), (-8, .6)], c["wingc"], 3 + bi)
        [o.line((0, 0), e, c["fin"], 2 + bi) for e in ((-11, -9.4), (-13, -5), (-12, -2))]
    chain(f, [O.P(-10, 0), O.P(-3, -.4), O.P(4, -.6), O.P(8, .4)], [1.4, 3, 3.4, 2.2], s, bias=.06); O.limb((-6, 1.2), (6, 1), 1.2, 1.6, c["belly"], bias=.2)
    O.dot(5, -.8, "14100a", 0, 2); O.dot(4.6, -1.4, "ffffff", 5, 1); return f
def serpent(c, p):
    """물결 바다뱀: 물 위로 두 번 솟은 몸, 반투명 지느러미 갈기, 몸의 빛 점. 물속에서 솟아올라요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 2 + k * 5
    for j, (cx, r) in enumerate(((x - 18, 6.4), (x - 6, 8))):
        P = [(cx - r + cos(t) * .2 + sin(w + j) * .6, FY - sin(t / 6 * pi) * (r + 3 + sin(w * 1 + j * 2) * 1.6)) for t in range(7)]; P = [(cx - r + i / 6 * 2 * r, y_) for i, (_, y_) in enumerate(P)]
        chain(f, P, [3.2 - j * .0, 3.6, 3.8, 3.8, 3.6, 3.2, 3], s, bias=.06)
        for i in (1, 3, 5): f.poly([(P[i][0] - 1.6, P[i][1] - 3), (P[i][0] - .6 - 1, P[i][1] - 8 - sin(w + i) * 1.4), (P[i][0] + 1.8, P[i][1] - 3.4)], c["fin"], 3)
        for i in (2, 4): f.dot(P[i][0], P[i][1] - .8, c["spot"], 5); f.glow.append((P[i][0], P[i][1] - .8, .9, c["spot"]))
    hd = (x + 13 + k * 8, FY - 25 + max(0, k) * 12 + sin(w) * 1.6); N = [(x + 2, FY), (x + 4, FY - 9), (x + 7 + k * 3, FY - 18 + max(0, k) * 6), hd]; chain(f, N, [4, 4, 3.6, 3.4], s, bias=.06)
    for t in (.2, .45, .7): a = mx(N[1], N[3], t); f.poly([(a[0] - 2.6, a[1] - 1), (a[0] - 7, a[1] - 5 + sin(w + t * 6)), (a[0] - 2, a[1] - 3.4)], c["fin"], 3)
    q = Loc(f, hd, .2 + k * .4); q.ball(0, 0, 4.6, 3.8, s, bias=.12); q.poly([(1, -2), (10, 0), (10.6, 1.6), (1.4, 3)], s, np.where(Y < q.P(5, .4)[1], 4, 3))
    q.poly([(1, 1.6), (10, 1.8 + max(0, k) * 3), (2, 3.4)], "2a1020", 1); q.ball(2.4, -1.4, 1.5, 1.4, c.get("eye", "ffd24a"), bias=.5, ao=0); q.dot(2.8, -1.4, "14100a", 0)
    for i in range(3): q.poly([(-2 - i * 1.6, -3), (-8 - i * 2.6, -8 + i * 2 + sin(w + i)), (-2 - i * 1.6, 0)], c["fin"], 3 + (i % 2))
    f.a[Y > FY] = False; return f
def octo(c, p):
    """큰 문어: 바다에서 솟아올라 여덟 다리를 휘둘러요. 한 다리에 배의 등불을 들고, 산호 왕관을 써요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - .6 + k * 4; y = FY - 34 + sin(w) * 1.6 + max(0, k) * 4
    for i in range(8):
        sd = -1 if i < 4 else 1; j = i % 4; a0 = (x + sd * (3 + j * 2), y + 11); ph = w + i * .8
        if i == 7: P = [a0, (x + 14, y + 6), (x + 18 + sin(w) * 1.4, y - 4), (x + 17, y - 13)]
        elif i == 6 and k > 0: P = [a0, (x + 14 + k * 4, y + 8 - k * 10), (x + 22 + k * 8, y - 2 - k * 6), (x + 28 + k * 6, y + 6 - k * 2)]
        else: r = 6.5 + j * 2; P = [a0, (a0[0] + sd * r * .5 + sin(ph) * 1.6, a0[1] + 9), (a0[0] + sd * r + sin(ph + 1) * 2, FY - 4), (a0[0] + sd * (r + 5) + sin(ph + 2) * 2.4, FY - 7 - abs(sin(ph)) * 4)]
        chain(f, P, [4.2, 3.2, 2.2, 1], s, bias=.04 - .3 * (j % 2 == 0 and sd < 0))
        for t in (.3, .55, .8): b = mx(P[1], P[2], t) if t < .6 else mx(P[2], P[3], t - .5); f.dot(b[0] + sd * .6, b[1] + 1.4, c["sucker"], 4)
    lt = (x + 17, y - 16); f.limb(lt, (lt[0], lt[1] - 3), .5, .5, "gold", ao=0); f.poly([(lt[0] - 2.6, lt[1] + 5), (lt[0] - 2.2, lt[1] - 1), (lt[0] + 2.2, lt[1] - 1), (lt[0] + 2.6, lt[1] + 5)], "ffd27a", 5); f.limb((lt[0] - 2.8, lt[1] - 1.4), (lt[0] + 2.8, lt[1] - 1.4), .9, .9, "3a2a2a"); f.limb((lt[0] - 2.8, lt[1] + 5.4), (lt[0] + 2.8, lt[1] + 5.4), .9, .9, "3a2a2a"); f.glow.append((lt[0], lt[1] + 2, 2.2 + sin(w * 2) * .4, "ffd27a"))
    f.ball((x - 2, y - 2), 14, 15, s, .25, bias=.05); f.ball((x + 2, y + 6), 11, 7, s, bias=.1)
    for (a, b, r) in ((-10, -8, 1.6), (-6, -13, 1.2), (-12, 0, 1.2), (-3, -6, 1)): f.ball((x + a, y + b), r, r, c["spot"], bias=.6, ao=0); f.glow.append((x + a, y + b, r * .8, c["spot"]))
    for d in (3.4, 10): f.ball((x + d, y + 2), 3, 3.2, c.get("eyec", "ffd86a"), bias=.3, ao=0); f.limb((x + d + .6, y + .4), (x + d + .6, y + 4.4), .6, .6, "14100a", bias=-.6, ao=0); f.dot(x + d - .8, y + .8, "ffffff", 5, 1); f.ball((x + d, y - .4), 3.4, 1.9, s, clip=Y < y + .2, bias=.05, ao=0)
    q = Loc(f, (x - 1, y - 14), .2); crown(q, -1, c["crown"], w=7, gem="e85a8a")
    return f
# ================= 동굴 =================
def axolotl(c, p):
    """수정 도롱뇽: 머리 옆 빛나는 아가미 가지, 등에 수정 가시, 늘 웃는 얼굴"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 1 + k * 7; y = FY - 6 + max(0, -k) * -1; wg = sin(w * 2) * 1.4 if run else sin(w) * .5
    P = [(x - 6, y), (x - 13, y - 1 + wg), (x - 20, y - 3 - wg), (x - 25, y - 4 + wg)]; chain(f, P, [3.6, 2.8, 2, .8], s); f.poly([(x - 10, y - 3), (x - 24, y - 7 + wg), (x - 20, y - 2)], c["fin"], 3)
    def lg(d, ph, bk): t = x + d + (cos(w + ph) * 3 if run else 0); f.limb((x + d, y + 1), (t, FY - 1 - (max(0, -sin(w + ph)) * 2 if run else 0)), 1.4, 1.1, s, bias=-.4 * bk)
    lg(-4, pi, 1); lg(6, 0, 1); f.limb((x - 7, y), (x + 6, y - .4), 4.4, 4.2, s, bias=.05); f.limb((x - 5, y + 2.4), (x + 5, y + 2), 1.8, 2, c["belly"], bias=.15); lg(-6, 0, 0); lg(4, pi, 0)
    for (a, h, l) in ((-5, 4.4, -1), (-.6, 6.4, 0), (3.4, 4.6, 1)): gem(f, (x + a, y - 3), h, 1.8, c["crystal"], l)
    f.glow.append((x - 1.2, y - 7.6, .9, c["crystal"]))
    hd = (x + 11 + k * 5, y - 3 + sin(w) * .4); q = Loc(f, hd, k * .15)
    for sg in (-1, 1):
        for i, a in enumerate((-2.2, -1.7, -1.2)): e = (-2 + cos(a) * 7, sin(a) * 6 * (1 if sg < 0 else .9) - 1); q.limb((-2, -1), e, 1, .7, c["gill"], bias=.2 + sg * .1, ao=0); q.dot(e[0], e[1], c["gill"], 5); sg < 0 and i == 1 and f.glow.append(q.P(*e) + (1.2, c["gill"]))
    q.ball(0, 0, 5.4, 4.2, s, bias=.12); q.dot(2.4, -1.2, "14100a", 0, 2); q.dot(2, -1.8, "ffffff", 5, 1); q.line((1, 2), (5, 1.6), "3a1a2a", 1); q.dot(5.2, 1.2, "3a1a2a", 1)
    return f
def glowworm(c, p):
    """반딧불 지렁이: 동굴 천장에서 실을 타고 내려와 흔들려요. 꼬리 끝이 등불처럼 빛나요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + sin(w) * 2 + k * 6; y = FY - 24 + sin(w * .5) * 2 + max(0, k) * 12
    f.line((x + 1, 0), (x + 1, y - 8), c["silk"], 4); [f.dot(x + 1 + sin(i) * .3, i * 7 % (y - 9), c["silk"], 5) for i in range(1, 6)]
    P = [(x + 1, y - 8), (x + 2, y - 3), (x, y + 2), (x - 3 + sin(w) * 1.4, y + 6), (x - 2 + sin(w + 1) * 2, y + 10)]; R = [3.4, 3.8, 3.6, 3, 2.4]
    for i in range(len(P) - 1): f.limb(P[i], P[i + 1], R[i], R[i + 1], s, bias=.06, ao=int(i == 0)); f.line((P[i + 1][0] - R[i + 1], P[i + 1][1]), (P[i + 1][0] + R[i + 1], P[i + 1][1]), s, 1)
    f.ball(P[-1], 3.2, 3.4, c["glow"], bias=.6, ao=0); f.glow.append(P[-1] + (1.6 + sin(w * 2) * .4, c["glow"]))
    q = Loc(f, (x + 2, y - 8), .3); q.ball(1, 0, 3.6, 3.4, s, bias=.15); q.dot(2.6, -.6, "14100a", 0, 2); q.dot(2.2, -1.2, "ffffff", 5, 1)
    for d in (-1, 1): q.limb((3, 1.6), (5.4, 1.6 + d * 1.2 + max(0, k) * d), .6, .4, "e8d8c0", ao=0)
    return f
def stalag(c, p):
    """종유석 괴물: 고깔 바위 몸 끝에 수정, 갈라진 틈의 눈. 통 튀어 와서 뾰족한 끝으로 찔러요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; j = abs(sin(w)) * 3.4 if run else 0; x = CX + k * 7; O = Loc(f, (x, FY - 1 - j), k * .55)
    O.poly([(-10, 0), (-7, -12), (-3, -26), (0, -34), (2, -25), (6, -12), (10, 0)], s, np.where(X < O.P(-1, -10)[0] + (Y - O.o[1]) * .1, 4, np.where(X < O.P(4, 0)[0], 3, 2)))
    for (a, b, e) in ((-6, -3, -12), (4, -5, -16), (-2, -14, -24)): O.line((a, b), (a + 1, e), s, 1)
    O.poly([(-2.4, -26), (0, -37), (2, -26)], c["crystal"], 4); f.glow.append(O.P(0, -31) + (1.1, c["crystal"]))
    O.poly([(-3, -14), (5, -15), (4, -11), (-3, -11.4)], "1a1620", 0)
    for d in (-.6, 2.6): O.dot(d, -13, c["eye"], 5); f.glow.append(O.P(d, -13) + (.8, c["eye"]))
    for d, b in ((8, .1), (-8, -.3)): h = O.P(d * 1.2 + (k * 3 if d > 0 else 0), -8 - max(0, -k) * 4 * (d > 0)); f.ball(h, 2.2, 1.8, s, bias=b)
    return f
def snail(c, p):
    """등불 달팽이: 껍데기 속에 따뜻한 불빛, 소용돌이 틈으로 빛이 새요. 천천히 밀고 와요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; st = sin(w) * 1.4 if run else 0; x = CX - 2 + k * 6
    f.limb((x - 11 - st, FY - 2), (x + 8 + st, FY - 2.6), 2.4, 3, s, bias=.1)
    hd = (x + 10 + st + k * 4, FY - 8); f.limb((x + 7 + st, FY - 3), hd, 3, 2.6, s, bias=.1)
    for d in (0, 2.4): e = (hd[0] + 2 + d, hd[1] - 7 - d * .4 + sin(w + d) * .6); f.limb(hd, e, .7, .6, s, ao=0); f.ball(e, 1.2, 1.2, s, bias=.2, ao=0); f.dot(e[0] + .3, e[1], "14100a", 0)
    f.dot(hd[0] + 1.6, hd[1] + .6, "f08a6a", 3)
    o = (x - 2, FY - 12); f.ball(o, 9.6, 9, c["shell"], bias=.04)
    for i in range(40): t = i / 39; r = 8.2 * (1 - t * .85); a = t * 10 + .4; f.dot(o[0] + cos(a) * r, o[1] + sin(a) * r, c["light"], 5 if i % 3 else 4)
    f.ball((o[0] + .6, o[1] + .6), 2.4, 2.4, c["light"], bias=.6, ao=0); f.glow.append((o[0] + .6, o[1] + .6, 1.8 + sin(w * 2) * .4, c["light"])); return f
# ================= 사람 모양 (머리만 새로) =================
def hd_goat(q, p, c):
    s = c["skin"]; hc = c.get("horn", "e8d8b0"); big = c.get("bighorn", 0)
    q.poly([(-3, 0), (-8, 2), (-3, 3)], s, 3); q.ball(0, 0, 5.6, 5.6, s, bias=.12); q.limb((2, 1.6), (8, 4), 3, 2.4, s, bias=.12); q.dot(8.6, 3.6, "2a1a20", 1); q.ball(6, 5, 2, 1.6, c.get("muzzle", "e8e0d0"), bias=.2, ao=0)
    q.poly([(3, 6), (4.6, 12 + big * 3), (6, 6)], c.get("beard", "e8e0d0"), 4); q.ball(2.6, -.6, 1.2, 1.4, "f0c84a", bias=.5, ao=0); q.dot(3, -.6, "14100a", 0)
    R = .72 + big * .28; W_ = .62 + big * .2
    for sx, bi in ((-1.6, -.2), (.6, .1)):
        P = [(sx, -4), (sx - 4 * R, -8 * R - 1), (sx - 9 * R, -7 * R - 1), (sx - 10 * R, -2 * R), (sx - 7 * R, 1.6 * R), (sx - 5 * R, 0)]; chain(q.f, [q.P(*a) for a in P], [2.2 * W_, 2.6 * W_, 2.4 * W_, 2 * W_, 1.5 * W_, .8 * W_], hc, bias=bi)
        for a in (1, 2, 3): q.line(P[a], mx(P[a], P[a + 1], .3), hc, 1)
def hd_pumpkin(q, p, c):
    o = c.get("pump", "e8782a"); gl = c.get("glowc", "ffd86a")
    for (a, r) in ((-4, 5.6), (4, 5.4), (0, 6.4)): q.ball(a, 1, r, 6.4, o, bias=.1 - abs(a) * .02)
    for a in (-3, 3): q.line((a, -4.6), (a * .9, 6.6), o, 1)
    q.limb((0, -5), (-1, -9), 1.2, 1, "5a6a2a"); q.poly([(1, 0), (4, -1), (3.4, 2)], gl, 5); q.poly([(5, 0), (7.6, .6), (6.4, 2.4)], gl, 5); q.poly([(1.4, 4), (7.4, 4), (6.4, 6.4), (4.6, 5.2), (3.4, 6.4), (2, 5)], gl, 5)
    h = c.get("hat", "8a6a3a"); q.limb((-11, -4), (11, -3.6), 1.4, 1, h, bias=.1); q.ball(-.6, -6, 6, 4.4, h, top=-4.8, bias=.1); q.poly([(-5, -7), (-2, -13), (4, -8)], h, 3); q.limb((-5.4, -5), (5.4, -5), .8, .8, c.get("band", "c8382c"), bias=.1)
    for (a, b) in ((-9, -2), (-10, 1), (8, -2)): q.line((a, b), (a - 1.4, b + 3), "e8c86a", 4)
def hd_reed(q, p, c):
    face(q, bias=-.4); h = c.get("hat", "d8b86a")
    q.poly([(2, 5.6), (7, 6), (5, 14), (2, 12)], c.get("beard", "eeeef4"), 4); q.line((3, 7), (4, 12.6), c.get("beard", "eeeef4"), 2)
    q.poly([(-14, 0), (0, -11), (14, .6), (10, 1.4), (0, -.4), (-10, 1)], h, np.where(X < q.o[0] - 1, 4, np.where(X < q.o[0] + 5, 3, 2)))
    for a in (-8, -4, 0, 4, 8): q.line((a * .9, -10 + abs(a) * 1.1), (a * 1.25, .4), h, 1)
    q.dot(3.2, 2.8, c.get("eyec", "c8ff8a"), 5); q.dot(4.2, 2.8, c.get("eyec", "c8ff8a"), 5); q.f.glow.append(q.P(3.6, 2.8) + (1, c.get("eyec", "c8ff8a")))
def hd_troll(q, p, c):
    s = c["skin"]; q.limb((-1, 4), (-1, 9), 3.6, 4.4, s, bias=-.2); q.ball(0, .4, 7.6, 7.4, s, bias=.12); q.poly([(-4, -1), (-11, -4), (-5, 3)], s, 3)
    q.limb((4, 0), (8.4, 5), 2.8, 2.2, s, bias=.2); q.ball(8.2, 5, 2.4, 2.2, s, bias=.3, ao=0); q.ball(3.6, -1.6, 1.3, 1.3, c.get("eyec", "ffd24a"), bias=.6, ao=0); q.line((1.6, -3.4), (5.6, -2.6), "1a120e", 1)
    q.line((2, 7), (7, 7), "1a120e", 1); q.poly([(3, 7), (3.6, 3.6), (4.6, 7)], "f2ead2", 4)
    for (a, b, r) in ((-4, -5, 3.6), (0, -7, 3.4), (4, -5.4, 2.6), (-7, -1, 2.6)): q.ball(a, b, r, r * .7, c.get("moss", "5a8a4a"), bias=.15)
heropix.HEAD.update(goat=hd_goat, pumpkin=hd_pumpkin, reed=hd_reed, troll=hd_troll); HEAD.update(heropix.HEAD)
B = dict(beast=1); Hm = dict(make=human); Q4 = dict(B, make=quad)
AUT = ("e0482a", "f08a2e", "f0c040")
MON.update({
 # ---------- 단풍 숲길 ----------
 "acorn_sprite": dict(B, make=acorn, skin="c8884a", cap="6a4228", leaf="e0602a"),
 "maple_fox": dict(Q4, hd="fox", skin="e07a34", legc="3a2230", belly="f8e8d0", bl=7, lh=9, R=4.2, lw=1.5, nx=4, ny=6, tail="bush", tailc=("c8402a", "e0602a", "f0902e", "ffd86a"), fur=("e07a34",)),
 "leaf_hedgehog": dict(B, make=hog, skin="e8c8a0", spine="6a4a3a", leaves=AUT),
 "moon_owl": dict(B, make=bird, mode="owl", skin="8a6a5a", wingc="6a4a44", belly="e8d8c0", face="f0e0c8", eye="ffc83a", tip="4a3434"),
 "scarecrow": dict(Hm, head="pumpkin", pump="e8782a", glowc="ffd86a", hat="8a6a3a", band="c8382c", torso="5a6a8a", arm="5a6a8a", fore="8a6a4a", glove="e8c86a", sleeve=1, thigh="8a6a4a", shin="8a6a4a", boot="4a3a2a", kilt="6a5a3a", belt="leather", strap="leather", w=1.0, wp="staff", tip="scythe", tipc="c8c8d0", wood="6a4a2c", atk="slash", arc=1),
 "elder_stag": dict(Q4, hd="stag", skin="8a5a3a", bark="6a4a34", belly="e8d0a8", legc="6a4430", hoof="2a1a20", bl=11, lh=15, R=7.4, lw=2.2, nx=6, ny=11, tail="e8d8c0", mane="c8b090", eye="ffe08a", leaves=AUT, flies=("e8ff8a", "ffd86a", "e8ff8a", "ffd86a"), fur=("8a5a3a",)),
 # ---------- 구름 위 산길 ----------
 "goat_warrior": dict(Hm, head="goat", skin="b8a898", horn="e8d8b0", torso="6a4a3a", arm="b8a898", fore="leather", glove="b8a898", thigh="5a4a3a", shin="b8a898", boot="3a3038", kilt="4a6a9a", belt="leather", strap="leather", fur="e8e0d8", w=1.0, wp="staff", tip="spear", tipc="c8d0e0", wood="6a4a2c", atk="thrust"),
 "rock_eagle": dict(B, make=bird, mode="fly", skin="6a5a52", wingc="5a4a44", belly="b8a890", headc="f0ece4", tailc="e8e4dc", beak="f0b83a", hook=1, size=1.15, tip="3a3034", brow="3a3034", eyec="ffd24a"),
 "cloud_sheep": dict(Q4, hd="sheep", skin="c8c8e0", face="4a4a6a", fleece="eef0fa", legc="4a4a6a", bl=6, lh=6, R=5, lw=1.5, nx=4, ny=4, tail="f4f4ff"),
 "pebble_spirit": dict(B, make=rocky, skin="8a8a9a", moss="6a9a5a", eye="8adcff"),
 "goat_chief": dict(Hm, head="goat", skin="e8e0d8", horn="c8a060", bighorn=1, beard="f8f8ff", torso="4a6a9a", arm="e8e0d8", fore="steel", glove="e8e0d8", thigh="mail", shin="steel", boot="3a3038", kilt="4a6a9a", belt="gold", pad="steel", fur="f0f0f8", cape="3a4a7a", capehem="e8e0d8", armw=1.2, legw=1.15, w=1.1, wp="staff", tip="axe", tipc="steel", wood="6a4a2c", arc=1),
 "stone_griffin": dict(Q4, hd="griffin", skin="9a948a", head="c8c4b8", beak="e8b84a", legc="8a847a", hoof="e8b84a", bl=10, lh=12, R=6.6, lw=2.2, nx=5, ny=10, tail="tuft", tuftc="6a645a", wing=(22, "a8a498", "e8c86a"), runes="8adcff", eye="8adcff", mane="b8b4a8"),
 # ---------- 반딧불 갈대늪 ----------
 "blue_wisp": dict(B, make=wisp, skin="4aa8f0", core="c8f4ff"),
 "lotus_bud": dict(B, make=lotus, pad="3a8a5a", petal="f0a0c8", core="fff0a0"),
 "firefly": dict(B, make=firefly, skin="3a3a5a", wingc="c8e8f8", glow="d8ff6a"),
 "heron": dict(B, make=bird, mode="heron", skin="c8d0dc", wingc="8a94a8", beak="e8c84a", crest="2a2a44"),
 "reed_hermit": dict(Hm, head="reed", hat="d8b86a", beard="eeeef4", eyec="c8ff8a", torso="3a6a5a", arm="3a6a5a", fore="4a7a6a", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="3a6a5a", robetrim="c8ff8a", front="2a4a44", belt="leather", pouch="d8b86a", w=.95, wp="staff", tip="flower", tipc="f0a0c8", wood="8a9a5a", atk="cast"),
 "turtle_king": dict(B, make=turtle, R=15, skin="6a8a6a", shell="4a6a4a", rim="8aa87a", moss="6a9a4a", leaf="7ab86a", isle=1, eye="ffe08a"),
 # ---------- 달빛 바닷가 ----------
 "hermit_crab": dict(B, make=hermit, skin="e0705a", claw="f08a6a", shell="e8d0b8", line="a87a6a"),
 "starfish": dict(B, make=starfish, skin="f0905a", dot="ffd0a0"),
 "pearl_clam": dict(B, make=clam, shell="b8a8d8", pearl="f8f4ff", hinge="8a7aa8"),
 "baby_seal": dict(B, make=seal, skin="9aa8b8", belly="e0e8f0"),
 "mer_guard": dict(B, make=mer, tail="3ab0a8", fin="8ae0f0", armor="f0c8d8", pearl="f8f4ff", coral="f08a7a", hair="3a6ac8", eyec="6ad0ff"),
 "seahorse_knight": dict(B, make=seahorse, skin="f0a04a", belly="ffd8a0", fin="8ad8f0", armor="gold", plume="4a8ae0", coral="f08a7a"),
 # ---------- 밤바다 뱃길 ----------
 "flying_fish": dict(B, make=fish, mode="fly", skin="5a8ad8", belly="d8e8f8", wingc="8ad0f0", fin="4a6ab0"),
 "lamp_angler": dict(B, make=fish, mode="angler", skin="2a3458", belly="4a5478", fin="3a4a78", lamp="ffe08a"),
 "dolphin": dict(B, make=fish, mode="dolphin", skin="6a8ab8", belly="d8e4f0"),
 "sea_gull": dict(B, make=bird, mode="fly", skin="f0f0f4", wingc="a8b0c0", belly="ffffff", tailc="f0f0f4", beak="f0c040", tip="3a3a44", size=.85, fast=1),
 "wave_serpent": dict(B, make=serpent, skin="2a7a9a", fin="8ae8f0", spot="c8fff0", eye="ffe08a"),
 "great_octopus": dict(B, make=octo, skin="b84a6a", sucker="f8c0c8", spot="8af0ff", crown="f08a7a"),
 # ---------- 등불 동굴 ----------
 "crystal_newt": dict(B, make=axolotl, skin="e8a8c8", belly="f8d8e8", fin="f0c8e0", crystal="8adcff", gill="b87aff"),
 "glow_worm": dict(B, make=glowworm, skin="6a6a8a", glow="a8ffb0", silk="c8d0e8"),
 "stalag_imp": dict(B, make=stalag, skin="7a7488", crystal="8adcff", eye="ffd27a"),
 "lamp_snail": dict(B, make=snail, skin="a89a8a", shell="4a3a4a", light="ffd27a"),
 "lamp_troll": dict(Hm, head="troll", skin="7a8a7a", moss="5a8a4a", eyec="ffd24a", torso="6a5a4a", arm="7a8a7a", fore="7a8a7a", glove="7a8a7a", thigh="5a5a4a", shin="7a8a7a", boot="4a4a3a", kilt="5a4a3a", belt="leather", strap="leather", armw=1.5, legw=1.35, w=1.18, wp="staff", tip="lantern", tipc="ffd27a", wood="5a4030", atk="slash", arc=1),
 "stone_bear": dict(Q4, hd="bear", skin="6a6478", muzzle="9a94a8", legc="5a5468", bl=10, lh=10, R=9, lw=3, nx=5, ny=8, tail="6a6478", plates="8a84a0", crystal="8adcff", hs=1.2, moss="5a8a5a", eye="8adcff", lamp="ffd27a", fur=("6a6478",)),
})
heropix.MON.update(MON)
NEW = [k for k in ("acorn_sprite maple_fox leaf_hedgehog moon_owl scarecrow elder_stag goat_warrior rock_eagle cloud_sheep pebble_spirit goat_chief stone_griffin "
                   "blue_wisp lotus_bud firefly heron reed_hermit turtle_king hermit_crab starfish pearl_clam baby_seal mer_guard seahorse_knight "
                   "flying_fish lamp_angler dolphin sea_gull wave_serpent great_octopus crystal_newt glow_worm stalag_imp lamp_snail lamp_troll stone_bear").split()]
ELITE = "scarecrow goat_chief reed_hermit mer_guard wave_serpent lamp_troll".split()
BOSS = "elder_stag stone_griffin turtle_king seahorse_knight great_octopus stone_bear".split()
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
