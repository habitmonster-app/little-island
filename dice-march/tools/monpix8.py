# 다이스 원정대 새 길 4묶음 몬스터 (2027-01-03): 지하 버섯 숲, 지하 수정 호수
# 사용: HERO_K=.72 python3 monpix8.py --game <assets/a> 0 <몬스터 id...>     보통 .72, 정예 1.06, 보스 1.45
import heropix, monpix, monpix5, monpix6, monpix7
from heropix import *
from monpix import base, eyes, legs
from monpix5 import mx, chain, leaf, gem, wingf
sin, cos, pi = math.sin, math.cos, math.pi
def shroom(f, b, r, m, spot=None, lean=0, glow=None):
    """작은 버섯 하나 (몸에 돋은 장식)"""
    x, y = b; t = (x + lean * r, y - r * 1.3); f.limb(b, t, r * .3, r * .35, "f0e8d8", bias=.2, ao=0); f.ball((t[0], t[1] - r * .2), r, r * .62, m, clip=Y < t[1] + r * .1, bias=.15)
    if spot: f.dot(t[0] - r * .3, t[1] - r * .5, spot, 5); f.dot(t[0] + r * .4, t[1] - r * .3, spot, 5)
    if glow: f.glow.append((t[0], t[1] - r * .3, r * .35, glow))
# ================= 지하 버섯 숲 =================
def root(c, p):
    """뿌리 정령: 양파처럼 둥근 몸, 머리에 빛나는 새싹, 잔뿌리 다리로 총총 걸어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 7; j = abs(sin(w * 2)) * 1.4 if run else 0; y = FY - 11 - j
    for i, (d, bk) in enumerate(((-4, 1), (3, 1), (-2, 0), (5, 0))):
        ph = w * 2 + i * 1.6; t = (x + d + (cos(ph) * 2 if run else 0) + k * 2 * (d > 0), FY - (max(0, -sin(ph)) * 2 if run else 0)); m_ = mx((x + d * .5, y + 6), t, .5)
        chain(f, [(x + d * .5, y + 5), (m_[0] - 1, m_[1]), t], [1.1, .8, .5], c["rootc"], bias=-.4 * bk, ao=0)
    f.ball((x, y), 7.4, 7, s, bias=.06); f.poly([(x - 3, y - 5), (x, y - 11), (x + 3, y - 5)], s, 3)
    for a in (-3.4, 0, 3.4): f.line((x + a * .6, y - 6), (x + a, y + 5), c["line"], 2, (s,))
    sp = (x + sin(w) * .6, y - 11); [leaf(f, sp[0] + d * 2.4, sp[1] - 2, 2, c["leaf"], -.9 * d - .3) for d in (-1, 1)]; f.ball((sp[0], sp[1] - 1), 1.3, 1.3, c["bud"], bias=.6, ao=0); f.glow.append((sp[0], sp[1] - 1, 1.1 + max(0, k) * .8, c["bud"]))
    eyes(f, x + 1.4, y - 1, gap=4, r=1.1, h=1.7); f.dot(x + 4, y + 2.6, "5a3a2a", 0); f.dot(x - .6, y + 2, "f0a090", 3); f.dot(x + 6.4, y + 2, "f0a090", 3)
    return f
def puff(c, p):
    """포자 솜뭉치: 보송보송한 솜공 몸에 작은 버섯들. 통 부풀었다가 빛 포자를 뿜어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 6; j = abs(sin(w)) * 2.6 if run else 0; inf = 1 + max(0, -k) * .2 - max(0, k) * .08 + (0 if run else sin(w) * .03); y = FY - 9 * inf - j
    for d, b in ((-3, -.3), (3, 0)): f.ball((x + d + (cos(w + (0 if d > 0 else pi)) * 1.6 if run else 0), FY - 1.4 - j * .3), 2, 1.5, c["foot"], bias=b)
    for i in range(14): a = i / 14 * 2 * pi; f.ball((x + cos(a) * 7.4 * inf, y + sin(a) * 7 * inf), 2.6, 2.4, s, bias=.1 + sin(a) * -.1)
    f.ball((x, y), 8 * inf, 7.6 * inf, s, bias=.08)
    shroom(f, (x - 3, y - 6.6 * inf), 2.4, c["cap"], "fff4e0", -.3); shroom(f, (x + 2.4, y - 7.4 * inf), 1.8, c["cap2"], None, .3, c["cap2"])
    eyes(f, x + 2, y, m="2a2230", gap=3.8, r=1, h=1.5); f.ball((x + 4, y + 3), 1.2, .9 if k < .3 else 1.6, "4a2a3a", bias=-.5, ao=0, spec=False)
    if k > .2: [f.glow.append((x + 9 + i * 3 + (k - .2) * 6, y + 2 - i * 2 + sin(i * 2) * 2, .7, c["spore"])) for i in range(4)]
    for i in range(2): a = (w * .4 + i * .5) % 1; f.dot(x - 6 + i * 11, y - 10 - a * 10, c["spore"], 5 - a * 2)
    return f
def cricket(c, p):
    """귀뚜라미 악사: 뒷다리로 서서 작은 바이올린을 켜며 와요. 음표가 날아가요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 5; j = abs(sin(w * 2)) * 1.4 if run else 0; y = FY - 15 - j
    for d, ph, bk in ((-2.4, w + pi, 1), (1.6, w, 0)):
        kn = (x + d - 4, y + 7 - (sin(ph) * 1.2 if run else 0)); ft = (x + d + (cos(ph) * 2 if run else 0), FY - 1 - j * .3); f.limb((x + d * .5, y + 6), kn, 1.8, 1.2, s, bias=-.4 * bk); f.limb(kn, ft, 1, .7, s, bias=-.4 * bk); f.limb(ft, (ft[0] + 2.6, ft[1]), .6, .5, s, bias=-.4 * bk)
    f.ball((x - 1.4, y + 2), 4.4, 6.6, c["wing"], .2, bias=.2, spec=False); [f.line((x - 4 + i * 1.6, y - 2), (x - 3.4 + i * 1.6, y + 7), c["vein"], 2) for i in range(3)]
    f.ball((x + .6, y + 1), 3.6, 6, s, bias=.08); f.ball((x + 1.8, y + 2), 1.8, 4, c["belly"], bias=.15, spec=False, ao=0)
    hd = (x + 1.6, y - 7.6); q = Loc(f, hd, .1 + k * .1); q.ball(0, 0, 4, 3.6, s, bias=.12); q.ball(2, -.6, 1.7, 1.8, c["eye"], bias=.4, ao=0); q.dot(2.4, -.4, "14100a", 0); q.dot(1.6, -1.4, "ffffff", 5, 1); q.dot(3.2, 2, "f0a090", 3)
    for a, L in ((-1.9, 13), (-1.55, 11)): chain(f, [q.P(0, -3), q.P(cos(a) * L * .5 - 1, -3 + sin(a) * L * .5), q.P(cos(a) * L - 3 + sin(w + L) * .8, -3 + sin(a) * L + 2)], [.4, .35, .3], s, bias=.2, ao=0)
    bw = max(0, k); vn = Loc(f, (x + 5, y - 3), .5)
    vn.ball(0, 0, 3.2, 2.2, c["violin"], bias=.2); vn.ball(-3.6, 0, 2.6, 1.9, c["violin"], bias=.15); vn.limb((2, 0), (8, 0), .7, .7, "2a1a14", ao=0); vn.dot(-1.6, -.6, "2a1a14", 0); vn.dot(-1.6, .6, "2a1a14", 0)
    f.limb((x + 2, y - 2), (x + 6, y - 5), .9, .8, s, ao=0)
    bo = (x + 2 + sin(w * 3) * 2.4 - bw * 2, y + 1); f.limb((x + 1, y - 1), bo, .9, .8, s, ao=0); f.line((bo[0] - 2, bo[1] - 6), (bo[0] + 5, bo[1] + 1), "e8dcc0", 4)
    for i in range(2 if not run else 1): a = ((w * .35 + i * .5) % 1); nx = x + 10 + a * 10 + bw * 10; ny = y - 10 - a * 8 + sin(a * 6 + i) * 2; f.ball((nx, ny), 1.2, 1, c["note"], bias=.5, ao=0); f.limb((nx + 1, ny), (nx + 1, ny - 3.4), .35, .35, c["note"], ao=0); f.limb((nx + 1, ny - 3.4), (nx + 2.6, ny - 2.6), .35, .35, c["note"], ao=0)
    return f
def pillbug(c, p):
    """공벌레: 마디마다 푸른 빛 점. 공격할 때 동그랗게 말려 굴러와요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 1 + k * 8; rl = max(0, k); y = FY - 6
    if rl > .35:
        r = 6.6; cy = FY - r; rot = rl * 6 + w; f.ball((x, cy), r, r, s, bias=.05)
        for i in range(5): a = rot + i * 1.25; f.line((x + cos(a) * r * .2, cy + sin(a) * r * .2), (x + cos(a) * r * .95, cy + sin(a) * r * .95), c["seam"], 1, (s,)); f.dot(x + cos(a + .6) * r * .6, cy + sin(a + .6) * r * .6, c["spot"], 5)
        f.glow.append((x, cy, .9, c["spot"])); return f
    for i in range(7): lx = x - 7 + i * 2.2; ph = w * 2 + i * .9; f.limb((lx, y + 2), (lx + (cos(ph) * 1.2 if run else 0) + .6, FY - .6), .5, .4, "2a2230", ao=0)
    for i in range(6):
        a = x - 8 + i * 3; h = 5.4 - abs(i - 2.4) * .4; f.ball((a, y - 1), 2.4, h, s, bias=.08 + i * .01)
        f.line((a + 1.6, y - h), (a + 1.6, y + 2), c["seam"], 1, (s,)); f.dot(a, y - h + 1.4, c["spot"], 5)
    f.ball((x + 9, y), 2.4, 2.6, s, bias=.1); f.dot(x + 10, y - .6, "14100a", 0); f.dot(x + 9.6, y - 1.2, "ffffff", 5, 1)
    for d in (0, 1): f.limb((x + 10, y - 1.6 + d), (x + 14, y - 3 + d * 3), .3, .3, s, ao=0)
    f.glow.append((x - 2, y - 5, .7, c["spot"])); return f
def hd_gnome(q, p, c):
    face(q, bias=-.3, eyec=c.get("eyec", "8a5a3a")); h = c.get("hat", "c8322e"); bd = c.get("beard", "f4f0e8")
    q.poly([(1, 4.6), (8, 4.6), (6.6, 11), (3.4, 13), (1, 9)], bd, np.where(X < q.o[0] + 4, 4, 3)); q.ball(5.6, 4, 1.6, 1.2, "f0a890", bias=.3, ao=0)
    w = sin(p.get("wave", 0)); q.poly([(-7, -1.6), (7, -1.6), (3, -8), (-4 + w * .6, -14), (-10 + w, -13), (-6, -8)], h, np.where(Y < q.o[1] - 7, 4, 3)); q.limb((-7.4, -1.6), (7.4, -1.4), 1.3, 1.3, c.get("band", "e8d8a0"), bias=.1)
    q.dot(-10 + w, -13, c.get("bell", "ffd24a"), 5, 2)
def giant(c, p):
    """버섯 거인(보스): 이끼 언덕 같은 큰 몸, 어깨와 등에 빛나는 버섯 숲, 뿌리 팔, 등불 눈. 느리지만 크게 내리쳐요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 3 + k * 4; y = FY - 20 + (abs(sin(w)) * -.8 if run else sin(w) * .4) + max(0, k) * 3
    for d, ph, bk in ((-6, w + pi, 1), (5, w, 0)):
        t = (x + d + (cos(ph) * 3 if run else 0), FY - 1); kn = (x + d * .7, y + 12); f.limb((x + d * .6, y + 6), kn, 4.4, 3.8, s, bias=-.4 * bk); f.limb(kn, t, 3.8, 3.4, s, bias=-.4 * bk); f.ball((t[0] + 1, FY - 1.6), 4, 2, c["dark"], bias=-.4 * bk)
    ba = (x - 8, y - 6); bh = (x - 12 - max(0, k) * 2, y + 8 - max(0, k) * 4); f.limb(ba, bh, 3.6, 3, s, bias=-.4)
    f.ball((x, y - 2), 15, 13, s, bias=.04); f.ball((x + 4, y + 3), 9, 7, c["belly"], bias=.12, spec=False)
    for (a, b, r) in ((-10, -10, 5), (-3, -14, 5.4), (5, -12, 4.6), (-13, -2, 3.6)): f.ball((x + a, y + b), r, r * .6, c["moss"], bias=.15, spec=False)
    for (a, b, r, m, sp, gl) in ((-9, -13, 4.4, c["cap"], "fff4e0", None), (-2, -16, 5.4, c["cap2"], None, c["cap2"]), (5, -14, 3.6, c["cap"], "fff4e0", None), (-13, -6, 2.6, c["cap2"], None, c["cap2"]), (2, -17, 2.2, c["cap"], None, None)): shroom(f, (x + a, y + b), r, m, sp, (a + 4) * .04, gl)
    q = Loc(f, (x + 7, y - 4), k * .1); q.ball(0, 0, 6, 5, s, bias=.1)
    for d in (0, 4): q.ball(d, -.6, 1.5, 1.4, c["eye"], bias=.6, ao=0); f.glow.append(q.P(d, -.6) + (1.2, c["eye"]))
    q.line((-1, -2.8), (2, -2.2), c["dark"], 1); q.line((3, -2.2), (6, -2.8), c["dark"], 1); q.limb((1, 2.6), (4.6, 2.6), .6, .6, c["dark"], bias=-.5, ao=0)
    fa = (x + 9, y - 2); sw = max(0, k); fh = (x + 16 + sw * 4 - max(0, -k) * 4, y + 6 - sw * 2 - max(0, -k) * 14)
    el = mx(fa, fh, .5); el = (el[0] + 2, el[1] - 2); f.limb(fa, el, 4.2, 3.6, s, bias=.05); f.limb(el, fh, 3.6, 3, s, bias=.05)
    for i in range(3): a = -1 + i * .8; f.limb(fh, (fh[0] + cos(a) * 4.6, fh[1] + sin(a) * 4.6 + 2), 1.1, .6, c["rootc"], bias=.1)
    for i in range(5): a = (w * .3 + i / 5) % 1; f.glow.append((x - 16 + i * 8, y - 20 - a * 12 + sin(i * 3) * 3, .7 + (i % 2) * .3, c["spore"]))
    if k > .6: [f.dot(fh[0] + d, FY - 1 - abs(d) * .4, "c8b8a0", 4) for d in (-6, -3, 3, 6)]
    return f
# ================= 지하 수정 호수 =================
def cavefish(c, p):
    """장님 물고기: 눈 대신 빛나는 옆줄 점. 투명한 지느러미로 물 위를 살짝 뛰어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; a = (w % (2 * pi)) / (2 * pi) if run else .5; x = CX + k * 8; y = FY - 11 - sin(a * pi) * 7 * run + max(0, k) * 2; an = (a - .5) * 1 * run + k * .15
    O = Loc(f, (x, y), an); O.poly([(-9, 0), (-15, -5 + sin(w * 2)), (-13, 0), (-15, 5 + sin(w * 2))], c["fin"], 3)
    O.poly([(-3, -4), (-7, -8), (3, -4.6)], c["fin"], 3); O.poly([(0, 3.4), (-4, 7), (4, 4)], c["fin"], 2)
    chain(f, [O.P(-10, 0), O.P(-4, -.3), O.P(3, -.4), O.P(8, .6)], [1.4, 3.8, 4.2, 2.6], s, bias=.1)
    for i in range(5): O.dot(-7 + i * 3, .6, c["spot"], 5)
    f.glow.append(O.P(-1, .6) + (.8, c["spot"])); O.dot(6.6, -1.2, c["eyec"], 4, 2); O.line((8, 2), (10, 1.6), "4a3a5a", 1)
    if run and (a < .12 or a > .88): [f.dot(x + d, FY - 2, "d8f0ff", 5) for d in (-5, -2, 2, 5)]
    return f
def shrimp(c, p):
    """빛새우: 등을 둥글게 말고 긴 더듬이를 흔들어요. 꼬리를 튕겨 뒤로 튀었다가 돌진해요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 9 - max(0, -k) * 4; y = FY - 10 + (sin(w * 2) * 1 if run else sin(w) * .5)
    P = [(x + 7, y - 1), (x + 3, y - 4.6), (x - 2, y - 5.4), (x - 7, y - 3.6), (x - 9.6, y + .4), (x - 9, y + 4)]
    for i in range(6): f.limb((P[i][0] - .4, P[i][1] + 2), (P[i][0] + .6 + (cos(w * 3 + i) * .8 if run else 0), FY - .6), .4, .3, s, ao=0)
    chain(f, P, [4, 4.2, 4, 3.4, 2.6, 1.6], s, bias=.1)
    for i in range(1, 5): f.line((P[i][0], P[i][1] - 3.6 + i * .3), (P[i][0] + .8, P[i][1] + 2.6), c["seam"], 1, (s,)); f.dot(P[i][0], P[i][1] - 1.6, c["spot"], 5)
    f.poly([(x - 9, y + 4), (x - 5, y + 8), (x - 12, y + 7)], s, 3); f.poly([(x + 9, y - 3), (x + 13, y - 5), (x + 10, y - 1)], s, 4)
    f.dot(x + 8, y - 3.4, "14100a", 0, 2); f.dot(x + 7.6, y - 4, "ffffff", 5, 1)
    for d, L in ((0, 16), (1, 12)): chain(f, [(x + 9, y - 2 + d), (x + 14, y - 8 + sin(w + d) * 2 - d * 2), (x + 9 + L * .2, y - 12 - L * .3 + sin(w * 1.3 + d) * 2)], [.35, .3, .25], c["ant"], bias=.2, ao=0)
    for i in (1, 3): f.glow.append((P[i][0], P[i][1] - 1.6, .7, c["spot"]))
    return f
def squid(c, p):
    """빛오징어: 긴 몸통 끝에 지느러미, 빛나는 점무늬. 먹물 대신 빛 구름을 뿜어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 1 + k * 7; y = FY - 14 + sin(w) * 2; O = Loc(f, (x, y), -.2 + k * .15)
    for i in range(6): O.limb((5, -1.6 + i * .7), (12 + i * .4 + sin(w * 2 + i) * 1.2, -4 + i * 1.8 + cos(w * 2 + i)), .9, .4, c["arm"], bias=.1 - (i % 2) * .3, ao=0)
    O.limb((5, 0), (14 + max(0, k) * 6, 1 + sin(w) * 1.6), .7, .6, c["arm"], bias=.2, ao=0)
    O.poly([(-11, 0), (-16, -5 - sin(w) * 1.2), (-9, -3)], c["fin"], 3); O.poly([(-11, 0), (-16, 5 + sin(w) * 1.2), (-9, 3)], c["fin"], 2)
    O.limb((-11, 0), (4, 0), 2.4, 4.2, s, bias=.08); O.ball(5, 0, 3, 3.4, s, bias=.1)
    for (a, b) in ((-7, -1.2), (-3, 1), (0, -1.6), (-5, 1.6)): O.dot(a, b, c["spot"], 5)
    O.ball(5.6, -1.2, 1.4, 1.5, "f8f4e8", bias=.3, ao=0); O.dot(6, -1, "14100a", 0); f.glow.append(O.P(-3, 0) + (.9, c["spot"]))
    if k > .3: [f.glow.append((x - 12 - i * 3, y + 2 + sin(i) * 3, .8 + i * .2, c["spot"])) for i in range(3)]
    return f
def puffer(c, p):
    """복어: 평소엔 통통, 화나면 가시를 세우고 동그랗게 부풀어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX + k * 6; inf = max(0, k) * .6 + (0 if run else (sin(w) * .04)); y = FY - 11 - (sin(w) * 1.4 if run else 0) - inf * 2; R = 6.6 + inf * 3
    f.poly([(x - R + 1, y), (x - R - 5, y - 4 + sin(w * 2) * 1.4), (x - R - 5, y + 4 + sin(w * 2) * 1.4)], c["fin"], 3)
    if inf > .1:
        for i in range(12): a = i / 12 * 2 * pi; f.poly([(x + cos(a - .2) * R * .9, y + sin(a - .2) * R * .9), (x + cos(a) * (R + 2.6), y + sin(a) * (R + 2.6)), (x + cos(a + .2) * R * .9, y + sin(a + .2) * R * .9)], c["spine"], 4)
    f.ball((x, y), R, R * .88, s, bias=.06); f.ball((x + 1, y + R * .35), R * .8, R * .45, c["belly"], bias=.15, spec=False, clip=Y > y)
    for (a, b) in ((-3, -3), (0, -4.6), (-5, 0), (2, -2)): f.dot(x + a, y + b, c["spot"], 1)
    f.poly([(x - 1, y - R * .6), (x - 4, y - R - 2), (x + 1, y - R * .8)], c["fin"], 3); f.poly([(x + 2, y + 1), (x - 1, y + 4 + sin(w * 3)), (x + 4, y + 2)], c["fin"], 2)
    f.ball((x + R * .5, y - 2), 2, 2, "f8f4e8", bias=.3, ao=0); f.ball((x + R * .5 + .5, y - 1.8), 1.1, 1.2, "14100a", bias=-.6, ao=0, spec=False); f.dot(x + R * .5 - .4, y - 2.8, "ffffff", 5, 1)
    f.ball((x + R - .4, y + 1.4), 1.1, .8 + inf * .4, "e07a6a", bias=.2, ao=0)
    return f
def croc(c, p):
    """수정 악어(정예): 등에 수정이 돋은 긴 악어. 물에서 솟아 큰 입으로 물어요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 3 + k * 4; y = FY - 7 - (abs(sin(w)) * .5 if run else 0); op = max(0, k) * .6 + max(0, -k) * .35
    chain(f, [(x - 8, y - 1), (x - 16, y + 1 + sin(w) * .8), (x - 21, y + 3 + sin(w + 1) * 1.4), (x - 25, y + 4)], [4, 3, 2, .8], s, bias=.05)
    for d, ph, bk in ((-6, w + pi, 1), (5, w, 1), (-7, w, 0), (4, w + pi, 0)): t = (x + d + (cos(ph) * 2.4 if run else 0), FY - 1); f.limb((x + d * .8, y + 1), (t[0] - 1, t[1] - 2), 1.8, 1.4, s, bias=-.4 * bk); f.limb((t[0] - 1, t[1] - 2), (t[0] + 1.6, t[1]), 1.2, 1, s, bias=-.4 * bk)
    f.limb((x - 9, y - 1), (x + 6, y - 1), 5, 5, s, bias=.04); f.limb((x - 8, y + 2.6), (x + 5, y + 2.6), 2, 2, c["belly"], bias=.15)
    for i, a in enumerate((-10, -5, 0, 4, -15, -20)): gem(f, (x + a, y - 4.6 + (i > 3) * 2), 5 - (i > 3) * 2 + (i == 2) * 2, 1.8, c["crystal"], (i - 2) * .3)
    f.glow.append((x - 2, y - 8, 1.2, c["crystal"]))
    hd = (x + 9, y - 1); q = Loc(f, hd, -op * .2)
    q.limb((0, -.6), (14, .4), 3.6, 1.8, s, bias=.08); q.ball(1, -2, 2, 1.8, s, bias=.2); q.ball(1.4, -2.6, 1.2, 1, c["eye"], bias=.6, ao=0); q.line((.8, -2.6), (2, -2.6), "14100a", 0); f.glow.append(q.P(1.4, -2.6) + (.8, c["eye"]))
    q.dot(13.6, -.8, "2a1a20", 1)
    lw = Loc(f, q.P(1, 2), op * .6); lw.limb((0, 0), (12.6, .4), 2, 1.4, s, bias=-.2)
    for i in range(5): q.poly([(3 + i * 2.2, 1.6), (3.8 + i * 2.2, 3.2), (4.6 + i * 2.2, 1.6)], "f4ecd8", 5)
    return f
def ray(c, p):
    """빛 가오리(보스): 넓은 날개를 물결치며 호수 위를 날아요. 날개 무늬가 별자리처럼 빛나요"""
    f = Fig(); w, k, run = base(p); s = c["skin"]; x = CX - 1 + k * 6; y = FY - 23 + sin(w) * 2 + max(0, k) * 3; fl = sin(w * 1.2); tl = -.12 + k * .12
    O = Loc(f, (x, y), tl)
    T = [O.P(-9, 0)] + [O.P(-9 - i * 3.8, sin(w * 1.5 + i * .8) * 1.4 + i * .5) for i in range(1, 6)]; chain(f, T, [1.6, 1.2, 1, .8, .6, .4], s, bias=.1, ao=0)
    ty = -18 * fl - 3; O.poly([(-9, -1), (1 + fl * 2, ty - 3 * (fl > 0)), (10, -1)], c["wing2"], 2)
    O.limb((-11, 0), (12, 0), 2.6, 4, s, bias=.06); O.poly([(-8, 1.6), (10, 2), (4, 3.6), (-4, 3.2)], c["belly"], 3)
    ny = 18 * fl + 3; O.poly([(-10, .6), (-1 - fl * 2, ny + 3 * (fl < 0)), (12, .6)], s, np.where(Y < O.P(0, 0)[1], 3, 2))
    for i, t in enumerate((.25, .5, .72, .4, .6)): O.dot(-6 + t * 14 + (i > 2) * 3, ny * t * (1.1 - (i > 2) * .4) + .6, c["star"], 5, 2 if i % 2 else 1)
    for t, t2 in ((.25, .5), (.5, .72)): O.line((-6 + t * 14, ny * t * 1.1 + .6), (-6 + t2 * 14, ny * t2 * 1.1 + .6), c["star"], 3)
    f.glow.append(O.P(1, ny * .55 + .6) + (1.2, c["star"]))
    for d in (-1, 1): O.limb((14, d * 1.4), (18 + max(0, k) * 2, d * 2.4 + 1), 1.3, .7, s, bias=.1)
    O.ball(12.4, -1.4, 1.5, 1.4, c["eye"], bias=.6, ao=0); O.dot(12.8, -1.4, "14100a", 0); f.glow.append(O.P(12.4, -1.4) + (.9, c["eye"]))
    if k > .3: [f.glow.append((x + 18 + i * 4, y + 2 + i * 2, .9 + i * .3, c["star"])) for i in range(3)]
    for i in range(4): a = (w * .5 + i / 4) % 1; f.dot(x - 20 + i * 11, FY - 2 - a * 5, "d8f0ff", 5 - a * 2)
    return f
B = dict(beast=1); Hm = dict(make=human)
heropix.HEAD.update(gnome=hd_gnome); HEAD.update(heropix.HEAD)
MON.update({
 # ---------- 지하 버섯 숲 ----------
 "root_sprite": dict(B, make=root, skin="e8d0a8", line="c8a880", rootc="a8805a", leaf="8ad05a", bud="c8ff8a"),
 "spore_puff": dict(B, make=puff, skin="f0e8e0", foot="a89a8a", cap="c86ab8", cap2="6ad8d0", spore="c8fff0"),
 "cave_cricket": dict(B, make=cricket, skin="7a8a3a", belly="c8d88a", wing="5a6a2a", vein="3a4a1a", eye="ffd24a", violin="c8783a", note="ffe8a0"),
 "pill_bug": dict(B, make=pillbug, skin="5a6a8a", seam="3a4a6a", spot="6ae0ff"),
 "gnome_gardener": dict(Hm, head="gnome", hat="6a4ac8", band="e8d8a0", bell="8af0d0", beard="f4f0e8", eyec="5a3a2a", torso="6a8a4a", arm="6a8a4a", fore="e8dcc0", glove="leather", sleeve=1, thigh="8a6a4a", shin="8a6a4a", boot="leather", apron="e8d8b0", kilt="8a6a4a", belt="leather", pouch="c86ab8", w=.9, wp="staff", tip="lantern", tipc="8af0d0", wood="8a6a4a", atk="cast"),
 "shroom_giant": dict(B, make=giant, skin="6a6a5a", dark="3a3a34", belly="8a8a6a", moss="5a8a4a", cap="c86ab8", cap2="6ad8d0", eye="c8ff8a", rootc="8a6a4a", spore="c8fff0"),
 # ---------- 지하 수정 호수 ----------
 "blind_fish": dict(B, make=cavefish, skin="e8d8e8", fin="c8d8f0", spot="8af0ff", eyec="c8b8d8"),
 "glow_shrimp": dict(B, make=shrimp, skin="f08a6a", seam="c86a4a", spot="ffe8a0", ant="f0b8a0"),
 "glow_squid": dict(B, make=squid, skin="8a7ad8", arm="a89ae8", fin="6a5ac8", spot="8af0ff"),
 "pufferfish": dict(B, make=puffer, skin="e8c86a", belly="f8f0d8", fin="c8e0f0", spine="f8f0d8", spot="a8884a"),
 "crystal_croc": dict(B, make=croc, skin="4a6a6a", belly="c8d0b0", crystal="8adcff", eye="ffd24a"),
 "light_ray": dict(B, make=ray, skin="4a5aa8", wing2="2a3a7a", belly="c8d8f0", star="bff4ff", eye="ffe08a"),
})
heropix.MON.update(MON)
NEW = "root_sprite spore_puff cave_cricket pill_bug gnome_gardener shroom_giant blind_fish glow_shrimp glow_squid pufferfish crystal_croc light_ray".split()
ELITE = ["gnome_gardener", "crystal_croc"]; BOSS = ["shroom_giant", "light_ray"]
if __name__ == "__main__": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
