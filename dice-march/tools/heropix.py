# 다이스 원정대 영웅 도트 그림 (2026-12-26 "금빛 성기사" 비율: 약 4등신, 옆모습)
# 뼈대(관절) + 둥근 덩어리마다 빛을 계산해 정해진 색 단계로 찍고, 튀는 점을 깎고, 달빛 테두리를 둘러요.
# 사용: python3 heropix.py <assets/a/h 폴더> [영웅 id ...]   좌표는 72칸 기준(발바닥 y=68), 실제 그림은 K배 촘촘하게 (108x108). 4줄 모두 같은 옆모습
import sys, math, os
import numpy as np
from PIL import Image
K = float(os.environ.get("HERO_K", "1.5")); S = int(72 * K); FY = 68; CX = 34      # S = 실제 칸 크기, 그 밖의 좌표는 모두 72칸 기준
# MON_PAD = 사방 여유 칸(px). 꼬리·날개·뿔·무기 끝이 칸 밖으로 잘리지 않게 그림판을 넓혀요 (2027-01-03). 0 이면 예전과 똑같아요
P = int(os.environ.get("MON_PAD", "0")); S0 = S; S = S0 + 2 * P
Y, X = (np.mgrid[0:S, 0:S].astype(float) + .5 - P) / K; PY, PX = np.mgrid[0:S, 0:S] - P
def dg(v, t):
    """np.digitize 의 부드러운 판: 색 단계를 반 칸씩 나눠요"""
    t = list(t); g0 = (t[1] - t[0]) / 2; g1 = (t[-1] - t[-2]) / 2
    return np.round(np.interp(v, [t[0] - g0] + t + [t[-1] + g1], [0] + [i + .5 for i in range(len(t))] + [len(t)]) * 2) / 2
def col(m, l):
    r = M[m]; i = min(4, int(l)); w = l - i; return tuple(int(r[i][k] + (r[i + 1][k] - r[i][k]) * w) for k in range(3))
def ramp(s): return [tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) for h in s.split()]
M = dict(
  gold=ramp("3b1d1c 6f3b1f a9682a d79d3c f3cd63 fff2b0"),
  goldd=ramp("2c1519 54291d 7f4a22 a8712e cf9a45 ecc777"),      # 뒤쪽 팔다리: 한 단계 어둡게
  steel=ramp("20233c 414b6e 7384a6 a9bbd2 dfeaf4 ffffff"),
  cape=ramp("150b2b 24134a 38206e 53359a 7655c0 9d80dc"),
  capein=ramp("100820 1a0e34 26164a 33205f 422c74 523a88"),
  plume=ramp("3b0c1e 6d1428 a7242f d9463a f47f52 ffbf86"),
  skin=ramp("5e2f30 a05f48 d3936a f0c296 ffe0ba fff0d8"),
  mail=ramp("12111f 202136 34374f 4f5673 747f9c a0abc2"),
  leather=ramp("23121a 452522 6d4230 99663f c49158 e2b880"),
  gem=ramp("0f2a55 1c5aa0 3aa0e0 8fe0ff e6fbff ffffff"))
import colorsys
def tone(hexs, hi=None):
    """바탕색 하나 → 6단계. 어두울수록 남보라 쪽, 밝을수록 노란 쪽으로 색을 틀어요"""
    r, g, b = [int(hexs[i:i+2], 16) / 255 for i in (0, 2, 4)]; o = []
    for k, (v, w) in enumerate([(.24, .55), (.44, .36), (.70, .16), (1, 0), (1.0, .28), (1.0, .62)]):
        if k < 4: c = [x * v * (1 - w) + y * v * .75 * w for x, y in zip((r, g, b), (.42, .30, .72))]
        else: c = [x + (y - x) * w for x, y in zip((r, g, b), hi or (1, .96, .82))]
        o.append(tuple(int(max(0, min(1, x)) * 255) for x in c))
    return o
def mat(n):
    if n not in M: M[n] = tone(n)
    return n
L = np.array([-.50, -.68, .54]); L /= np.linalg.norm(L)
class Fig:
    def __init__(s): s.c = np.zeros((S, S, 3), np.uint8); s.a = np.zeros((S, S), bool); s.mat = np.full((S, S), "", object); s.lv = np.zeros((S, S)); s.lock = np.zeros((S, S), bool); s.glow = []
    def lay(s, mask, lv, mat, ao=1):
        """앞 조각을 올리기 전에, 바로 뒤에 닿는 칸을 한 단계 어둡게 (겹친 그늘)"""
        lv = np.clip(np.broadcast_to(lv, (S, S)), 0, 5).astype(float)
        if ao:
            e = np.zeros((S, S), bool); e[1:] |= mask[:-1]; e[:, 1:] |= mask[:, :-1]; e[:, :-1] |= mask[:, 1:]
            e &= s.a & ~mask; s.lv[e] = np.maximum(0, s.lv[e] - ao)
        mat not in M and M.__setitem__(mat, tone(mat)); s.lock[mask] = False
        s.a |= mask; s.mat[mask] = mat; s.lv[mask] = lv[mask]
    def ball(s, c, rx, ry, mat, ang=0, clip=None, bias=0, spec=True, ao=1):
        dx, dy = X - c[0], Y - c[1]; ca, sa = math.cos(ang), math.sin(ang)
        u = (dx * ca + dy * sa) / rx; v = (-dx * sa + dy * ca) / ry; d = u * u + v * v; m = d <= 1
        if clip is not None: m &= clip
        nz = np.sqrt(np.clip(1 - d, 0, 1)); nx = u * ca - v * sa; ny = u * sa + v * ca
        s.lay(m, s.q(nx * L[0] + ny * L[1] + nz * L[2], bias, spec), mat, ao)
    def q(s, t, bias=0, spec=True):
        return dg(t + bias, [-.28, .10, .46, .78] + ([.965] if spec else []))
    def limb(s, a, b, ra, rb, mat, bias=0, spec=False, ao=1):
        a = np.array(a, float); b = np.array(b, float); d = b - a; n = np.hypot(*d) or 1; d /= n
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / n, 0, 1); px = X - a[0] - d[0] * n * t; py = Y - a[1] - d[1] * n * t
        r = ra + (rb - ra) * t; q = (px * px + py * py) / (r * r); m = q <= 1; nz = np.sqrt(np.clip(1 - q, 0, 1))
        s.lay(m, s.q(px / r * L[0] + py / r * L[1] + nz * L[2], bias, spec), mat, ao)
    def poly(s, pts, mat, lv, ao=1, clip=None):
        m = np.zeros((S, S), bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 == y1: continue
            m ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
        if clip is not None: m &= clip
        s.lay(m, lv, mat, ao); return m
    def px(s, i, j, mat, lv):
        if 0 <= i < S and 0 <= j < S: s.lock[j, i] = True; s.a[j, i] = True; s.mat[j, i] = mat; s.lv[j, i] = lv
    def dot(s, x, y, mat, lv, n=None):
        """점: 촘촘한 칸으로 n x n (기본 2)"""
        mat not in M and M.__setitem__(mat, tone(mat)); n = n or max(1, round(K)); i, j = int(math.floor(x * K)) + P, int(math.floor(y * K)) + P
        for a in range(n):
            for b in range(n): s.px(i + a, j + b, mat, lv)
    def line(s, a, b, mat, lv, only=None):
        mat not in M and M.__setitem__(mat, tone(mat)); n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * K) + 1
        for t in range(n + 1):
            i = int((a[0] + (b[0] - a[0]) * t / n) * K) + P; j = int((a[1] + (b[1] - a[1]) * t / n) * K) + P
            if only is None or (0 <= j < S and 0 <= i < S and s.mat[j, i] in only): s.px(i, j, mat, lv)
    def clean(s):
        """깎기: 혼자 튀는 점은 이웃 색 단계로 (눈·장식선은 그대로)"""
        for _ in range(2):
            lv = s.lv.copy()
            for y in range(1, S - 1):
                for x in range(1, S - 1):
                    if not s.a[y, x] or s.lock[y, x]: continue
                    n = [lv[b, a] for a, b in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)) if s.mat[b, a] == s.mat[y, x]]
                    if len(n) >= 3 and lv[y, x] not in n: s.lv[y, x] = sorted(n)[len(n) // 2]
    def tex(s):
        """재질 결: 사슬 고리, 가죽 얼룩, 천의 올, 털 가닥"""
        rs = np.random.RandomState(7); nz = rs.rand(S, S); lv = s.lv
        for m in set(s.mat[s.a]):
            e = s.a & (s.mat == m) & ~s.lock
            if m == "mail": lv[e] += np.where((PX + (PY // 2) * 2) % 4 < 2, .5, -.5)[e] * (PY % 2 == 0)[e]
            elif m in ("leather", "7a4a2c"): lv[e & (nz < .12)] -= .5
            elif m in s.fur: lv[e] += np.where(np.sin(X * 1.1 + Y * 2.6 + nz * 2.2) > .62, -.75, np.where(np.sin(X * 1.1 + Y * 2.6 + 2 + nz * 2.2) > .8, .5, 0))[e]
        s.lv = np.clip(lv, 0, 5)
    fur = ()
    def out(s, rim=(134, 172, 240)):
        s.clean(); s.tex(); im = np.zeros((S, S, 4), np.uint8); a = s.a; b = np.pad(a, 2)
        for y in range(S):
            for x in range(S):
                if a[y, x]:
                    c = col(s.mat[y, x], s.lv[y, x])
                    if rim and not s.lock[y, x] and not (K < 1.1 and s.mat[y, x] == "skin") and Y[y, 0] < FY - 4 and s.lv[y, x] <= 3:      # 달빛 테두리: 뒤쪽 가장자리 두 칸
                        w = .5 if not b[y + 2, x + 3] else .22 if not b[y + 2, x + 4] else 0
                        if w: c = tuple(int(c[k] * (1 - w) + rim[k] * w) for k in range(3))
                    im[y, x] = c + (255,)
                else:
                    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        p, q = x + dx, y + dy
                        if 0 <= p < S and 0 <= q < S and a[q, p]: im[y, x] = tuple(int(v * .55) for v in M[s.mat[q, p]][0]) + (255,); break
        for (gx, gy, r, m) in s.glow:      # 마법 빛: 또렷한 십자 별
            c = M[mat(m)] ; dx, dy = np.abs(X - gx), np.abs(Y - gy); st = (dx * dy < r * .55) & (dx + dy < r * 1.7); im[st] = c[4] + (255,); im[(dx + dy) < r * .9] = c[5] + (255,)
        return Image.fromarray(im)
class Loc:
    """기준점 + 기울기를 가진 자리: 머리나 무기를 제 좌표로 그려요"""
    def __init__(s, f, o, an=0): s.f, s.o, s.an, s.c, s.s = f, o, an, math.cos(an), math.sin(an)
    def P(s, x, y): return (s.o[0] + x * s.c - y * s.s, s.o[1] + x * s.s + y * s.c)
    def ball(s, x, y, rx, ry, m, ang=0, top=None, **k):
        if top is not None: k["clip"] = ((X - s.o[0]) * -s.s + (Y - s.o[1]) * s.c) < top
        s.f.ball(s.P(x, y), rx, ry, m, s.an + ang, **k)
    def limb(s, a, b, ra, rb, m, **k): s.f.limb(s.P(*a), s.P(*b), ra, rb, m, **k)
    def poly(s, pts, m, lv, **k): return s.f.poly([s.P(*p) for p in pts], m, lv, **k)
    def line(s, a, b, m, lv, only=None): s.f.line(s.P(*a), s.P(*b), m, lv, only)
    def dot(s, x, y, m, lv, n=None): s.f.dot(*s.P(x, y), m, lv, n)
def ik(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = min(math.hypot(dx, dy), l1 + l2 - .01); d = max(d, .01)
    k = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); g = math.atan2(dy, dx) + bend * k
    return (a[0] + math.cos(g) * l1, a[1] + math.sin(g) * l1)

# ================= 몸 =================
def leg(f, hip, foot, c, back, tilt=0):
    k = -1 if back else 0; an = (foot[0] - .6, foot[1] - 3.2); kn = ik(hip, an, 8.8, 9.0, -1); th, sh, bo = c["thigh"], c["shin"], c["boot"]; w = c.get("legw", 1); bi = -.32 if back else 0
    f.limb(hip, kn, 3.5 * w, 2.7 * w, th, bias=bi); f.limb(kn, an, 2.7 * w, 2.0 * w, sh, bias=bi, spec=not back)
    if c.get("knee"): f.ball((kn[0] + .5, kn[1]), 2.7, 2.6, c["knee"], bias=bi); f.dot(kn[0] + .2, kn[1] - .6, c["knee"], 5 + k)
    if c.get("knee"): f.line((kn[0] + 1, kn[1] + 2.4), (an[0] + .8, an[1] - 1), sh, 5 + k * 1.5, (sh,)); f.line((kn[0] - 1.8, kn[1] + 3.2), (kn[0] + 2, kn[1] + 3.4), sh, 1, (sh,))
    q = Loc(f, an, tilt); f.poly([q.P(-2.3, -.6), q.P(1.8, -.8), q.P(5.4, 1.9), q.P(5.6, 3.4), q.P(-2.5, 3.4)], bo, 3 + k)
    q.line((-2, 2.9), (5, 2.9), bo, 1, (bo,)); q.line((-1, .3), (2, .6), bo, 4 + k, (bo,))
def cape(f, neck, p, col="cape", hem="gold", ln=31, w=1.0):
    n = 18; lift, sway, wave = p.get("lift", 0), p.get("sway", 0), p.get("wave", 0); A, B = [], []; ln_ = ln - lift * 7
    for i in range(n + 1):
        t = i / n; v = math.sin(t * 3.4 - wave) * 1.7 * t; y = neck[1] + t * ln_
        A.append((neck[0] - 3 - t ** .8 * (9 * w + lift * 9 + sway) + v, y - t * t * lift * 4)); B.append((neck[0] + 4 - t * (2 + lift * 6) + v * .5, y + (t == 1)))
    lv = np.full((S, S), 2)
    for y in range(S):
        t = (Y[y, 0] - neck[1]) / max(1, ln_)
        if -.2 <= t <= 1.3:
            t = min(1, max(0, t)); k = int(t * n); l, r = A[k][0], B[k][0]; u = (X[y] - l) / max(1, r - l)
            lv[y] = dg(np.sin(u * 8.5 + t * 1.4 - wave * .55) * .8 + .5 - u * 1.5 + .4 - t * .5, [-1.15, -.35, .35, .95])
    m = f.poly(A + B[::-1], col, lv)
    if hem:
        low = np.zeros((S, S), bool); low[:-2] = m[2:]; e = m & ~low & (Y > neck[1] + 14); hem in M or mat(hem); f.mat[e] = hem; f.lv[e] = np.clip(lv[e] + 1, 1, 4)
def skirt(f, hx, hy, p, col, trim, ln=17, w=1.0, front=None, tat=False):
    """로브 자락: 주름이 걸음 따라 흔들려요"""
    wv = p.get("wave", 0); L_ = p.get("lift", 0) * 5; st = p.get("stride", 0); n = 14; A, B = [], []
    for i in range(n + 1):
        t = i / n; v = math.sin(t * 3 - wv) * 1.1 * t; A.append((hx - 5.6 - t * (4.4 * w + L_) + v, hy - 4 + t * (ln + 4))); B.append((hx + 5.6 + t * (3.4 * w + st) + v * .5, hy - 4 + t * (ln + 4)))
    t = np.clip((Y - hy + 4) / (ln + 4), 0, 1); u = (X - (hx - 5.6 - t * (4.4 * w + L_))) / (11.2 + t * (7.8 * w + L_ + st))
    lv = dg(np.sin(u * 11 - wv * .5 + t * 1.2) * (.25 + .6 * t) + .95 - u * 1.7, [-.95, -.3, .42, 1.12]); m = f.poly(A + B[::-1], col, lv)
    if tat:
        cut = m & (Y > hy + ln - 3 + 2.2 * np.sin(X * 1.7)); f.a[cut] = False; return
    if front: f.poly([(hx + 1.6, hy - 4), (hx + 5, hy - 4), (hx + 7 + st * .8, hy + ln - 1), (hx + 2.4 + st * .5, hy + ln - 1)], front, np.where(u < .72, 3, 2), clip=m); [(f.line((hx + 3.4 + k * .35, hy - 1 + k * 3.2), (hx + 4.6 + k * .4, hy + .6 + k * 3.2), front, 1, (front,)), f.line((hx + 4.6 + k * .4, hy + .6 + k * 3.2), (hx + 3.6 + k * .4, hy + 1.8 + k * 3.2), front, 4.5, (front,))) for k in range(int((ln - 3) / 3.2))]
    if trim:
        for k in range(16):                       # 밑단 위 자수: 마름모와 점
            x = hx - 11 + k * 1.75 + (st + 3) * .2; y = hy + ln - 4.2; j_, i_ = int(y * K) + P, int(x * K) + P
            if 0 <= i_ < S and m[j_, i_] and f.mat[j_, i_] == col: f.dot(x, y, trim, 3.5, 1); k % 2 == 0 and (f.dot(x, y - .7, trim, 2.5, 1), f.dot(x, y + .7, trim, 2.5, 1))
        low = np.zeros((S, S), bool); low[:-2] = m[2:]; e = m & ~low & (Y > hy + ln - 6); trim in M or mat(trim); f.mat[e] = trim; f.lv[e] = np.clip(lv[e] + 1, 1, 5)
def wings(f, o, kind, m, p):
    """등 뒤 날개 (변신 모습)"""
    fl = math.sin(p.get("wave", 0)) * .13
    if kind in ("feather", "flame", "ice"):
        N = 7 if kind != "ice" else 5
        for i in range(N):
            an = math.pi + .95 - i * (.27 if kind != "ice" else .36) + fl; ln = 13 + 9 * math.sin((i + 1.4) / (N + 1) * math.pi); e = (o[0] + math.cos(an) * ln, o[1] - 0 + -math.sin(-an) * ln * 1.0)
            if kind == "ice": f.poly([(o[0], o[1] - 2.4), ((o[0] + e[0]) / 2 - 1.5, (o[1] + e[1]) / 2 - 3), e, ((o[0] + e[0]) / 2 + 1.5, (o[1] + e[1]) / 2 + 2.6), (o[0], o[1] + 2.4)], m, 3 + i % 2)
            else: f.limb(o, e, 2.2, 1.5 if kind == "feather" else .5, m, bias=.12 + (i % 2) * .16)
    elif kind == "butterfly":
        for (dx, dy, rx, ry, a) in ((-9, 6, 7, 5, -.7), (-11, -8, 10, 7.5, .6)):
            f.ball((o[0] + dx, o[1] + dy + fl * 12), rx, ry, m, a + fl, bias=.1); f.ball((o[0] + dx - 1.5, o[1] + dy + fl * 12), rx * .5, ry * .5, "ff9ad8", a + fl, ao=0); f.dot(o[0] + dx - 2, o[1] + dy + fl * 12, "ffffff", 5)
    elif kind == "bat":
        T = [(-6, -13), (-20, -15 + fl * 20), (-25, 0 + fl * 22), (-18, -1), (-15, 8), (-9, 3), (-3, 8), (0, 2)]; f.poly([(o[0], o[1])] + [(o[0] + x, o[1] + y) for x, y in T], m, np.where((X + Y) % 9 < 4, 2, 1))
        for (x, y) in (T[1], T[2], T[4]): f.limb((o[0] - 5, o[1] - 11), (o[0] + x, o[1] + y), 1, .6, m, bias=.3)
def crown(q, y, m="gold", x=0, w=6, gem="gem"):
    q.poly([(x - w, y + 3), (x - w - .6, y - 2.6), (x - w * .5, y), (x, y - 4.2), (x + w * .5, y), (x + w + .6, y - 2.6), (x + w, y + 3)], m, 3); q.line((x - w, y + 2.4), (x + w, y + 2.4), m, 1, (m,)); q.line((x - w + .5, y + .8), (x + w - .5, y + .8), m, 4, (m,)); q.dot(x + 2, y + .8, gem, 3); q.dot(x + 2, y - .2, gem, 4)
def halo(q, y, m="ffe27a"):
    q.limb((-5, y), (6, y), 1.7, 1.7, m, ao=0, bias=.3); q.line((-3, y), (4, y), m, 1)
# ================= 머리 =================
FACE = os.environ.get("FACE", "A")      # A 순한 점눈, B 또렷한 큰 눈, C 그늘에 가린 얼굴
def eye(q, x=3.7, y=2.7, c="gem", lash=False, hair="leather", **_):
    """눈: 세로로 긴 점눈. 흰자·눈썹·주름 없이 단순하게 (사실적으로 그리면 이 크기에서는 무서워 보여요)"""
    ex, ey = q.P(x, y); f = q.f; i, j = int(ex * K) + P, int(ey * K) + P; D = lambda a, b, m, l: (mat(m), f.px(i + a, j + b, m, l)); E = "3a2438"
    if FACE == "C": D(0, 0, c, 4); D(1, 0, c, 4); D(0, 1, c, 3); D(1, 1, c, 3); return
    if FACE == "B":
        for a in (-1, 0, 1): D(a, -2, E, 1)
        lash and D(-2, -1, E, 1)
        for b, l in ((-1, 1), (0, 2), (1, 3), (2, 4)): D(0, b, c, l * .8); D(1, b, c, l * .8 if b < 2 else 3)
        D(-1, -1, "ffffff", 5); D(-1, 0, "f4f0ea", 4); D(-1, 1, "f4f0ea", 4); D(0, -1, "ffffff", 5); return
    for b in range(-1, 2 if K > 1.3 else 1): D(0, b, E, 1); K > 1.3 and D(1, b, E, 1)
    K > 1.3 and D(0, -1, "ffffff", 5); lash and K > 1.3 and D(-1, -1, E, 1)
def face(q, skin="skin", lash=False, eyec="gem", mouth=True, bias=.46, hair="leather"):
    """둥글고 매끈한 옆얼굴: 코는 살짝만, 입과 주름은 안 그려요"""
    b = bias - (1.05 if FACE == "C" else 0); w = .5 * bool(lash)
    q.limb((-.6, 5), (-.6, 8.6), 2.1 - w * .5, 2.4 - w * .5, skin, bias=-.35)
    q.ball(1.4, 1.0, 5.8, 5.7, skin, bias=b, spec=False); q.ball(2.6, 3.4, 4.1, 3.4, skin, bias=b + .04, spec=False, ao=0); q.ball(6.6, 3.5, 1.0, .9, skin, bias=b + .1, spec=False, ao=0)
    if FACE != "C": bx, by = q.P(1.6, 5.2); mat("f2a48c"); [q.f.px(int(bx * K) + P + k, int(by * K) + P, "f2a48c", 3.5) if K > 1 else None for k in range(max(1, round(K * 1.4)))]
    if K < 1.1 and FACE != "C":        # 작은 크기: 얼굴은 밝은 살색 한 덩어리로
        e = (q.f.mat == skin) & ~q.f.lock; q.f.lv[e] = np.maximum(q.f.lv[e], 3)
    eye(q, c=eyec, lash=lash, hair=hair)
def hd_paladin(q, p, c):
    pl = c.get("plume", "plume")
    for k, (ln, up, r) in enumerate([(15, -.5, 2.2), (14, 2.2, 2.3), (11.5, 4.4, 2.0)]):
        prev = (1.5, -7.6)
        for i in range(1, 7):
            t = i / 6; e = (1.5 - ln * t, -7.6 - up * math.sin(t * 2.5) + t * t * (6.5 - k * 2.4) + math.sin(p.get("plume", 0) - t * 3 + k * .5) * 1.5 * t); q.limb(prev, e, r * (1 - .55 * (t - .16)), r * (1 - .55 * t), pl, bias=.22 * k - .3, ao=int(i == 1)); prev = e
    g = c.get("helm", "gold"); face(q)
    if c.get("horn"): q.limb((-3, -5), (-8, -9), 2, 1.5, "e8dcc0"); q.limb((-8, -9), (-7, -15), 1.5, .5, "e8dcc0")
    q.ball(-.4, -1.8, 7.2, 6.9, g, top=.3); q.poly([(-7.2, -1.2), (-.6, -.6), (.6, 3), (-.8, 7), (-4.6, 6.6), (-6.8, 3)], g, np.where(X < q.o[0] - 4.4, 3, 2))
    q.line((-.4, 0), (.4, 3), g, 4, (g,)); q.line((.4, 3), (-.8, 6), g, 4, (g,)); q.dot(-3.4, 2, g, 1); q.dot(-3.4, 4, g, 1); q.dot(-3.4, 1, g, 5)
    q.limb((-7, -.7), (7, -.2), 1.1, 1.1, g, bias=.25); q.line((-6, .3), (6.4, .6), g, 1, (g,)); q.dot(4.4, -.8, "gem", 3); q.dot(5.3, -.8, "gem", 2); q.limb((.5, -8.4), (5.2, -3), .8, .8, g, bias=.35); q.line((-5.6, -3.4), (3, -3), g, 1.5, (g,)); q.line((-3.4, -7), (-5.4, -4), g, 5, (g,)); [q.dot(x, -2.4, g, 5, 1) for x in (-5, -3, -1, 1)]
def hd_wizard(q, p, c):
    face(q, lash=c.get("fem", 0)); h = c["hair"]; w = math.sin(p.get("wave", 0)) * .8
    if c.get("fem"): q.limb((-3.4, 0), (-6 + w * .4, 12), 3.6, 1.8, h); q.limb((-3, 2), (-3.4 + w * .3, 10), 2, 1.2, h, bias=.2)
    else: q.ball(-3, 1, 3.6, 4.6, h)
    q.limb((-1.6, -1), (-.6, 5.6), 1.7, .8, h, bias=.12); [q.line((x, 1), (x - 1.6 + w * .3, 11), h, l, (h,)) for x, l in ((-5, 4.5), (-3.6, 1), (-2.2, 4))]; m = c["hat"]; b = c.get("band", "gold")
    prev = (0, -3); 
    for i, (x, y, r) in enumerate([(-.6, -7, 5), (-2, -11, 3.6), (-4.6, -14.4, 2.4), (-8.4 + w, -16 + w * .5, 1.3)]): q.limb(prev, (x, y), [6.2, 5, 3.6, 2.4][i], r, m, ao=0); prev = (x, y)
    q.limb((-6.2, -4.2), (6.2, -3.8), 1.5, 1.5, b, bias=.2); q.ball(3.2, -4, 1.5, 1.5, "gem", bias=.2); q.limb((-12, -1.6), (0, -2.2), 1.3, 1.7, m, bias=.12); q.limb((0, -2.4), (10.6, -1.4 - .8 * (K < 1.1)), 1.7, 1.1, m, bias=.06, ao=0); q.line((-11.6, -.6), (9.6, -.2), b, 3); [q.line((-3.4 + k * 1.2, -13 + k * 3), (.6 + k * 1.3, -12 + k * 2.6), m, 1, (m,)) for k in range(3)]; q.line((-3.4, -9), (-4.6, -5), m, 4.5, (m,)); q.dot(-2.4, -8.4, b, 4); q.dot(.6, -10.6, b, 3, 1); q.dot(2.4, -7.6, b, 3, 1)
    if K < 1.1:        # 작은 크기: 챙 그늘에 얼굴이 묻히지 않게 살색과 눈을 다시
        q.ball(3.2, 3.0, 3.6, 2.5, "skin", bias=.6, spec=False, ao=0); eye(q, y=3.0, lash=c.get("fem", 0))
def hd_hood(q, p, c):
    m = c["hood"]; tr = c.get("trim"); dark = c.get("dark")
    q.poly([(-7, -2), (-9.6, 8), (-6, 11), (4, 10.4), (3, 6)], m, dg(X - q.o[0], [-7, -3]) * -1 + 3)
    if dark:
        q.ball(1.6, 1.6, 5.8, 6.4, "0c0a14", spec=False, bias=-.6); q.dot(3.4, 2.2, dark, 4); q.dot(4.4, 2.2, dark, 5); q.dot(6, 2.4, dark, 4)
    else:
        face(q, lash=c.get("fem", 0), mouth=not c.get("mask"))
        if c.get("hair"): q.limb((-.6, -2), (.6, 6), 1.9, 1.3, c["hair"], bias=.2); q.limb((0, -3), (5, -1.6), 1.8, 1.2, c["hair"], bias=.2)
        if c.get("mask"): q.poly([(-2, 3.9), (7.4, 4.4), (5.6, 8.4), (-1, 8.8)], c["mask"], np.where(X < q.o[0] + 3, 3, 2)); q.line((-1, 4.2), (6.6, 4.6), c["mask"], 4, (c["mask"],))
    cl = (((X - q.o[0] - 4.4) / 5.8) ** 2 + ((Y - q.o[1] - 2.4) / 6.2) ** 2 > 1); f = q.f; f.ball(q.P(-.6, .2), 8.2, 8.6, m, q.an, clip=cl)
    if c.get("peak"): q.poly([(-4, -7.4), (-10, -10), (-7, -3)], m, 3)
    if tr:
        d = ((X - q.o[0] - 4.4) / 5.8) ** 2 + ((Y - q.o[1] - 2.4) / 6.2) ** 2; e = f.a & (d > 1) & (d < 1.42) & (X < q.o[0] + 5.5) & (f.mat == m); mat(tr) if tr not in M else 0; f.mat[e] = tr; f.lv[e] = np.where(Y[e] < q.o[1], 4, 3)
    if c.get("band"): q.limb((-7.6, -2.4), (5, -4), 1, 1, c["band"], bias=.2); q.dot(4, -4, c.get("bandgem", "gem"), 4); q.dot(5, -4, c.get("bandgem", "gem"), 3)
def hd_hair(q, p, c):
    """긴 머리 / 불꽃 머리 / 띠 두른 머리"""
    h = c["hair"]; k = c.get("style", "long"); w = math.sin(p.get("wave", 0))
    if k == "long":
        q.limb((-3, -2), (-7, 8), 5.4, 4, h); q.limb((-7, 8), (-9.5 + w, 17), 4, 1, h, bias=.1)
    if k == "fire":
        for i, (x, y) in enumerate([(-14, 3), (-15, -3), (-13, -9), (-8, -14), (-1, -15)]): q.limb((-2, -2), (x + w * .8, y + w * (i % 2) * 1.4), 4.6, .6, h if i % 2 else c.get("hair2", h), bias=.1, ao=int(i == 0))
    if k == "tie": q.limb((-5, -1), (-13 + w, 3 + w), 1.8, .7, c["band"]); q.limb((-5, 0), (-11 + w, 7), 1.6, .6, c["band"], bias=-.2)
    face(q, c.get("skin", "skin"), lash=c.get("fem", 0), eyec=c.get("eyec", "gem"))
    q.ball(-1.2, -2, 6.9, 6.2, h, top=1.0); q.ball(-3.6, 1.6, 3.4, 5, h); q.limb((0, -5), (5.6, -1.6), 2.5, 1.1, h, bias=.15); q.line((-4, -5), (0, -7), h, 5, (h,)); q.limb((-.4, 0), (.2, 4), 1.2, .7, h, ao=0)
    if c.get("band"): q.limb((-7, -2), (6.4, -2), 1, 1, c["band"], bias=.2); q.dot(4, -2, "gem", 3)
    if c.get("flower"):
        for i, (x, y) in enumerate([(-7, -3), (-4.4, -6.6), (0, -8), (4.2, -6)]):
            for a in range(5): q.ball(x + math.cos(a * 1.257) * 1.7, y + math.sin(a * 1.257) * 1.7, 1.3, 1.3, c["flower"], ao=int(a == 0), bias=.2)
            q.dot(x, y, "gold", 4)
    if c.get("ears"):
        for x in (-5, 1): q.poly([(x - 2.4, -5), (x - 1.6, -14), (x + 3, -6)], c["ears"], 3); q.poly([(x - 1, -6), (x - .8, -11), (x + 1.6, -6.4)], "ffd8c0", 3)
def hd_turban(q, p, c):
    m = c["hat"]; w = math.sin(p.get("wave", 0)); q.limb((-5, 0), (-13 + w, 8 + w), 2.4, 1, c["scarf"]); face(q, mouth=False, bias=.2)
    for i, (y, rx) in enumerate([(-1.6, 7.6), (-4.4, 7.4), (-7, 5.8)]): q.limb((-rx + 2.4, y + 1), (rx - 2.4, y - 1), 2.6, 2.4, m, bias=.08 * i)
    q.ball(3.6, -4.4, 1.7, 1.9, "e03a4a"); q.dot(3.2, -5, "e03a4a", 5); q.poly([(-6, 3.6), (7.6, 4.2), (6, 9.4), (-6, 10)], c["scarf"], dg(X - q.o[0], [-3, 3]) * -1 + 4); q.line((-5, 6.4), (6.4, 6.8), c["scarf"], 1, (c["scarf"],))
def hd_mummy(q, p, c):
    b = c["wrap"]; w = math.sin(p.get("wave", 0))
    if not c.get("nemes"): q.limb((-5, -1), (-14 + w, 2 + w), 1.5, .6, c["band"]); q.limb((-5, 1), (-12 + w, 7), 1.2, .5, b)
    q.limb((-.6, 5), (-.4, 8.4), 2.4, 2.6, b); q.ball(.8, .6, 6.8, 7.4, b, bias=.1)
    for y in (-4, -1, 4.6, 7): q.line((-5.6, y + 1), (7, y - .6), b, 1, (b,))
    q.poly([(1.4, 1), (7.6, .8), (7.6, 3.8), (1.4, 3.4)], "0c0a14", 1); q.dot(4.4, 2, "6ae0ff", 4); q.dot(5.4, 2, "6ae0ff", 5)
    if c.get("nemes"):
        q.poly([(-7.4, -3), (-10, 11), (-3, 12), (-1.6, 1), (0, -2)], "gold", np.where(np.floor(Y / 2) % 2 == 0, 4, 2)); q.ball(-.4, -2.8, 7.6, 6, "gold", top=-.8); 
        for x in (-5, -2, 1, 4): q.line((x, -7), (x + .5, -2), "2a5ab8", 3, ("gold",))
        q.limb((-7, -1), (7.4, -1), 1.1, 1.1, "gold", bias=.3); q.limb((6, -2), (8.4, -6), 1.1, .8, "gold"); q.dot(8, -6, "e03a4a", 3)
    else: q.limb((-6.4, -2.4), (7.2, -2.6), 1.4, 1.4, c["band"], bias=.15); q.dot(5, -2.8, "gem", 3)
def hd_skull(q, p, c):
    b = c.get("bonec", "e6dfc8"); q.limb((-1, 6), (-1, 9), 1.2, 1.2, b, bias=-.2); q.ball(-.2, -.8, 7.4, 7.2, b, bias=.12); q.poly([(-1, 4.4), (6.6, 4), (6, 8.6), (0, 8.6)], b, 3)
    q.ball(3.6, .8, 2.4, 2.4, "120e1a", bias=-.6); q.dot(3.6, .8, "ff5a3a", 4); q.dot(4.4, .8, "ff5a3a", 5); q.poly([(6, 2.4), (7.4, 4.2), (5.6, 4.2)], "120e1a", 0)
    for x in (1.4, 3.2, 5): q.line((x, 5.6), (x, 8), "120e1a", 1, (b,))
    q.line((0, 5.4), (6.4, 5.2), "120e1a", 1, (b,)); q.line((-4, -4), (-2, -2), b, 1, (b,))
def hd_orc(q, p, c):
    s = c["skin"]; q.limb((-1, 4), (-1, 9), 3.4, 4, s, bias=-.2); q.ball(1, .8, 7.2, 7.2, s, bias=.12); q.ball(3.4, 4.6, 5, 3.8, s, bias=.05); q.poly([(-4, 0), (-10, -3), (-5, 3.6)], s, 3)
    q.poly([(6.6, 1), (9, 3), (6.4, 3.8)], s, 3, ao=0); q.line((2.4, .2), (7, 1), "1a120e", 1); q.dot(4.8, 1.8, "ffd24a", 4); q.dot(5.6, 1.8, "120c08", 0); q.line((3, 6), (7.6, 5.8), s, 0, (s,))
    q.poly([(4, 6), (4.6, 3.2), (5.8, 6)], "f2ead2", 4); q.poly([(6.6, 6), (7.4, 3.8), (8, 5.8)], "f2ead2", 4)
    h = c["hair"]; q.ball(-1.4, -4, 6.4, 4, h, top=-1.6); q.limb((-3, -6), (-9 + math.sin(p.get("wave", 0)), -9), 2.6, 1.6, h); q.limb((-9, -9), (-13, -3), 1.6, .6, h, ao=0)
    if c.get("leafs"):
        for (x, y) in ((-6, -7), (-2, -9.4), (3, -8), (6, -4.6)): q.ball(x, y, 3, 1.7, "5ac05a", -.6 + x * .1, bias=.2)
def hd_goblin(q, p, c):
    s = c["skin"]; q.limb((-1, 4), (-1, 8), 2.2, 2.4, s, bias=-.2); q.poly([(-2, -1), (-15, -5), (-11, 0), (-3, 4)], s, np.where(Y < q.o[1] - .6, 3, 2)); q.line((-4, .6), (-11, -2.6), "e08a8a", 2, (s,))
    q.ball(.8, .6, 6.6, 6.6, s, bias=.14); q.poly([(5, 1), (12, 4.2), (10, 5.6), (5, 4.6)], s, 3); q.dot(11, 4.6, s, 5); q.line((2, -.2), (6, .6), s, 0, (s,)); q.dot(4, 1.8, "ffd24a", 4); q.dot(5, 1.8, "ff7a2a", 3); q.line((2.4, 6), (6, 5.6), "1a120e", 1); q.dot(5.4, 5, "f2ead2", 5)
    if c.get("feathers"):
        for i, m in enumerate(("e04a3a", "4a90e0", "f0c040", "e04a3a", "4a90e0")): q.limb((-4 + i * 2, -5), (-9 + i * 4 + math.sin(p.get("wave", 0)) * .5, -15 + abs(i - 2) * 1.6), 1.7, .9, m, bias=.15)
    q.limb((-6, -3.4), (6.4, -3), 1.3, 1.3, c.get("band", "leather"), bias=.15); q.poly([(1.8, -7), (5, -7), (5, -2), (1.8, -2)], "e6dfc8", 3); q.dot(2.8, -4.6, "120e1a", 0); q.dot(4.2, -4.6, "120e1a", 0)
def hd_imp(q, p, c):
    s = c["skin"]; q.limb((-1, 4), (-1, 8), 2, 2.4, s, bias=-.2)
    for (x, k) in ((3, .4), (-3, 1)): q.limb((x, -4), (x - 1 - k, -10), 2, 1.5, "2a2230", bias=.2); q.limb((x - 1 - k, -10), (x + 2.6, -15), 1.5, .5, "2a2230", bias=.3)
    q.poly([(-3, 0), (-12, -4), (-4, 4)], s, 2); q.ball(1, .8, 6.6, 6.6, s, bias=.15); q.poly([(6, 1.6), (9, 3.6), (6, 4)], s, 3, ao=0); q.line((2.6, 0), (6.6, 1.2), s, 0, (s,)); q.dot(4.4, 1.9, "ffe24a", 5); q.dot(5.4, 1.9, "ffe24a", 4); q.line((3, 5.6), (7, 4.8), "2a0a10", 1); q.dot(5, 5.8, "ffffff", 5); q.limb((3.6, 7), (4.6, 9.6), 1.2, .5, "2a2230")
def hd_mushroom(q, p, c):
    face(q); q.ball(-2.6, 1.6, 3.2, 4.6, "8a5a34"); m = c["hat"]; q.poly([(-11, -1), (11, -1), (6.4, 1.4), (-6, 1.8)], "f0e2c8", np.where(np.floor(X / 2) % 2 == 0, 3, 2)); q.ball(0, -1, 13, 12, m, top=-.6, bias=.05)
    for (x, y, r) in ((-7, -5, 2.4), (-.6, -9, 2.9), (6.6, -5, 2.2), (1.6, -3, 1.3), (-3, -2.6, 1.2)): q.ball(x, y, r * 1.1, r * .85, "f6ecd8", bias=.2, spec=False)
def hd_plague(q, p, c):
    b = "d8c8a4"; q.limb((-1, 5), (-1, 9), 3, 3.4, c["coat"]); q.ball(.6, .6, 6.8, 7, b, bias=.1); q.poly([(4.4, 1), (12, 3.4), (17, 7.6), (12, 6.6), (4.4, 6.4)], b, np.where(Y - q.o[1] < 3.2 + (X - q.o[0] - 5) * .33, 4, 2)); q.line((5, 4.6), (13, 6), b, 1, (b,))
    q.ball(3.6, .8, 2.8, 2.8, "3a3a44"); q.ball(3.6, .8, 1.9, 1.9, c["lens"], bias=.3); q.dot(3, .2, c["lens"], 5); q.line((-6, 1), (.8, .8), "leather", 1); h = c["hat"]
    q.poly([(-6, -3.6), (-5.4, -13), (5.4, -13), (6, -3.6)], h, dg(X - q.o[0], [-3.6, 1.6]) * -1 + 3); q.limb((-5, -13), (5, -13), 1, 1, h, bias=.2, ao=0); q.limb((-5.6, -5.4), (5.8, -5.2), 1.3, 1.3, c["lens"], bias=-.25); q.limb((-11.5, -2.8), (11.5, -2.4), 1.4, 1.2, h, bias=.15)
def hd_golem(q, p, c):
    if c.get("ice"): return hd_ice(q, p, c)
    s = c["skin"]; q.ball(0, 1, 7.4, 7, s); q.ball(-2, -4, 5, 4, s, bias=.1); q.ball(3.4, -2.6, 4.6, 3, s, .2); q.ball(3.6, 5, 4.4, 3.2, s, bias=-.05)
    q.line((-5, 0), (-2, 3), "ff8a2a", 3); q.line((-2, 3), (-3, 7), "ff8a2a", 4); q.line((-2, -7), (0, -3), "ff8a2a", 4); q.limb((3, 1.2), (6.6, 1.6), 1, .8, "ffb83a", bias=.5, ao=0); q.dot(5, 1.2, "ffe88a", 5); q.line((3.4, 5.6), (7, 5.2), "ff8a2a", 3)
def hd_ice(q, p, c):
    s = c["skin"]; q.ball(0, 1, 7.4, 7, s); q.ball(-2, -4, 5, 4, s, bias=.1); q.ball(3.6, 5, 4.4, 3.2, s, bias=-.05); [q.poly([(x - 2.4, -5), (x - 1.6 + x * .3, -13 + abs(x)), (x + 2.4, -4)], "c8f0ff", 3 + (x > -3)) for x in (-5, -1, 3)]; q.limb((2.6, 1.2), (6.8, 1.4), 1, .9, "f4ffff", bias=.6, ao=0); q.line((-5, 2), (-2, 5), "e8ffff", 4); q.line((3.4, 5.6), (7, 5.2), s, 0)
def hd_yeti(q, p, c):
    s = c["skin"]
    for (x, y) in ((-3.4, 0), (2.6, -2)): q.limb((x, -5), (x - 5 + y * .5, -9), 2, 1.5, "8a94b0"); q.limb((x - 5 + y * .5, -9), (x - 4, -15), 1.5, .5, "b8c4e0")
    q.ball(0, .6, 8, 8, s, bias=.12)
    for (x, y) in ((-7, 5), (-8, 0), (-5, 9), (-1, 10), (3, 9.6)): q.poly([(x - 1.6, y - 2), (x - 2.6, y + 3), (x + 2, y - 1)], s, 2)
    q.ball(3.4, 2.2, 4.6, 4.6, "8fb4dc", bias=.25, spec=False); q.line((1.4, .2), (7, .6), s, 1); q.dot(3.6, 2, "14203a", 0); q.dot(6, 2, "14203a", 0); q.dot(3.6, 1.2, "eaffff", 5); q.line((3.4, 5), (7, 5), "14203a", 1); q.dot(4, 5.8, "ffffff", 5); q.dot(6, 5.8, "ffffff", 5)
def hd_cat(q, p, c):
    s = c["skin"]
    for x in (-3.6, 2.4): q.poly([(x - 3, -4), (x - 2, -13), (x + 3, -5)], s, 3); q.poly([(x - 1.4, -5), (x - 1.2, -10.4), (x + 1.4, -5.4)], "e89ab8", 3)
    q.limb((-1, 5), (-1, 8.6), 2.4, 2.6, s, bias=-.2); q.ball(.4, .6, 7.4, 6.8, s, bias=.1); q.ball(5, 3.6, 3.4, 2.7, s, bias=.3); q.dot(7.6, 2.4, "e86a9a", 3); q.dot(6.8, 2.4, "e86a9a", 3)
    for (x, y) in ((-3, -5), (-1, -5.6), (-6, 1), (-5.4, 3)): q.line((x, y), (x + .6, y + 2.6), s, 1, (s,))
    q.poly([(2, -.6), (6, .4), (5, 2.4), (2.4, 1.8)], "3ae0f0", 4); q.line((4, 0), (4, 1.8), "0a1430", 0); q.line((1.6, -1), (6, .2), s, 0, (s,)); q.line((6, 4.6), (11, 4), "e8e0f4", 4); q.line((6, 5.6), (10.4, 6.6), "e8e0f4", 4)
HEAD = dict(paladin=hd_paladin, wizard=hd_wizard, hood=hd_hood, hair=hd_hair, turban=hd_turban, mummy=hd_mummy, skull=hd_skull, orc=hd_orc, goblin=hd_goblin, imp=hd_imp, mushroom=hd_mushroom, plague=hd_plague, golem=hd_golem, yeti=hd_yeti, cat=hd_cat)
# ================= 손에 든 것 =================
def wp_sword(q, c, p):
    m = c.get("blade", "steel"); q.poly([(3, -1.8), (20, -1.6), (24, 0), (3, 0)], m, 4); q.poly([(3, 0), (24, 0), (20, 1.6), (3, 1.8)], m, 2, ao=0); q.line((5, -1.2), (19, -1.2), m, 5, (m,)); q.line((5, .1), (15, .1), m, 1, (m,))
    q.limb((-3.6, 0), (2, 0), 1, 1, "leather"); q.ball(-4.6, 0, 1.7, 1.7, "gold"); q.limb((2.8, -4.2), (2.4, 0), 1, 1.3, "gold", spec=True); q.limb((2.4, 0), (2.8, 4.2), 1.3, 1, "gold", spec=True); q.dot(17, -1.4, m, 5, 1); q.dot(20, -1, "ffffff", 5, 1); q.dot(2.6, 0, "gem", 3)
def wp_staff(q, c, p):
    k = c["tip"]; m = c.get("tipc", "gem"); wd = c.get("wood", "7a4a2c"); q.limb((-17, 0), (13, 0), 1.05, 1.15, wd); 
    for x in (-3, 9): q.limb((x, -.9), (x, .9), 1, 1, "gold")
    t = 16; g = p.get("cast", 0)
    if k == "orb": q.limb((12, -3), (17, -4), 1.1, .6, "gold"); q.limb((12, 3), (17, 4), 1.1, .6, "gold"); q.ball(t, 0, 3.4, 3.4, m, bias=.15)
    if k == "flame":
        for (a, r, b) in ((-1.8, 3.2, "e0482a"), (1.4, 2.8, "f08a2e"), (0, 2.4, "ffd84a")): q.limb((14.6, a * .5), (20.6 - abs(a), a * .9), r, .4, b, ao=0, bias=.3)
        q.limb((12.6, -2), (12.6, 2), 1.2, 1.2, "gold")
    if k == "ice":
        for (a, l) in ((-.7, 6), (.7, 6), (0, 10)): q.poly([(12.6, a * 3 - 1.6), (13 + l, a * 6), (12.6, a * 3 + 1.6)], m, 4 if a <= 0 else 2)
    if k == "star":
        P = [((3.0 if i % 2 else 5.6) * math.cos(i * math.pi / 5), (2.6 if i % 2 else 5.6) * math.sin(i * math.pi / 5)) for i in range(10)]; q.poly([(t + x, y) for x, y in P], m, np.where(X < q.P(t, 0)[0] + .5, 4, 3)); q.dot(t, 0, m, 5)
    if k == "flower":
        for a in range(6): q.ball(t + 3 * math.cos(a * 1.05), 3 * math.sin(a * 1.05), 2.3, 2, m, ao=int(a == 0), bias=.15)
        q.ball(t, 0, 1.7, 1.7, "gold", bias=.3); q.ball(8, 2.6, 3, 1.4, "5ac05a", .5)
    if k == "crystal": q.poly([(12.6, -3), (17, -3.4), (22, 0), (15, 0)], m, 4); q.poly([(12.6, 3), (17, 3.4), (22, 0), (15, 0)], m, 2, ao=0); q.line((13, 0), (21, 0), m, 5)
    if k == "skull": q.ball(t, 0, 3.8, 3.6, "e6dfc8"); q.dot(t - .5, -1, "120e1a", 0); q.dot(t - .5, 1.4, "120e1a", 0); q.limb((t + 3, -2), (t + 7, -4), 1.2, .5, m, bias=.3); q.limb((t + 3, 2), (t + 7, 3), 1.2, .5, m, bias=.3)
    if k == "lantern": q.limb((13, 0), (15, 4), .8, .8, "gold"); o = q.P(15, 6); q.f.ball((o[0], o[1] + 3), 3.2, 3.8, m, bias=.3); q.f.limb((o[0] - 2, o[1] - .4), (o[0] + 2, o[1] - .4), 1, 1, "gold"); q.f.limb((o[0] - 2, o[1] + 6.4), (o[0] + 2, o[1] + 6.4), 1, 1, "gold")
    if k == "whirl":
        for i, r in enumerate((2, 3, 4)): q.limb((13 + i * 2.6, -r), (13 + i * 2.6, r), 1.2, 1.2, m, bias=.1 * i)
    if k == "scythe":
        g_ = 1 if c.get("atk") == "cast" or "ft" not in p and p.get("cast") is None or p.get("ft") is not None else -1      # 들고 있을 땐 날이 앞쪽으로 (얼굴을 안 가리게)
        q.poly([(12, -1.5 * -g_), (15, 9 * g_), (12, 17 * g_), (6, 22 * g_), (9.6, 15 * g_), (9.6, 8 * g_), (9, -1.6 * g_)], m, np.where((X - q.P(11.6, 10 * g_)[0]) * q.c + (Y - q.P(11.6, 10 * g_)[1]) * q.s > 0, 4, 2)); q.limb((9, 0), (13, 0), 2, 2, "3a3450")
    if k == "shovel": q.poly([(12, -3.4), (18, -3.4), (22, 0), (18, 3.4), (12, 3.4)], "steel", np.where(Y < q.P(16, 0)[1], 4, 2)); q.limb((-17, -2), (-17, 2), 1, 1, wd)
    if k == "spear": q.poly([(12, -2.8), (16, -3), (27, 0), (12, 0)], m, 4); q.poly([(12, 2.8), (16, 3), (27, 0), (12, 0)], m, 2, ao=0); q.line((14, -.6), (25, -.4), m, 5, (m,)); q.limb((11.6, -3), (11.6, 3), 1.3, 1.3, "gold", spec=True)
    if k == "axe": q.poly([(9, -1), (7, -8), (12, -10.4), (17, -8), (15, -1)], "steel", np.where(Y < q.P(12, -7)[1], 4, 3)); q.line((8, -8.4), (16, -8.4), "steel", 5, ("steel",)); q.poly([(10, 1), (9, 5), (15, 5), (14, 1)], "steel", 2)
    if g and k not in ("scythe", "shovel", "axe", "spear"): q.f.glow.append(q.P(17, 0) + (g, m))
def wp_dagger(q, c, p): m = c.get("blade", "steel"); q.poly([(2, -1.4), (10, -1), (13, 0), (2, 0)], m, 4); q.poly([(2, 1.4), (10, 1), (13, 0), (2, 0)], m, 2, ao=0); q.limb((1.8, -2.4), (1.8, 2.4), .9, .9, "gold")
def wp_star(q, c, p):
    P = [((2 if i % 2 else 7) * math.cos(i * math.pi / 4 + .3), (2 if i % 2 else 7) * math.sin(i * math.pi / 4 + .3)) for i in range(8)]; q.poly([(3 + x, y) for x, y in P], "steel", np.where(X + Y < sum(q.P(3, 0)), 4, 2)); q.ball(3, 0, 1.4, 1.4, c.get("tipc", "gem"))
def wp_bone(q, c, p):
    b = "eee6cc"; q.limb((-3, 0), (10, 0), 1.6, 1.6, b)
    for x in (-3.6, 10.6): q.ball(x, -1.6, 2.1, 2, b); q.ball(x, 1.6, 2.1, 2, b)
def wp_fan(q, c, p):
    for i in range(6): a = -1.0 + i * .4; q.limb((1, 0), (13 * math.cos(a), 13 * math.sin(a)), 1.4, 2.4, "f05a2a" if i % 2 else "ffb23a", bias=.15, ao=int(i == 0))
    q.ball(1, 0, 1.6, 1.6, "gold")
def wp_flask(q, c, p): m = c.get("tipc", "7ae04a"); o = q.o; f = q.f; f.ball((o[0] + 3.6, o[1] + 1), 4.4, 4.2, m, bias=.1); f.limb((o[0] + 3.4, o[1] - 3.4), (o[0] + 3.4, o[1] - 6), 1.4, 1.4, "b8dce8"); f.limb((o[0] + 2, o[1] - 6.6), (o[0] + 5, o[1] - 6.6), 1, 1, "leather"); f.dot(o[0] + 2, o[1] - .6, m, 5); f.dot(o[0] + 5.4, o[1] + 2, m, 5)
def wp_syringe(q, c, p): m = c.get("lens"); q.limb((-2, 0), (8, 0), 2.2, 2.2, "b8dce8", spec=True); q.limb((1, 0), (7, 0), 1.3, 1.3, m, bias=.3, ao=0); q.line((9, 0), (16, 0), "steel", 4); q.limb((-5, 0), (-2, 0), .8, .8, "steel"); q.limb((-5.4, -2), (-5.4, 2), .8, .8, "steel")
def wp_chain(q, c, p):
    sw = p.get("cast", 0); o = q.o; n = 9
    for i in range(n): t = i / (n - 1); x, y = (o[0] + t * 20, o[1] - math.sin(t * 3.1) * 5) if sw else (o[0] + math.sin(t * 5 + p.get("wave", 0) * .5) * 1.4 + t * 2, o[1] + t * 15); q.f.ball((x, y), 1.7, 1.2 if i % 2 else 1.8, "9a7ad8" if i % 2 else "steel", ao=int(i % 2)); 
    q.f.ball((x + 1, y + 1), 2.8, 2.8, "6a4ab0")
def wp_claw(q, c, p):
    for k in (-1.6, .2, 2): q.poly([(1, k - .8), (7.4, k * 1.3), (1, k + .8)], "f2f0ff", 4)
def wp_pouch(q, c, p): o = q.o; q.f.ball((o[0] + 2, o[1] + 4), 3.8, 4.2, "9a6a3a"); q.f.limb((o[0], o[1] + .6), (o[0] + 4, o[1] + .6), 1, 1, "gold"); [q.f.dot(o[0] + x, o[1] + y, "8ae06a", 4) for x, y in ((1, -3), (4, -5), (6, -2))]
WP = dict(sword=wp_sword, staff=wp_staff, dagger=wp_dagger, star=wp_star, bone=wp_bone, fan=wp_fan, flask=wp_flask, syringe=wp_syringe, chain=wp_chain, pouch=wp_pouch, claw=wp_claw)
# ================= 사람 몸 조립 =================
def human(c, p):
    f = Fig(); hx, hy = p["hip"]; ln = p.get("lean", 0); ch = (hx + math.sin(ln) * 12, hy - math.cos(ln) * 12); k = c.get("w", 1); A = c["arm"]; G = c["glove"]; F = c.get("fore", A); T = c["torso"]
    if c.get("wings"): wings(f, (ch[0] - 3, ch[1]), *c["wings"], p)
    if c.get("tails"):
        n = c["tails"]
        for i in range(n):
            a = 2.5 + i * (1.6 / max(1, n - 1)) if n > 1 else 3.4; w = math.sin(p.get("wave", 0) + i * .6) * 1.6; e1 = (hx - 4 + math.cos(a) * 11, hy - 1 + math.sin(a) * 9 + w); e2 = (hx - 4 + math.cos(a + .25) * 20, hy - 3 + math.sin(a + .25) * 19 + w)
            f.limb((hx - 3, hy - 2), e1, 1.6, c.get("tailw", 3.2), c["tail"]); f.limb(e1, e2, c.get("tailw", 3.2), 1, c["tail"], bias=.1, ao=0); f.ball(e2, 1.8, 1.8, c.get("tailtip", c["tail"]), ao=0)
    if c.get("scarfback"): sw_ = math.sin(p.get("wave", 0)) * 2; f.limb((ch[0] - 3, ch[1] - 6), (ch[0] - 12, ch[1] - 5 + sw_), 2, 1.6, c["scarfback"]); f.limb((ch[0] - 12, ch[1] - 5 + sw_), (ch[0] - 21, ch[1] - 2 - sw_), 1.6, .7, c["scarfback"], bias=.12, ao=0)
    if c.get("fuzz"): f.fur = (T, F)
    if c.get("cape"): cape(f, (ch[0] - 2.6, ch[1] - 3.6), p, c["cape"], c.get("capehem", "gold"), c.get("capel", 31))
    bs = (ch[0] + 4.2 * k, ch[1] - 2); bh = p["bh"]; be = ik(bs, bh, 6.4, 6.2, 1); aw = c.get("armw", 1)
    f.limb(bs, be, 2.4 * aw, 2.1 * aw, A, bias=-.3); f.limb(be, bh, 2.2 * aw, 1.9 * aw, F, bias=-.35); f.ball(bh, 2.1 * aw, 2.1 * aw, G, bias=-.3)
    leg(f, (hx + 2 * k, hy), p["bf"], c, True, p.get("bt", 0)); leg(f, (hx - 1.6 * k, hy), p["ff"], c, False, p.get("ft", 0)); B = Loc(f, (hx, hy), ln * .5)
    if c.get("robe"): skirt(f, hx, hy, p, c["robe"], c.get("robetrim", "gold"), c.get("robel", 17), c.get("robew", 1), c.get("front"), c.get("tat"))
    elif c.get("plate"):
        B.poly([(-6, -4), (6, -4), (7, 3.4), (3.4, 4.8), (-3, 4.8), (-7, 3)], T, dg(X - hx, [-3.5, 1, 4.6]) * -1 + 4); f.poly([B.P(.6, -3), B.P(4.6, -3), B.P(5.4, 7), B.P(3, 9), B.P(1, 7)], c.get("tab", "cape"), np.where(X - hx < 2.6, 3, 2)); B.line((1.6, 7), (4.6, 7), "gold", 4, (c.get("tab", "cape"),)); B.line((-3, -2), (-3.6, 4), T, 1, (T,)); B.line((-6.4, 1.8), (-3.4, 3), T, 5, (T,)); B.line((-6, -.6), (-3.2, 0), T, 1, (T,)); B.line((-6, 0), (-3.2, .6), T, 4.5, (T,)); B.line((2.6, 0), (2.6, 5), "gold", 3, (c.get("tab", "cape"),)); B.line((1.6, 2.4), (3.8, 2.4), "gold", 3, (c.get("tab", "cape"),))
    elif c.get("kilt"): B.poly([(-5.8, -4), (5.8, -4), (7, 4), (4, 6), (1, 4.6), (-2, 6), (-6.6, 4)], c["kilt"], dg(np.sin(X * 1.3) - (X - hx) * .14, [-.6, .2, .9]) + 1)
    f.ball((hx + math.sin(ln) * 5, hy - 5.4), 5.6 * k, 5, T, ln, bias=-.12, spec=False); f.ball((ch[0] + .8, ch[1] + 1.4), 7.2 * k, 6.6, T, ln, bias=.12, spec=bool(c.get("plate"))); Q = Loc(f, ch, ln)
    if c.get("plate"):
        Q.line((4.8, -3), (4.8, 6), T, 4, (T,)); Q.line((5.8, -2), (5.8, 5), T, 1, (T,)); Q.line((-5, 5.6), (6, 6), T, 1, (T,)); Q.dot(2, 0, "gem", 3); Q.dot(2, 1, "gem", 2); [Q.dot(x, y, T, 5, 1) for x, y in ((.6, .4), (3.8, .4), (2.2, -1.6), (2.2, 2.6))]; Q.line((-3.4, -4), (1, -2.4), T, 1, (T,)); Q.line((-3.4, -3.4), (1, -1.8), T, 4.5, (T,)); Q.line((-2, 3), (.6, 4.6), T, 1, (T,)); Q.line((3.4, 3.6), (1.4, 4.8), T, 4.5, (T,)); Q.line((-5, 6.4), (6, 6.8), T, 4.5, (T,))
    if c.get("ribs"):
        for y in (-2, 1, 4): Q.limb((-3, y), (6, y + .6), 1, .9, "e6dfc8", bias=.1)
        Q.limb((2.4, -4), (1.6, 8), .8, .8, "e6dfc8")
    if c.get("wrapt"):
        for y in range(-4, 10, 3): Q.line((-6, y + 1.4), (7, y - .6), T, 1, (T,))
    if c.get("crack"):
        for a, b in (((-3, -3), (0, 1)), ((0, 1), (-2, 6)), ((0, 1), (4, 3)), ((4, 3), (5, 7))): Q.line(a, b, c["crack"], 4)
        Q.ball(2, 0, 1.8, 1.8, c["crack"], bias=.6, ao=0)
    if c.get("belly"): Q.ball(3.4, 4, 4.4, 6, c["belly"], bias=.2, spec=False)
    if c.get("lapel"): Q.poly([(0, -5), (6, -5), (4.4, 8), (1.6, 8)], c["lapel"], np.where(X < ch[0] + 3, 4, 3)); Q.line((3, -4), (3, 7), c["lapel"], 1, (c["lapel"],))
    if c.get("strap"): Q.limb((-5, -4), (5.6, 6), 1.1, 1.1, c["strap"], bias=.1); Q.dot(.6, 1, "gold", 4)
    if c.get("belt"): B.limb((-5.6 * k, -3.4), (5.8 * k, -3.4), 1.3, 1.3, c["belt"]); B.poly([(1.4, -5), (4.4, -5), (4.4, -2), (1.4, -2)], "gold", 4); B.dot(2.6, -3.6, "gold", 1); c.get("pouch") and (B.ball(-3.4, -.4, 2.3, 2.5, c["pouch"], bias=.05), B.line((-5.2, -1.2), (-1.6, -1), c["pouch"], 1), B.dot(-3.6, -.6, "gold", 4, 1))
    q = Loc(f, (ch[0] + 1.4, ch[1] - 12.4 + c.get("heady", 0)), p.get("tilt", 0)); HEAD[c["head"]](q, p, c)
    if c.get("crown") is not None: crown(q, c["crown"], c.get("crownm", "gold"), w=c.get("crownw", 6))
    if c.get("halo"): halo(q, c["halo"])
    if c.get("collar"): Q.limb((-4, -4.6), (5.4, -4.2), 1.6, 1.6, c["collar"], bias=.1)
    if c.get("fur"): [Q.ball(x, -4 + abs(x) * .12, 2.4, 2.1, c["fur"], ao=1, bias=.15) for x in (-5, -2, 1, 4)]
    fs = (ch[0] - 3.8 * k, ch[1] - 1.2); fh = p["fh"]; fe = ik(fs, fh, 7, 6.8, 1); w = Loc(f, fh, p["sw"]); fr = p.get("swfront")
    f.limb(fs, fe, 2.7 * aw, 2.3 * aw, A)
    if c.get("wp") and not fr: WP[c["wp"]](w, c, p)
    if c.get("sleeve"): f.limb(fe, (fe[0] + (fh[0] - fe[0]) * .75, fe[1] + (fh[1] - fe[1]) * .75), 2.6, 3.8, F, bias=.05); f.limb((fe[0] + (fh[0] - fe[0]) * .72, fe[1] + (fh[1] - fe[1]) * .72 - 2.6), (fe[0] + (fh[0] - fe[0]) * .72, fe[1] + (fh[1] - fe[1]) * .72 + 2.8), 1, 1, c.get("robetrim") or "gold")
    else: f.limb(fe, fh, 2.6 * aw, 2.1 * aw, F, bias=-.05)
    if c.get("knee"): f.ball(fe, 2.4, 2.4, c["knee"])
    if c.get("wp") and fr: WP[c["wp"]](w, c, p)
    f.ball(fh, 2.4 * aw, 2.3 * aw, G, bias=.08); pa = c.get("pad")
    if pa: f.ball((fs[0] - .3, fs[1] + 1.8), 4.8, 4, pa, .25, bias=-.18, spec=False); f.ball((fs[0] - .2, fs[1] + .4), 5.0, 4.2, pa, .2, bias=-.05, spec=False); f.ball((fs[0] - .1, fs[1] - 1), 5.2, 4.0, pa, .2); e_ = Loc(f, fs, .3); e_.line((-4.6, 1.2), (4, 1), pa, 5, (pa,)); e_.line((-4.4, 3), (3.8, 2.8), pa, 4.5, (pa,)); e_.ball(-.2, -1.4, 1.5, 1.5, "gem", bias=.1); [e_.dot(x, y, pa, l, 1) for x, y, l in ((-2.6, -1.4, 1), (2, -1.2, 1), (-.2, -3.6, 5), (-3.4, .2, 5), (2.8, .2, 5))]
    elif c.get("mantle"): f.poly([Q.P(-7, -5), Q.P(5.6, -5), Q.P(7.4, 1), Q.P(3, 3.4), Q.P(-3.6, 4.6), Q.P(-9, 2)], c["mantle"], dg(X - ch[0], [-6, -1, 4]) * -1 + 4); Q.line((-8.4, 2), (-3.6, 4), "gold", 4); Q.line((-3.6, 4), (3, 2.8), "gold", 3); Q.line((3, 2.8), (6.8, .8), "gold", 2); Q.ball(4.4, -3.6, 1.7, 1.7, "gem", bias=.2)
    if c.get("orb") and p.get("cast") is not None: f.ball((fh[0] + 3, fh[1] - 2), 3.6, 3.6, c["orb"], bias=.35)
    if c.get("fire"): [f.limb((q.P(x_, -6)), q.P(x_ + math.sin(p.get("wave", 0) + x_) - 1, -6 - h_), r_, .5, m_, bias=.3, ao=0) for x_, h_, r_, m_ in ((-4, 8, 3, "d8402a"), (3, 7, 2.6, "d8402a"), (-1, 11, 3.2, "f08a2e"), (0, 6, 2.2, "ffd84a"))]
    if c.get("spike"): f.poly([(fs[0] - 3, fs[1] - 3), (fs[0] - 6, fs[1] - 10), (fs[0] + 1, fs[1] - 4)], c["spike"], 4)
    return f
# ================= 사람이 아닌 영웅 =================
def fox(c, p):
    f = Fig(); hx, hy = p["hip"]; hy += 4; s = c["skin"]; w = p.get("wave", 0); by = FY - 17 + (hy - FY + 16.6) * .5 + p.get("lean", 0) * -6
    prev = (hx - 9, by - 1)
    for i, (x, y, r) in enumerate([(-15, -5, 3), (-20, -12, 4), (-19, -21, 3.6)]): e = (hx + x, by + y + math.sin(w - i) * 1.2); f.limb(prev, e, [1.8, 3, 4][i], r, s, ao=int(i == 0)); prev = e
    for (a, b, r) in zip((0, .6, 1), c.get("flame", ("e0482a", "ff9a2e", "ffe06a")), (4, 3, 2)): f.limb((prev[0], prev[1] + 1), (prev[0] + 1 + math.sin(w * 2) * .8, prev[1] - 8 + a * 4), r, .4, b, bias=.3, ao=0)
    ff, bf = p["ff"], p["bf"]; g = lambda q, d: ((q[0] - CX) * .7 + hx + d, q[1])
    for (sx, q, d, bk) in ((-6, bf, -7, 1), (8, ff, 8, 1), (-9, ff, -10, 0), (5, bf, 5, 0)):
        t = g(q, d); kn = ik((hx + sx, by + 2), (t[0], t[1] - 1), 7.4, 7.4, 1 if sx < 0 else -1); f.limb((hx + sx, by + 2), kn, 3.4, 2.1, s, bias=-.35 * bk); f.limb(kn, (t[0], t[1] - 1.6), 2.0, 1.7, "3a2230", bias=-.2 * bk); f.limb((t[0] - .6, t[1] - 1), (t[0] + 2, t[1] - .9), 1.2, 1, "3a2230")
    f.limb((hx - 7, by), (hx + 6, by - 1), 6.2, 6.4, s, bias=.05); f.ball((hx + 8, by + 1.6), 4.6, 6, "fbeedd", .3, bias=.1, spec=False); q = Loc(f, (hx + 12, by - 11), p.get("tilt", 0) - .05); q.limb((-4, 9), (0, 2), 5, 4.6, s)
    for x in (-3, 2.6): q.poly([(x - 3, -4), (x - 3, -14), (x + 2.6, -5)], s, 3); q.poly([(x - 1.8, -5), (x - 2, -11), (x + .8, -5.4)], "3a2230", 2)
    q.ball(0, 0, 7.2, 6.6, s, bias=.1); q.poly([(4, -1.6), (13, 2.4), (12, 5), (3, 5.8)], s, 3); q.poly([(1, 3.6), (12.6, 4), (10, 6.4), (2, 7)], "fbeedd", 4); q.ball(12.6, 2.8, 1.4, 1.2, "1a1018"); q.line((3, -1), (6, 0), "1a1018", 0); q.dot(4.4, .2, "ffd24a", 5); q.dot(5.4, .4, "1a1018", 0); q.poly([(-6, 1), (-9, 6), (-2, 6)], "fbeedd", 3)
    if p.get("cast"): f.glow.append(q.P(17, 4) + (p["cast"], "ff8a2e"))
    return f
def penguin(c, p):
    f = Fig(); hx, hy = p["hip"]; hy = FY - 17 + (hy - FY + 20.6); ln = p.get("lean", 0); n = c.get("skin", "26324e"); ch = (hx + math.sin(ln) * 10, hy - 10); Q = Loc(f, ch, ln)
    if c.get("cape"): cape(f, (ch[0] - 4, ch[1] - 4), p, c["cape"], "gold", 26, 1.1)
    for q, b in ((p["bf"], -.3), (p["ff"], 0)): f.limb((hx + (q[0] - CX) * .3, hy + 8), (q[0], q[1] - 2), 2.4, 1.8, "f0962e", bias=b); f.poly([(q[0] - 3, q[1] - 2.6), (q[0] + 2, q[1] - 2.8), (q[0] + 6.4, q[1]), (q[0] - 3.4, q[1])], "f0962e", 3 + int(b < 0) * -1)
    f.limb((ch[0] + 7, ch[1]), p["bh"], 2.8, 1.8, n, bias=-.3); f.ball((hx + math.sin(ln) * 3, hy - 2), 11, 13, n, ln * .5); f.ball((hx + 4.4 + math.sin(ln) * 3, hy - 1), 7, 10.6, "f2f4f8", ln * .5, bias=.12, spec=False)
    f.poly([Q.P(-9, 6), Q.P(10, 7), Q.P(10, 10), Q.P(-9, 9)], "leather", 3); f.poly([Q.P(4, 5.6), Q.P(8, 5.8), Q.P(8, 10.4), Q.P(4, 10.2)], "gold", 4)
    q = Loc(f, (ch[0] + 2, ch[1] - 12), p.get("tilt", 0)); q.ball(0, 1, 8.4, 8, n); q.ball(3.6, 2.4, 5, 5.2, "f2f4f8", bias=.2, spec=False); q.poly([(6, 1), (15, 3.6), (14, 5), (6, 6)], "f0962e", np.where(Y < q.P(8, 3.6)[1], 4, 2)); q.line((1.6, -1.2), (6, -.2), n, 0); q.dot(4.4, .8, n, 0); q.dot(4.4, 1.6, n, 0); q.dot(3.6, .6, "ffffff", 5)
    for (x, b) in ((4, -.2), (-6, .1)): q.limb((x, -4), (x - 5, -8), 2.4, 1.9, "e8dcc0", bias=b); q.limb((x - 5, -8), (x - 4, -15), 1.9, .5, "e8dcc0", bias=b)
    g = c.get("helm", "steel"); q.ball(-.4, -2, 8.8, 7.4, g, top=-1); q.limb((-8.6, -1.4), (8, -1), 1.3, 1.3, "gold", bias=.2); q.limb((0, -9), (1, -2), 1, 1, "gold", bias=.3); q.dot(1, -1.4, "gem", 3)
    if c.get("crown") is not None: crown(q, -9, w=5)
    fs = (ch[0] - 4, ch[1] + 1); fh = p["fh"]; w = Loc(f, fh, p["sw"]); WP["staff"](w, dict(tip="axe"), p); f.limb(fs, fh, 3.6, 2.2, n, bias=.12); f.ball((fs[0], fs[1] - 1.4), 5, 4, g, .2); return f
def robot(c, p):
    f = Fig(); hx = p["hip"][0]; b = (p["hip"][1] - (FY - 20.6)) * .5; s = c["skin"]; ln = p.get("lean", 0); r = p.get("roll", 0)
    f.limb((hx - 10, FY - 5), (hx + 11, FY - 5), 5.2, 5.2, "34343e")
    for x in range(-14, 17, 3): f.dot(hx + x + (r % 3), FY - 10, "34343e", 5); f.dot(hx + x - (r % 3), FY - .8, "34343e", 5)
    for x in (-10, -3, 4, 11): f.ball((hx + x, FY - 5), 3, 3, "steel"); f.dot(hx + x + math.cos(r) * 1.4, FY - 5 + math.sin(r) * 1.4, "34343e", 0)
    O = Loc(f, (hx, FY - 11 + b), ln * .5); O.poly([(-3, -4), (4, -4), (5, 1), (-4, 1)], "34343e", 2)
    def arm(sx, h, bi):
        a = O.P(sx, -15); e = ik(a, h, 7, 7, 1); f.limb(a, e, 1.7, 1.7, "34343e", bias=bi + .15); f.limb(e, h, 1.7, 1.7, "34343e", bias=bi + .15); f.ball(e, 2.2, 2.2, "steel", bias=bi)
        for k in (-1, 1): f.limb(h, (h[0] + 3, h[1] + k * 3), 1.8, 1.6, "d83a3a", bias=bi); f.limb((h[0] + 3, h[1] + k * 3), (h[0] + 6.6, h[1] + k * 2.6), 1.6, 1.2, "d83a3a", bias=bi); f.limb((h[0] + 6.4, h[1] + k * 2.6), (h[0] + 7.6, h[1] + k * 2.6), 1.3, 1.3, "steel", bias=.3)
    arm(8, p["bh"], -.3); O.poly([(-9, -19), (9, -19), (10, -4), (-10, -4)], s, dg(X - hx, [-7, 3.5, 7.5]) * -1 + 4); O.line((-9, -18), (9, -18), s, 5, (s,)); O.line((-9, -5), (9, -5), s, 1, (s,)); O.poly([(-1, -16), (8, -16), (8, -7), (-1, -7)], "23232c", 1)
    O.poly([(4.6, -15.4), (.6, -11), (3.4, -11), (2, -7.6), (7, -12.4), (4, -12.4)], "ffd24a", 4); [O.dot(x, y, s, 0) for x, y in ((-7.4, -16.6), (-7.4, -6.6), (-4, -16.6), (-4, -6.6))]; O.line((-8, -12), (-3, -12), s, 1, (s,)); O.line((-8, -10), (-3, -10), s, 1, (s,))
    q = Loc(f, O.P(1, -29), p.get("tilt", 0) + ln * .3); q.limb((-2, -9), (-3, -14), .8, .8, "34343e"); q.ball(-3, -15.4, 2.2, 2.2, "ff5a4a", bias=.2); q.limb((-1, 8), (-1, 11), 3, 3, "34343e")
    q.poly([(-9, -8), (7.6, -9), (10, -6), (10, 7), (7, 9), (-9, 8)], s, dg(X - q.o[0], [-7, -1.4, 7]) * -1 + 4); q.line((-8, -7.4), (7, -8), s, 5, (s,)); q.poly([(-.6, -5.6), (9.4, -5.6), (9.4, 5), (-.6, 5)], "0e1626", 1); q.poly([(2, -2.6), (4, -2.6), (4, 1), (2, 1)], c["lens"], 4); q.poly([(6.6, -2.6), (8.4, -2.6), (8.4, 1), (6.6, 1)], c["lens"], 4); q.line((.6, -4.6), (4.6, -3.6), "0e1626", 0); q.line((3, 3.2), (7.4, 3.2), c["lens"], 3); q.ball(-5, 0, 2.7, 2.7, "steel"); q.dot(-5, 0, "34343e", 0)
    arm(-7, p["fh"], 0); O.ball(-7, -15.4, 4, 3.6, s, bias=.05)
    if p.get("cast"): f.glow.append((p["fh"][0] + 9, p["fh"][1], p["cast"], "6ad8ff"))
    return f
# ================= 자세 =================
HOLD = dict(staff=(13, -7, -1.36), sword=(8.5, -5.6, -1.0), other=(8.5, -5, -.5))
def hold(c): x, y, a = HOLD.get(c.get("wp"), HOLD["other"]); return x + c.get("holdx", 0), y + c.get("holdx", 0) * .4, a + c.get("holdx", 0) * .06
def idle(i, c):
    t = i / 4 * 2 * math.pi; b = [0, .6, 1, .6][i]; h = (CX, FY - 20.6 + b + c.get("crouch", 0)); x, y, a = hold(c)
    return dict(hip=h, ff=(CX - 4, FY), bf=(CX + 5, FY), fh=(CX + x, h[1] + y), bh=(CX + 8, h[1] - 1.5), sw=a, wave=t, lift=.05, plume=t, lean=.03)
def walk(i, c):
    t = i / 8 * 2 * math.pi
    def foot(ph): s = math.sin(ph); k = math.cos(ph); return (CX + 1 + k * 7.6, FY - max(0, -s) * 5), (-.35 if k > .6 and s <= 0 else .5 if s < -.2 and k < 0 else 0)
    ff, ft = foot(t); bf, bt = foot(t + math.pi); h = (CX, FY - 19 - abs(math.sin(t)) * 1.6 + c.get("crouch", 0)); a = math.cos(t); x, y, r = hold(c); st = c.get("wp") == "staff"
    return dict(hip=h, ff=ff, ft=ft, bf=bf, bt=bt, fh=(CX + x - 1 - a * (1 if st else 2.4), h[1] + y), bh=(CX + 6 + a * 4, h[1] - 4.4), sw=r + .16 + a * (.05 if st else .1), wave=t, lift=.38, plume=t, lean=.13, sway=1, roll=i, stride=2 + abs(a) * 2)
ATK = dict(
 slash=[(1, -13, -2.0, -.10), (-7, -19, -2.75, -.22), (-8, -20, -2.9, -.25), (9, -17, -.75, .22), (13, -8, .28, .34), (11, -4, .62, .34), (9, -5, .2, .2), (6, -6, -.6, .08)],
 cast=[(8, -9, -1.7, -.04), (10, -13, -1.5, -.14), (10, -15, -1.55, -.16), (12, -13, -1.1, .14), (14, -11, -.75, .24), (14, -11, -.75, .24), (12, -9, -1.1, .14), (10, -8, -1.4, .04)],
 throw=[(3, -12, -1.4, -.08), (-6, -17, -2.3, -.2), (-7, -18, -2.5, -.22), (7, -18, -.9, .16), (14, -11, 0, .3), (13, -7, .4, .28), (10, -5, .2, .15), (8, -5, -.3, .05)],
 thrust=[(4, -9, -.3, -.06), (-3, -10, -.1, -.16), (-4, -10, -.08, -.18), (9, -10, -.03, .2), (15, -10, 0, .32), (14, -10, .02, .3), (10, -8, -.5, .14), (9, -7, -1.1, .05)])
def attack(i, c):
    k = c.get("atk", "slash"); dx, dy, sw, ln = ATK[k][i]; st = [0, 0, 0, 3, 5, 5, 3, 1][i] * (.6 if k == "cast" else 1); h = (CX - 1 + st * .6 - (2 if i in (1, 2) else 0), FY - 19.6 + [0, .4, .6, .6, 2, 2, 1.2, .4][i] * (.5 if k == "cast" else 1) + c.get("crouch", 0))
    return dict(hip=h, ff=(CX - 6, FY), bf=(CX + 6 + st, FY), fh=(h[0] + dx, h[1] + dy), bh=(h[0] + (10 if i < 3 else 4), h[1] - 7), sw=sw, wave=i * .8, lift=[.1, .1, .15, .55, .7, .5, .3, .15][i], plume=i * .9, lean=ln, swfront=k == "slash" and i in (4, 5), cast=[0, 2, 3, 4, 6, 5, 3, 0][i], stride=st * .7)
def slash(im, i):
    if i not in (4, 5): return im
    a = np.array(im); cx, cy = CX + 5, FY - 26; dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy); th = np.arctan2(dy, dx); a0, a1 = (-1.35, .55) if i == 4 else (-.5, .75)
    k = np.clip((th - a0) / (a1 - a0), 0, 1); wd = (6.5 if i == 4 else 3.4) * np.sin(k * math.pi * .5) ** 1.2; m = (th > a0) & (th < a1) & (r < 29) & (r > 29 - wd) & (a[..., 3] == 0)
    ed = m & (r > 27.7); a[m] = (247, 205, 105, 255); a[m & (r > 29 - wd * .55)] = (255, 240, 180, 255); a[ed] = (255, 255, 255, 255); return Image.fromarray(a)
# ================= 몬스터 =================
def gob(c, p):
    """고블린: 굽은 등, 큰 머리와 귀, 긴 팔, 못 박힌 몽둥이. 영웅보다 낮고 넓은 덩어리"""
    f = Fig(); hx = p["hip"][0] - 3; b = p["hip"][1] - (FY - 20.6); hy = FY - 13 + b * .6; ln = p.get("lean", 0); s = c["skin"]; ch = (hx + 6 + ln * 9, hy - 9 + max(0, ln) * 4)
    if c.get("cape"): cape(f, (ch[0] - 5, ch[1] - 5), p, c["cape"], "gold", 25, 1.15)
    def lg(q, sx, bk):
        t = (hx + sx + (q[0] - CX) * .8, q[1]); a = (t[0] - 1, t[1] - 3); kn = ik((hx + sx, hy), a, 6.4, 5.6, -1); f.limb((hx + sx, hy), kn, 4.2, 3.2, s, bias=-.34 * bk); f.limb(kn, a, 3, 2.1, s, bias=-.34 * bk)
        f.poly([(t[0] - 3.4, t[1] - 3.4), (t[0] + 2, t[1] - 3.6), (t[0] + 7, t[1] - .8), (t[0] + 7, t[1]), (t[0] - 3.6, t[1])], s, 3 - bk); f.dot(t[0] + 6.6, t[1] - .5, "e8dcc0", 4 - bk); f.dot(t[0] + 4.4, t[1] - .5, "e8dcc0", 3 - bk)
    bs = (ch[0] + 5, ch[1] + 1); bh = (p["bh"][0] + 4, p["bh"][1] + 11); be = ik(bs, bh, 7, 7, 1); f.limb(bs, be, 2.8, 2.4, s, bias=-.34); f.limb(be, bh, 2.6, 2.3, s, bias=-.34); f.ball(bh, 2.9, 2.7, s, bias=-.3)
    for k in (-1, 1): f.dot(bh[0] + 3, bh[1] + k * 1.4, "e8dcc0", 3)
    lg(p["bf"], 3, 1); lg(p["ff"], -2, 0)
    f.limb((hx, hy - 1), ch, 7.2, 8.4, s, bias=-.02); f.ball((hx + 5, hy - 3), 5.4, 6, "dcd690", .4, bias=.05, spec=False)
    f.poly([(hx - 7.4, hy - 3), (hx + 8, hy - 1), (hx + 8.6, hy + 5), (hx + 5, hy + 3), (hx + 2, hy + 7), (hx - 1.4, hy + 4), (hx - 5, hy + 7), (hx - 8, hy + 3)], "8a4a30", dg(np.sin(X * 1.2) - (X - hx) * .1, [-.6, .2, .9]) + 1); c.get("robe") and (skirt(f, hx + 1, hy - 1, p, c["robe"], "gold", FY - hy - 3, 1.0), f.ball((hx + 3, hy - 7), 8.4, 8, c["robe"], .3, spec=False)); f.limb((hx - 7, hy - 3), (hx + 7.6, hy - 1), 1.3, 1.3, "4a2e20"); f.ball((hx + 4, hy - 1.4), 2.3, 2.3, "e6dfc8", bias=.1); f.dot(hx + 3.4, hy - 1.6, "120e1a", 0); f.dot(hx + 5, hy - 1.6, "120e1a", 0)
    q = Loc(f, (ch[0] + 9, ch[1] - 6), p.get("tilt", 0) + ln * .2)
    q.poly([(0, -2), (4, -7), (10, -13), (8, -5)], s, 1); q.limb((-6, 4), (-1, 2), 5, 5, s, bias=-.25)
    q.ball(0, 0, 8.8, 7.8, s, bias=.1); q.ball(3.4, 4.2, 6.6, 4.2, s, bias=.04)
    q.poly([(-2, -4), (-11, -11), (-19, -12), (-15, -5), (-10, 0), (-3, 3)], s, np.where(Y - q.o[1] < (X - q.o[0]) * .42 - 2.4, 4, 2), clip=None); q.poly([(-4, -1.6), (-10, -6.6), (-15.6, -9.4), (-11, -3.4), (-5, .8)], "c86a6a", 2); q.dot(-13, -5, s, 0); q.ball(-13.4, -3.4, 1.4, 1.4, "gold")
    q.poly([(6, -1.4), (15, 3), (14, 5.4), (10, 4.6), (6, 4)], s, np.where(Y < q.P(9, 2.2)[1], 4, 3)); q.dot(13.6, 4.2, s, 1); q.dot(10, 3.4, s, 5)
    q.poly([(1.2, -3), (7.4, -1), (6.6, 1.8), (2, 1.2)], "1a120e", 0); q.line((2.6, -.6), (5.6, .4), "ffd24a", 5); q.line((3, .3), (5.4, .9), "ffd24a", 3); q.dot(5, .2, "b0201a", 2); q.limb((.2, -3.8), (7.6, -1.6), 1.1, .8, s, bias=.15); q.line((1, -2.6), (7.6, -.6), s, 0); q.line((9, 1.6), (12.6, 3.4), s, 5); q.line((-2, 1.4), (-.6, 4), s, 1)
    q.poly([(.4, 4.8), (9.4, 5.4), (7.6, 8), (2.4, 7.6)], "3a0c14", 1); [q.poly([(x, 5), (x + 1.8, 5), (x + .9, 7)], "f2ead2", 5) for x in (3, 6)]; q.poly([(1.4, 7.8), (2.6, 3.4), (4, 7.8)], "f2ead2", 4)
    for (x, y) in ((-3, -5), (-5, -3), (-1, -6)): q.dot(x, y, s, 1, 1); q.dot(x - .7, y - .7, s, 5, 1)
    fs = (ch[0] - 3, ch[1] + 1); fh = (p["fh"][0] + 2, p["fh"][1] + 8); fe = ik(fs, fh, 7.6, 7.4, 1); w = Loc(f, fh, p["sw"])
    if c.get("band"): q.limb((-6.6, -3.6), (5.4, -4.6), 1.3, 1.2, c["band"], bias=.15); q.limb((-6.6, -3.4), (-13 + math.sin(p["wave"]), 1), 1.4, .6, c["band"])
    if c.get("skullhat"): q.ball(.6, -5.6, 5.4, 4.2, "e6dfc8", bias=.1); q.ball(3.2, -4.6, 1.5, 1.5, "120e1a", bias=-.5); [q.limb((-2 - k_ * 2, -8), (-6 - k_ * 3, -14 + k_ * 3), 1.4, .7, m_, bias=.15) for k_, m_ in enumerate(("c8382c", "4a90e0"))]
    if c.get("crown"): crown(q, -8.4, w=5.4)
    if c.get("wpn"): WP[c["wpn"]](w, dict(c, wood="7a4a2c"), p)
    else:
        w.limb((-4, 0), (6, 0), 1.3, 1.7, "7a4a2c"); w.limb((6, 0), (15, 0), 2.4, 4.2, "7a4a2c", bias=.08); w.limb((8.4, -3), (8.4, 3), .9, .9, "steel")
        for (x, y) in ((11, -4.6), (15.4, -4.6), (19, -1), (18, 3.4), (12.6, 4.8)): w.poly([(x - 1.3, y * .7), (x + 1.3, y * .7), (x + (.6 if x > 17 else 0), y * 1.45)], "steel", 4)
    f.limb(fs, fe, 3.4, 2.7, s, bias=.05); f.limb(fe, fh, 2.9, 2.7, s, bias=.05); mid = ((fe[0] + fh[0]) / 2, (fe[1] + fh[1]) / 2); f.ball(mid, 3.1, 3, "leather"); [f.line((mid[0] - 2 + k_, mid[1] - 2.4), (mid[0] - 1 + k_, mid[1] + 2.4), "leather", 1, ("leather",)) for k_ in (0, 2)]; f.line((fs[0], fs[1] + 1), (fe[0] + 1, fe[1] - 1), s, 4.5, (s,)); f.ball(fh, 3.2, 3, s, bias=.12)
    if c.get("ghoul"): [f.dot(fs[0] - 5 + i_ * 2.4, fs[1] - 5 + i_ * .6, "e8dcc0", 4) for i_ in range(4)]; return f
    f.ball((fs[0] - .4, fs[1] - 1.4), 5.4, 4.4, "8a5a34", .2); [f.poly([(fs[0] + x - 1.6, fs[1] - 4), (fs[0] + x + 1.6, fs[1] - 4), (fs[0] + x - 1.4, fs[1] - 10 + abs(x))], "e8dcc0", 4) for x in (-3, 1.4)]
    return f
def slime(c, p):
    """슬라임: 말랑한 젤리. 통통 튀고, 속이 비쳐 보여요"""
    f = Fig(); w = p["wave"]; k = p.get("pounce", 0); run = p.get("run"); j = max(0, math.sin(w)) if run else 0; sq = (math.cos(w) * .16 if run else math.sin(w) * .07) + k * .18; rx, ry = 13.5 * (1 - sq), 13 * (1 + sq * 1.2); x, y = CX + k * 8, FY - j * 5; s = c["skin"]
    f.ball((x, y - ry * .62), rx, ry, s, clip=Y < y, bias=.04); f.limb((x - rx + 2.4, y - 1.8), (x + rx - 2.4, y - 1.8), 2, 2, s, bias=-.12, ao=0)
    e = ((X - x + 1) / (rx * .72)) ** 2 + ((Y - y + ry * .42) / (ry * .5)) ** 2 < 1; f.lv[e & f.a] = np.maximum(1, f.lv[e & f.a] - .8); f.ball((x - 3, y - ry * .5), 2, 1.6, s, bias=.5, ao=0); f.ball((x - 6, y - ry * .3), 1.1, 1, s, bias=.6, ao=0); f.ball((x - rx * .4, y - ry * 1.18), 3.4, 1.7, "ffffff", -.5, bias=.6, ao=0)
    ey = y - ry * .66; f.ball((x + rx * .28, ey), 1.7, 2.5, "14202a", bias=-.7, spec=False, ao=0); f.ball((x + rx * .68, ey), 1.5, 2.4, "14202a", bias=-.7, spec=False, ao=0); f.dot(x + rx * .28 - .8, ey - 1.6, "ffffff", 5, 1); f.dot(x + rx * .68 - .8, ey - 1.6, "ffffff", 5, 1); f.limb((x + rx * .4, ey + 4.6), (x + rx * .62, ey + 4.4), .9 + k, .9 + k, "14202a", bias=-.5, ao=0)
    return f
def wolf(c, p):
    """늑대: 솟은 어깨 갈기, 낮게 깐 머리, 빛나는 눈. 공격할 때 앞으로 덮쳐요"""
    f = Fig(); f.fur = (c["skin"], c["dark"], "c9c6d2"); w = p.get("wave", 0); k = p.get("pounce", 0); hx = p["hip"][0] - 1; b = p["hip"][1] - (FY - 20.6); by = FY - 19 + b * .5 - k * 5; s = c["skin"]; d = c["dark"]; an = -.10 * k; run = p.get("run"); O = Loc(f, (hx, by), an)
    O.limb((-13, 1), (-20, -1 + math.sin(w) * 1.6), 2.6, 3.8, d); O.limb((-20, -1 + math.sin(w) * 1.6), (-29, 3 + math.sin(w - .8) * 2.4), 3.8, .8, d, bias=.1, ao=0)
    def lg(sx, ph, bk, hind):
        if run: cx, sn = math.cos(ph), math.sin(ph); t = (hx + sx + 1 + cx * 6.4, FY - max(0, -sn) * 4.4)
        else: t = (hx + sx + (1.5 if hind else 2) + k * (9 if not hind else -5), FY - (k * 7 if not hind else 0))
        r = O.P(sx, 2); kn = ik(r, (t[0] - 1, t[1] - 5), 7.4, 6, 1 if hind else -1); f.limb(r, kn, 5 if hind else 4, 2.4, s, bias=-.42 * bk); f.limb(kn, (t[0] - 1, t[1] - 5), 2.4, 1.7, s, bias=-.42 * bk); f.limb((t[0] - 1, t[1] - 5), (t[0], t[1] - 1.8), 1.7, 1.8, s, bias=-.42 * bk); f.limb((t[0] - .4, t[1] - 1.2), (t[0] + 2.6, t[1] - 1), 1.5, 1.2, d if bk else s); f.dot(t[0] + 3.6, t[1] - .5, "e8dcc0", 4 - bk)
    ph = w
    lg(-8, ph + math.pi, 1, 1); lg(10, ph, 1, 0); O.limb((-10, 0), (8, -1), 6.2, 8, s, bias=.02); O.limb((-6, 4), (6, 5), 3, 4, "c9c6d2", bias=-.1); lg(-11, ph, 0, 1); lg(7, ph + math.pi, 0, 0)
    for i, (x, y, l) in enumerate([(-9, -5, 4), (-4, -6.6, 5.4), (1, -8, 7), (6, -9, 8), (10, -9.6, 8)]): O.poly([(x - 3, y + 3), (x - 4 - l * .5, y - l * .72 + math.sin(w + i) * .5), (x + 4, y + 2)], d, np.where((X + Y) % 5 < 2, 3, 2))
    q = Loc(f, O.P(17, -5 + b * .4), .12 + an - k * .12); q.limb((-8, 0), (-1, 0), 7, 5.6, s)
    for (x, y) in ((-6, 6), (-3, 7), (-9, 5)): q.poly([(x - 2, y - 3), (x - 2.4, y + 3.4), (x + 2.6, y - 2)], "c9c6d2", 3)
    q.poly([(-1, -4), (-3, -13), (4, -4)], d, 2); q.poly([(-5, -3), (-8.6, -12), (0, -5)], s, 3); q.poly([(-4.6, -4.4), (-7, -9.6), (-2, -5)], "8a4a5a", 2)
    q.ball(0, 0, 6.4, 5.8, s, bias=.1); o = 1.6 + k * 2.4; q.poly([(2, 3), (12, 3 + o), (10, 5 + o), (1, 6)], s, 2); q.poly([(3, 2.4), (12, 2.6), (11, 3 + o)], "6a1420", 1)
    q.poly([(2, -3), (13, -.4), (14.4, 1.6), (13, 3.2), (2, 3.8)], s, np.where(Y < q.P(6, .4)[1], 4, 3)); q.ball(13.6, 0, 1.6, 1.4, "15131c"); [q.poly([(x - 1, 2.8), (x + 1, 2.8), (x, 5.2)], "f6f0de", 5) for x in (6, 9, 11.6)]; q.poly([(9.4, 3.2 + o), (10.8, 3.4 + o), (10.4, 1.4 + o)], "f6f0de", 5)
    q.line((1, -2.6), (5.4, -.8), d, 0); q.line((2, -1), (4.4, -.2), "ff5a2a", 4); q.dot(3, -.8, "ffd24a", 5); q.line((-1, 2), (1, 5), "c9c6d2", 3)
    return f
def mon_pose(kind, k, i):
    c = dict(MON[kind]); c.setdefault("wp", "club"); c.setdefault("atk", "slash"); p = dict(idle=idle, walk=walk, attack=attack)[k](i, c)
    if kind.startswith("goblin") and MON[kind].get("wpn") == "staff" and k != "attack": p["fh"] = (CX + 13, FY - 27 + (p["hip"][1] - FY + 20) * .6); p["sw"] = -1.4 + math.sin(p["wave"]) * .05
    elif kind.startswith("goblin") and k != "attack": p["fh"] = (CX + 3 + (p["fh"][0] - CX - 7) * .8, FY - 23 + (p["hip"][1] - FY + 20) * .6); p["sw"] = .12 + math.sin(p["wave"]) * .08; p["bh"] = (p["bh"][0], p["bh"][1] - 4)   # 몽둥이는 낮게: 얼굴을 안 가리게
    if c.get("beast") or c["make"] in (wolf, slime):
        p["run"] = k == "walk"
        if k == "attack": p["pounce"] = [-.3, -.5, -.4, .7, 1, .8, .3, 0][i]; p["hip"] = (CX - 4 + max(0, p["pounce"]) * 8, FY - 20.6 + (2 if i < 3 else 0))
        p["wave"] = p["wave"] if k != "attack" else i * .5
    if c.get("reach"): p["fh"] = (p["fh"][0] + 6, p["fh"][1] - 5); p["bh"] = (p["bh"][0] + 5, p["bh"][1] - 7)      # 두 팔을 앞으로 뻗은 좀비 자세
    return p
MON = {"goblin": dict(make=gob, skin="a3c23c"), "wolf": dict(make=wolf, skin="6f7690", dark="3a3d56"), "slime": dict(make=slime, skin="58c85a"), "blue_slime": dict(make=slime, skin="4a9cf0"),
 "goblin_spear": dict(make=gob, skin="93b83c", band="c8382c", wpn="staff", tip="spear", tipc="steel", atk="thrust"),
 "goblin_shaman": dict(make=gob, skin="8cae3e", robe="6a3a9a", skullhat=1, wpn="staff", tip="skull", tipc="8af06a", atk="cast"),
 "goblin_king": dict(make=gob, skin="a3c23c", crown=1, cape="2a5ab8", wpn="sword")}
# ================= 영웅마다 =================
H = {
 "bolt": dict(head="paladin", torso="gold", arm="mail", fore="steel", glove="gold", thigh="mail", shin="gold", boot="gold", knee="gold", pad="gold", plate=1, belt="leather", collar="gold", cape="cape", wp="sword"),
 "rumi": dict(head="wizard", hat="c8382c", band="gold", hair="e0762a", fem=1, torso="b8302a", arm="b8302a", fore="b8302a", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="c8382c", robetrim="gold", front="ffc04a", belt="leather", pouch="6a4a8a", mantle="8a2028", w=.88, wp="staff", tip="flame", tipc="ff9a2e", atk="cast"),
 "bolt2": dict(head="paladin", helm="steel", horn=1, plume="5a9af0", torso="steel", arm="mail", fore="gold", glove="gold", thigh="mail", shin="steel", boot="gold", knee="gold", pad="gold", plate=1, belt="leather", collar="gold", cape="e8ecf8", wings=("feather", "f4f0dc"), tab="2a5ab8", wp="sword", blade="8fd8ff"),
 "rumi2": dict(head="wizard", hat="e8a82c", band="c8382c", hair="e0762a", fem=1, torso="c8382c", arm="c8382c", fore="e8a82c", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="gold", robe="e8a82c", robetrim="fff0b0", front="c8382c", belt="leather", pouch="c8382c", mantle="c8382c", w=.88, wings=("flame", "ff8a2e"), wp="staff", tip="flame", tipc="ff9a2e", wood="c89038", atk="cast"),
 "serin2": dict(head="hood", hood="e8f4ff", trim="5a9ad8", hair="9ccdf2", fem=1, crown=-7, crownm="8adcff", torso="b8dcf8", arm="e8f4ff", fore="b8dcf8", glove="skin", sleeve=1, thigh="mail", shin="6a8ab8", boot="6a8ab8", robe="cfe8fa", robetrim="8adcff", front="ffffff", belt="5a86c0", pouch="8adcff", fur="ffffff", cape="4a86d8", capehem="ffffff", capel=29, w=.88, wings=("ice", "9adcff"), wp="staff", tip="ice", tipc="6ad0ff", wood="8a9cc0", atk="cast"),
 "serin": dict(head="hood", hood="d4e4f6", trim="5a9ad8", hair="9ccdf2", band="gold", fem=1, torso="8fc0e8", arm="dfeaf6", fore="8fc0e8", glove="skin", sleeve=1, thigh="mail", shin="6a8ab8", boot="6a8ab8", robe="a8d0ee", robetrim="ffffff", front="eef6fc", belt="5a86c0", pouch="e8eef8", fur="ffffff", cape="7ab0e0", capehem="ffffff", capel=29, w=.88, wp="staff", tip="ice", tipc="6ad0ff", wood="8a9cc0", atk="cast"),
 "kai": dict(head="hood", hood="33507e", trim="4a6ea8", mask="2a4066", band="6ab0f0", peak=1, torso="33507e", arm="33507e", fore="8a92a8", glove="2a3450", thigh="2a3450", shin="8a92a8", boot="1e2438", strap="6a4a2c", belt="6ab0f0", kilt="2a4066", scarfback="6ab0f0", w=.9, wp="star", tipc="6ad0ff", atk="throw"),
 "kai2": dict(head="hood", hood="26222e", trim="e0362e", mask="1e1a26", band="e0362e", bandgem="ffd24a", peak=1, torso="26222e", arm="26222e", fore="5a5268", glove="1a1620", thigh="1e1a26", shin="5a5268", boot="1a1620", strap="e0362e", belt="e0362e", kilt="3a2230", cape="3a2a52", capehem="e0362e", capel=26, scarfback="e0362e", w=.9, wp="star", tipc="ff5a4a", atk="throw"),
 "bone": dict(head="skull", torso="4a4250", ribs=1, arm="e6dfc8", fore="e6dfc8", glove="e6dfc8", armw=.72, legw=.7, thigh="e6dfc8", shin="e6dfc8", boot="cfc6aa", kilt="5a3a7a", belt="leather", cape="4a3468", capehem="7a5aa0", capel=27, w=.86, wp="bone", atk="throw"),
 "bone2": dict(head="skull", crown=-8, torso="4a4250", ribs=1, arm="e6dfc8", fore="gold", glove="e6dfc8", armw=.78, legw=.76, thigh="e6dfc8", shin="gold", boot="gold", kilt="6a34a0", belt="gold", cape="7a34b8", capehem="gold", pad="gold", w=.9, wp="bone", atk="throw"),
 "orin": dict(head="hood", hood="a8683a", trim="ffd27a", band="3a5ac0", bandgem="ffe27a", hair="6a4428", torso="b8763a", arm="b8763a", fore="b8763a", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="c8843e", robetrim="ffd27a", front="3a4a90", belt="leather", pouch="3a5ac0", mantle="8a5228", wp="staff", tip="star", tipc="ffe06a", atk="cast"),
 "orin2": dict(head="wizard", hat="2a3a7a", band="gold", hair="6a4428", halo=-17, torso="2a3a7a", arm="2a3a7a", fore="34489a", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="gold", robe="2a3a7a", robetrim="ffe27a", front="5a78d8", belt="gold", pouch="gold", mantle="1e2a5e", cape="1e2a5e", capehem="ffe27a", wp="staff", tip="star", tipc="fff0a0", wood="c89038", atk="cast"),
 "mor": dict(head="hood", hood="4a3a6a", dark="c8b8f0", torso="42345e", arm="42345e", fore="4a3a6a", glove="d8d0c0", sleeve=1, thigh="mail", shin="mail", boot="2a2240", robe="42345e", robetrim=None, tat=1, robel=19, belt="8a8298", cape="32284a", capehem="4a3a6a", wp="staff", tip="scythe", tipc="b8c4d8", wood="5a4030"),
 "mor2": dict(head="hood", hood="262434", dark="5affa0", trim="3ac07a", torso="221f30", arm="221f30", fore="2a2840", glove="d8e8d8", sleeve=1, thigh="mail", shin="mail", boot="1a1826", robe="262434", robetrim="4affa0", robel=19, belt="4ad88a", cape="1c1a2a", capehem="4affa0", wp="staff", tip="scythe", tipc="6affb0", wood="3a3048"),
 "pori": dict(head="mushroom", hat="d8322e", torso="4a8a3a", arm="4a8a3a", fore="skin", glove="skin", thigh="7a5a34", shin="7a5a34", boot="leather", kilt="3a6a30", belt="leather", strap="leather", pouch="9a6a3a", heady=2.5, w=.9, wp="pouch", atk="throw"),
 "pori2": dict(head="mushroom", hat="d8322e", crown=-14, crownw=5, torso="7a3aa8", arm="7a3aa8", fore="9a5ac8", glove="skin", thigh="5a4030", shin="7a5a34", boot="gold", kilt="5a2a80", belt="gold", strap="gold", pouch="9a6a3a", cape="5a2a80", capehem="f6ecd8", fur="f6ecd8", heady=2.5, w=.9, wp="pouch", atk="throw"),
 "aria": dict(head="hood", hood="7ab8ec", trim="gold", hair="b8dcf8", band="gold", bandgem="f08ad0", fem=1, torso="f0e2bc", arm="f0e2bc", fore="f6ecd0", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="f0e0b0", robetrim="gold", front="7ab8ec", belt="gold", mantle="6aa4dc", w=.88, wp="staff", tip="crystal", tipc="f0a0e8", wood="c89038", atk="cast"),
 "aria2": dict(head="hood", hood="8ac8f4", trim="gold", hair="c8e8ff", band="gold", bandgem="f08ad0", halo=-13, fem=1, torso="f4f2fa", arm="f4f2fa", fore="ffffff", glove="skin", sleeve=1, thigh="mail", shin="gold", boot="gold", robe="f4f2fa", robetrim="8ad0ff", front="f4b8e8", belt="gold", mantle="7ab8ec", w=.88, wings=("ice", "e0b0f4"), wp="staff", tip="crystal", tipc="ff9af0", wood="d8a848", atk="cast"),
 "lilia": dict(head="hair", hair="e87ab8", flower="ffb0dc", fem=1, torso="3a9a4a", arm="3a9a4a", fore="52b45a", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="34904a", robetrim="ff9ad0", front="7ad06a", belt="leather", mantle="2a7a3a", w=.88, wp="staff", tip="flower", tipc="ff7ac0", wood="5a8a3a", atk="cast"),
 "lilia2": dict(head="hair", hair="6ac05a", flower="ff8acc", fem=1, torso="f07ab8", arm="f07ab8", fore="ff9ad0", glove="skin", sleeve=1, thigh="mail", shin="5a8a3a", boot="5a8a3a", robe="f07ab8", robetrim="8ae07a", front="ffd0e8", belt="5a8a3a", mantle="4aa84a", w=.88, wings=("feather", "7ad06a"), wp="staff", tip="flower", tipc="ff7ac0", wood="5a8a3a", atk="cast"),
 "phoenix": dict(head="hair", style="fire", hair="e8482a", hair2="ff9a2e", band="gold", eyec="ffb23a", fem=1, torso="b8262a", arm="skin", fore="gold", glove="skin", thigh="b8262a", shin="gold", boot="e8702a", kilt="ff8a2e", belt="gold", collar="gold", cape="d8402a", capehem="ffb23a", capel=24, w=.86, wp="fan", atk="slash"),
 "phoenix2": dict(head="hair", style="fire", hair="ff6a2a", hair2="ffd04a", band="gold", crown=-10, crownw=4.5, eyec="ffb23a", fem=1, torso="d8322a", arm="gold", fore="gold", glove="skin", thigh="b8262a", shin="gold", boot="gold", kilt="ffb23a", belt="gold", collar="gold", pad="gold", w=.86, wings=("flame", "ff8a2e"), wp="fan", atk="slash"),
 "magma": dict(head="golem", skin="7a5648", torso="7a5648", arm="7a5648", fore="c8502a", glove="ff8a2a", thigh="6a4a40", shin="7a5648", boot="6a4a40", crack="ff8a2a", kilt="5a3e38", armw=1.45, legw=1.35, w=1.16, wp=None, atk="throw", orb="ff8a2a"),
 "magma2": dict(head="golem", skin="9a4030", crown=-9, torso="9a4030", arm="9a4030", fore="e8702a", glove="ffb23a", thigh="7a342a", shin="9a4030", boot="7a342a", crack="ffd04a", kilt="5a2a28", belt="gold", spike="ff9a3a", armw=1.6, legw=1.45, w=1.22, wp=None, atk="throw", orb="ffb23a"),
 "frost": dict(head="paladin", helm="steel", plume="e0483a", torso="6a9ad8", arm="mail", fore="steel", glove="steel", thigh="mail", shin="steel", boot="6a9ad8", knee="steel", pad="steel", plate=1, tab="e8f0fa", belt="leather", collar="steel", cape="3a6ac8", capehem="cfe4fa", wp="staff", tip="spear", tipc="8adcff", wood="7a8ab0", atk="thrust"),
 "frost2": dict(head="paladin", helm="9ad0f4", horn=1, plume="5a9af0", torso="4a7ae0", arm="mail", fore="9ad0f4", glove="9ad0f4", thigh="mail", shin="9ad0f4", boot="4a7ae0", knee="gold", pad="9ad0f4", plate=1, tab="e8f0fa", belt="gold", collar="gold", cape="2a4ab8", capehem="8adcff", wings=("ice", "9adcff"), wp="staff", tip="spear", tipc="a8f0ff", wood="gold", atk="thrust"),
 "yeti": dict(head="yeti", skin="dfe6f6", fuzz=1, torso="dfe6f6", arm="dfe6f6", fore="dfe6f6", glove="8fb4dc", thigh="cfd8ee", shin="dfe6f6", boot="8fb4dc", belly="f6faff", kilt="8a6a4a", armw=1.5, legw=1.4, w=1.16, wp=None, atk="slash", noarc=1),
 "yeti2": dict(head="yeti", skin="eef4ff", fuzz=1, crown=-9, crownm="8adcff", torso="eef4ff", arm="eef4ff", fore="b8dcf8", glove="8fb4dc", thigh="dfe8fa", shin="eef4ff", boot="8fb4dc", belly="ffffff", kilt="3a6ac8", belt="gold", cape="4a86d8", capehem="ffffff", pad="9ad8ff", armw=1.6, legw=1.45, w=1.2, wp=None, atk="slash", noarc=1),
 "gob": dict(head="goblin", skin="8ac04a", torso="7a3a8a", arm="8ac04a", fore="8ac04a", glove="8ac04a", thigh="8ac04a", shin="leather", boot="leather", robe="6a3480", robetrim="gold", robel=13, belt="leather", strap="leather", crouch=2, w=.92, wp="staff", tip="skull", tipc="6ad8ff", atk="cast"),
 "gob2": dict(head="goblin", skin="8ac04a", feathers=1, band="gold", torso="a8302e", arm="8ac04a", fore="gold", glove="8ac04a", thigh="8ac04a", shin="gold", boot="leather", robe="b8382e", robetrim="ffd24a", robel=14, belt="gold", mantle="7a2420", cape="7a2420", crouch=2, w=.96, wp="staff", tip="skull", tipc="8ae8ff", atk="cast"),
 "jar": dict(head="turban", hat="e8dcb8", scarf="4a8ac0", torso="d8b87a", arm="d8b87a", fore="e8d09a", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="d8b87a", robetrim="4a8ac0", front="f0e2b8", belt="leather", pouch="leather", cape="b8905a", capehem="4a8ac0", wp="staff", tip="whirl", tipc="f0d088", atk="cast"),
 "jar2": dict(head="turban", hat="ffc83a", scarf="d8322e", torso="e8b84a", arm="e8b84a", fore="ffd46a", glove="gold", sleeve=1, thigh="mail", shin="gold", boot="gold", robe="e8c05a", robetrim="d8322e", front="4a9ad0", belt="gold", mantle="c8902e", cape="d8a83a", capehem="d8322e", wings=("feather", "f0d898"), wp="staff", tip="whirl", tipc="ffe8a0", wood="c89038", atk="cast"),
 "echo": dict(head="hood", hood="a88ae0", trim="gold", band="gold", bandgem="f08ad0", hair="d8c8f8", fem=1, torso="7a4ac0", arm="7a4ac0", fore="8a5ad0", glove="skin", sleeve=1, thigh="mail", shin="leather", boot="leather", robe="6e40b4", robetrim="gold", front="c8a8f4", belt="gold", mantle="5a3298", w=.88, wp="staff", tip="lantern", tipc="b88aff", atk="cast"),
 "echo2": dict(head="hood", hood="b89af0", trim="gold", hair="e8d8ff", crown=-7, fem=1, torso="5a2ea0", arm="5a2ea0", fore="6e40b4", glove="skin", sleeve=1, thigh="mail", shin="gold", boot="gold", robe="4e2890", robetrim="ff9ad8", front="d8a8f4", belt="gold", mantle="42207a", w=.88, wings=("butterfly", "a87af0"), wp="staff", tip="lantern", tipc="ff9ae8", wood="c89038", atk="cast"),
 "ramu": dict(head="mummy", wrap="dccfa8", band="6a4ab0", wrapt=1, torso="dccfa8", arm="dccfa8", fore="dccfa8", glove="cfc096", thigh="dccfa8", shin="dccfa8", boot="b8a87a", kilt="6a4ab0", belt="gold", w=.92, wp="chain", atk="throw"),
 "ramu2": dict(head="mummy", wrap="dccfa8", band="gold", nemes=1, wrapt=1, torso="dccfa8", arm="dccfa8", fore="gold", glove="cfc096", thigh="dccfa8", shin="gold", boot="gold", kilt="f0e8d0", belt="gold", collar="2a5ab8", mantle="gold", cape="2a5ab8", capehem="gold", w=.96, wp="chain", atk="throw"),
 "gron": dict(head="orc", skin="6aa858", hair="4a3426", torso="9a6a3a", arm="6aa858", fore="leather", glove="6aa858", thigh="5a6a3a", shin="leather", boot="leather", kilt="7a5230", strap="4a7a3a", belt="leather", pouch="7a9a3a", armw=1.35, legw=1.2, w=1.12, wp="staff", tip="shovel"),
 "gron2": dict(head="orc", skin="6aa858", hair="3a8a3a", leafs=1, torso="7a5a34", arm="6aa858", fore="6a8a3a", glove="6aa858", thigh="4a6a34", shin="6a8a3a", boot="5a4028", kilt="4a9a3a", strap="gold", belt="gold", pad="5aa84a", cape="3a7a34", capehem="8ad06a", armw=1.45, legw=1.25, w=1.16, wp="staff", tip="shovel", wood="5a8a3a"),
 "pim": dict(head="imp", skin="d8483e", torso="343244", lapel="5ad06a", arm="343244", fore="343244", glove="d8483e", thigh="2a2838", shin="2a2838", boot="1a1824", belt="leather", kilt="343244", tails=1, tail="d8483e", tailw=1.3, tailtip="8a1e24", armw=.9, legw=.85, crouch=2, w=.86, wp="flask", tipc="7ae04a", atk="throw"),
 "pim2": dict(head="imp", skin="e0403a", torso="2a2434", lapel="b44af0", arm="2a2434", fore="gold", glove="e0403a", thigh="2a2434", shin="gold", boot="1a1824", belt="gold", kilt="4a1e2e", wings=("bat", "8a2a34"), tails=1, tail="e0403a", tailw=1.4, tailtip="ffb23a", crown=-8, crownw=4.5, armw=.95, legw=.9, crouch=1, w=.9, wp="flask", tipc="c05aff", atk="throw"),
 "hoya": dict(make=lambda c, p: fox(c, p), skin="f0803a", atk="cast"),
 "hoya2": dict(head="hair", hair="f0803a", ears="f0803a", fem=1, eyec="ffb23a", band="e0362e", torso="e0402e", arm="fff2e0", fore="fff2e0", glove="skin", sleeve=1, thigh="mail", shin="fff2e0", boot="8a2a24", robe="e0402e", robetrim="ffd24a", front="fff2e0", robel=15, belt="gold", w=.88, tails=9, tail="f0803a", tailtip="fff2e0", tailw=2.6, wp="fan", atk="cast"),
 "veno": dict(head="plague", hat="2e2c3a", coat="2e6a44", lens="6af07a", torso="2e6a44", arm="2e6a44", fore="2e6a44", glove="4a3a30", sleeve=1, thigh="mail", shin="leather", boot="2a2230", robe="286040", robetrim="6af07a", belt="leather", pouch="leather", strap="leather", cape="1e4630", capehem="3a8a5a", wp="syringe", atk="thrust"),
 "veno2": dict(head="plague", hat="241e34", coat="4a2e7a", lens="c87aff", torso="4a2e7a", arm="4a2e7a", fore="5a3a90", glove="2a2230", sleeve=1, thigh="mail", shin="gold", boot="2a2230", robe="42286e", robetrim="c87aff", belt="gold", mantle="2e1e50", cape="2a1c48", capehem="c87aff", wings=("bat", "4a3470"), wp="syringe", atk="thrust"),
 "nyang": dict(head="cat", skin="b8a4dc", torso="3e3064", arm="3e3064", fore="b8a4dc", glove="b8a4dc", thigh="32284e", shin="b8a4dc", boot="a08cc8", kilt="32284e", belt="gold", collar="gold", tails=1, tail="b8a4dc", tailw=1.9, tailtip="c08aff", w=.88, wp="claw", atk="slash"),
 "nyang2": dict(head="cat", skin="dccff8", halo=-15, torso="5a34a0", arm="5a34a0", fore="gold", glove="dccff8", thigh="42287a", shin="dccff8", boot="c8b8ec", kilt="42287a", belt="gold", collar="gold", cape="6a3ac0", capehem="c89aff", tails=3, tail="dccff8", tailw=2.2, tailtip="c08aff", w=.92, wp="claw", atk="slash"),
 "peng": dict(make=lambda c, p: penguin(c, p), helm="9ac4e4"),
 "peng2": dict(make=lambda c, p: penguin(c, p), helm="gold", crown=1, cape="c8322e"),
 "volt": dict(make=lambda c, p: robot(c, p), skin="a8b0bc", lens="5ae8f8", atk="cast"),
 "volt2": dict(make=lambda c, p: robot(c, p), skin="4a7ad8", lens="6af0ff", atk="cast"),
}
# ================= 스킨 75벌 =================
# (바탕, 둘째 색, 장식) x 보통·화려·전설. 이름은 게임의 Skins.kt 와 같은 순서. 화려는 왕관, 전설은 날개와 둘레 빛이 더해져요
SKIN = {
 "rumi": ("4a9a4a 7a5a34 e8d87a", "5aa8e8 e8f4ff bfe8ff", "f0e6c8 e8a82c gold"), "kai": ("c8322e f4f0ea 5ac05a", "5a3aa0 2a1c4a e06ad0", "b81e2a 2a1418 gold"), "serin": ("6ac8a0 e0f4d8 gold", "e8702e c8302a ffd86a", "e8f2ff 5a9ae8 8ae0ff"),
 "bolt": ("c4ccda c0283a gold", "3aa860 1e5a3a f0e08a", "ffc83a f4f0e4 ff8a2e"), "bone": ("9ad0f4 2a5a9a bfe8ff", "f4cc5a a8722a fff0a0", "b89af0 3a1e6a b45aff"), "orin": ("3a8a4a 6a4a2a f0e08a", "d85a8a 8a2a54 ffd0e0", "3a3ab0 8a5af0 fff0a0"),
 "mor": ("8a94a8 4a5468 e0e8f4", "9a1e2a 4a0e18 ff6a5a", "5a3a9a 2a1a50 ffb25a"), "pori": ("3a78d8 2a4a8a ffe08a", "e8b82a a8722a fff0b0", "7a5af0 3a2a90 ffe88a"), "aria": ("4aa0f0 f4f8ff bfe8ff", "f49ac0 fff0f6 8ad06a", "ffc84a fff4d8 ff9a3a"),
 "lilia": ("d8702a 9a3a22 ffd06a", "f08ac0 ffd8ea 8ad86a", "4ac05a e8f0b0 gold"), "phoenix": ("3aa848 e0d83a ffff9a", "9a4ae0 e07af0 ffc0ff", "3a7af0 8ad8ff ffffff"), "magma": ("b87a3a 6a4a2a 6af0d8", "8a4ad8 4a2a8a f0a0ff", "a8281e 4a1418 ffd04a"),
 "frost": ("b8c4d8 5a6a8a ffffff", "c8323a 6a1a2a ffd0a0", "f0c040 fff0c0 ff9a3a"), "yeti": ("f8b8d8 e07ab0 ffffff", "f8e87a d8a83a ffffff", "7af0dc 4a8ae0 e0a0ff"), "gob": ("2a5ac8 1a2a6a 8ae0ff", "d89a2a 8a4a1e fff0a0", "7a2ac0 3a1470 gold"),
 "jar": ("3a4a7a 222a4a d8c07a", "c84a3a 6a2222 f4d8a0", "f8c84a fff4d8 e0382e"), "echo": ("a8b0c4 5a6480 ffffff", "4ad0a8 f49ad0 ffe0f4", "7a80e8 d8dcff fff4b0"), "ramu": ("d8b478 a87a3a gold", "5a5478 2a2440 gold", "ffd45a d8602a ffffff"),
 "gron": ("c8502a 5a2a1e ffb03a", "5aa4e0 2a4a8a e8f8ff", "e8702a 8a1e1a gold"), "pim": ("7ac0f8 2a4a8a ffffff", "f8b02a 9a2a1a fff0a0", "c03a8a 2a1a4a c87aff"), "hoya": ("f0b84a fff0d0 gold", "4a3a4e e0405a ff8a9a", "bfe4ff ffffff 6ac8ff"),
 "veno": ("3a7a3a 1e3a22 d8e86a", "a8242e 3a1018 ffb0a0", "2aa88a 14403a gold"), "nyang": ("4a4a5e 1e1e2a ffd24a", "f4f2fa a8a0c0 gold", "8a9af8 3a2a8a fff0a0"), "peng": ("c8486a ff9ac0 fff0a0", "4a7ac0 bfe0ff gold", "8a5a1e ffd04a ffffff"), "volt": ("c4ccd8 6a7488 5ae8f8", "f0b83a 8a5a1e ffff9a", "2ac8c0 145a6a e0ffff")}
_MAIN = {"hat", "hood", "robe", "helm", "coat", "wrap", "sash"}; _SEC = {"cape", "mantle", "front", "scarf", "plume", "pouch", "tab", "lapel", "scarfback", "mask", "petal", "strap"}; _TRIM = {"trim", "band", "robetrim", "capehem", "collar", "belt", "tipc", "tailtip", "lens", "crack", "orb", "fur", "bandgem", "blade"}
def recolor(id, n):
    c = dict(H[id]); b = id.rstrip("2"); A, B, T = SKIN[b][n - 1].split(); beast = b in ("magma", "yeti", "nyang", "pim", "gron", "hoya", "volt", "peng"); m0 = c.get("skin") if beast and b != "peng" else c.get("torso")
    if beast and "torso" in c and b not in ("magma", "yeti"): c = {k: (B if k in ("torso", "kilt", "thigh") or (k in ("arm", "robe", "shin") and v != m0) else v) for k, v in c.items()}
    o = {k: A if (k in _MAIN or (isinstance(v, str) and v == m0)) else B if k in _SEC else T if k in _TRIM else v for k, v in c.items()}
    if not beast: o["arm"] = A if c.get("arm") not in ("skin", "mail") and b != "gob" and b != "bone" else c.get("arm"); o["fore"] = B if c.get("sleeve") else c.get("fore"); o["kilt"] = B if c.get("kilt") else None
    if c.get("head") == "paladin": o["helm"] = A; o["plume"] = B
    if b == "bone": o.update({k: A for k in ("arm", "fore", "glove", "thigh", "shin", "boot")}, bonec=A)
    if b in ("lilia", "phoenix"): o["hair"] = A if b == "phoenix" else B; o["hair2"] = B; o["flower"] = T; o["torso"] = A
    if b == "peng": o.update(skin=A, helm=B); o["cape"] = T if c.get("cape") or n == 3 else None
    if b == "hoya": o["flame"] = (A, T, "ffffff")
    if c.get("wings"): o["wings"] = (c["wings"][0], T)
    if n == 2 and "make" not in c and o.get("crown") is None and c["head"] in ("hood", "hair", "skull", "golem", "yeti", "orc", "cat", "imp"): o["crown"] = -8; o["crownw"] = 5
    if n == 3:
        o["aura"] = T
        if "make" not in c: o.setdefault("wings", ("feather" if b not in ("serin", "frost", "yeti", "echo") else "ice" if b != "echo" else "butterfly", T)); o["pad"] = o.get("pad") or (T if not c.get("mantle") else None)
        if "make" not in c and o.get("crown") is None and c["head"] in ("hood", "hair", "skull", "golem", "yeti", "orc", "cat"): o["crown"] = -8; o["crownw"] = 5.4
        if b == "peng": o["crown"] = 1
    return o
def aura(im, m):
    """전설 스킨: 몸 둘레 두 겹 빛"""
    a = np.array(im); k = a[..., 3] > 0; c = M[mat(m)][4]; d = k.copy()
    for al in (150, 60):
        e = d.copy(); e[1:] |= d[:-1]; e[:-1] |= d[1:]; e[:, 1:] |= d[:, :-1]; e[:, :-1] |= d[:, 1:]; n = e & ~d; a[n] = tuple(c) + (al,); d = e
    return Image.fromarray(a)
def draw(id, k, i):
    if "_s" in id and id not in MON:
        id_, n = id.rsplit("_s", 1); H[id] = H.get(id) or recolor(id_, int(n)); im = draw_(id, k, i); return aura(im, H[id]["aura"]) if H[id].get("aura") else im
    return draw_(id, k, i)
def draw_(id, k, i):
    if id in MON:
        c = MON[id]; im = c["make"](c, mon_pose(id, k, i)).out(); return slash(im, i) if k == "attack" and c.get("arc") else im
    c = H[id]; p = dict(idle=idle, walk=walk, attack=attack)[k](i, c); im = (c.get("make") or human)(c, p).out()
    return slash(im, i) if k == "attack" and not c.get("noarc") and c.get("atk", "slash") == "slash" else im
N = dict(idle=4, walk=8, attack=8)
# ================= 게임 시트로 내보내기 =================
# 칸 = 72칸 좌표를 K 배로 그린 뒤 아래 여백 3칸을 맞춘 정사각. 4줄(앞·왼·오·뒤) 가운데 왼쪽 줄만 뒤집고 나머지는 오른쪽 모습
# hit 2칸(번쩍) · death 6칸(넘어지며 부서짐) · down 10칸(뒤로 쓰러짐, 발 위치는 down.json)
def cellof(im, C):
    o = Image.new("RGBA", (C, C)); o.alpha_composite(im, ((C - S) // 2 if C >= S else 0, P) if C - S < 2 else ((C - S) // 2, C - 3 - round(FY * K) - P)); return o
def footy(C):
    """칸 안에서 발바닥 줄 (서기·걷기 그림과 같은 곳). 맞기·쓰러짐도 여기에 발을 맞춰요: 보스가 맞을 때 툭 내려앉던 것 (2027-01-03)"""
    return (2 * P + FY * K) if C - S < 2 else C - 3
def tint(im, k, c=(255, 255, 255)):
    a = np.array(im).astype(float); a[..., :3] = a[..., :3] * (1 - k) + np.array(c) * k; return Image.fromarray(a.astype(np.uint8))
def spin(im, deg, C, foot, lift=0, dx=0, px=None):
    """발을 축으로 돌리기: 4배로 키워 돌린 뒤 가운데 점만 골라 도트를 살려요. px = 칸 안 발 x (없으면 칸 가운데)"""
    q = 4; fx, fy = CX * K + P, FY * K + P; cx = (C / 2 if px is None else px) + dx; big = Image.new("RGBA", (C * q, C * q)); s4 = im.resize((im.width * q, im.height * q), 0); big.paste(s4, (int((cx - fx) * q), int((foot - fy) * q)))
    big = big.rotate(-deg, 0, center=(cx * q, foot * q)); return Image.fromarray(np.array(big)[q // 2::q, q // 2::q]).transform((C, C), Image.AFFINE, (1, 0, 0, 0, 1, lift))
def crumble(im, k, seed=5):
    a = np.array(im); a[..., 3][np.random.RandomState(seed).rand(*a.shape[:2]) < k] = 0; return Image.fromarray(a)
def save(fs, p, rows=4):
    C = fs[0].width; o = Image.new("RGBA", (C * len(fs), C * rows))
    for i, f in enumerate(fs):
        for r in range(rows): o.paste(f.transpose(0) if (r == 1 and rows == 4) else f, (i * C, r * C))
    o.save(p)
def export(a_dir, ids, C=None):
    import json
    C = C or S + 1; dj = os.path.join(a_dir, "h", "down.json"); down = json.load(open(dj))
    for id in ids:
        mon = id in MON; d = os.path.join(a_dir, "m" if mon else "h", id + "_"); fr = {k: [draw(id, k, i) for i in range(n)] for k, n in N.items()}
        for k in N:
            if not (mon and k == "idle"): save([cellof(f, C) for f in fr[k]], d + k + ".png")
        if "_s" in id and not mon: continue      # 스킨은 서기·걷기·공격만 (맞기·쓰러짐은 게임에서 서기 그림을 기울여 써요)
        hurt = fr["idle"][0]; hz = [tint(hurt, .7), tint(hurt, .35, (255, 120, 100))]; fy = footy(C); fxc = (C - S) // 2 + CX * K + P if C - S < 2 else None
        save([cellof(spin(f, -7, C, fy, px=fxc), C) if f.width == C else spin(f, -7, C, fy, px=fxc) for f in hz], d + "hit.png")
        # 몬스터 쓰러짐: 예전엔 뒤로 88도까지 누워 칸 밖으로 잘렸어요 → 32도까지만 기울며 부서져요 (큰 보스도 칸 안) (2027-01-03)
        sg = [(-3, .0, .75), (-8, .0, .3), (-16, .15, .1), (-24, .38, 0), (-29, .62, 0), (-32, .85, 0)] if mon else [(-4, .0, .75), (-16, .0, .3), (-38, .12, .1), (-62, .35, 0), (-80, .62, 0), (-88, .85, 0)]
        save([crumble(tint(spin(hurt, a, C, fy, 0, 2 * -a / 32 if mon else 6 * -a / 88, px=fxc), w), k) for a, k, w in sg], d + "death.png")
        if not mon:
            D = int(C * 1.9); foot = int(D * .62); save([spin(hurt, a, D, foot, 9 * K * min(1, -a / 88), 0) for a in (0, -8, -22, -44, -68, -88, -95, -90, -86, -88)], d + "down.png", 1); down[id] = round((foot + 1) / D, 3)
    json.dump(down, open(dj, "w"))
def portrait(id, p):
    """메뉴용 얼굴 그림 48x48: 촘촘한 도트(K 1.25 이상)로 그린 상반신"""
    im = draw(id, "idle", 0); bb = np.argwhere(np.array(im)[..., 3] > 0); top = bb[:, 0].min(); x = int(CX * K) - 22 + PT_DX.get(id.split("_s")[0], 0); y = max(0, min(top - 2, S - 48)); im.crop((x, y, x + 48, y + 48)).save(p)
# 네 발 동물은 머리가 앞(오른쪽)에 있어서, 얼굴 그림 창을 머리 쪽으로 옮겨요 (꼬리만 보이지 않게)
PT_DX = dict(hoya=int(__import__("os").environ.get("PT_HOYA", "14")))
if __name__ == "__main__":
    # python3 heropix.py <폴더> [id...] : 한 줄 시트(미리보기)   /   --game <assets/a> <칸 크기|0> id... : 게임 시트   /   --pt <assets/a> id... : 얼굴 그림
    if sys.argv[1] == "--game": export(sys.argv[2], sys.argv[4:], int(sys.argv[3]) or None)
    elif sys.argv[1] == "--pt": [portrait(id, os.path.join(sys.argv[2], "h", id + "_pt.png")) for id in sys.argv[3:]]
    else:
        for id in sys.argv[2:] or [*H, *MON]:
            for k, n in N.items():
                o = Image.new("RGBA", (S * n, S))
                for i in range(n): o.paste(draw(id, k, i), (i * S, 0))
                o.save(os.path.join(sys.argv[1], "%s_%s.png" % (id, k)))
