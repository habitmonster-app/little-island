# 다이스 원정대 촘촘한 배경 (1080 화면에서 도트 2px, 화면 540x1170). 지금은 1구역 초원의 밤만 있어요.
# 사용: python3 bghd.py <출력 폴더>  → sky, tower, cloud, far, mid, trees, ground, blades, mist .png
#       python3 bghd.py --game <assets/a/bg>  → grass_*.png 로 게임에 바로 저장. 2~6구역은 이어서 bgzone.py
#       멀리 보이는 탑(<구역>_tower.png)은 12구역 모두 towerpix.py 가 그려요
# 빛은 왼쪽 위 달에서 와요. 잎은 덩어리마다 작은 잎 조각을 뒤에서 앞으로 겹쳐 찍어요.
import sys, os, math
import numpy as np
from PIL import Image
W, H, GT = 540, 1170, 608
MOON = (112, 330)
# 크기 기준 (2026-12-27 사용자가 고른 크기): 영웅 키 약 36칸(72px), 나무와 탑은 Z 배, 하늘을 넓게
Z = .86
hx = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float)
def ramp(s): return np.array([hx(h) for h in s.split()])
def pal(r, lv): lv = np.clip(np.round(lv * 2) / 2, 0, len(r) - 1); i = np.minimum(lv.astype(int), len(r) - 2); w = (lv - i)[..., None]; return r[i] * (1 - w) + r[i + 1] * w
def noise(w, h, cx, cy, rs):
    """가로로 이어지는 부드러운 잡음"""
    g = rs.rand(cy + 2, cx); y, x = np.mgrid[0:h, 0:w]; u = x / w * cx; v = y / h * cy; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b)
    return (g[j, i % cx] * (1 - a) + g[j, (i + 1) % cx] * a) * (1 - b) + (g[j + 1, i % cx] * (1 - a) + g[j + 1, (i + 1) % cx] * a) * b
class Can:
    def __init__(s, w, h): s.w, s.h = w, h; s.c = np.zeros((h, w, 3)); s.a = np.zeros((h, w))
    def put(s, x, y, c, a=1.0):
        x = np.asarray(x) % s.w; y = np.asarray(y); k = (y >= 0) & (y < s.h); x, y = x[k], y[k]; c = np.broadcast_to(c, (len(k),) + np.shape(c)[-1:])[k]; s.c[y, x] = s.c[y, x] * (1 - a) + c * a; s.a[y, x] = np.maximum(s.a[y, x], a)
    def outline(s, col, k=.75):
        b = s.a > .5; e = np.zeros_like(b); e[1:] |= b[:-1]; e[:-1] |= b[1:]; e |= np.roll(b, 1, 1) | np.roll(b, -1, 1); e &= ~b; s.c[e] = col; s.a[e] = k
    def save(s, p): Image.fromarray(np.dstack([np.clip(s.c, 0, 255), s.a * 255]).astype(np.uint8), "RGBA").save(p)
LEAF = [np.array(q) for q in ([(0, 0), (1, 0), (2, 0), (1, 1), (0, 1), (1, -1)], [(0, 0), (1, 0), (1, 1), (2, 1), (0, -1)], [(0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (2, 1), (1, -1), (2, -1)], [(0, 0), (0, 1), (1, 1), (1, 2), (2, 1)])]
def foliage(c, balls, r, rs, den=.34, base=0):
    """balls: (x, y, rx, ry). 뒤 덩어리부터 잎을 겹쳐 찍기"""
    for (bx, by, rx, ry) in balls:
        n = int(rx * ry * 3.14 * den); an = rs.rand(n) * 6.283; q = np.sqrt(rs.rand(n)) * 1.03; u, v = np.cos(an) * q, np.sin(an) * q; nz = np.sqrt(np.clip(1 - u * u - v * v, 0, 1)); t = -.52 * u - .70 * v + .48 * nz
        yy, xx = np.mgrid[int(-ry):int(ry) + 1, int(-rx):int(rx) + 1]; e = (xx / rx) ** 2 + (yy / ry) ** 2 < .9; c.put(xx[e] + int(bx), yy[e] + int(by), r[0] * .6 + r[1] * .4)      # 속 그늘
        for k in np.argsort(t + rs.rand(n) * .35):
            l = 1.0 + base + t[k] * 3.7 + rs.randn() * .55; s = LEAF[rs.randint(4)]; x, y = int(bx + u[k] * rx), int(by + v[k] * ry); sg = 1 if u[k] > 0 else -1
            c.put(x + s[:, 0] * sg, y + s[:, 1], pal(r, np.full(len(s), l) - (s[:, 1] > 0) * .8))
def trunk(c, x, y0, y1, w, r, rs, roots=True):
    for y in range(int(y0), int(y1) + 1):
        t = (y - y0) / max(1, y1 - y0); ww = w * (.8 + .3 * t) + (max(0, t - .82) * w * 5 if roots else 0); xs = np.arange(int(x - ww), int(x + ww) + 1); u = (xs - x) / max(1, ww)
        c.put(xs, np.full(len(xs), y), pal(r, 2.7 - u * 1.9 + np.sin(xs * 1.9 + math.sin(y * .16) * 2) * .7 - (1 - t) ** 3 * 2.2))
def oak(c, x, y, h, L, T, rs):
    r = h * .31; cy = y - h + r * .9; trunk(c, x, y - h * .62, y, h * .055 + 1.5, T, rs)
    for sg in (-1, 1):
        for i in range(int(h * .22)): t = i / (h * .22); xs = np.arange(-1, 2); c.put((x + sg * t * r * .8 + xs).astype(int), np.full(3, int(y - h * .4 - t * h * .2)), pal(T, 2.4 - xs))
    B = []
    for i in range(15): a = rs.rand() * 6.283; q = rs.rand() ** .5; B.append((x + math.cos(a) * q * r * 1.15, cy + math.sin(a) * q * r * .72 + r * .1, r * rs.uniform(.34, .52), r * rs.uniform(.28, .42)))
    B.sort(key=lambda b: -b[1] + b[0] * .2 - (abs(b[0] - x) < r * .4) * 6); foliage(c, [(x, cy + r * .1, r * 1.05, r * .74)] + B, L, rs)
def pine(c, x, y, h, L, T, rs):
    trunk(c, x, y - h * .2, y, h * .03 + 1, T, rs); n = int(h / 11) + 2
    for i in range(n):
        t = 1 - i / n; w = h * .25 * t + 2; cy = y - h * .1 - (h * .86) * (1 - t); m = int(w * 9)
        for k in range(m):
            u = rs.uniform(-1, 1); d = rs.rand(); X = x + u * w; Y = cy + abs(u) * h * .055 - d * h * .10 * (1 - abs(u)) ; l = 2.1 - u * 1.4 + d * 1.6 - 1.2 * (d < .22) + rs.randn() * .4; sg = 1 if u > 0 else -1; q = np.arange(3); c.put((X + q * sg).astype(int), (Y + q * .7).astype(int), pal(L, np.array([l, l, l - .7])))
    c.put(np.array([int(x)] * 4), np.arange(4) + int(y - h), pal(L, np.array([4., 3.5, 3, 3])))
def main(O):
    os.makedirs(O, exist_ok=True); P = lambda n: os.path.join(O, n + ".png"); rs = np.random.RandomState(11); y, x = np.mgrid[0:H, 0:W].astype(float)
    # 하늘: 부드러운 띠 + 은하수 + 달무리
    st = [(0, "070b1c"), (.28, "0f1a38"), (.55, "1a3058"), (.78, "2f5480"), (.93, "5a83a4"), (1, "8aa9b8")]; t = np.clip(y / GT, 0, 1); t = np.round(t * 150) / 150; sky = np.dstack([np.interp(t, [a for a, _ in st], [hx(b)[k] for _, b in st]) for k in range(3)])
    n = noise(W, H, 7, 16, rs) * .6 + noise(W, H, 19, 40, rs) * .4; band = np.exp(-((y - (430 - x * .62)) / 80) ** 2) * np.clip(1 - y / GT * 1.1, 0, 1); sky += (np.round(n * band * 9) / 9)[..., None] * np.array([34, 36, 66])
    for i in range(330):
        X, Y = rs.randint(W), int(rs.rand() ** 1.2 * GT * .8); a = rs.uniform(.15, .7) * (1 - Y / GT) * (1 + band[Y, X]); sky[Y, X] += (np.array([255, 244, 220]) if rs.rand() < .3 else np.array([205, 222, 255])) * a
    for i in range(12): X, Y = rs.randint(10, W - 10), rs.randint(10, int(GT * .55)); [sky.__setitem__((Y + b, X + a), np.minimum(255, sky[Y + b, X + a] + np.array([200, 215, 255]) * q)) for a, b, q in ((0, 0, 1), (1, 0, .4), (-1, 0, .4), (0, 1, .4), (0, -1, .4), (2, 0, .15), (-2, 0, .15), (0, 2, .15), (0, -2, .15))]
    d = np.hypot(x - MOON[0], y - MOON[1]);  R = 21
    for q, a in ((170, .06), (110, .07), (68, .10), (44, .15), (30, .2)): sky += np.clip(1 - d / q, 0, 1)[..., None] ** 1.3 * np.array([190, 214, 255]) * a * 1.5
    m = d <= R; nx, ny = (x - MOON[0]) / R, (y - MOON[1]) / R; ml = 4.4 - np.clip(nx * .9 + ny * .7, 0, 2) * 1.5; mn = noise(W, H, 60, 130, rs); ml -= (mn > .6) * 1.0
    for (a, b, q) in ((-.3, -.25, .2), (.28, .1, .27), (-.12, .42, .17), (.42, -.42, .13), (-.6, .15, .11)): e = np.hypot(nx - a, ny - b); ml -= (e < q) * .9; ml += ((e >= q) & (e < q + .06)) * .4
    sky[m] = pal(ramp("7d90b8 a4b5d0 c9d4e0 e6e9e4 fbf6e2 ffffff"), ml)[m]; Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).save(P("sky"))
    # 구름: 달빛 받은 뭉게구름
    c = Can(960, 440); CR = ramp("2c456c 3d5b84 56779c 7a99b6 a5bdcc cfdde0")
    for (bx, by, sc) in ((70, 60, .55), (118, 84, .4), (330, 40, .7), (300, 74, .42), (560, 96, .5), (780, 50, .62), (860, 76, .42), (200, 178, .46), (244, 196, .36), (430, 170, .5), (476, 188, .4), (660, 206, .46), (900, 184, .5), (40, 290, .34), (90, 300, .28), (300, 312, .34), (520, 286, .36), (560, 298, .28), (740, 316, .32), (860, 296, .3), (160, 372, .26), (420, 380, .28), (640, 376, .24), (930, 384, .26)):
        B = [(bx + rs.uniform(-1, 1) * 78 * sc, by - rs.rand() ** 1.6 * 26 * sc, rs.uniform(16, 32) * sc, rs.uniform(9, 17) * sc) for _ in range(17)]; B.sort(key=lambda b: b[1])
        for (X, Y, rx, ry) in B:
            yy, xx = np.mgrid[int(-ry):int(ry) + 1, int(-rx):int(rx) + 1]; u, v = xx / rx, yy / ry; q = u * u + v * v; e = (q < 1) & (yy + Y < by + 5 * sc + np.sin((xx + X) * .11) * 2); nz = np.sqrt(np.clip(1 - q, 0, 1)); l = 1.1 + (-.45 * u - .75 * v + .3 * nz) * 3.0 - np.clip((yy + Y - by) / (16 * sc), -1, 1) * .9
            c.put((xx[e] + X).astype(int), (yy[e] + Y).astype(int), pal(CR, l[e]))
    fd = np.clip((430 - np.mgrid[0:440, 0:960][0]) / 260, 0, 1) * .5 + .3; c.a *= np.round(fd * 12) / 12; c.save(P("cloud"))
    # 먼 산: 왼쪽 면이 밝은 바위산, 아래는 안개
    c = Can(900, 200); 
    for (seed, base, amp, R_) in ((3, 152, 26, ramp("2c4a70 37587e 46698e 5f83a4 88a6bc bccdd4")), (9, 172, 18, ramp("213c5c 2a4868 355676 466a88 5f8399 84a2b0"))):
        q = np.random.RandomState(seed); pk = []; X = 0
        while X < 900: pk.append((X, base - amp * q.uniform(.2, 1), q.uniform(.7, 1.0))); X += q.uniform(30, 60)
        yy, xx = np.mgrid[0:200, 0:900].astype(float); ho = np.full((200, 900), 999.); side = np.zeros((200, 900)); nn = noise(900, 200, 70, 24, q)
        for (px, py, sl) in pk:
            dx = (xx - px + 450) % 900 - 450; top = py + np.abs(dx) * sl + (nn - .5) * 13; b = top < ho; ho = np.where(b, top, ho); side = np.where(b, np.where(dx + (nn - .5) * 26 + (yy - py) * .25 < 0, 2.7, 1.5), side)
        e = yy > ho; l = side + (nn - .5) * 1.3 - np.clip((yy - ho) / 70, 0, 1) * .5 + ((yy - ho) < 2) * .6; col = pal(R_, l); hz = (.25 + np.clip((yy - 130) / 60, 0, 1) * .6)[..., None]; col = col * (1 - hz) + hx("5f86a4") * hz; c.c[e] = col[e]; c.a[e] = 1
    c.save(P("far"))
    # 탑: 돌 벽돌 원통, 불 켜진 창, 꼭대기의 금빛 주사위 빛
    U = .62 * Z; TW, TH = 94, int(400 * U); c = Can(TW, TH); S_ = ramp("16243e 20324f 2c4262 3d587a 587899 86a5bc bdd2d8"); cx = 47
    def cyl(y0, y1, r0, r1, dl=0):
        y0, y1, r0, r1 = y0 * U, y1 * U, r0 * U, r1 * U
        for Y in range(int(y0), int(y1)):
            t = (Y - y0) / max(1, y1 - y0); r = r0 + (r1 - r0) * t; xs = np.arange(int(cx - r), int(cx + r) + 1); u = (xs - cx) / r; row_ = Y // 5; ph = np.arcsin(np.clip(u, -1, 1)) * r + (row_ % 2) * 4; br = ((Y % 5 == 0) | (ph.astype(int) % 9 == 0)) * .8; g = np.random.RandomState(row_ * 7 + 1).rand(40)[((ph + 60) // 9).astype(int) % 40]
            c.put(xs, np.full(len(xs), Y), pal(S_, 3.5 - (u + .45) ** 2 * 1.9 * (u > -.45) - (u < -.93) * -1.4 - br + g * .8 + dl - np.clip((Y - TH + 43) / 43, 0, 1) * -.4))
    def ring(Y, r, h=6):
        cyl(Y, Y + h, r, r, .7); cyl(Y + h, Y + h + 5, r - 1, r - 5, -1.3)
        r_ = int(r * U); [c.put(cx + k + np.arange(3), np.full(3, int(Y * U) - 1 - j), pal(S_, np.full(3, 4.2 - (k + r_) / (2 * r_) * 2.6))) for k in range(-r_, r_, 5) for j in range(3)]
    def cone(Y0, Y1, r, X=cx):
        Y0, Y1, r = int(Y0 * U), int(Y1 * U), r * U
        for Y in range(Y0, Y1): t = (Y - Y0) / (Y1 - Y0); q = r * t ** 1.25; xs = np.arange(int(X - q), int(X + q) + 1); u = (xs - X) / max(1, q); c.put(xs, np.full(len(xs), Y), pal(ramp("141833 1e2548 2c3862 445284 6b7eae 9db4d4"), 3.1 - u * 2 - ((Y + (np.abs(u) * 3).astype(int)) % 5 == 0) * .8))
    for sg in (-1, 1):       # 곁탑
        q = cx; cx = 47 + sg * int(27 * U + .5); cyl(236, 400, 9, 11, -.3 * (sg > 0)); cone(196, 238, 13, cx); cx = q
    cyl(300, 400, 27, 34); ring(294, 31); cyl(180, 294, 21, 25); ring(176, 26); cyl(96, 176, 16, 19); ring(90, 21); cyl(66, 90, 11, 12); cone(18, 68, 17)
    for (X, Y, w, h) in ((75, 120, 2, 5), (68, 150, 2, 5), (80, 206, 2, 5), (67, 236, 2, 5), (78, 266, 2, 5), (75, 76, 2, 4), (48, 262, 1, 4), (102, 270, 1, 4)):
        X, Y = int(47 + (X - 75) * U), int(Y * U); yy, xx = np.mgrid[-1:h + 1, -w - 1:w + 1]; e = (yy >= 0) & (yy < h) & (xx >= -w) & (xx < w); c.put(xx.ravel() + X, yy.ravel() + Y, hx("131c33"), .85); c.put(xx[e] + X, yy[e] + Y, pal(ramp("a8501e e08a30 ffc65a fff0b0"), 2.8 - yy[e] / h * 2))
    c.put(np.full(6, 47), np.arange(6) + 6, hx("c8a050")); yy, xx = np.mgrid[-5:6, -5:6]; e = np.abs(xx) + np.abs(yy) <= 4; c.put(xx[e] + 47, yy[e] + 5, pal(ramp("b06a20 e8a838 ffd86a fff4c0"), 1.8 - (xx[e] + yy[e]) * .3))
    fog = np.clip((np.mgrid[0:TH, 0:TW][0] - TH + 98) / 90, 0, 1)[..., None] * .6; c.c = c.c * (1 - fog) + hx("6f93aa") * fog; c.save(P("tower"))
    # 뒷줄 숲: 푸른 안개 속 침엽수
    c = Can(840, 90); T2 = ramp("142a40 1a3448 23404f 2e4e5a"); L2 = ramp("132c40 1a3a4a 244c58 326468 4a8280 6fa296")
    for (dy, k, lo, hi) in ((0, 44, 34, 62), (0, 40, 20, 42)):
        for i in range(k): X = i * 840 / k + rs.uniform(-9, 9); (pine if rs.rand() < .72 else oak)(c, X, 89, rs.uniform(lo, hi) * Z, L2, T2, rs)
    f = np.clip((np.mgrid[0:90, 0:840][0] - 40 + noise(840, 90, 14, 5, rs) * 26 - 13) / 48, 0, 1)[..., None] * .62; c.c = c.c * (1 - f) + hx("6a94a2") * f; c.save(P("mid"))
    # 앞줄 나무
    c = Can(1080, 230); T3 = ramp("120e1c 241a26 3d2a30 5c4038 80604a a88a68"); LA = ramp("081c22 0e2c2c 184234 28603e 45864a 7cb060 bcd888"); LB = ramp("071a26 0d2934 163e42 235a52 3a7e66 68a884 a8d4ac"); LC = ramp("0c1e1c 182e22 2c4826 48682e 6e8c3a a0b454 d6da8a")
    F = [(26, 84, "o", LA), (74, 58, "p", LB), (108, 92, "o", LB), (176, 50, "o", LC), (214, 66, "p", LB), (286, 88, "o", LA), (326, 62, "o", LC), (404, 72, "p", LB), (424, 48, "p", LB), (476, 90, "o", LB), (556, 60, "o", LC), (588, 86, "o", LA), (640, 66, "p", LB), (716, 92, "o", LA), (752, 58, "o", LB), (820, 74, "p", LB), (884, 84, "o", LC), (930, 90, "o", LB), (1000, 56, "p", LB), (1036, 70, "o", LA)]
    for (X, h, k, L) in sorted(F, key=lambda q: -q[1]): (oak if k == "o" else pine)(c, X, 228, h * Z, L, T3, rs); 
    for i in range(40): X = rs.randint(1080); q = rs.uniform(3.4, 7.6); foliage(c, [(X, 228 - q * .3, q * 1.3, q * .8), (X + q * .7, 229 - q * .2, q * .8, q * .5)], [LA, LB, LC][rs.randint(3)], rs, base=-.3)
    SR = ramp("141a2a 252e42 3c485c 5b6a7c 8696a2 b8c6c8")
    for i in range(9):       # 이끼 낀 바위
        X = rs.randint(1080); rx = rs.uniform(4, 9); ry = rx * .6; yy, xx = np.mgrid[int(-ry):4, int(-rx):int(rx) + 1]; u, v = xx / rx, yy / ry; e = (u * u + v * v < 1); fc = np.sin(u * 5 + v * 3) > 0; l = 2.4 - u * 1.4 - v * 1.4 - fc * .7; c.put(xx[e] + X, yy[e] + 226, pal(SR, l[e])); ms = e & (v < -.45 + np.sin(xx * .9) * .18); c.put(xx[ms] + X, yy[ms] + 226, pal(LC, 3.2 - u[ms] * 1.5))
    c.outline(hx("061218"), .8); g = np.clip((np.mgrid[0:230, 0:1080][0] - 170) / 60, 0, 1)[..., None] * .22; c.c = c.c * (1 - g) + hx("16303c") * g; c.save(P("trees"))
    # 땅: 한 장으로 그린 뒤 윗면과 땅속을 이어요
    GW = 720; DH = 562; c = Can(GW, DH); yy, xx = np.mgrid[0:DH, 0:GW].astype(float); SO = ramp("140d14 251722 3a242a 543632 70503e 947054"); n1 = noise(GW, DH, 56, 40, rs); n2 = noise(GW, DH, 220, 150, rs)
    def stones(k, y0, y1, a, b, dk=0):
        for i in range(k):
            X, Y = rs.randint(GW), rs.randint(y0, y1); rx = rs.uniform(a, b); ry = rx * rs.uniform(.5, .75); q, p = np.mgrid[int(-ry) - 1:int(ry) + 2, int(-rx) - 1:int(rx) + 2]; u, v = p / rx, q / ry; d_ = u * u + v * v; o = (d_ < 1.5); c.put(p[o] + X, q[o] + Y, SO[0]); e = d_ < 1; c.put(p[e] + X, q[e] + Y, pal(SR * .9, 2.6 - dk - u[e] * 1.5 - v[e] * 1.7))
    wv = lambda k, a: np.sin(xx / GW * 6.283 * k + a) * 5 + np.sin(xx / GW * 6.283 * (k * 3 + 1) + a) * 2.5 + (n1 - .5) * 10
    lay = np.zeros((DH, GW))
    for i, b in enumerate((40, 104, 186, 276)): e = yy + wv(3 + i, i * 2); lay += e > b; lay = np.where(np.abs(e - b) < 1.6, lay - .7, lay)
    c.c = pal(SO, 3.05 - lay * .6 + (n1 - .5) * 1.5 + (n2 - .5) * 1.2); w = np.clip(lay - .5, 0, 3)[..., None] * .09; c.c = c.c * (1 - w) + w * hx("1c2040"); c.a[:] = 1
    for i in range(26):      # 뿌리
        X, Y = float(rs.randint(GW)), 12.; a = 1.57 + rs.uniform(-.5, .5); w = rs.uniform(1, 2.6); ln = rs.uniform(24, 90)
        for k in range(int(ln)): X += math.cos(a); Y += math.sin(a); a += rs.uniform(-.2, .2) + (1.57 - a) * .04; q = np.arange(max(1, round(w * (1 - k / ln)) + 1)); c.put((X + q).astype(int), np.full(len(q), int(Y)), pal(T3, 3.4 - q * 1.1)); c.put(np.array([int(X + len(q))]), np.array([int(Y)]), SO[0])
    stones(30, 18, 60, 1.5, 3); stones(40, 50, 160, 2, 6, .3); stones(50, 160, 550, 3, 9, 1.0)
    for i in range(7):       # 땅속 수정
        X, Y = rs.randint(GW), rs.randint(110, 250)
        for (dx, h, sl) in ((-4, 7, -.35), (3, 8, .35), (0, 12, 0)):
            for j in range(h): w = 2.2 * (1 - j / h) + .6; xs = np.arange(int(-w), int(w) + 1); c.put((X + dx + j * sl + xs).astype(int), np.full(len(xs), Y - j), pal(ramp("16305c 2a5c96 4a98cc 9adcf0 f0ffff"), 2.2 - xs * .9 + (xs == int(-w)) * .8 + j / h))
    ed = 6 + np.round(noise(GW, 1, 60, 1, rs)[0] * 6 + (np.arange(GW) % 5 == 0) * 2).astype(int); LG = ramp("0a2224 12362c 1e5236 337842 58a04e 94c868 d2ec96")
    for X in range(GW): Y = np.arange(ed[X]); c.put(np.full(len(Y), X), Y, pal(LG, 4.0 - Y * .42 + (n2[Y, X] - .5) * 2)); c.put(np.array([X, X]), np.array([ed[X], ed[X] + 1]), SO[0])
    c.save(P("ground"))
    # 맨 앞 풀잎: 발목 높이
    c = Can(GW, 26)
    for i in range(430):
        X = rs.randint(GW); h = rs.uniform(2, 5) if rs.rand() < .85 else rs.uniform(5, 9); b = rs.uniform(-.5, .5); L = [LG, LA, LC][rs.randint(3)]
        for j in range(int(h)): t = j / h; c.put(np.array([int(X + b * j * t)]), np.array([25 - j]), pal(L, np.array([1.4 + t * 3.4])))
    for i in range(22):
        X = rs.randint(GW); h = rs.randint(3, 6); c.put(np.full(h, X), 25 - np.arange(h), pal(LG, np.full(h, 2.5))); p = [ramp("8a4a8a d88ad0 ffd0f4"), ramp("a08030 f0d060 fff8c0"), ramp("4a6ab0 8ab4f0 e0f0ff")][i % 3]
        for (a, b, l) in ((0, 0, 2), (-1, 0, 1), (1, 0, .5), (0, -1, 1.6), (0, 1, .4)): c.put(np.array([X + a]), np.array([25 - h + b]), pal(p, np.array([l])))
    c.save(P("blades"))
    # 바닥 안개 띠
    rs = np.random.RandomState(4); fy, fx = np.mgrid[0:60, 0:720]; g = np.zeros((60, 720))
    for k in range(1, 6): g += np.sin(fx / 720 * 2 * math.pi * k * 2 + rs.rand() * 6 + fy * .05 * k) / k
    fa = np.round(np.clip(.5 + g * .22, 0, 1) * np.sin(fy / 60 * math.pi).clip(0) ** 1.5 * .34 * 14) / 14
    Image.fromarray(np.dstack([np.full((60, 720), v) for v in (150, 190, 205)] + [fa * 255]).astype(np.uint8), "RGBA").save(P("mist"))
if __name__ == "__main__":
    if sys.argv[1] == "--game":
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            main(d)
            for n in ("sky", "cloud", "far", "mid", "trees", "ground", "blades", "mist"):
                im = Image.open(os.path.join(d, n + ".png")); (im.crop((0, 0, W, GT)) if n == "sky" else im).save(os.path.join(sys.argv[2], "grass_" + n + ".png"))
    else: main(sys.argv[1])
