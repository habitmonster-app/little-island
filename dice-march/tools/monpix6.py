# 다이스 원정대 새 길 2묶음 몬스터 (2027-01-03): 오로라 얼음바다, 별 모래언덕
# 사용: HERO_K=.72 python3 monpix6.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45
# monpix5 의 뼈대(quad, fish, seal, mer)에 새 모양 값을 주거나 새 몸을 그려요. 예전 몬스터 색만 바꾼 것은 없어요
import heropix, monpix, monpix5
from heropix import *
from monpix import base, eyes, legs
from monpix5 import mx, chain, gem, wingf, quad, fish, HD4
sin, cos, pi = math.sin, math.cos, math.pi
# ================= 오로라 얼음바다 =================
def pengbandit(c, p):
    """펭귄 도적단: 뒤뚱뒤뚱, 한쪽 눈을 가린 두건, 등에 훔친 보따리, 날개에 작은 단검"""
    f = Fig(); w, k, run = base(p); n = c["skin"]; x = CX + k * 7; wb = sin(w * 2) * .12 if run else sin(w) * .03; y = FY - 12 - (abs(sin(w * 2)) * 1.4 if run else 0); O = Loc(f, (x, y), wb + k * .2)
    O.ball(-9, -4, 6, 6.4, c["sack"], bias=.08); O.limb((-9, -10), (-6, -12), 1.2, 1.2, c["sack"], bias=.2); O.line((-12, -2), (-6, -6), "4a3a2a", 1)
    for d, b in ((-3, -.3), (3, 0)): t = x + d + (sin(w * 2 + (0 if d > 0 else pi)) * 1.6 if run else 0); f.poly([(t - 2.4, FY - 1.6), (t + 3.6, FY - 1.6), (t + 4, FY), (t - 2.4, FY)], "f0962e", 3 + b * 3)
    O.ball(0, 0, 8.4, 10.4, n, bias=.06); O.ball(2.6, 1.6, 5.4, 8, "f2f4f8", bias=.15, spec=False)
    q = Loc(f, O.P(1.6, -10), k * .15); q.ball(0, 0, 6.4, 5.8, n, bias=.12); q.ball(2.6, 1.4, 3.6, 3.4, "f2f4f8", bias=.2, spec=False); q.poly([(5, 0), (10, 1.6), (5, 3)], "f0962e", 4)
    q.dot(3.6, -.4, "14100a", 0, 2); q.dot(3.2, -1, "ffffff", 5, 1); q.ball(-.6, -3, 6.8, 3.6, c["band"], top=-1.6, bias=.1); q.limb((-5, -2.6), (-10 + sin(w * 2) * 1.2, 1), 1.2, .6, c["band"], bias=.1); q.limb((-5, -2), (-9 + sin(w * 2 + 1), 3.4), 1, .5, c["band"])
    q.line((2, -2.6), (6, 0), "1a1418", 1); q.ball(1.4, -.2, 1.6, 1.4, "1a1418", bias=-.5, ao=0)   # 안대
    h = O.P(7 + k * 5, 0 - max(0, -k) * 5); f.limb(O.P(5, -3), h, 2, 1.4, n, bias=.1); wq = Loc(f, h, -.5 + k * .9); wq.poly([(0, -.8), (6, -.6), (8, 0), (0, .8)], "steel", 4); wq.limb((-1, -1.6), (-1, 1.6), .6, .6, "gold")
    return f
def walrus(c, p):
    """바다코끼리 족장(정예) · 서리 바다표범 전사: 물개 몸을 세워 투구와 창(또는 큰 엄니)"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; sq = sin(w * 2) * .1 if run else sin(w) * .03; x = CX - 2 + k * 7; G = c.get("G", 1.0)
    f.poly([(x - 9 * G, FY - 3), (x - 16 * G, FY - 6 + sin(w) * 1.4), (x - 15 * G, FY), (x - 8 * G, FY - 1)], s, 2)
    f.limb((x - 8 * G, FY - 4), (x + 1, FY - 17 * G - sq * 6), 5 * G, 9 * G, s, bias=.05); f.limb((x - 4 * G, FY - 3), (x + 3 * G, FY - 14 * G), 3 * G, 5.6 * G, c["belly"], bias=.12)
    if c.get("cape"): f.poly([(x - 6 * G, FY - 24 * G), (x - 14 * G, FY - 8), (x - 4 * G, FY - 6), (x + 2, FY - 20 * G)], c["cape"], np.where((X + Y) % 5 < 2, 3, 2))
    hd = (x + 4 * G + k * 3, FY - 27 * G - sq * 8 + max(0, k) * 3); q = Loc(f, hd, k * .2)
    q.ball(0, 0, 6.4 * G, 5.8 * G, s, bias=.12); q.ball(4.6 * G, 2.6 * G, 4.4 * G, 3.2 * G, c["belly"], bias=.2)
    if c.get("tusk"): [q.limb((3.4 * G + d, 4.6 * G), (3.8 * G + d + max(0, k) * 1.4, 12 * G), 1 * G, .5 * G, "f4efe0", bias=.2) for d in (0, 2.4 * G)]
    q.dot(8.6 * G, 1.6 * G, "14100a", 1); q.ball(2.4 * G, -1.6 * G, 1.5 * G, 1.6 * G, "14100a", bias=-.6, spec=False, ao=0); q.dot(1.8 * G, -2.4 * G, "ffffff", 5, 1)
    for d in (-1, 1): q.line((6 * G, 2.6 * G + d * .6), (10.4 * G, 2 * G + d * 1.6), "e8e8f0", 4)
    hm = c.get("helm")
    if hm: q.ball(-.6, -2.4 * G, 6.6 * G, 4 * G, hm, top=-1 * G, bias=.15); [q.limb((a, -5 * G), (a - 3, -11 * G), 1.4, .5, "e8dcc0", bias=b) for a, b in ((-2.6 * G, -.2), (2 * G, .1))]
    if c.get("crown"): heropix.crown(q, -6.4 * G, c.get("crownm", "gold"), w=4.4 * G)
    hh = (x + 8 * G + max(0, k) * 7, FY - 15 * G - max(0, k) * 2); f.limb((x + 2, FY - 18 * G), hh, 2.4 * G, 1.8 * G, s, bias=.1)
    if c.get("spear"): wq = Loc(f, hh, -1.35 + max(0, k) * 1.25); heropix.wp_staff(wq, dict(tip="spear", tipc=c["spear"], wood=c.get("wood", "8a6a4a")), dict(cast=0))
    f.ball(hh, 2.2 * G, 1.8 * G, s, bias=.1); return f
def blizzard(c, p):
    """눈보라 정령: 빛나는 눈송이 심장 둘레로 바람 띠 세 가닥이 돌아요"""
    f = Fig(); w, k, run = base(p); x = CX + k * 8; y = FY - 22 + sin(w) * 2.4; r0 = w * .8 + k * 2
    for j in range(3):
        P = []
        for i in range(9): a = r0 + j * 2.1 + i * .42; rr = 4 + i * 1.3; P.append((x + cos(a) * rr * 1.2, y + sin(a) * rr * .8))
        chain(f, P, [1.8 - i * .12 for i in range(9)], c["wind"] if j != 1 else c["wind2"], bias=.25, ao=0)
    for i in range(6): a = i * pi / 3 + r0 * .3; e = (x + cos(a) * 5.4, y + sin(a) * 5.4); f.limb((x, y), e, 1.2, .7, c["core"], bias=.5, ao=0); f.limb(mx((x, y), e, .6), (e[0] + cos(a + .8) * 1.6, e[1] + sin(a + .8) * 1.6), .5, .4, c["core"], bias=.5, ao=0)
    f.ball((x, y), 2.6, 2.6, "ffffff", bias=.6, ao=0); eyes(f, x - 1.2, y - .6, m="3a5a9a", gap=2.6, r=.7, h=1)
    for i in range(5): a = (w * .5 + i / 5) % 1; f.dot(x + 12 - a * 26, y - 8 + a * 14 + sin(i * 3) * 4, "ffffff", 5 - a * 2)
    f.glow.append((x, y, 1.6 + max(0, k), c["core"])); return f
def aurora(c, p):
    """오로라 정령(보스): 별 왕관을 쓴 빛의 여인. 아래는 오로라 띠가 길게 흘러요"""
    f = Fig(); w, k, run = base(p); x = CX - 2 + k * 5; hy = FY - 24 + sin(w) * 2
    R = c["ribbon"]
    for j, m in enumerate(R):        # 오로라 띠: 몸 아래로 흘러 뒤쪽 위로 휘어 올라가요
        P = [(x + j * 1.5 - 1, hy)]
        for i in range(1, 9): t = i / 8; P.append((x - t * 19 - j * 2.4 + sin(w + t * 4 + j) * 2.4, hy + sin(t * 2.6) * 18 - t * t * (20 + j * 6)))
        chain(f, P, [max(.6, 4.4 - j * .6 - i * .4) for i in range(9)], m, bias=.3 - j * .1, ao=0)
    ch = (x + 1 + k * 2, hy - 9); Q = Loc(f, ch, .04 + k * .12); sk = c["skin"]
    f.ball(mx((x, hy), ch, .4), 4.6, 5.2, c["robe"], bias=.2); Q.ball(.6, .6, 5, 5.4, c["robe"], bias=.25); Q.limb((-4, 4.6), (5, 5), 1, 1, c["ribbon"][0], bias=.4)
    bh = Q.P(-5 - k * 2, -12 - k * 2); f.limb(Q.P(-2, -2), bh, 1.5, 1.2, sk, bias=-.2); f.ball(bh, 2, 2, c["ribbon"][0], bias=.6, ao=0); f.glow.append(bh + (1.2, c["ribbon"][0])); f.ball(bh, 1.4, 1.4, sk, bias=.3)
    q = Loc(f, Q.P(1.2, -10.4), 0); heropix.HEAD["hair"](q, p, dict(c, skin=sk, fem=1, style="long", hair=c["hair"], eyec=c.get("eyec", "8af0d0")))
    for i in range(5): a = -pi / 2 + (i - 2) * .38; q.limb((cos(a) * 6.6 - 1, sin(a) * 6.6 - 1.6), (cos(a) * 10 - 1, sin(a) * 10 - 2.2), .9, .3, "fff4c0", bias=.5, ao=0)
    fs = Q.P(-3, -2); fh = Q.P(10 + k * 7, -2 - k * 5); fe = ik(fs, fh, 6, 6, 1); f.limb(fs, fe, 1.6, 1.4, sk, bias=.2); f.limb(fe, fh, 1.4, 1.2, sk, bias=.2)
    f.ball((fh[0] + 2, fh[1] - 1), 2.2, 2.2, c["ribbon"][1], bias=.6, ao=0); f.glow.append((fh[0] + 2, fh[1] - 1, 1.8 + max(0, k) * 1.6, c["ribbon"][1]))
    for i in range(6): a = i / 6 * 2 * pi + w * .4; f.glow.append((x - 4 + cos(a) * 21, hy - 12 + sin(a) * 16, .9 + (i % 2) * .5, "fff4c0" if i % 2 else c["ribbon"][0]))
    return f
# ================= 별 모래언덕 =================
def frill(c, p):
    """목도리 도마뱀: 목의 큰 주름을 펼치며 두 발로 달려요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 2 + k * 7; y = FY - 11 - (abs(sin(w * 2)) * 1.6 if run else 0); op = .5 + max(0, k) * .5 + (.1 * sin(w) if not run else 0)
    P = [(x - 4, y + 2), (x - 11, y + 5), (x - 18, y + 7 + sin(w) * 1.2), (x - 24, y + 6)]; chain(f, P, [2.4, 1.8, 1.2, .5], s)
    for ph, bk in ((w + pi, 1), (w, 0)):
        t = (x + (cos(ph) * 5 if run else (2 if bk else -1)), FY - (max(0, -sin(ph)) * 3 if run else 0)); kn = ik((x - 2, y + 3), t, 5, 5.4, -1); f.limb((x - 2, y + 3), kn, 1.8, 1.3, s, bias=-.4 * bk); f.limb(kn, t, 1.3, 1, s, bias=-.4 * bk); f.limb(t, (t[0] + 3, t[1]), .8, .6, s, bias=-.4 * bk)
    f.limb((x - 5, y + 2), (x + 3, y - 5), 4, 3.4, s, bias=.06); f.limb((x - 3, y + 3), (x + 3, y - 3), 1.6, 1.8, c["belly"], bias=.15)
    hd = (x + 6 + k * 4, y - 9); o = Loc(f, (hd[0] - 1.6, hd[1] + .6), 0)
    for i in range(7): a = -2.5 + i * .62; r = 5 + op * 5; o.poly([(0, 0), (cos(a - .3) * r, sin(a - .3) * r), (cos(a) * (r + 1.4), sin(a) * (r + 1.4)), (cos(a + .3) * r, sin(a + .3) * r)], c["frill"] if i % 2 else c["frill2"], 3 + (i % 2) * .5)
    q = Loc(f, hd, .1 + k * .1); q.ball(0, 0, 3.6, 3, s, bias=.15); q.poly([(1, -1.4), (7, .6), (1, 2)], s, 4); q.dot(1.6, -.8, "ffd24a", 5, 1); q.dot(2, -.6, "14100a", 0)
    if k > .3: q.poly([(2, .8), (7, 1), (2, 2.6)], "8a1a2a", 1)
    return f
def hd_camel(q, c, w, k):
    s = c["skin"]; q.ball(0, 0, 3.6, 3.2, s, bias=.12); q.limb((1, .6), (7, 2.4), 2.6, 2.4, s, bias=.1); q.ball(7.4, 3, 2.2, 1.8, c.get("muzzle", s), bias=.15); q.line((6.4, 3.6), (9, 3.6), "2a1a20", 1)
    q.poly([(-1.6, -2), (-3, -5), (0, -2.4)], s, 3); q.dot(2, -1, c.get("eye", "14100a"), 5 if c.get("eye") else 0); c.get("eye") and q.f.glow.append(q.P(2, -1) + (.8, c["eye"]))
    if c.get("bridle"): q.limb((-1, 1.6), (6, 3.6), .5, .5, c["bridle"], ao=0); q.dot(6.4, 3.8, "gold", 5)
def hd_sphinx(q, c, w, k):
    sk = c["face"]; g = c.get("nemes", "gold"); b2 = c.get("nemes2", "2a5ab8")
    q.poly([(-6, -3), (-9, 10), (-2, 11), (-1, 1), (1, -3)], g, np.where(np.floor(Y / 2) % 2 == 0, 4, 2)); [q.line((x, -3), (x - 1.6, 10), b2, 3, (g,)) for x in (-6.4, -3.6)]
    face(q, sk, eyec=c.get("eye", "8adcff")); q.ball(-.4, -2.6, 6.8, 5, g, top=-1.2); [q.line((x, -7), (x + .5, -2), b2, 3, (g,)) for x in (-4, -1, 2)]
    q.limb((-6.6, -1.2), (6.4, -1), 1, 1, g, bias=.3); q.limb((5, -2), (7.4, -5.6), 1, .7, g); q.dot(7, -5.6, "e03a4a", 3)
    q.poly([(1.6, 7.6), (3.4, 7.6), (2.6, 12)], g, 4)    # 턱수염 장식
    if c.get("eye"): q.f.glow.append(q.P(3.7, 2.7) + (.9, c["eye"]))
HD4.update(camel=hd_camel, sphinx=hd_sphinx)
def meerkat(c, p):
    """미어캣: 두 발로 서서 두리번. 꼬리로 버티고, 공격할 때 모래를 차요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 6; j = abs(sin(w * 2)) * 2.4 if run else 0; y = FY - 14 - j
    f.limb((x - 3, y + 8), (x - 8, FY - 1), 1.4, .8, s); f.limb((x - 8, FY - 1), (x - 12, FY - 2), .8, .5, c.get("tip", "3a2a22"))
    for d, b in ((-1.6, -.3), (1.6, 0)): t = x + d + (cos(w * 2 + (0 if d > 0 else pi)) * 2 if run else 0); f.limb((x + d * .6, y + 8), (t, FY - 1 - j * .3), 1.6, 1.2, s, bias=b); f.limb((t, FY - 1 - j * .3), (t + 2.6, FY - 1 - j * .3), .8, .8, s, bias=b)
    f.limb((x, y + 8), (x + 1 + k * 2, y - 3), 4, 3.2, s, bias=.06); f.limb((x + 1, y + 7), (x + 2.6 + k * 2, y - 1), 2, 1.8, c["belly"], bias=.15)
    for d in (0, 2): f.limb((x + 2 + d + k * 2, y), (x + 4 + d + k * 4, y + 2 - max(0, -k) * 3), .8, .7, s, ao=0)
    hd = (x + 2 + k * 3 + sin(w * .5) * .6, y - 7); q = Loc(f, hd, k * .2); q.ball(0, 0, 3.4, 3, s, bias=.12); q.poly([(1.6, -1), (6.6, 1), (1.6, 2.4)], s, 4); q.dot(6.2, .8, "14100a", 0)
    q.ball(1.4, -.6, 1.4, 1.2, "3a2a22", bias=-.4, ao=0, spec=False); q.dot(1.6, -.8, "14100a", 0); q.dot(1.2, -1.2, "ffffff", 5, 1); q.ball(-2.2, -1.6, 1.1, 1, "3a2a22", ao=0)
    return f
def scarab(c, p):
    """별 풍뎅이: 빛나는 별 구슬을 굴려 와요. 정예는 날개를 펴고 금빛 뿔로 들이받아요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; G = c.get("G", 1.0); x = CX - 2 + k * 6; y = FY - 6 * G - (sin(w * 2) * .4 if run else 0)
    if c.get("ball"): bx = x - 11 * G; f.ball((bx, FY - 6.4), 6.4, 6.4, c["ball"], bias=.3); [f.dot(bx + cos(a + w) * 3.6, FY - 6.4 + sin(a + w) * 3.6, "fff8d0", 5) for a in (0, 2.1, 4.2)]; f.glow.append((bx, FY - 6.4, 1.4, c["ball"]))
    legs(f, (-5 * G, 0, 5 * G), y + 2, 1.35, c.get("leg", "2a2230"), w, run, True, 3 * G, 1.1 * G)
    if c.get("wing") and (k > 0 or not run): fl = sin(w * 3) * .2; [f.ball((x - 4 * G + d, y - 8 * G - d * .3), 8 * G, 3 * G, c["wing"], -.5 - fl - d * .1, bias=.35, spec=False, ao=0) for d in (0, 3)]
    f.ball((x, y - 2 * G), 8 * G, 6 * G, s, bias=.08); f.line((x - 7 * G, y - 3 * G), (x + 6 * G, y - 6 * G), s, 1); f.ball((x - 2 * G, y - 5 * G), 3 * G, 1.6 * G, s, -.3, bias=.5, ao=0)
    hd = (x + 8 * G, y - 1 * G); f.ball(hd, 3.4 * G, 3 * G, s, bias=.1)
    if c.get("horn"): hq = Loc(f, hd, -.5 - max(0, k) * .3); hq.limb((1, -1), (6 * G, -6 * G), 1.4 * G, .8 * G, c["horn"], bias=.3); hq.limb((6 * G, -6 * G), (8 * G, -4 * G), .8 * G, .4 * G, c["horn"], bias=.4)
    f.dot(hd[0] + 1.4 * G, hd[1] - 1, c.get("eye", "ffd24a"), 5, 2 if G > 1.2 else None)
    legs(f, (-4 * G, 1 * G, 6 * G), y + 3, 1.35, c.get("leg", "2a2230"), w + .8, run, False, 3 * G, 1.3 * G)
    if c.get("gems"): [gem(f, (x + a * G, y - 7 * G), 3 * G, 1.2 * G, c["gems"]) for a in (-3, 1)]
    return f
def hd_nomad(q, p, c):
    s = c.get("wrap", "d8c8a0"); v = c.get("veil", "3a4a7a")
    q.limb((-.6, 5), (-.6, 8.6), 2.2, 2.4, s, bias=-.35); q.ball(.6, .4, 6.6, 6.8, s, bias=.1)
    for y in (-4, -1.6): q.line((-6, y + 1), (6.4, y - .4), s, 1, (s,))
    q.poly([(-1, 3), (7.6, 2.6), (7, 8), (0, 8.6)], v, np.where(X < q.o[0] + 3.4, 3, 2)); q.limb((-5, 3), (-12 + sin(p.get("wave", 0)) * 1.4, 7), 1.4, .6, v, bias=.1)
    q.ball(4.4, 1, 2.2, 1.4, "1a1620", bias=-.6, ao=0, spec=False); q.dot(3.6, 1, c.get("eyec", "ffb23a"), 5); q.dot(5.2, 1, c.get("eyec", "ffb23a"), 5); q.f.glow.append(q.P(4.4, 1) + (.8, c.get("eyec", "ffb23a")))
    q.limb((-6.4, -3), (6.4, -3.4), 1, 1, c.get("band", "gold"), bias=.2); q.dot(4.4, -3.6, "e03a4a", 4)
def wp_scim(q, c, p):
    m = c.get("blade", "steel"); q.poly([(3, -1.4), (14, -2.4), (21, -.6), (23, 2.6), (17, .8), (3, 1.2)], m, 4); q.line((5, -.6), (19, -1.2), m, 5, (m,)); q.limb((2.4, -2.6), (2.4, 2.6), .9, .9, "gold")
heropix.HEAD.update(nomad=hd_nomad); HEAD.update(heropix.HEAD); heropix.WP["scim"] = wp_scim; WP["scim"] = wp_scim
B = dict(beast=1); Hm = dict(make=human); Q4 = dict(B, make=quad)
MON.update({
 # ---------- 오로라 얼음바다 ----------
 "penguin_bandit": dict(B, make=pengbandit, skin="2a3452", band="c8322e", sack="b8946a"),
 "frost_seal": dict(B, make=walrus, skin="8aa0b8", belly="dce8f4", helm="c8e0f4", spear="a8f0ff", wood="6a7a9a", G=.86),
 "blizzard_spirit": dict(B, make=blizzard, wind="cfe8ff", wind2="9ac4f0", core="e8f8ff"),
 "narwhal": dict(B, make=fish, mode="dolphin", skin="8a9ab8", belly="e8eef8", horn="f4efe0"),
 "walrus_chief": dict(B, make=walrus, skin="8a6a5a", belly="c8a890", tusk=1, crown=1, cape="3a5a8a", G=1.12),
 "aurora_spirit": dict(B, make=aurora, ribbon=("6af0b0", "8ad8ff", "c89aff"), robe="8a7ae0", hair="bff8e0", skin="f4dcd4", eyec="6af0b0"),
 # ---------- 별 모래언덕 ----------
 "frill_lizard": dict(B, make=frill, skin="c89a5a", belly="f0d8a8", frill="e0682a", frill2="f0b84a"),
 "star_camel": dict(Q4, hd="camel", skin="d8b47a", muzzle="e8cc98", legc="c8a468", hoof="6a5a4a", bl=8, lh=14, R=5, lw=1.6, nx=6, ny=12, tail="d8ccb0", humps=("c8a06a", "ffd27a"), eye="8adcff", bridle="c8322e", ribs="8a7a6a"),
 "meerkat": dict(B, make=meerkat, skin="c8a070", belly="f0dcb8"),
 "star_scarab": dict(B, make=scarab, G=1.25, skin="3a4a8a", ball="ffe08a", eye="ffd24a"),
 "dune_nomad": dict(Hm, head="nomad", wrap="d8c8a0", veil="3a4a7a", eyec="ffb23a", band="gold", torso="3a4a7a", arm="d8c8a0", fore="d8c8a0", glove="leather", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="4a5a8a", robetrim="gold", front="c8322e", belt="gold", strap="leather", cape="d8c8a0", capehem="c8322e", capel=24, w=1.0, wp="scim", blade="e8eef8", arc=1),
 "star_sphinx": dict(Q4, hd="sphinx", skin="d8a84a", face="c8905a", eye="8adcff", nemes="gold", nemes2="2a5ab8", legc="c8983e", hoof="f0e0b0", bl=9, lh=10, R=5.8, lw=2.3, nx=4, ny=11, neck="d8a84a", tail="tuft", tuftc="8a5a2a", wing=(30, "2a5ab8", "f0d890"), runes="8adcff", fur=("d8a84a",)),
})
heropix.MON.update(MON)
# 낙타: 혹 두 개(등불 천 덮개) + 갈비 무늬 — quad 의 등 장식을 여기서 더해요
_quad = quad
def camel(c, p):
    f = _quad(c, p); w, k, run = base(p); bl = c["bl"]; R = c["R"]; lh = c["lh"]; x = CX - 2 + k * 6; y = FY - lh - R * .35 - (abs(sin(w)) * 1.2 if run else sin(w) * .4) + max(0, -k) * 2
    for a in (-bl * .45, bl * .25): f.ball((x + a, y - R + .4), 4.6, 4.8, c["skin"], bias=.1, clip=Y < y - R + 1)
    f.poly([(x - bl * .35, y - R - 1.6), (x + bl * .1, y - R - 1.6), (x + bl * .25, y + 1.6), (x - bl * .5, y + 1.6)], "c8322e", np.where(np.floor(X) % 3 == 0, 4, 3))
    f.limb((x - bl * .1, y - R - 1.6), (x - bl * .1, y - R - 4), .4, .4, "gold", ao=0); f.ball((x - bl * .1, y - R - 5.4), 1.6, 2, c["humps"][1], bias=.6, ao=0); f.glow.append((x - bl * .1, y - R - 5.4, 1.1, c["humps"][1]))
    return f
MON["star_camel"]["make"] = camel
# 일각고래: 돌고래 뼈대 + 긴 뿔
def narwhal(c, p):
    f = fish(c, p); w, k, run = base(p); a = (w % (2 * pi)) / (2 * pi) if run else .5; x = CX - 1 + k * 8; y = FY - 14 - sin(a * pi) * 8 * run + max(0, k) * 2; an = (a - .5) * 1.1 * run + k * .2
    O = Loc(f, (x, y), an); O.limb((15, -.6), (27, -2.4), 1, .3, c["horn"], bias=.3); [O.line((17 + i * 2.4, -1.4 - i * .3), (18 + i * 2.4, -.2 - i * .3), c["horn"], 1) for i in range(4)]; return f
MON["narwhal"]["make"] = narwhal
NEW = "penguin_bandit frost_seal blizzard_spirit narwhal walrus_chief aurora_spirit frill_lizard star_camel meerkat star_scarab dune_nomad star_sphinx".split()
ELITE = ["walrus_chief", "dune_nomad"]; BOSS = ["aurora_spirit", "star_sphinx"]
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
