# 다이스 원정대 기술 효과 도트 그림 (2026-12-27, 새 그림체에 맞춘 고품질판)
# 영웅·몬스터 그림과 같은 규칙: 그림 1칸 = 세상 2단위, 왼쪽 위에서 빛, 색 단계로 찍고 어두운 테두리.
# 불·번개·빛 같은 "기운"은 세기 지도(0~1)를 색 단계로 바꿔 그려요 (흰 심 → 밝은 색 → 진한 색 → 어두운 가장자리).
# 사용: python3 fxpix.py <assets/a 폴더>        → a/c/*.png 를 모두 다시 만들어요
#       python3 fxpix.py --view <미리보기.png>   → 모든 그림을 4배로 한 장에
import sys, os, math
import numpy as np
from PIL import Image

def R(s): return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in s.split()], np.uint8)
P = dict(
    fire=R("4a0c16 9a1e1a d8461c ff8a2a ffc24a fff0a0 ffffff"),
    acid=R("0c2a1c 1a5a2a 2f8f3a 5cc84a 9ef07a e0ffb0 ffffff"),
    fox=R("4a1410 a0301a e8641e ffa040 ffd070 fff4c0 ffffff"),
    holy=R("4a2a10 9a6418 e0a630 ffd060 fff09a fffbe0 ffffff"),
    bolt=R("5a3a0a b08a14 f0c82a ffe95c fff6a8 fffde8 ffffff"),
    volt=R("4a0c1c a01e2a e04a4a ff8a5a ffd27a fff4c8 ffffff"),
    ice=R("0f1f45 1c4a8a 2f82c8 6cc4f0 b8ecff e8fbff ffffff"),
    purple=R("1a0a34 3a1a6e 6a3ab8 9c6ef0 cdb0ff f0e6ff ffffff"),
    gold=R("3b1d1c 6f3b1f a9682a d79d3c f3cd63 fff2b0 ffffff"),
    steel=R("141a30 26304e 46557e 7a8eb6 b8cce6 e8f2ff ffffff"),
    rock=R("1a0f14 33201e 52302a 7a4630 b0602e f09036 ffd27a"),
    bone=R("221a28 4a3e48 85766a b8aa90 e0d4b8 fbf4e2 ffffff"),
    bark=R("1e1016 3e2220 643a2a 8e5a36 b8844e dcb27a f0d8a8"),
    leaf=R("0e2418 1a4424 2a6a2e 44963a 72c24a a8e46a e0ffb0"),
    snow=R("2a3a6a 5a76aa 94b4dc c8def4 e8f4ff ffffff ffffff"),
    sand=R("3e2812 6e4a24 a07a40 ccaa66 ecd496 fff2c8 ffffff"),
    lava=R("1e0a0c 3e1210 6a1e12 a8341a e8641e ffb040 fff0a0"),
    pink=R("3e0c28 82204a c84a7a f07aa8 ffb0cc ffe4ee ffffff"),
    cat=R("160a30 2e1a5a 4e3290 7a5ac8 a88ae8 d8c8ff f4eeff"),
    crow=R("0a0a14 161628 262640 3a3a5e 565684 8282b0 b8b8e0"),
    orange=R("3a140e 7a2a12 c4521e f0853a ffb066 ffe0b8 fff6ea"),
    white=R("2a2a34 5a5a66 8a8a96 b4b4be d8d8e0 f2f2f6 ffffff"),
    shroom=R("10301c 1e5a2a 2f8a36 5cba4a 92e070 d0ffb0 ffffff"),
)
LIT = np.array([-.5, -.68, .54]); LIT /= np.linalg.norm(LIT)

class C:
    """그림판 w x h (도트). 층마다 색을 바로 찍고, 마지막에 테두리를 둘러요"""
    def __init__(s, w, h):
        s.w, s.h = w, h; s.Y, s.X = np.mgrid[0:h, 0:w].astype(float) + .5
        s.rgb = np.zeros((h, w, 3), np.uint8); s.al = np.zeros((h, w), np.uint8); s.lk = np.zeros((h, w), bool)
    def put(s, m, pal, lv, al=255):
        p = P[pal] if isinstance(pal, str) else pal
        lv = np.clip(np.round(np.broadcast_to(lv, (s.h, s.w))), 0, len(p) - 1).astype(int)
        m = m & ~s.lk; s.rgb[m] = p[lv[m]]; s.al[m] = np.broadcast_to(al, (s.h, s.w))[m] if np.ndim(al) else al
        return m
    def lock(s, m): s.lk |= m
    # ---- 모양 + 빛 ----
    def lit(s, nx, ny, nz, bias=0):
        t = nx * LIT[0] + ny * LIT[1] + nz * LIT[2] + bias
        return np.interp(t, [-.6, -.2, .15, .45, .72, .92], [0, 1, 2, 3, 4, 5])
    def ball(s, cx, cy, rx, ry, pal, bias=0, lo=1, hi=5, ang=0):
        dx, dy = s.X - cx, s.Y - cy; ca, sa = math.cos(ang), math.sin(ang)
        u = (dx * ca + dy * sa) / rx; v = (-dx * sa + dy * ca) / ry; d = u * u + v * v; m = d <= 1
        nz = np.sqrt(np.clip(1 - d, 0, 1)); nx = u * ca - v * sa; ny = u * sa + v * ca
        return s.put(m, pal, np.clip(s.lit(nx, ny, nz, bias), lo, hi))
    def tube(s, a, b, ra, rb, pal, bias=0, lo=1, hi=5):
        a = np.array(a, float); b = np.array(b, float); d = b - a; n = np.hypot(*d) or 1; d /= n
        t = np.clip(((s.X - a[0]) * d[0] + (s.Y - a[1]) * d[1]) / n, 0, 1); px = s.X - a[0] - d[0] * n * t; py = s.Y - a[1] - d[1] * n * t
        r = ra + (rb - ra) * t; q = (px * px + py * py) / (r * r); m = q <= 1; nz = np.sqrt(np.clip(1 - q, 0, 1))
        return s.put(m, pal, np.clip(s.lit(px / r, py / r, nz, bias), lo, hi))
    def pmask(s, pts):
        m = np.zeros((s.h, s.w), bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 == y1: continue
            m ^= ((y0 > s.Y) != (y1 > s.Y)) & (s.X < (x1 - x0) * (s.Y - y0) / (y1 - y0) + x0)
        return m
    def poly(s, pts, pal, lv, al=255): return s.put(s.pmask(pts), pal, lv, al)
    def dot(s, x, y, pal, lv, al=255):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h: p = P[pal]; s.rgb[y, x] = p[min(len(p) - 1, lv)]; s.al[y, x] = al
    def energy(s, I, pal, cut=(0, .16, .32, .5, .68, .84), al=255):
        """세기 지도 → 색 단계. cut[0] 미만은 비워요"""
        lv = np.digitize(I, cut) - 1; m = I > cut[0]
        return s.put(m, pal, lv, al)
    # ---- 마무리 ----
    def clean(s):
        """혼자 떨어진 점 지우기"""
        a = s.al > 0; n = np.zeros_like(a, int)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): n += np.roll(np.roll(a, dy, 0), dx, 1)
        s.al[a & (n == 0)] = 0
    def outline(s, col=None, k=.45, al=255):
        """비어 있는 칸 중 옆에 그림이 있으면 테두리: 이웃 색을 어둡게 (col 을 주면 그 색)"""
        a = s.al > 0; o = np.zeros((s.h, s.w, 3), float); hit = np.zeros_like(a)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(a, dy, 0), dx, 1)
            if dy == 1: sh[0] = False
            if dy == -1: sh[-1] = False
            if dx == 1: sh[:, 0] = False
            if dx == -1: sh[:, -1] = False
            nw = sh & ~a & ~hit; src = np.roll(np.roll(s.rgb, dy, 0), dx, 1); o[nw] = src[nw]; hit |= nw
        if col is not None: o[hit] = col
        else: o[hit] = o[hit] * k + np.array([18, 10, 34]) * (1 - k) * .6
        s.rgb[hit] = o[hit].astype(np.uint8); s.al[hit] = al
    def img(s):
        s.clean(); return Image.fromarray(np.dstack([s.rgb, s.al]))

def noise(X, Y, t, seed, fx=(1, 2, 3), fy=(1, 2, 3), amp=(1, .5, .25), W=1, H=1):
    """이어지는 결: 사인 여러 개 (t 를 2π 만큼 돌리면 처음과 같아져요)"""
    rs = np.random.RandomState(seed); o = 0
    for a, b, A in zip(fx, fy, amp):
        p1, p2 = rs.rand(2) * 6.28; o = o + A * np.sin(2 * math.pi * (a * X / W) + p1 + t * b) * np.cos(2 * math.pi * (b * Y / H) + p2 - t * a)
    return o / sum(amp)
def sheet(frames, rows=None):
    rows = rows or [frames]; w, h = rows[0][0].size
    o = Image.new("RGBA", (w * max(len(r) for r in rows), h * len(rows)))
    for j, r in enumerate(rows):
        for i, f in enumerate(r): o.alpha_composite(f, (i * w, j * h))
    return o

# ================= 불·기운 =================
def flame(pal, i, n=6, W=22, H=44):
    """땅에서 솟는 불꽃 혀 한 칸 (6칸 돌아가며 흔들림)"""
    c = C(W, H); t = 2 * math.pi * i / n; X, Y = c.X, c.Y
    f = (H - Y) / H; cx = W / 2 + np.sin(f * 4.2 - t) * 2.2 * f
    w = (W / 2 - 1.2) * np.clip(1 - f, 0, 1) ** .42 * np.clip(.7 + f * 5, 0, 1)
    nz = noise(X, Y, t, 3, fx=(1, 2, 4), fy=(2, 3, 5), W=W, H=H)
    I = 1 - np.abs(X - cx) / np.maximum(w, .1) + nz * (.25 + .5 * f) - f * .55 + .14
    I = np.where(w > .3, I, -1)
    c.energy(I, pal, cut=(0, .12, .3, .48, .64, .8)); c.outline(P[pal][0], al=200); return c.img()
def ember(pal, i, n=6, W=10):
    """불티 덩이: 커졌다가 식으며 작아져요 (꼬리용)"""
    c = C(W, W); k = i / (n - 1); r = 4.2 * (1 - k * .55); X, Y = c.X, c.Y
    d = np.hypot(X - W / 2, Y - W / 2 + k * 1.5) / r; nz = noise(X, Y, i * 1.3, 5, W=W, H=W)
    I = (1 - d) * (1.1 - k * .7) + nz * .25
    c.energy(I, pal, cut=(.02, .14, .3, .46, .62, .8)); c.outline(P[pal][0], al=170); return c.img()
def bolt(pal, seed, W=30, H=100):
    """번개 한 줄기 (위 → 아래), 곁가지 둘"""
    c = C(W, H); rs = np.random.RandomState(seed); X, Y = c.X, c.Y
    def path(x0, y0, x1, y1, n, jit):
        pts = [(x0, y0)]
        sd = 1 if rs.rand() > .5 else -1
        for k in range(1, n):
            f = k / n; sd = -sd; pts.append((x0 + (x1 - x0) * f + sd * (.35 + rs.rand() * .65) * jit * .5 * (1 - f * .4), y0 + (y1 - y0) * (f + (rs.rand() - .5) * .5 / n)))
        pts.append((x1, y1)); return pts
    def dist(pts):
        d = np.full((H, W), 99.)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy or 1; t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0, 1)
            d = np.minimum(d, np.hypot(X - ax - vx * t, Y - ay - vy * t))
        return d
    main = path(W / 2 + (rs.rand() - .5) * 8, 2, W / 2, H - 1, 8, 16); d = dist(main)
    db = np.full((H, W), 99.)
    for _ in range(2):
        k = rs.randint(2, 7); sx, sy = main[k]; dr = 1 if rs.rand() > .5 else -1
        db = np.minimum(db, dist(path(sx, sy, sx + dr * (6 + rs.rand() * 6), sy + 14 + rs.rand() * 12, 4, 6)))
    halo = (d < 3.6) | (db < 2.2); c.put(halo, pal, 2, 80)
    c.put((d < 2.5) | (db < 1.5), pal, 3, 210); c.put((d < 1.7) | (db < 1.0), pal, 4); c.put((d < .95) | (db < .5), pal, 6)
    r = np.hypot(X - main[0][0], Y - 4); c.put(r < 4.5, pal, 3, 160); c.put(r < 3, pal, 5); c.put(r < 1.6, pal, 6)
    return c.img()

def meteor(i, n=4, W=48, H=48):
    """비스듬히 떨어지는 불타는 바위: 바위는 왼쪽 아래, 불꼬리는 오른쪽 위로"""
    c = C(W, H); X, Y = c.X, c.Y; t = 2 * math.pi * i / n
    cx, cy = 14, 34; dx, dy = .66, -.75; u = (X - cx) * dx + (Y - cy) * dy; v = -(X - cx) * dy + (Y - cy) * dx
    L = 40; R0 = 9.5
    r = np.where(u > 0, R0 * np.clip(1 - u / L, 0, 1) ** .9, np.sqrt(np.clip(R0 ** 2 - u ** 2, 0, None)))
    nz = noise(X, Y, t, 11, fx=(2, 3, 5), fy=(2, 4, 6), W=W, H=H)
    I = 1 - np.abs(v) / np.maximum(r, .1) + nz * .4 - np.clip(u / L, 0, 1) * .55
    I = np.where(r > .3, I, -1); c.energy(I, "fire", cut=(0, .12, .28, .44, .6, .78)); c.outline(P["fire"][0], al=190)
    # 바위: 불빛을 앞쪽 아래에서 받아요
    rr = 6.2; dd = ((X - cx) ** 2 + (Y - cy) ** 2) / rr ** 2; m = dd <= 1 + .25 * noise(X, Y, t * .25, 2, W=12, H=12)
    nzz = np.sqrt(np.clip(1 - dd, 0, 1)); lv = np.interp((X - cx) / rr * -.6 + (Y - cy) / rr * .5 + nzz * .4, [-.6, -.1, .25, .5, .75], [1, 2, 3, 4, 5])
    cr = noise(X + i * 2.2, Y, 0, 9, fx=(3, 5, 7), fy=(3, 4, 6), W=14, H=14) > .45
    lv = np.where(cr, lv - 1.5, lv); c.put(m, "rock", lv); c.outline(P["rock"][0], k=.7)
    return c.img()
def sun(i, n=4, W=28):
    """태양 구슬: 돌아가는 햇살 + 하얀 심"""
    c = C(W, W); X, Y = c.X - W / 2, c.Y - W / 2; r = np.hypot(X, Y); th = np.arctan2(Y, X); t = 2 * math.pi * i / n
    ray = np.abs(np.cos(4 * (th - t / 8))) ** 6; ray2 = np.abs(np.cos(4 * (th + t / 8) + .78)) ** 10
    edge = 8 + 4.5 * ray + 2.5 * ray2 + noise(c.X, c.Y, t, 4, W=W, H=W) * 1.2
    I = 1 - r / edge; c.energy(I * 1.2, "fire", cut=(0, .12, .26, .4, .55, .7)); c.outline(P["fire"][0], al=170)
    c.put(r < 6.5, "holy", np.interp(r, [0, 2.5, 4.5, 6.5], [6, 5, 4, 3]))
    c.put((np.hypot(X + 2.2, Y + 2.2) < 1.6), "holy", 6)
    return c.img()
def lava(i, n=4, W=18):
    """용암 덩이: 검은 껍질 사이로 빛나는 금"""
    c = C(W, W); X, Y = c.X - W / 2, c.Y - W / 2; th = np.arctan2(Y, X); t = 2 * math.pi * i / n
    rr = 6.2 + .7 * np.sin(3 * th + t) + .4 * np.sin(5 * th - 2 * t); d = np.hypot(X, Y) / rr; m = d <= 1
    nz = np.sqrt(np.clip(1 - d * d, 0, 1)); lv = c.lit(X / rr, Y / rr, nz) * .55
    crack = np.abs(noise(c.X, c.Y, t * .5, 21, fx=(2, 3, 5), fy=(2, 4, 5), W=W, H=W)) < .13
    lv = np.where(crack, 5 - d * 1.5, lv); lv = np.where(d > .86, np.minimum(lv, 1.5), lv)
    c.put(m, "lava", lv); c.outline(P["lava"][0], k=.7)
    c.dot(W / 2 - 3, W / 2 - 3, "lava", 6); return c.img()
def shuriken(i, W=18):
    """수리검: 칼날마다 반은 밝고 반은 어두운 날 (4칸 = 22.5도씩)"""
    c = C(W, W); X, Y = c.X - W / 2, c.Y - W / 2; a0 = i * math.pi / 8
    for b in range(4):
        a = a0 + b * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        tip = (W / 2 + 8.6 * ca, W / 2 + 8.6 * sa); l = (W / 2 + 4.6 * math.cos(a + .75), W / 2 + 4.6 * math.sin(a + .75)); r = (W / 2 + 4.2 * math.cos(a - .55), W / 2 + 4.2 * math.sin(a - .55))
        ctr = (W / 2, W / 2)
        c.poly([ctr, l, tip], "steel", 4 if (b + i // 2) % 2 == 0 else 3); c.poly([ctr, tip, r], "steel", 2)
    c.outline(P["steel"][0], k=.8)
    rr = np.hypot(X, Y); c.put(rr < 2.6, "steel", 1); c.put(rr < 1.3, "steel", 0)
    c.put((np.abs(rr - 2.4) < .5) & (X + Y < 0), "steel", 5)
    for b in range(4):
        a = a0 + b * math.pi / 2; c.dot(W / 2 + 6 * math.cos(a) - .5, W / 2 + 6 * math.sin(a) - .5, "steel", 6)
    return c.img()

# ================= 얼음 =================
def spike(v, W=14, H=44):
    """얼음 가시: 육각 결정을 옆에서 본 모습 (왼쪽 밝은 면 · 가운데 · 오른쪽 그늘)"""
    c = C(W, H); X, Y = c.X, c.Y; lean = (-2.5, 0, 2.5)[v]; f = (H - Y) / H
    cx = W / 2 + lean * f; hw = np.where(f < .62, 5.6 - f * 1.5, 4.7 * np.clip((1 - f) / .38, 0, 1)); hw = np.where(f < .04, 4.4, hw)
    m = np.abs(X - cx) < hw; rel = (X - cx) / np.maximum(hw, .1)
    lv = np.where(rel < -.35, 4, np.where(rel < .3, 3, 2)); lv = np.where(f > .62, lv + 1, lv)
    crack = (np.abs((X - cx) * 1.4 - (Y - H * .45) * .5) < .5) & (f > .2) & (f < .55)
    lv = np.where(crack, 5, lv); c.put(m, "ice", lv)
    c.put(m & (np.abs(rel + .35) < .12) & (f > .62), "ice", 6); c.outline(P["ice"][0], k=.6)
    return c.img()
def prison(i, W=44, H=52):
    """얼음 감옥: 큰 결정 셋이 엇갈려 솟아요 (몸은 반투명, 가장자리는 또렷)"""
    c = C(W, H); X, Y = c.X, c.Y
    def crystal(bx, ht, hw, lean, al):
        f = (H - Y) / ht; cx = bx + lean * f; w = np.where(f < .72, hw * (.85 + f * .2), hw * np.clip((1 - f) / .28, 0, 1)); m = (np.abs(X - cx) < w) & (f >= 0) & (f <= 1)
        rel = (X - cx) / np.maximum(w, .1); lv = np.where(rel < -.4, 4, np.where(rel < .35, 3, 2)); lv = np.where(f > .72, lv + 1, lv)
        c.put(m, "ice", lv, al); c.put(m & (np.abs(rel) > .82), "ice", 5); c.put(m & (np.abs(rel + .4) < .1), "ice", 6)
    crystal(12, 34, 6, -4, 190); crystal(33, 30, 6, 4, 190); crystal(22, 48, 9, 0, 165)
    c.outline(P["ice"][0], k=.6)
    for (x, y) in [((14, 10), (30, 20)), ((26, 6), (10, 26))][i]: c.dot(x, y, "ice", 6); c.dot(x + 1, y, "ice", 5); c.dot(x - 1, y, "ice", 5); c.dot(x, y + 1, "ice", 5); c.dot(x, y - 1, "ice", 5)
    return c.img()
def snowball(i, n=4, W=30):
    """구르는 눈덩이: 울퉁불퉁한 눈 결이 같이 돌아요"""
    c = C(W, W); X, Y = c.X - W / 2, c.Y - W / 2; a = i * math.pi / 2 / n; ca, sa = math.cos(a), math.sin(a)
    XR, YR = X * ca - Y * sa, X * sa + Y * ca; th = np.arctan2(YR, XR)
    rr = 12 + .8 * np.sin(7 * th) + .5 * np.sin(11 * th + 1); d = np.hypot(X, Y) / rr; m = d <= 1
    nz = np.sqrt(np.clip(1 - d * d, 0, 1)); lv = c.lit(X / rr, Y / rr, nz, .15)
    lump = noise(XR, YR, 0, 31, fx=(3, 5, 7), fy=(3, 4, 7), W=W, H=W); lv = lv + np.where(lump > .35, -1, np.where(lump < -.5, .7, 0))
    c.put(m, "snow", np.clip(lv, 1, 5)); c.outline(P["snow"][0], k=.7); return c.img()
def dragon_head(i, W=30, H=22):
    """얼음 용 머리 (오른쪽을 봐요): 0 입 다묾 · 1 입 벌림"""
    c = C(W, H)
    c.poly([(3, 6), (9, 1), (8, 7)], "ice", 4); c.poly([(7, 5), (14, 0), (13, 7)], "ice", 5)      # 뿔
    c.tube((2, 12), (12, 10), 5.5, 5, "ice", .05)                                        # 목
    c.ball(13, 10, 7, 6, "ice", .1)                                                      # 머리통
    c.tube((14, 9), (26, 10 - i), 4, 3, "ice", .15)                                       # 윗 주둥이
    c.tube((14, 14), (24, 15 + i * 3), 2.6, 2, "ice", -.3, hi=3)                            # 아래턱
    c.outline(P["ice"][0], k=.6)
    if i: c.put(c.pmask([(16, 12), (25, 12), (23, 16)]), "fire", 1)                        # 입속
    c.dot(15, 7, "ice", 0); c.dot(16, 7, "ice", 6); c.dot(25, 9 - i, "ice", 0)
    for k in range(3): c.dot(6 + k * 2, 16 + k, "ice", 6)
    return c.img()
def dscale(i, W=14):
    """용 몸통 마디 (0·1) · 꼬리 지느러미 (2)"""
    c = C(W, W)
    if i < 2:
        c.ball(7, 7.5, 5.6, 5.2, "ice", .05 if i == 0 else -.1)
        c.poly([(4, 3), (7, -1), (9, 3)], "ice", 5 if i == 0 else 4)
        c.outline(P["ice"][0], k=.6); c.dot(5, 9, "ice", 2); c.dot(8, 10, "ice", 2)
    else:
        c.poly([(13, 6), (2, 1), (5, 7), (1, 13)], "ice", 4); c.poly([(13, 6), (5, 7), (1, 13)], "ice", 2); c.outline(P["ice"][0], k=.6)
    return c.img()

# ================= 사슬·낫·뿌리 =================
def chain(i, W=16):
    """0 마주 본 고리 · 1 옆으로 선 고리 · 2 자물쇠"""
    c = C(W, W); X, Y = c.X - W / 2, c.Y - W / 2
    if i == 0:
        d = (X / 6) ** 2 + (Y / 4.2) ** 2; h = (X / 3.2) ** 2 + (Y / 1.4) ** 2; m = (d <= 1) & (h > 1)
        c.put(m, "gold", np.where(Y < -1, 5, np.where(Y < 1, 4, 2))); c.outline(P["gold"][0], k=.7)
    elif i == 1:
        c.tube((2.5, 8), (13.5, 8), 1.8, 1.8, "gold", .1); c.outline(P["gold"][0], k=.7)
    else:
        c.put(((np.hypot(X, Y + 2.5) < 4.2) & (np.hypot(X, Y + 2.5) > 2.3) & (Y < -1.5)), "steel", 4)
        c.poly([(2.5, 7), (13.5, 7), (13.5, 15), (2.5, 15)], "gold", 3)
        c.put((c.Y < 9) & (c.Y > 7) & (c.X > 2.5) & (c.X < 13.5), "gold", 5); c.put((c.Y > 13) & (c.Y < 15) & (c.X > 2.5) & (c.X < 13.5), "gold", 1)
        c.outline(P["gold"][0], k=.7); c.dot(8, 10, "gold", 0); c.dot(8, 11, "gold", 0); c.dot(7, 10, "gold", 0)
    return c.img()
def scythe(i, W=56, H=64):
    """보라 초승달 베기: 0 휘두르기 시작 · 1 가장 밝음 · 2 잔상 · 3 사라짐"""
    c = C(W, H); X, Y = c.X - 18, c.Y - 32; r1 = np.hypot(X, Y); r2 = np.hypot(X + 10, Y); th = np.arctan2(Y, X)
    span = (1.1, 2.5, 2.5, 2.3)[i]; th0 = (-1.25, -1.25, -1.15, -1.0)[i]
    m = (r1 < 30) & (r2 > 28) & (th > th0) & (th < th0 + span)
    depth = 30 - r1; fade = np.clip((th - th0) / span, 0, 1); fade = np.minimum(fade, 1 - fade) * 2
    lv = np.where(depth < 1.2, 6, np.where(depth < 2.6, 5, np.where(depth < 4.5, 4, np.where(depth < 7, 3, 2))))
    lv = np.where(fade < .35, lv - 1, lv); k = (1, 1, .75, .45)[i]
    c.put(m, "purple", lv, int(255 * k)); c.outline(P["purple"][1], al=int(170 * k))
    return c.img()
def root(i, W=18, H=50):
    """가시 덩굴: 나무껍질 줄기 + 가시 + 잎 (3칸 흔들림)"""
    c = C(W, H); ph = i * 2.1; pts = []
    for k in range(13):
        f = k / 12; pts.append((W / 2 + math.sin(f * 4.6 + ph * .3) * 3.2 * f, H - 1 - f * (H - 3)))
    for k in range(12):
        f = k / 12; c.tube(pts[k], pts[k + 1], 4.2 * (1 - f * .72) + .6, 4.2 * (1 - (f + 1 / 12) * .72) + .6, "bark", .1)
    for k in (3, 6, 9):
        x, y = pts[k]; sd = 1 if k % 2 else -1; w = 4.2 * (1 - k / 12 * .72)
        c.poly([(x + sd * (w - .5), y - 1.5), (x + sd * (w + 3.5), y - 3.5), (x + sd * (w - .5), y + 1)], "bone", 4)
    c.outline(P["bark"][0], k=.6)
    for k in (2, 5, 8, 10):
        x, y = pts[k]; sd = -1 if k % 2 else 1; w = 4.2 * (1 - k / 12 * .72)
        c.ball(x + sd * (w + 2.5), y - 1, 3, 1.6, "leaf", .1, ang=sd * .5)
    c.outline(P["leaf"][0], k=.6)
    for k in range(1, 11, 2):
        x, y = pts[k]; c.dot(x - 1, y, "bark", 5)
    return c.img()

# ================= 정령 동물 =================
def quad(c, pal, body, head, legs, tail, ears, eye, bias=0):
    """네발짐승 옆모습 (오른쪽을 봐요): 뒷다리 → 꼬리 → 몸 → 앞다리 → 머리 순서"""
    for (a, b, ra, back) in legs:
        if back: c.tube(a, b, ra, ra * .8, pal, bias - .25, hi=3)
    tail()
    c.ball(*body, pal, bias)
    for (a, b, ra, back) in legs:
        if not back: c.tube(a, b, ra, ra * .8, pal, bias)
    for e in ears: c.poly(e, pal, 4)
    c.ball(*head, pal, bias + .1)
def run_legs(i, hipx, shx, y0, y1, ln):
    """달리기 4칸: 다리 끝 위치"""
    sw = [(-1, 1), (-.3, .6), (1, -1), (.6, -.3)][i]
    L = []
    for back in (True, False):
        for k, x in enumerate((hipx, shx)):
            s = sw[k] * (1 if back else -1) * .8
            L.append(((x, y0), (x + s * ln * .55, y1 - abs(s) * 1.5), 1.9, back))
    return L
def cat(i, W=40, H=26):
    c = C(W, H); bob = (0, -1, 0, 1)[i]
    def tail():
        for k in range(6):
            f = k / 5; c.ball(8 - f * 5 + math.sin(f * 3 + i) * 1, 12 - f * 9 + bob, 2.2 - f * .6, 2.2 - f * .6, "cat", .1)
    quad(c, "cat", (17, 14 + bob, 9.5, 5.2), (29, 9 + bob, 5.6, 5), run_legs(i, 11, 23, 16 + bob, 24, 9), tail,
         [[(25, 6 + bob), (26.5, -.5 + bob), (29, 5 + bob)], [(29, 5 + bob), (31.5, -.5 + bob), (33, 6 + bob)]], None)
    c.outline(P["cat"][0], k=.6)
    c.dot(31, 8 + bob, "ice", 6); c.dot(32, 8 + bob, "ice", 4); c.dot(32, 9 + bob, "ice", 3); c.dot(34, 11 + bob, "pink", 4)
    c.ball(4, 3 + bob, 1.8, 1.8, "ice", .2); c.dot(3, 2 + bob, "ice", 6)
    return c.img()
def fox(i, W=44, H=26):
    c = C(W, H); bob = (0, -1, 0, 1)[i]
    def tail():
        X, Y = c.X, c.Y; t = 2 * math.pi * i / 4
        u = (X - 12) * -.85 + (Y - 13 - bob) * -.53; v = -(X - 12) * -.53 + (Y - 13 - bob) * -.85
        r = np.where(u > 0, 5.5 * np.clip(1 - u / 14, 0, 1) ** .6, np.sqrt(np.clip(25 - u * u, 0, None)))
        I = 1 - np.abs(v) / np.maximum(r, .1) + noise(X, Y, t, 7, W=W, H=H) * .35 - np.clip(u / 14, 0, 1) * .3
        c.energy(np.where(r > .3, I, -1), "fire", cut=(0, .14, .3, .46, .62, .8))
    quad(c, "orange", (20, 14 + bob, 10, 5.2), (33, 10 + bob, 5.2, 4.6), run_legs(i, 14, 26, 16 + bob, 24, 9), tail,
         [[(29, 7 + bob), (30, 0 + bob), (33, 6 + bob)]], None)
    c.tube((34, 11 + bob), (41, 12 + bob), 2.6, 1.4, "orange", .1)
    c.ball(23, 17 + bob, 6, 2.2, "white", .3)
    c.outline(P["orange"][0], k=.6)
    c.dot(35, 9 + bob, "crow", 0); c.dot(41, 11 + bob, "crow", 0); c.dot(36, 8 + bob, "white", 6)
    for k in range(3): c.dot(16 + k * 4, 8 + bob - (k % 2), "fire", 5)
    return c.img()
def crow(i, W=24, H=18):
    c = C(W, H); wy = (-6, 0, 5)[i]
    c.poly([(3, 9), (-1, 6), (0, 11)], "crow", 2)                                         # 꼬리
    c.poly([(9, 8), (13, 8), (7 + (wy < 0) * 1, 8 + wy), (4, 8 + wy * .6)], "crow", 1)        # 뒷 날개
    c.ball(10, 9, 6.5, 3.4, "crow", .1); c.ball(16.5, 7.5, 3.4, 3.2, "crow", .2)
    c.poly([(19, 6.5), (23.5, 8), (19, 9)], "gold", 4)
    c.poly([(8, 8), (14, 8), (11 + (wy < 0) * 2, 8 + wy * 1.2), (5, 8 + wy)], "crow", 4)     # 앞 날개
    c.outline(col=(6, 6, 12))
    c.dot(17, 6, "acid", 4); c.dot(17, 7, "acid", 6)
    return c.img()
def moth(i, W=24, H=20):
    c = C(W, H); ws = (1, .65, .18)[i]; X, Y = c.X, c.Y
    for sd in (-1, 1):
        cx = 12 + sd * 5.5 * ws
        c.ball(cx, 7, 5.4 * ws + .6, 5.2, "purple", .05 if sd < 0 else -.15)
        c.ball(12 + sd * 4 * ws, 14, 3.6 * ws + .6, 3.6, "purple", -.1)
    c.tube((12, 4), (12, 16), 1.6, 1.2, "crow", .3)
    c.outline(P["purple"][0], k=.5)
    if ws > .5:
        for sd in (-1, 1): c.dot(12 + sd * 5.5 * ws, 7, "pink", 5); c.dot(12 + sd * 5.5 * ws, 6, "white", 6)
    c.dot(11, 2, "purple", 5); c.dot(13, 2, "purple", 5)
    return c.img()
def bonehand(i, W=22, H=34):
    """땅에서 솟는 해골 손: 0 펼침 · 1 움켜쥠"""
    c = C(W, H)
    c.tube((9, 33), (9.5, 19), 1.9, 1.6, "bone"); c.tube((13, 33), (12.5, 19), 1.7, 1.5, "bone", -.1)   # 팔뼈 둘
    c.ball(11, 17.5, 4.6, 3, "bone", .1)                                                            # 손목·손바닥
    if i == 0:
        for k, (dx, ln, a) in enumerate([(-4, 9, -.5), (-1.6, 12, -.15), (1, 12.5, .05), (3.4, 10.5, .25)]):
            x0 = 11 + dx; y0 = 15; x1 = x0 + math.sin(a) * ln; y1 = y0 - math.cos(a) * ln
            c.tube((x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), 1.3, 1.2, "bone", .1); c.tube(((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1), 1.2, .9, "bone", .1)
        c.tube((7, 18), (2, 12), 1.4, 1, "bone", .05)
    else:
        c.ball(11, 12.5, 5, 4.2, "bone", .1)
        for k in range(4): c.dot(7.5 + k * 2.3, 10, "bone", 1); c.dot(7.5 + k * 2.3, 14.5, "bone", 2)
        c.tube((7, 16), (4, 12), 1.5, 1.2, "bone")
    c.outline(P["bone"][0], k=.6)
    for y in (22, 26, 30): c.dot(9, y, "bone", 2); c.dot(13, y + 1, "bone", 2)
    return c.img()
def flower(W=24, H=32):
    c = C(W, H)
    c.tube((12, 31), (12, 13), 1.4, 1.2, "leaf"); c.ball(7.5, 23, 4, 1.8, "leaf", .1, ang=.5); c.ball(16.5, 20, 4, 1.8, "leaf", 0, ang=-.5)
    for k in range(6):
        a = k * math.pi / 3 + .3; c.ball(12 + math.cos(a) * 5, 10 + math.sin(a) * 4.2, 4, 3.4, "pink", .1 - (math.sin(a) > 0) * .2, ang=a)
    c.ball(12, 10, 3, 2.8, "holy", .2)
    c.outline(P["pink"][0], k=.55)
    c.dot(11, 9, "holy", 6); c.dot(13, 11, "holy", 2)
    return c.img()
def shroom(W=24, H=28):
    c = C(W, H)
    c.tube((12, 27), (12, 15), 3.6, 3, "white", .1)
    c.ball(12, 12, 11, 8, "shroom", .05); c.put((c.Y > 13) & (c.al > 0) & (np.abs(c.X - 12) < 11) & (c.Y < 16) & (np.abs(c.X - 12) > 3.6), "shroom", 1)
    for x, y, r in ((7, 8, 2.2), (14, 6, 1.8), (17, 11, 1.6), (10, 12, 1.4)): c.ball(x, y, r, r * .8, "white", .3, lo=3)
    c.outline(P["shroom"][0], k=.55)
    c.dot(10, 20, "crow", 0); c.dot(14, 20, "crow", 0)
    return c.img()
def tornado(i, n=3, W=26, H=34):
    """모래 회오리: 띠가 돌아 올라가요"""
    c = C(W, H); X, Y = c.X, c.Y; f = (H - Y) / H; t = 2 * math.pi * i / n
    cx = W / 2 + np.sin(f * 5 + t) * 1.6 * f; hw = 2 + 10.5 * f ** 1.3 + noise(X, Y, t, 41, fx=(2, 3, 5), fy=(3, 5, 7), W=W, H=H) * 1.6
    rel = (X - cx) / hw; m = (np.abs(rel) <= 1) & ~((np.sin(Y * .9 - t * 2 + rel * 2.2) < -.75) & (np.abs(rel) > .7))
    band = np.sin(rel * 2.2 + Y * .9 - t * 2); lv = np.where(band > .45, 4, np.where(band > -.2, 3, 2)); lv = np.where(rel < -.55, lv + 1, np.where(rel > .6, lv - 1, lv))
    c.put(m, "sand", lv, np.where(np.abs(rel) > .8, 150, 230)); c.outline(P["sand"][0], al=150)
    for k in range(-3, 4): c.ball(W / 2 + k * 3 + math.sin(t + k) , H - 2, 2.2, 1.4, "sand", .2, lo=2)
    rs = np.random.RandomState(i)
    for k in range(5): c.dot(rs.randint(2, W - 2), rs.randint(1, H - 6), "sand", 1)
    return c.img()
def phoenix(i, W=56, H=36):
    """불사조: 불로 된 새가 불길 맨 앞을 날아가요 (날갯짓 4칸)"""
    c = C(W, H); X, Y = c.X, c.Y; t = 2 * math.pi * i / 4; wy = (-13, -5, 6, -3)[i]
    def sh(pts): return c.pmask(pts)
    m = np.zeros((H, W), bool); dist = np.zeros((H, W))
    body = ((X - 32) / 10) ** 2 + ((Y - 20) / 5) ** 2; head = ((X - 43) / 4.4) ** 2 + ((Y - 15) / 4) ** 2
    m |= body <= 1; m |= head <= 1
    wing = sh([(26, 18), (38, 18), (30 + (wy < 0) * 4, 18 + wy), (18, 18 + wy * .9)])
    tl = sh([(24, 18), (2, 13 + math.sin(t) * 2), (8, 19), (1, 25 + math.cos(t) * 2), (24, 22)])
    I = np.where(body <= 1, 1 - body * .6, 0); I = np.maximum(I, np.where(head <= 1, 1 - head * .5, 0))
    I = np.maximum(I, np.where(wing, .55, 0)); I = np.maximum(I, np.where(tl, .62 - (24 - X) / 40, 0))
    I = I + noise(X, Y, t, 13, fx=(2, 4, 6), fy=(1, 3, 5), W=W, H=H) * .22
    I = np.where(m | wing | tl, I, -1); c.energy(I, "fire", cut=(0, .14, .3, .46, .62, .82)); c.outline(P["fire"][0], al=210)
    c.poly([(46.5, 14), (52, 15.5), (46.5, 17)], "holy", 4); c.dot(44, 14, "crow", 0); c.dot(44, 13, "holy", 6)
    c.poly([(40, 11), (37, 5), (42, 10)], "fire", 4)
    return c.img()

# ================= 몬스터 기술 탄 (색은 게임에서 몬스터 색을 곱해요: 윗줄 = 물들일 층, 아랫줄 = 그대로 얹는 흰 빛·테두리) =================
def tinted(fn, n):
    tops, bots = [], []
    for i in range(n):
        a, b = fn(i); tops.append(a); bots.append(b)
    return [tops, bots]
def two(w, h):
    return C(w, h), C(w, h)
def needle(i, W=20, H=8):
    a, b = two(W, H)
    a.tube((3, 4), (14, 4), 1.3, 1.1, "white", .2); a.poly([(1, 1), (6, 4), (1, 7)], "white", 4)
    b.poly([(14, 2.4), (19.5, 4), (14, 5.6)], "steel", 5); b.dot(15, 3, "white", 6)
    a.outline(col=(14, 10, 20)); b.outline(col=(14, 10, 20))
    return a.img(), b.img()
def rock(i, W=14):
    a, b = two(W, W); X, Y = a.X - W / 2, a.Y - W / 2; ang = i * math.pi / 2 / 1; ca, sa = math.cos(ang), math.sin(ang)
    pts = [(W / 2 + 5.5 * math.cos(k * 1.05 + ang) * (1 + .2 * (k % 2)), W / 2 + 5 * math.sin(k * 1.05 + ang) * (1 + .2 * (k % 2))) for k in range(6)]
    m = a.pmask(pts); nx = X / 6; ny = Y / 6; lv = np.where(nx + ny < -.3, 5, np.where(nx + ny < .35, 3, 1))
    a.put(m, "white", lv); a.outline(col=(14, 10, 20)); b.dot(W / 2 - 2, W / 2 - 2, "white", 6)
    return a.img(), b.img()
def orb(i, W=14):
    a, b = two(W, W); X, Y = a.X - W / 2, a.Y - W / 2; r = np.hypot(X, Y); th = np.arctan2(Y, X); t = 2 * math.pi * i / 4
    edge = 5 + .8 * np.sin(5 * th + t) ; a.put(r < edge, "white", np.interp(r / edge, [0, .5, .8, 1], [5, 4, 3, 2]), 235)
    b.put(r < 2.6, "white", 6); b.put((np.abs(X) < .6) & (np.abs(Y) < 5.5 + (i % 2)), "white", 6, 150); b.put((np.abs(Y) < .6) & (np.abs(X) < 5.5 + (i % 2)), "white", 6, 150)
    return a.img(), b.img()
def fireball(i, W=22, H=14):
    a, b = two(W, H); X, Y = a.X, a.Y; t = 2 * math.pi * i / 4
    u = -(X - 16); v = Y - H / 2; r = np.where(u > 0, 5 * np.clip(1 - u / 15, 0, 1) ** .8, np.sqrt(np.clip(25 - u * u, 0, None)))
    I = 1 - np.abs(v) / np.maximum(r, .1) + noise(X, Y, t, 17, W=W, H=H) * .35 - np.clip(u / 15, 0, 1) * .45
    a.energy(np.where(r > .3, I, -1), "white", cut=(0, .14, .3, .5, .7, .9)); a.outline(col=(14, 10, 20), al=170)
    b.put(np.hypot(X - 16.5, Y - H / 2) < 2.2, "white", 6)
    return a.img(), b.img()

def build():
    out = {}
    out["flame"] = sheet(None, [[flame(p, i) for i in range(6)] for p in ("fire", "acid", "fox")])
    out["ember"] = sheet(None, [[ember(p, i) for i in range(6)] for p in ("fire", "lava", "holy")])
    out["bolt"] = sheet(None, [[bolt(p, s) for s in (3, 8, 15, 21)] for p in ("bolt", "volt")])
    out["meteor"] = sheet([meteor(i) for i in range(4)])
    out["sun"] = sheet([sun(i) for i in range(4)])
    out["lava"] = sheet([lava(i) for i in range(4)])
    out["shuriken"] = sheet([shuriken(i) for i in range(4)])
    out["spike"] = sheet([spike(v) for v in range(3)])
    out["prison"] = sheet([prison(i) for i in range(2)])
    out["snowball"] = sheet([snowball(i) for i in range(4)])
    out["dragon"] = sheet([dragon_head(i) for i in range(2)])
    out["dscale"] = sheet([dscale(i) for i in range(3)])
    out["chain"] = sheet([chain(i) for i in range(3)])
    out["scythe"] = sheet([scythe(i) for i in range(4)])
    out["root"] = sheet([root(i) for i in range(3)])
    out["phoenix"] = sheet([phoenix(i) for i in range(4)])
    out["cat"] = sheet([cat(i) for i in range(4)])
    out["fox"] = sheet([fox(i) for i in range(4)])
    out["crow"] = sheet([crow(i) for i in range(3)])
    out["moth"] = sheet([moth(i) for i in range(3)])
    out["bonehand"] = sheet([bonehand(i) for i in range(2)])
    out["flower"] = sheet([flower()]); out["shroom"] = sheet([shroom()])
    out["tornado"] = sheet([tornado(i) for i in range(3)])
    out["m_needle"] = sheet(None, tinted(needle, 1)); out["m_rock"] = sheet(None, tinted(rock, 4))
    out["m_orb"] = sheet(None, tinted(orb, 4)); out["m_fire"] = sheet(None, tinted(fireball, 4))
    return out

if __name__ == "__main__":
    o = build()
    if sys.argv[1] == "--view":
        K = 4; ims = list(o.items()); W = max(v.width for _, v in ims) * K + 20; H = sum(v.height * K + 12 for _, v in ims)
        v = Image.new("RGBA", (W, H), (30, 38, 66, 255)); y = 0
        for k, im in ims: v.alpha_composite(im.resize((im.width * K, im.height * K), Image.NEAREST), (10, y)); y += im.height * K + 12
        v.save(sys.argv[2])
    else:
        d = os.path.join(sys.argv[1], "c"); os.makedirs(d, exist_ok=True)
        for k, im in o.items(): im.save(os.path.join(d, k + ".png"))
