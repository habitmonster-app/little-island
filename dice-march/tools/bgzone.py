# 다이스 원정대 촘촘한 배경 2~6구역 (독안개숲 moss, 사막 sand, 서리벌판 snow, 용암바위 lava, 묘지 grave)
# 사용: python3 bgzone.py <assets/a/bg> [지역...]   1구역 그림(grass_cloud, grass_tower)을 색만 바꿔 쓰니 bghd.py --game 을 먼저 돌려요
import sys, os, math
import numpy as np
from PIL import Image
from bghd import W, GT, Z, hx, ramp, pal, noise, Can, foliage, trunk, oak, pine
H = GT; TW, TH = 1080, 230; MW, MH = 840, 90
def grid(w, h): y, x = np.mgrid[0:h, 0:w].astype(float); return y, x
def fill(c, m, col): c.c[m] = col[m] if np.ndim(col) == 3 else col; c.a[m] = 1
def haze(c, y0, y1, col, k):
    y, _ = grid(c.w, c.h); f = np.clip((y - y0) / (y1 - y0), 0, 1)[..., None] * k; c.c = c.c * (1 - f) + hx(col) * f
def poly(c, pts, R, lvf):
    """다각형: lvf(x, y) → 밝기"""
    ys = [p[1] for p in pts]; xs = [p[0] for p in pts]; y, x = np.mgrid[int(min(ys)):int(max(ys)) + 1, int(min(xs)):int(max(xs)) + 1].astype(float); m = np.zeros(x.shape, bool); n = len(pts)
    for i in range(n):
        (a, b), (d, e) = pts[i], pts[(i + 1) % n]
        if b != e: m ^= ((b > y) != (e > y)) & (x < (d - a) * (y - b) / (e - b) + a)
    c.put(x[m].astype(int), y[m].astype(int), pal(R, lvf(x[m], y[m])))
def ball(c, X, Y, rx, ry, R, b=0, top=None):
    y, x = np.mgrid[int(-ry) - 1:int(ry) + 2, int(-rx) - 1:int(rx) + 2]; u, v = x / rx, y / ry; q = u * u + v * v; e = (q <= 1) & ((y + Y < top) if top is not None else True); nz = np.sqrt(np.clip(1 - q, 0, 1)); l = 1.3 + (-.5 * u - .7 * v + .5 * nz) * 2.9 + b; c.put(x[e] + int(X), y[e] + int(Y), pal(R, l[e]))
def dead(c, x, y, h, R, rs, w=None, an=-1.57, dep=0):
    """앙상한 나무: 휘며 갈라지는 가지"""
    w = w or h * .075 + 1; ln = h * (.5 if dep == 0 else .62); X, Y, a = x, y, an; bend = rs.uniform(-.012, .012)
    for i in range(int(ln)):
        t = i / ln; r = w * (1 - t * .45) * (1 + (max(0, .16 - t) * 4 if dep == 0 else 0)); q = np.arange(int(-r), int(r) + 1); nx, ny = -math.sin(a), math.cos(a); l = 2.5 + (q * nx * -1.1 + q * ny * -1.0) / max(1, r) * 1.4 + (rs.rand(len(q)) - .5) * .8; c.put((X + q * nx).astype(int), (Y + q * ny).astype(int), pal(R, l)); X += math.cos(a); Y += math.sin(a); a += bend + rs.uniform(-.07, .07)
        if dep < 4 and i > ln * .45 and rs.rand() < .055 and w > 1.2: dead(c, X, Y, h * .42, R, rs, w * .5, a + rs.choice([-1, 1]) * rs.uniform(.5, 1.0), dep + 1)
    if dep < 5 and w > .7: [dead(c, X, Y, h * .56, R, rs, w * .56, a + s * rs.uniform(.25, .65), dep + 1) for s in (-1, 1)]
def rock(c, X, Y, rx, ry, R, rs, top=None, tr=None):
    y, x = np.mgrid[int(-ry):4, int(-rx) - 2:int(rx) + 3]; u, v = x / rx, y / ry; s = rs.rand() * 6; e = (np.abs(u) ** 1.7 + np.abs(np.minimum(v, 0)) ** 1.7) < 1 + .13 * np.sin(u * 6 + s); fc = np.sin(u * 5 + v * 4 + s) > .1; l = 2.5 - u * 1.4 - v * 1.1 - fc * .8; c.put(x[e] + int(X), y[e] + int(Y), pal(R, l[e]))
    if tr is not None: m = e & (v < -.5 + np.sin(x * .8 + s) * .14); c.put(x[m] + int(X), y[m] + int(Y), pal(tr, 4.2 - u[m] * 1.3))
def spire(c, X, Y, w, h, R, rs, crack=None):
    k = rs.uniform(-.25, .25); P = [(X - w, Y), (X - w * .7, Y - h * .45), (X - w * .3 + k * w, Y - h * .8), (X + k * w * 2, Y - h), (X + w * .35 + k * w, Y - h * .66), (X + w * .75, Y - h * .35), (X + w, Y)]; md = X + k * w * .6
    poly(c, P, R, lambda x, y: 3.3 - (x > md + np.sin(y * .22 + X) * 2) * 1.5 - (np.sin(x * .9 + y * .35) > .8) * .7 + (np.abs(x - md) < 1.2) * .5)
    if crack is not None:
        x, y = X + k * w, Y - h * .7
        while y < Y - 2: c.put(np.array([int(x), int(x) + 1]), np.array([int(y)] * 2), pal(crack, np.array([3.4, 2.2]))); y += 1; x += rs.choice([-1, 0, 0, 1])
def crystal(c, X, Y, h, R, rs, n=4):
    for i in np.argsort(-np.abs(np.arange(n) - n / 2)): a = (i - (n - 1) / 2) * .3 + rs.uniform(-.06, .06); q = h * (1 - abs(i - (n - 1) / 2) * .2) * rs.uniform(.8, 1.05); w = q * .15 + 1; dx, dy = math.sin(a), -math.cos(a); px, py = -dy, dx; tx, ty = X + i * 2 + dx * q, Y + dy * q; mx, my = X + i * 2 + dx * q * .72, Y + dy * q * .72; poly(c, [(X + i * 2 - px * w, Y - py * w), (mx - px * w, my - py * w), (tx, ty), (mx + px * w, my + py * w), (X + i * 2 + px * w, Y + py * w)], R, lambda x, y: 3.6 - (((x - X - i * 2) * px + (y - Y) * py) > 0) * 1.5 + ((x + y).astype(int) % 11 == 0) * .8 - (y > Y - 5) * .7)
def dots(sky, rs, n, k=1.0):
    for i in range(n): X, Y = rs.randint(W), int(rs.rand() ** 1.2 * H * .75); sky[Y, X] += (np.array([255, 240, 220]) if rs.rand() < .3 else np.array([210, 222, 255])) * rs.uniform(.15, .7) * (1 - Y / H) * k
def moon(sky, mx, my, R, col, glow, k=1.0):
    y, x = grid(W, H); d = np.hypot(x - mx, y - my)
    for q, a in ((8, .06), (5.2, .07), (3.2, .10), (2.1, .15), (1.45, .2)): sky += np.clip(1 - d / (q * R), 0, 1)[..., None] ** 1.3 * hx(glow) * a * 1.5 * k
    m = d <= R; nx, ny = (x - mx) / R, (y - my) / R; ml = 4.4 - np.clip(nx * .9 + ny * .7, 0, 2) * 1.5 - (noise(W, H, 60, 65, np.random.RandomState(11)) > .6) * 1.0
    for (a, b, q) in ((-.3, -.25, .2), (.28, .1, .27), (-.12, .42, .17), (.42, -.42, .13), (-.6, .15, .11)): e = np.hypot(nx - a, ny - b); ml -= (e < q) * .9; ml += ((e >= q) & (e < q + .06)) * .4
    sky[m] = pal(ramp(col), ml)[m]
def sky_(stops):
    y, x = grid(W, H); t = np.round(y / H * 150) / 150; return np.dstack([np.interp(t, [a for a, _ in stops], [hx(b)[k] for _, b in stops]) for k in range(3)])
def peaks(c, layers):
    """먼 산: (씨앗, 높이, 들쭉날쭉, 색, 눈 모자, 안개색)"""
    for (seed, base, amp, R, snow, hz) in layers:
        q = np.random.RandomState(seed); pk = []; X = 0; w, h = c.w, c.h
        while X < w: pk.append((X, base - amp * q.uniform(.2, 1), q.uniform(.7, 1.05))); X += q.uniform(34, 70)
        yy, xx = grid(w, h); ho = np.full((h, w), 999.); h2 = ho.copy(); side = np.zeros((h, w)); py_ = np.zeros((h, w)); nn = noise(w, h, 70, 24, q)
        for (px, py, sl) in pk: dx = (xx - px + w / 2) % w - w / 2; top = py + np.abs(dx) * sl + (nn - .5) * 13; b = top < ho; h2 = np.where(b, ho, np.minimum(h2, top)); ho = np.where(b, top, ho); py_ = np.where(b, py, py_); side = np.where(b, np.where(dx + (nn - .5) * 26 + (yy - py) * .25 < 0, 2.8, 1.5), side)
        side = 2.1 + (side - 2.1) * np.clip((h2 - ho) / 20, 0, 1)   # 두 봉우리가 만나는 골짜기는 세로 줄이 안 생기게 부드럽게
        e = yy > ho; col = pal(R, side + (nn - .5) * 1.3 + ((yy - ho) < 2) * .6)
        if snow is not None: sn = (yy - py_) < 30 + np.sin(xx * .5) * 6 + (nn - .5) * 26; col = np.where(sn[..., None], pal(snow, side + 1.2 + (nn - .5)), col)
        k = (.18 + np.clip((yy - base + 10) / 60, 0, 1) * .62)[..., None]; col = col * (1 - k) + hx(hz) * k; fill(c, e, col)
def ground(SO, top, edge, SR, rs, blades, extra=None, veins=None, roots=None, waves=(40, 104, 186, 276)):
    GW, DH = 720, 562; c = Can(GW, DH); yy, xx = grid(GW, DH); n1 = noise(GW, DH, 56, 40, rs); n2 = noise(GW, DH, 220, 150, rs)
    wv = lambda k, a: np.sin(xx / GW * 6.283 * k + a) * 5 + np.sin(xx / GW * 6.283 * (k * 3 + 1) + a) * 2.5 + (n1 - .5) * 10
    lay = np.zeros((DH, GW))
    for i, b in enumerate(waves): e = yy + wv(3 + i, i * 2); lay += e > b; lay = np.where(np.abs(e - b) < 1.6, lay - .7, lay)
    c.c = pal(SO, 3.05 - lay * .6 + (n1 - .5) * 1.5 + (n2 - .5) * 1.2); c.a[:] = 1
    if veins is not None:
        for i in range(16):
            X, Y = float(rs.randint(GW)), float(rs.randint(14, 220)); a = rs.uniform(-.6, .6); ln = rs.randint(30, 110)
            for k in range(ln): X += math.cos(a); Y += math.sin(a); a += rs.uniform(-.35, .35) - a * .05; t = math.sin(k / ln * 3.14); q = np.arange(-2, 3); Y = max(9, Y); c.put((X + q).astype(int), np.full(5, int(Y)), pal(veins, np.array([.6, 1.8, 3.6, 1.8, .6]) * t + .4)); c.put(np.array([int(X)]), np.array([int(Y) - 1]), pal(veins, np.array([2.4 * t])))
    if roots is not None:
        for i in range(24):
            X, Y = float(rs.randint(GW)), 12.; a = 1.57 + rs.uniform(-.5, .5); w = rs.uniform(1, 2.6); ln = rs.uniform(24, 90)
            for k in range(int(ln)): X += math.cos(a); Y += math.sin(a); a += rs.uniform(-.2, .2) + (1.57 - a) * .04; q = np.arange(max(1, round(w * (1 - k / ln)) + 1)); c.put((X + q).astype(int), np.full(len(q), int(Y)), pal(roots, 3.4 - q * 1.1))
    for (k, y0, y1, a, b, dk) in ((30, 18, 60, 1.5, 3, 0), (40, 50, 160, 2, 6, .3), (50, 160, 550, 3, 9, 1)):
        for i in range(k): X, Y = rs.randint(GW), rs.randint(y0, y1); rx = rs.uniform(a, b); ry = rx * rs.uniform(.5, .75); q, p = np.mgrid[int(-ry) - 1:int(ry) + 2, int(-rx) - 1:int(rx) + 2]; u, v = p / rx, q / ry; d = u * u + v * v; o = d < 1.5; c.put(p[o] + X, q[o] + Y, SO[0]); e = d < 1; c.put(p[e] + X, q[e] + Y, pal(SR * .9, 2.6 - dk - u[e] * 1.5 - v[e] * 1.7))
    if extra: extra(c, rs)
    ed = edge[0] + np.round(noise(GW, 1, 60, 1, rs)[0] * edge[1] + (np.arange(GW) % 5 == 0) * edge[2]).astype(int)
    for X in range(GW): Y = np.arange(ed[X]); c.put(np.full(len(Y), X), Y, pal(top, 4.2 - Y * (3.4 / (edge[0] + edge[1])) + (n2[Y, X] - .5) * 1.6)); c.put(np.array([X, X]), np.array([ed[X], ed[X] + 1]), SO[0])
    B = Can(GW, 26)
    for (n, lo, hi, R) in blades:
        for i in range(n):
            X = rs.randint(GW); h = rs.uniform(lo, hi); b = rs.uniform(-.5, .5)
            for j in range(int(h)): t = j / h; B.put(np.array([int(X + b * j * t)]), np.array([25 - j]), pal(R, np.array([1.4 + t * 3.4])))
    return c, B
def mist(col, k=.34, seed=4):
    rs = np.random.RandomState(seed); fy, fx = np.mgrid[0:60, 0:720]; g = np.zeros((60, 720))
    for q in range(1, 6): g += np.sin(fx / 720 * 2 * math.pi * q * 2 + rs.rand() * 6 + fy * .05 * q) / q
    fa = np.round(np.clip(.5 + g * .22, 0, 1) * np.sin(fy / 60 * math.pi).clip(0) ** 1.5 * k * 14) / 14; return Image.fromarray(np.dstack([np.full((60, 720), v) for v in hx(col)] + [fa * 255]).astype(np.uint8), "RGBA")
def remap(im, R, k=1.0, keep=False, a=1.0):
    """1구역 그림의 밝기를 다른 색 단계로. keep 이면 불빛(노란 창)은 그대로"""
    q = np.array(im).astype(float); l = (q[..., 0] * .3 + q[..., 1] * .5 + q[..., 2] * .2) / 215; c = pal(R, np.clip(l * (len(R) - 1) * k, 0, len(R) - 1)); 
    if keep: w = (q[..., 0] > q[..., 2] + 40); c[w] = q[..., :3][w]
    return Image.fromarray(np.dstack([c, q[..., 3] * a]).clip(0, 255).astype(np.uint8), "RGBA")
def scatter(rs, n, w, gap): 
    o = []; X = rs.uniform(0, gap)
    while X < w - gap * .3: o.append(X); X += gap * rs.uniform(.6, 1.4)
    return o
# ================= 지역 =================
def moss(rs):
    s = sky_([(0, "06100f"), (.3, "0c1f1f"), (.6, "173634"), (.82, "2f5c4c"), (1, "79a07a")]); dots(s, rs, 120, .6); moon(s, 408, 250, 17, "6a9a70 8ab88a a8d0a0 c4e4b4 e0f6cc f4ffe8", "a8f0b0", .7)
    far = Can(900, 200); yy, xx = grid(900, 200)
    for (dy, col, n) in ((0, "3f6d5c", 26), (1, "2f5a4e", 20)):        # 안개 속 거대한 나무 기둥
        R = ramp("%s %s %s" % (col, col, col)); r = np.random.RandomState(5 + dy)
        for i in range(n): dead(far, i * 900 / n + r.uniform(-14, 14), 199, r.uniform(110, 170) - dy * 20, R, r, w=r.uniform(3, 6))
        haze(far, 60, 200, "79a07a", .55)
    mid = Can(MW, MH); L = ramp("0e2622 16382e 22503c 34684a 558a5c 80ac74"); T = ramp("0c1a1a 162826 223a34 345046")
    for i in range(46): (oak if rs.rand() < .6 else pine)(mid, i * MW / 46 + rs.uniform(-8, 8), 89, rs.uniform(34, 66) * Z, L, T, rs)
    haze(mid, 20, 90, "6f9a78", .6)
    t = Can(TW, TH); T3 = ramp("0e1214 1a2220 2a3630 3e4e40 5a6e54 86987a"); LA = ramp("07181a 0c2824 143c30 20583c 3c7e48 72ac58 b4dc80"); LB = ramp("0c1820 142c34 1e4646 30665a 509074 8abc90 c0e4ac"); PU = ramp("1e0e30 3a1a56 5e2c86 8a48b4 b87adc e8baf8"); ST = ramp("3a3448 5c5468 88809a b4aebe dcd6da ffffff"); GL = ramp("1a4a2a 3a8a3a 7ad04a c0ff7a f0ffc0")
    for X in scatter(rs, 0, TW, 92): h = rs.uniform(72, 104) * Z; oak(t, X, 228, h, LA if rs.rand() < .6 else LB, T3, rs); [t.put(np.full(q, int(X + d)), int(228 - h * .5) + np.arange(q), pal(LA, 3.4 - np.arange(q) / q * 2.2)) for d, q in zip(rs.uniform(-h * .36, h * .36, 9), rs.randint(8, 24, 9))]      # 늘어진 이끼
    for X in scatter(rs, 0, TW, 74):       # 빛나는 큰 버섯
        h = rs.uniform(20, 48) * Z; w = h * .34; [t.put((X + math.sin(j * .06) * 2 + np.arange(-2, 3)).astype(int), np.full(5, 228 - j), pal(ST, np.array([3.6, 3.2, 2.6, 1.9, 1.2]))) for j in range(int(h))]; ball(t, X, 228 - h, w + 3, w * .72, PU, .1, 229 - h); t.put(np.arange(int(X - w - 1), int(X + w + 2)), np.full(int(X + w + 2) - int(X - w - 1), int(229 - h)), GL[3]); [t.put(np.array([int(X + a * w), int(X + a * w) + 1]), np.array([int(228 - h - b * w)] * 2), GL[3]) for a, b in ((-.5, .3), (0, .55), (.45, .25), (-.1, .2))]
    for i in range(34): X = rs.randint(TW); q = rs.uniform(4, 8); foliage(t, [(X, 227 - q * .3, q * 1.3, q * .8)], [LA, LB][rs.randint(2)], rs, base=-.3)
    t.outline(hx("050c0e"), .8); haze(t, 170, 230, "163a30", .22); SR = ramp("121a20 202c30 34464a 506668 789090 a8bcb4")
    g, b = ground(ramp("0e0d12 1a1a20 28302e 3a463a 50604a 6e8060"), LA, (7, 6, 2), SR, rs, [(420, 2, 6, LA), (60, 4, 9, LB), (30, 3, 5, PU)], roots=ramp("0e1214 1a2220 2a3630 3e4e40 5a6e54"), extra=lambda c, r: [ball(c, r.randint(720), r.randint(30, 280), a, a, GL, .4) for a in r.uniform(1, 2.6, 26)])
    return s, far, mid, t, g, b, ramp("1c3c38 2c5248 44705e 648e74 8caf8c b4cfa6"), .8, ramp("0c1c20 16302e 24483f 386354 578470 86ac8c b8d4ac"), mist("9ad8a0", .5)
def sand(rs):
    s = sky_([(0, "150f2c"), (.3, "35204c"), (.55, "6e3658"), (.76, "b65a56"), (.92, "e89660"), (1, "f8cc8a")]); dots(s, rs, 170, .8); moon(s, 128, 420, 30, "e88a4a f4a45a fcc070 ffd88c ffe8ac fff6d0", "ffb070", .8)
    far = Can(900, 200); yy, xx = grid(900, 200); q = np.random.RandomState(8); R = ramp("5a2c4a 7a3c50 9c5456 c07460 dc9a70 f0be88")
    for (X, w, h) in ((90, 70, 74), (250, 44, 52), (470, 90, 84), (640, 40, 46), (790, 66, 66)):       # 층진 바위산
        for j in range(h): r = w * (.5 + .07 * (j // 14) + .5 * max(0, j / h - .55) + .012 * math.sin(j * 1.7)); a = np.arange(int(X - r), int(X + r)); u = (a - X) / r; far.put(a, np.full(len(a), 199 - h + j - 30), pal(R, 3.2 - (u > .1 + .1 * np.sin(j * .3)) * 1.3 - (j % 9 < 2) * .7))
    haze(far, 60, 190, "e89660", .5); du = 150 + np.sin(xx / 900 * 6.283 * 3) * 12 + np.sin(xx / 900 * 6.283 * 7 + 1) * 5; sl = np.cos(xx / 900 * 6.283 * 3) * .8 + np.cos(xx / 900 * 6.283 * 7 + 1); fill(far, yy > du, pal(ramp("8a4654 a85e58 c87c60 e09c70 f0ba84"), 2.2 - sl * .9)); haze(far, 150, 200, "f0b070", .4)
    mid = Can(MW, MH); P = ramp("5a3048 7c4450 a05e54 c4805e e0a474 f4c894"); yy, xx = grid(MW, MH)
    for (X, h) in ((120, 56), (190, 34), (520, 66), (610, 40), (760, 30)): poly(mid, [(X - h * .95, 89), (X, 89 - h), (X + h * .95, 89)], P, lambda x, y: 3.8 - (x > X + (y - 89 + h) * .22) * 1.9 - (y.astype(int) % 5 == 0) * .5 - ((x + (y // 5) * 4).astype(int) % 9 == 0) * .3)
    for X in (30, 48, 66, 300, 318, 350, 410): h = rs.randint(22, 40); poly(mid, [(X - 3, 89), (X - 3, 89 - h), (X + 3, 89 - h), (X + 3, 89)], P, lambda x, y: 3.6 - (x - X + 3) * .36); poly(mid, [(X - 5, 89 - h), (X - 5, 86 - h), (X + 5, 86 - h), (X + 5, 89 - h)], P, lambda x, y: 4 - (x - X) * .15)
    haze(mid, 10, 90, "e0986a", .5)
    t = Can(TW, TH); G = ramp("0e1c1c 183024 28482e 40663a 668a48 98b464 cce08a"); T3 = ramp("24141c 3c2226 5c3830 805640 a87c58 d0a87c"); SR = ramp("3a1e2c 5a3038 804a42 a86c52 cc946a ecc08c"); CO = ramp("4a2c38 6e4846 96705c c09a78 e0c09a f8e4c0")
    for X in scatter(rs, 0, TW, 150):       # 야자수
        h = rs.uniform(74, 104) * Z; k = rs.uniform(-.3, .3); 
        for j in range(int(h)): q = np.arange(-2 - (j < 6), 3 + (j < 6)); t.put((X + k * j * j / h * .8 + q).astype(int), np.full(len(q), 228 - j), pal(T3, 3.4 - q * .7 - (j % 5 == 0) * 1.1))
        ex, ey = X + k * h * .8, 228 - h
        for a in np.concatenate([np.linspace(3.5, 5.9, 6), np.linspace(2.7, 6.7, 7)]):
            L = h * .42
            for j in range(int(L)): u = j / L; px, py = ex + math.cos(a) * j, ey + math.sin(a) * j * .7 + u * u * L * .62; w = int(5 * math.sin(u * 2.9 + .2)) + 1; t.put(np.full(w, int(px)) , int(py) + np.arange(w), pal(G, 4.4 - np.arange(w) * .8 - (j % 3 == 0) * .9 - (a % 6.28 < 4.7) * -.3 - (math.cos(a) > 0) * .9))
        [ball(t, ex + d, ey + 3, 2.4, 2.4, T3, .3) for d in (-3, 1, 4)]
    for X in scatter(rs, 0, TW, 66):
        k = rs.rand(); 
        if k < .5:       # 선인장
            h = rs.uniform(24, 46) * Z; 
            def arm(x, y0, y1, r): [t.put((x + np.arange(-r, r + 1)).astype(int), np.full(2 * r + 1, y), pal(G, 4.0 - (np.arange(-r, r + 1) + r) / (2 * r) * 2.6 - (np.arange(2 * r + 1) % 2) * .7 + (y == y0) * .5)) for y in range(int(y0), int(y1))]
            arm(X, 228 - h, 228, 3)
            for sg, q in ((-1, .55), (1, .68)): y = 228 - h * q; arm(X + sg * 8, y - h * .3, y, 2); [t.put((X + sg * np.arange(3, 9)).astype(int), np.full(6, int(y - d)), pal(G, np.full(6, 2.6 + d * .4 - (sg > 0)))) for d in range(4)]
        elif k < .75: rock(t, X, 227, rs.uniform(8, 20), rs.uniform(9, 20), SR, rs)
        else:       # 부서진 기둥
            h = rs.uniform(22, 50) * Z; poly(t, [(X - 6, 228), (X - 6, 228 - h), (X - 2, 225 - h), (X + 2, 230 - h), (X + 6, 226 - h), (X + 6, 228)], CO, lambda x, y: 3.9 - (x - X + 6) / 12 * 2.5 - ((x - X).astype(int) % 4 == 0) * .8 - ((228 - y).astype(int) % 14 == 0) * .8); poly(t, [(X - 8, 228), (X - 8, 224), (X + 8, 224), (X + 8, 228)], CO, lambda x, y: 4 - (x - X + 8) * .14)
    for i in range(26): rock(t, rs.randint(TW), 227, rs.uniform(3, 8), rs.uniform(2, 5), SR, rs)
    t.outline(hx("1e0e18"), .8); haze(t, 180, 230, "a85e48", .25); TO = ramp("6a3a38 8e5a42 b4804e d8a868 f0ca88 fce8b4 fff6d4"); DG = ramp("4a3420 7a5a2e b08c48 dcc078 f4e4a8")
    def bones(c, r):
        for i in range(8): X, Y = r.randint(720), r.randint(40, 240); [c.put(np.arange(int(X + j * 3), int(X + j * 3) + 2), np.full(2, int(Y - math.sin(j * .5) * 5)), hx("e8d4b0")) for j in range(6)]; ball(c, X - 4, Y, 3, 2.6, ramp("8a7058 b89c7c e0c8a4 f8ecd0"))
    g, b = ground(ramp("241420 3e2430 64403a 92664a bc8e60 dcb480"), TO, (7, 5, 0), SR, rs, [(90, 2, 6, DG), (24, 4, 10, DG)], extra=bones, waves=(30, 78, 140, 210, 290))
    return s, far, mid, t, g, b, ramp("6a3452 8e4a58 b46a62 d89074 f0b48c fcd4a8"), .9, ramp("3a1e3c 562c48 7a4052 a05c5a c47e66 e0a47c f4cc9c"), mist("f0c088", .36)
def snow(rs):
    s = sky_([(0, "050a1e"), (.3, "0c1c40"), (.58, "1c3a6a"), (.8, "4470a0"), (.94, "84aacb"), (1, "bcd4e4")]); dots(s, rs, 360, 1.1); moon(s, 420, 210, 16, "8098c0 a4b8d8 c4d4e8 e0eaf4 f4faff ffffff", "c0dcff", .9); y, x = grid(W, H)
    for (y0, a, col, k) in ((190, 0, "3af0a8", .34), (240, 2, "5ab8f0", .26), (150, 4, "a07af0", .22)):       # 오로라
        c0 = y0 + np.sin(x * .012 + a) * 34 + np.sin(x * .031 + a) * 12; v = np.where(y < c0, np.exp(-((y - c0) / 52) ** 2), np.exp(-((y - c0) / 9) ** 2)) * (.62 + .38 * np.sin(x * .19 + np.sin(x * .05) * 3)) * (.6 + .4 * np.sin(x * .014 + a)); s += (np.round(v * 12) / 12)[..., None] * hx(col) * k
    far = Can(900, 200); SN = ramp("5a7ca8 7a9cc4 a4c0dc cfe0f0 eef6fc ffffff"); peaks(far, [(3, 140, 46, ramp("34507e 456494 5e80ac 80a0c4 a4bed8"), SN, "a4c0d8"), (9, 168, 26, ramp("283f6c 385484 4e6e9e 6e90b8 94b0cc"), SN, "a4c0d8")])
    def spine(c, X, Y, h, L, T, r):       # 눈 얹힌 침엽수
        k0 = c.a.copy(); pine(c, X, Y, h, L, T, r); n = int(h / 11) + 2
        for i in range(n):
            q = 1 - i / n; w = h * .25 * q + 2; cy = Y - h * .1 - h * .86 * (1 - q)
            for u in np.linspace(-.95, .8, int(w * 2.6)): d = r.rand() * h * .045; c.put((X + u * w + np.arange(2)).astype(int), np.full(2, int(cy + abs(u) * h * .05 - h * .04 - d)), pal(SN, np.full(2, 4.6 - (u + .9) * 1.5)))
    L2 = ramp("1c3454 284868 3a6080 54809c 7ea6bc a8c8d8"); T2 = ramp("1a2c48 26405c 365470 4a6c84"); mid = Can(MW, MH)
    for i in range(60): spine(mid, i * MW / 60 + rs.uniform(-8, 8), 89, rs.uniform(26, 68) * Z, L2, T2, rs)
    haze(mid, 14, 90, "9cbcd4", .58)
    t = Can(TW, TH); T3 = ramp("141222 26203a 40344e 604e64 8a7484 b8a4ac"); L = ramp("08182c 10283e 1a3e54 2a5a6c 4a8290 80b0b4 bcdcd8"); IC = ramp("1e4a86 3a7ac0 66aee4 9cdcfa d4f6ff ffffff"); SR = ramp("1e2844 34446a 526890 7c94b4 aac0d4 dce8f0")
    for X in scatter(rs, 0, TW, 52): spine(t, X, 228, rs.uniform(50, 100) * Z, L, T3, rs)
    for X in scatter(rs, 0, TW, 118): crystal(t, X, 228, rs.uniform(22, 44) * Z, IC, rs, rs.randint(3, 6))
    for i in range(16): rock(t, rs.randint(TW), 227, rs.uniform(6, 15), rs.uniform(5, 12), SR, rs, tr=SN)
    for i in range(30): X = rs.randint(TW); q = rs.uniform(6, 16); ball(t, X, 229, q, q * .42, SN, .2, 229)
    t.outline(hx("0a1428"), .8); haze(t, 180, 230, "5a80a8", .18)
    g, b = ground(ramp("101a36 1c2c52 2e4674 486698 6c8cb8 98b4d2"), SN, (9, 7, 1), SR, rs, [(46, 2, 5, SN), (30, 3, 7, IC)], extra=lambda c, r: [crystal(c, r.randint(720), r.randint(60, 300), r.uniform(9, 20), IC * .85, r, r.randint(2, 5)) for i in range(16)])
    return s, far, mid, t, g, b, ramp("34547e 4c70a0 6e92bc 98b4d4 c0d4e8 e4f0fa"), 1, ramp("16264a 223a62 34527e 5072a0 7698be a4c0d8 d8e8f4"), mist("d4e8f8", .42)
def lava(rs):
    s = sky_([(0, "0a0610"), (.3, "1c0c18"), (.58, "3e141e"), (.8, "7e2a22"), (.94, "c8562a"), (1, "f09a44")]); dots(s, rs, 70, .5); y, x = grid(W, H); n = noise(W, H, 6, 12, rs) * .6 + noise(W, H, 17, 34, rs) * .4; k = np.clip((n - .5) * 3, 0, 1) * np.clip(1 - np.abs(y - 330) / 260, 0, 1); s = s * (1 - np.round(k * 8)[..., None] / 8 * .5) + hx("2a1420") * np.round(k * 8)[..., None] / 8 * .5; moon(s, 112, 210, 18, "a02a20 c03e26 dc5a30 f07c40 ffa45c ffd090", "ff6a3a", .8)
    LV = ramp("5a1410 a82a14 e8561c ff9430 ffd060 fff4b8"); far = Can(900, 200); peaks(far, [(5, 150, 30, ramp("3a1a24 4e222a 6a2e30 8c4038 b05a42"), None, "c8582e")]); yy, xx = grid(900, 200); nn = noise(900, 200, 80, 30, rs)
    for (X, h, w) in ((210, 150, 120), (650, 118, 96)):       # 화산
        dx = xx - X; top = 200 - h + np.abs(dx) ** 1.0 * (h / w) * .98 + (nn - .5) * 9; top = np.maximum(top, 200 - h + 13 - np.abs(dx) * .1); e = yy > top; fill(far, e, pal(ramp("1e0e16 30161e 482028 663034 8a4640"), 2.9 - (dx + (nn - .5) * 30 > 0) * 1.5 + (nn - .5) * 1.3))
        for j in range(3):
            Xp = X - 8 + j * 8.; Y = 200 - h + 12
            while Y < 198: q = np.arange(-2, 3) if Y < 150 else np.arange(-1, 2); far.put((Xp + q).astype(int), np.full(len(q), int(Y)), pal(LV, 4.2 - np.abs(q) * 1.2)); Y += 1; Xp += rs.choice([-1, 0, 1]) * .8 + (j - 1) * .36
        far.put(np.arange(X - 13, X + 14), np.full(27, 200 - h + 12), LV[4])
        for i in range(26): r = rs.uniform(5, 15); ball(far, X + rs.normal() * 10 + i * 1.6, 200 - h - i * 1.6 + 6, r * .9, r * .6, ramp("3a1820 5a2628 86382e b8542e"), 0) if 200 - h - i * 1.6 > 6 else None
    haze(far, 90, 200, "c8582e", .5)
    BA = ramp("120a10 20121a 341e26 4e3036 6e484a 98686a"); mid = Can(MW, MH); R2 = ramp("2a1018 3e1a20 5a262a 7c3a34 a45444")
    for i in range(64): spire(mid, i * MW / 64 + rs.uniform(-9, 9), 90, rs.uniform(5, 14), rs.uniform(20, 72) * Z, R2, rs)
    haze(mid, 10, 90, "b8502c", .5)
    t = Can(TW, TH)
    for X in scatter(rs, 0, TW, 120): dead(t, X, 228, rs.uniform(74, 104) * Z * 1.1, BA, rs)
    for X in scatter(rs, 0, TW, 40): spire(t, X, 229, rs.uniform(6, 17), rs.uniform(22, 84) * Z, BA, rs, LV if rs.rand() < .7 else None)
    for i in range(26): rock(t, rs.randint(TW), 227, rs.uniform(5, 14), rs.uniform(4, 11), BA, rs)
    t.outline(hx("080408"), .8); y2, _ = grid(TW, TH); k = np.clip((y2 - 176) / 54, 0, 1)[..., None] * .3; t.c = t.c * (1 - k) + hx("d8481c") * k
    TO = ramp("1a0c12 2e161a 48262a 6a3c3a 94605a c08c7c e8c0a0")
    g, b = ground(ramp("0a0509 160b10 26141a 3a2026 523034 704648"), TO, (6, 5, 1), BA, rs, [(60, 2, 5, BA), (40, 2, 6, LV)], veins=LV, extra=lambda c, r: [ball(c, r.randint(720), r.randint(60, 420), q, q * .5, LV, -.4) for q in r.uniform(4, 13, 12)])
    return s, far, mid, t, g, b, ramp("2a1018 44181e 6c2824 9c4028 cc6430 f49a4c"), .85, ramp("160a14 28121c 401c24 622c2c 8c4434 b86440 e09458"), mist("ff8a4a", .3)
def grave(rs):
    s = sky_([(0, "07060f"), (.3, "13102a"), (.58, "26204a"), (.8, "463c70"), (.94, "7a6c9c"), (1, "aa9cc0")]); dots(s, rs, 260, .9); moon(s, 400, 280, 34, "8a84b0 aaa4ca c6c0de dedaee f0eefa ffffff", "b8a8ff", .9)
    far = Can(900, 200); peaks(far, [(7, 168, 22, ramp("2e2850 3c3462 504878 6c6292 8c82ac"), None, "7a6c9c")]); R = ramp("1e1a3a 2c264e 3e3664 564c80 746a9c"); yy, xx = grid(900, 200)
    for X0 in (170, 610):       # 무너진 성
        for (dx, w, h, k) in ((-46, 9, 74, 1), (-22, 14, 56, 0), (6, 11, 104, 1), (32, 16, 62, 0), (58, 8, 84, 1), (0, 62, 34, 0)):
            X = X0 + dx; poly(far, [(X - w, 199), (X - w, 170 - h), (X + w, 170 - h), (X + w, 199)], R, lambda x, y: 3 - (x - X + w) / (2 * w) * 1.7 - (y.astype(int) % 5 == 0) * .4)
            if k: poly(far, [(X - w - 3, 170 - h), (X, 170 - h - w * 2.6), (X + w + 3, 170 - h)], R, lambda x, y: 2.4 - (x > X) * 1.2)
            else: [poly(far, [(X + a - 2, 171 - h), (X + a - 2, 166 - h), (X + a + 2, 166 - h), (X + a + 2, 171 - h)], R, lambda x, y: np.full(len(x), 2.6)) for a in range(-int(w) + 2, int(w), 7)]
            h > 60 and [far.put(np.array([X - 1, X, X - 1, X, X - 1, X]), np.array([0, 0, 1, 1, 2, 2]) + 182 - h, hx("c8a0ff"))]
    haze(far, 90, 200, "7a6c9c", .62)
    mid = Can(MW, MH); T2 = ramp("201a38 2e264a 40365e 5a4e78 7a6e96"); ST2 = ramp("2c2848 403a5e 5a5478 7c7698 a29cb8")
    for X in scatter(rs, 0, MW, 40): dead(mid, X, 89, rs.uniform(44, 80) * Z, T2, rs)
    for X in range(0, MW, 7): mid.put(np.array([X, X + 1] * 20), 89 - np.repeat(np.arange(20), 2), ST2[1]); mid.put(np.array([X, X + 1]), np.array([68, 68]), ST2[3])
    mid.put(np.arange(MW), np.full(MW, 74), ST2[1]); mid.put(np.arange(MW), np.full(MW, 85), ST2[1]); haze(mid, 10, 90, "6e628e", .55)
    t = Can(TW, TH); T3 = ramp("0e0a16 1a1426 2a2238 40364e 5e526a 8a7e94"); ST = ramp("1a1828 2c2a3e 46445a 68667e 9290a6 c0c0d0"); MO = ramp("121c1c 1e3028 30483a 4a6a4c 749264 a8c08a"); YL = ramp("7a3a1a c87a2a ffc85a fff4b8")
    for X in scatter(rs, 0, TW, 96): dead(t, X, 228, rs.uniform(84, 116) * Z * 1.1, T3, rs)
    for X in (300, 840):        # 돌 납골당
        poly(t, [(X - 26, 228), (X - 26, 186), (X + 26, 186), (X + 26, 228)], ST, lambda x, y: 3.1 - (x - X + 26) / 52 * 1.5 - (y.astype(int) % 7 == 0) * .9 - (((x + (y // 7) * 6).astype(int)) % 13 == 0) * .7); poly(t, [(X - 31, 187), (X, 168), (X + 31, 187)], ST, lambda x, y: 3.8 - (x > X) * 1.2 - (y > 184) * .8); poly(t, [(X - 8, 228), (X - 8, 202), (X, 196), (X + 8, 202), (X + 8, 228)], T3, lambda x, y: np.full(len(x), .3)); [t.put(np.full(28, X + d), 201 + np.arange(28), ST[2]) for d in (-5, 0, 5)]; [ball(t, X + d, 208, 1.8, 2.8, YL, .4) for d in (-17, 17)]
    for X in scatter(rs, 0, TW, 40):        # 비석
        w = rs.uniform(6, 10); h = rs.uniform(16, 30) * Z * 1.1; k = rs.uniform(-.12, .12); sh = rs.randint(3); q = lambda x, y: (X + x - k * y, 228 + y)
        if sh < 2: poly(t, [q(-w, 0), q(-w, -h * .75), q(-w * .6, -h), q(w * .6, -h), q(w, -h * .75), q(w, 0)], ST, lambda x, y: 3.7 - (x - X + w) / (2 * w) * 2.2 + (rs.rand(len(x)) - .5) * .6); [t.put(np.arange(int(X - w * .5 - k * y), int(X + w * .5 - k * y)), np.full(int(X + w * .5 - k * y) - int(X - w * .5 - k * y), int(228 + y)), ST[1]) for y in (-h * .7, -h * .52)]
        else: poly(t, [q(-2, 0), q(-2, -h * 1.2), q(2, -h * 1.2), q(2, 0)], ST, lambda x, y: 3.8 - (x > X) * 1.4); poly(t, [q(-w * .8, -h * .78), q(-w * .8, -h * .94), q(w * .8, -h * .94), q(w * .8, -h * .78)], ST, lambda x, y: 3.8 - (x > X) * 1.2)
        foliage(t, [(X - w * .6, 227, 4, 2.4), (X + w * .7, 227, 3.6, 2)], MO, rs, base=-.2)
    for X in range(420, 600, 9): t.put(np.array([X, X + 1] * 26), 228 - np.repeat(np.arange(26), 2), T3[2]); t.put(np.array([X, X + 1]), np.array([201, 201]), T3[4])
    for y_ in (206, 222): t.put(np.arange(416, 602), np.full(186, y_), T3[3])
    t.outline(hx("07060e"), .8); haze(t, 176, 230, "3e3668", .28)
    def coffin(c, r):
        for i in range(7): X, Y = r.randint(720), r.randint(60, 260); [c.put(np.arange(X + j * 4, X + j * 4 + 2), np.full(2, Y), hx("d8d0bc")) for j in range(5)]; ball(c, X - 6, Y - 1, 4, 3.8, ramp("5a5468 8a8494 bab4bc e4e0dc")); c.put(np.array([X - 7, X - 5]), np.array([Y - 1, Y - 1]), hx("14101e"))
    g, b = ground(ramp("0c0a12 18141f 28222e 3c3440 544a54 70666a"), MO, (6, 5, 2), ST, rs, [(300, 2, 5, MO), (60, 4, 9, MO), (16, 3, 5, ramp("4a2a7a 8a5ac8 c8a0f4 f0e0ff"))], roots=T3, extra=coffin)
    return s, far, mid, t, g, b, ramp("241e40 362e58 504674 726696 9a8eb6 c4bcd6"), .85, ramp("120e24 1e1836 2e264c 443a68 64588a 8c80ac bab0d0"), mist("b8aee0", .44)
Z_ = dict(moss=moss, sand=sand, snow=snow, lava=lava, grave=grave)
if __name__ == "__main__":
    O = sys.argv[1]
    for z in sys.argv[2:] or list(Z_):
        P = lambda n: os.path.join(O, z + "_" + n + ".png"); s, far, mid, t, g, b, CR, ca, TR, mi = Z_[z](np.random.RandomState(21)); Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).save(P("sky"))
        for n, c in (("far", far), ("mid", mid), ("trees", t), ("ground", g), ("blades", b)): c.save(P(n))
        remap(Image.open(os.path.join(O, "grass_cloud.png")).convert("RGBA"), CR, 1.05, a=ca).save(P("cloud")); remap(Image.open(os.path.join(O, "grass_tower.png")).convert("RGBA"), TR, 1.0, True).save(P("tower")); mi.save(P("mist"))
