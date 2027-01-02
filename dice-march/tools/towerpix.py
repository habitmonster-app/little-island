# 다이스 원정대 멀리 보이는 탑 12구역 (2026-12-29): 구역마다 그 땅에 맞게 다른 탑
#   모든 탑 꼭대기에는 같은 금빛 주사위 불빛이 있어요 (원정대가 가는 "그 탑"의 표시). 몸통과 장식은 그 땅 모습.
#   크기는 예전 그대로: 1~6구역 1배, 7~12구역은 갈수록 커져요 (가까워져요).
# 사용: python3 towerpix.py <assets/a/bg> [구역...]   → <구역>_tower.png
#   그림 칸 맨 위 가운데에 주사위 불빛이 와요 (World.drawBg 가 tx + 폭/2, 위 + 5칸에 빛을 겹쳐요).
import sys, os, math
import numpy as np
from PIL import Image
from bghd import hx, ramp, pal, Can, noise
from bgzone import poly, ball
Z = .86
K = dict(grass=1, moss=1, sand=1, snow=1, lava=1, grave=1, crystal=1.15, coast=1.3, cloud=1.5, swamp=1.5, shadow=1.6, spire=1.75)   # 2027-01-03: 10~12구역 탑이 화면 위로 잘려서 줄였어요 (예전 1.7·1.95·2.4)
GOLD = ramp("b06a20 e8a838 ffd86a fff4c0"); WIN = ramp("a8501e e08a30 ffc65a fff0b0")
class T:
    """탑 한 장. 좌표는 '단위'(탑 높이 400 기준), 그릴 때 U 배"""
    def __init__(s, k, wu=176, hu=400):
        s.U = .62 * Z * k; s.c = Can(int(wu * s.U) | 1, int(hu * s.U)); s.cx = s.c.w // 2; s.k = k; s.rs = np.random.RandomState(11)
    def px(s, v): return v * s.U
    def X(s, u): return s.cx + u * s.U
    # ---- 몸통 ----
    def cyl(s, y0, y1, r0, r1, R, dl=0, mat="brick", ox=0):
        c = s.c; y0, y1, r0, r1 = s.px(y0), s.px(y1), s.px(r0), s.px(r1); cx = s.cx + s.px(ox)
        for Y in range(int(y0), int(y1)):
            t = (Y - y0) / max(1, y1 - y0); r = r0 + (r1 - r0) * t; xs = np.arange(int(cx - r), int(cx + r) + 1); u = (xs - cx) / max(r, 1)
            sh = 3.5 - (u + .45) ** 2 * 1.9 * (u > -.45) + (u < -.93) * 1.4 + dl
            ph = np.arcsin(np.clip(u, -1, 1)) * r
            if mat == "brick":
                row = Y // 5; ph2 = ph + (row % 2) * 4; br = ((Y % 5 == 0) | (ph2.astype(int) % 9 == 0)) * .8; g = np.random.RandomState(row * 7 + 1).rand(40)[((ph2 + 60) // 9).astype(int) % 40]; l = sh - br + g * .8 - .4
            elif mat == "block":     # 큰 돌 (사막, 첨탑)
                row = Y // 8; ph2 = ph + (row % 2) * 7; br = ((Y % 8 == 0) | (ph2.astype(int) % 14 == 0)) * .7; g = np.random.RandomState(row * 5 + 3).rand(40)[((ph2 + 80) // 14).astype(int) % 40]; l = sh - br + g * .5 - .3
            elif mat == "ice":       # 얼음 덩어리: 비스듬한 빛줄기
                row = Y // 9; ph2 = ph + (row % 2) * 6; br = ((Y % 9 == 0) | (ph2.astype(int) % 12 == 0)) * .9; l = sh - br + ((ph * .7 + Y * .5).astype(int) % 13 == 0) * 1.2 - .2
            elif mat == "basalt":    # 세로 기둥 현무암
                col = ((ph + 40) // 4).astype(int); g = np.random.RandomState(9).rand(80)[col % 80]; l = sh - (ph.astype(int) % 4 == 0) * .9 + g * .7 - ((Y + (g * 30).astype(int)) % 23 == 0) * .8 - .5
            elif mat == "obsidian":  # 검은 유리: 매끈하고 띠만
                l = sh - (Y % 14 == 0) * .8 + (np.abs(u + .5) < .08) * 1.3 - .3
            elif mat == "wood":      # 썩은 판자
                col = ((ph + 40) // 5).astype(int); g = np.random.RandomState(4).rand(80)[col % 80]; l = sh - (ph.astype(int) % 5 == 0) * 1.0 + g * .8 - ((Y + col * 7) % 31 == 0) * 1.2 - .5
            else: l = sh
            c.put(xs, np.full(len(xs), Y), pal(R, l))
    def ring(s, Y, r, R, h=6, teeth=True, ox=0):
        s.cyl(Y, Y + h, r, r, R, .7, "none", ox); s.cyl(Y + h, Y + h + 5, r - 1, r - 5, R, -1.3, "none", ox)
        if teeth:
            r_ = int(s.px(r)); cx = s.cx + int(s.px(ox))
            for k in range(-r_, r_, 5):
                for j in range(3): s.c.put(cx + k + np.arange(3), np.full(3, int(s.px(Y)) - 1 - j), pal(R, np.full(3, 4.2 - (k + r_) / (2 * r_) * 2.6)))
    def cone(s, Y0, Y1, r, R, X=0, p=1.25, stripe=5):
        c = s.c; Y0, Y1, r = int(s.px(Y0)), int(s.px(Y1)), s.px(r); X = s.cx + s.px(X)
        for Y in range(Y0, Y1):
            t = (Y - Y0) / max(1, Y1 - Y0); q = r * t ** p; xs = np.arange(int(X - q), int(X + q) + 1); u = (xs - X) / max(1, q); c.put(xs, np.full(len(xs), Y), pal(R, 3.1 - u * 2 - ((Y + (np.abs(u) * 3).astype(int)) % stripe == 0) * .8))
    def dome(s, Y0, Y1, r, R):
        """양파 지붕"""
        c = s.c; Y0, Y1, r = int(s.px(Y0)), int(s.px(Y1)), s.px(r)
        for Y in range(Y0, Y1):
            t = (Y - Y0) / max(1, Y1 - Y0); q = r * (math.sin(t * 2.3) ** 1.4) * (1.0 if t < .7 else 1 - (t - .7) * .5) + 1; xs = np.arange(int(s.cx - q), int(s.cx + q) + 1); u = (xs - s.cx) / q
            c.put(xs, np.full(len(xs), Y), pal(R, 3.2 - (u + .3) * 1.8 - (np.abs(np.sin(u * 3.4)) < .14) * .9))
    def win(s, lst, R=WIN, dark="131c33"):
        for (x, y, w, h) in lst:
            X, Y = int(s.X(x)), int(s.px(y)); kk = 1 + (s.k - 1) * .55; w = max(1, int(w * kk)); h = max(3, int(h * kk)); yy, xx = np.mgrid[-1:h + 1, -w - 1:w + 1]; e = (yy >= 0) & (yy < h) & (xx >= -w) & (xx < w)
            s.c.put(xx.ravel() + X, yy.ravel() + Y, hx(dark), .85); s.c.put(xx[e] + X, yy[e] + Y, pal(R, 2.8 - yy[e] / h * 2))
    def beacon(s, R=GOLD):
        """꼭대기 금빛 주사위: 모든 탑이 같아요"""
        c = s.c; cx = s.cx; c.put(np.full(6, cx), np.arange(6) + 6, hx("c8a050")); yy, xx = np.mgrid[-5:6, -5:6]; e = np.abs(xx) + np.abs(yy) <= 4; c.put(xx[e] + cx, yy[e] + 5, pal(R, 1.8 - (xx[e] + yy[e]) * .3))
    def fog(s, col, k=.6, d=98):
        c = s.c; f = np.clip((np.mgrid[0:c.h, 0:c.w][0] - c.h + d * s.k) / (90 * s.k), 0, 1)[..., None] * k; c.c = c.c * (1 - f) + hx(col) * f
    def save(s, p): s.c.save(p)
    # ---- 공통 장식 ----
    def drip(s, Y, r, R, n, ln, ox=0, rs=None):
        """고드름, 용암, 이끼 줄기: 띠 아래로 흘러내림"""
        rs = rs or s.rs; Y = int(s.px(Y))
        for i in range(n):
            u = rs.uniform(-.92, .92); X = int(s.cx + s.px(ox) + u * s.px(r)); L = int(rs.uniform(.3, 1) * ln * s.k) + 2
            for j in range(L):
                xs = np.array([X, X + 1]) if j < L * .6 else np.array([X]); s.c.put(xs, np.full(len(xs), Y + j), pal(R, 3.2 - j / L * 2.2 - (u > .3) * .8 - (xs - X) * .6))
    def vines(s, y0, y1, r, R, n, rs=None):
        rs = rs or s.rs
        for i in range(n):
            u = rs.uniform(-.85, .85); x = s.cx + u * s.px(r); y = s.px(y0) + rs.rand() * s.px(y1 - y0) * .3; L = rs.uniform(.4, 1) * s.px(y1 - y0)
            for j in range(int(L)):
                x += math.sin(j * .3 + i) * .5; yy = int(y + j)
                if rs.rand() < .35: s.c.put(np.array([int(x) - 1, int(x) + 1]), np.array([yy, yy]), pal(R, np.array([3.4 - (u > 0) * 1.2, 2.4 - (u > 0) * 1.2])))
                s.c.put(np.array([int(x)]), np.array([yy]), pal(R, np.array([2.6 - (u > 0) * 1.2])))
    def flag(s, x, y, h, w, R, sg=1):
        X, Y = int(s.X(x)), int(s.px(y)); h = int(h * s.k); w = int(w * s.k)
        s.c.put(np.full(h, X), Y - np.arange(h), hx("2a2230"))
        for j in range(max(3, h // 3)):
            ln = int(w * (1 - j / max(3, h // 3) * .3)); xs = np.arange(ln); s.c.put(X + sg * (1 + xs), np.full(ln, Y - h + j) + (np.sin(xs * .6) * 1).astype(int), pal(R, 3 - xs / max(1, ln) * 1.2 - (j > h // 4) * .6))
    def crystals(s, x, y, h, R, n=4, lean=0):
        X, Y = s.X(x), s.px(y); h = s.px(h)
        for i in np.argsort(-np.abs(np.arange(n) - n / 2)):
            a = (i - (n - 1) / 2) * .32 + lean + s.rs.uniform(-.06, .06); q = h * (1 - abs(i - (n - 1) / 2) * .22) * s.rs.uniform(.8, 1.05); w = q * .16 + 1; dx, dy = math.sin(a), -math.cos(a); qx, qy = -dy, dx; bx = X + (i - n / 2) * 2
            tx, ty = bx + dx * q, Y + dy * q; mx, my = bx + dx * q * .72, Y + dy * q * .72
            poly(s.c, [(bx - qx * w, Y - qy * w), (mx - qx * w, my - qy * w), (tx, ty), (mx + qx * w, my + qy * w), (bx + qx * w, Y + qy * w)], R, lambda xx, yy, bx=bx, qx=qx, qy=qy: 3.6 - (((xx - bx) * qx + (yy - Y) * qy) > 0) * 1.5 + ((xx + yy).astype(int) % 11 == 0) * .8)
    def spikes(s, Y, r, R, n, ln, up=True):
        Y = s.px(Y); r = s.px(r)
        for i in range(n):
            u = -1 + 2 * (i + .5) / n; X = s.cx + u * r; L = s.px(ln) * (1 - abs(u) * .3); sg = -1 if up else 1; w = max(1.5, s.px(3))
            poly(s.c, [(X - w, Y), (X + u * L * .25, Y + sg * L), (X + w, Y)], R, lambda xx, yy, X=X: 3.2 - (xx > X) * 1.4)
    def glowdots(s, pts, R):
        for (x, y) in pts: X, Y = int(s.X(x)), int(s.px(y)); s.c.put(np.array([X, X + 1, X, X + 1]), np.array([Y, Y, Y + 1, Y + 1]), pal(R, np.array([3., 2.4, 2.4, 1.8])))
# ================= 구역별 탑 =================
def classic(t, S, CN, mat="brick"):
    """1구역과 같은 짜임: 곁탑 둘 + 3단 몸통 + 뾰족 지붕"""
    for sg in (-1, 1): t.cyl(236, 400, 9, 11, S, -.3 * (sg > 0), mat, ox=sg * 27); t.cone(196, 238, 13, CN, X=sg * 27)
    t.cyl(300, 400, 27, 34, S, 0, mat); t.ring(294, 31, S); t.cyl(180, 294, 21, 25, S, 0, mat); t.ring(176, 26, S); t.cyl(96, 176, 16, 19, S, 0, mat); t.ring(90, 21, S); t.cyl(66, 90, 11, 12, S, 0, mat); t.cone(18, 68, 17, CN)
WINS = [(0, 120, 2, 5), (-7, 150, 2, 5), (5, 206, 2, 5), (-8, 236, 2, 5), (3, 266, 2, 5), (0, 76, 2, 4), (-27, 262, 1, 4), (27, 270, 1, 4)]
def grass(t):     # 초원: 풍차 날개를 단 따뜻한 돌탑, 담쟁이, 곁탑에 깃발
    S = ramp("1e2238 2c3248 404660 5a6078 7e8494 aeb0b4 dcd8cc"); classic(t, S, ramp("3a1418 5a2020 7e3028 a4483a c86a50 e8987a")); t.win(WINS)
    IV = ramp("0a2224 12362c 1e5236 337842 58a04e 94c868"); t.vines(300, 400, 30, IV, 9); t.vines(180, 290, 22, IV, 5); t.vines(240, 400, 9, IV, 2)
    t.flag(-27, 196, 22, 10, ramp("5a1a24 8a2a30 c04a40 e47a5a"), -1); t.flag(27, 196, 22, 10, ramp("1a3a6a 2a5a9a 4a86c4 8ab8e4"))
    WD = ramp("1a120c 2e2014 4a3420 6a4c2e 8e6a40"); SL = ramp("6a5a48 9a8a6e c8b894 ecdcb4 fff4dc"); hx_, hy = t.cx, t.px(140); L = t.px(92)
    for k in range(4):           # 풍차 날개 (살짝 돌아간 X자)
        a = .45 + k * 1.5708; ca, sa = math.cos(a), math.sin(a)
        for j in range(int(L)):
            X, Y = hx_ + ca * j, hy + sa * j; t.c.put(np.array([int(X), int(X) + 1]), np.array([int(Y)] * 2), pal(WD, np.array([3.0, 2.0])))
            if j > L * .22:
                w = t.px(20) * (1 if j < L * .95 else .5)
                for q in range(1, int(w)):
                    px_, py_ = X - sa * q, Y + ca * q; lat = (j % max(3, int(t.px(9))) == 0) or q == int(w) - 1
                    t.c.put(np.array([int(px_)]), np.array([int(py_)]), WD[2] if lat else pal(SL, np.array([3.2 - q / w * 1.2 - (k % 2) * .6]))[0])
    ball(t.c, hx_, hy, t.px(4), t.px(4), WD, .5); t.beacon(); t.fog("6f93aa", .3)
def moss(t):      # 이끼숲: 뿌리가 감싸고 이끼가 덮인 탑, 버섯
    S = ramp("0c1c20 16302e 24483f 386354 578470 86ac8c b8d4ac"); MO = ramp("0e2a1a 184424 26602e 3a843a 5eaa4a 96d064 d0f09a"); classic(t, S, ramp("0c1c18 142a22 1e3e2c 2c5638 447448 6a9a62"))
    for (Y, r) in ((294, 31), (176, 26), (90, 21)):     # 이끼 덮인 띠
        for X in range(int(-t.px(r)), int(t.px(r))): h = int(2 + 2 * abs(math.sin(X * .7)) + t.rs.rand() * 2); t.c.put(np.full(h, t.cx + X), int(t.px(Y)) - np.arange(h), pal(MO, 3.5 - X / t.px(r) * 1.4 - np.arange(h) * .2))
    t.drip(300, 30, MO, 14, 22); t.drip(182, 25, MO, 9, 18); t.drip(96, 20, MO, 6, 12); t.win(WINS, ramp("2a6a2a 5ab040 a8ec6a e8ffc0"), "0a1a10")
    RT = ramp("120e10 22181a 3a2a24 584032 7a5e44")
    for i in range(7):          # 뿌리
        sg = 1 if i % 2 else -1; x = t.cx + sg * t.px(34) * t.rs.uniform(.2, 1); y = t.c.h - 1; a = -1.57 - sg * t.rs.uniform(.1, .5)
        for k in range(int(t.px(t.rs.uniform(80, 170)))): x += math.cos(a) * .8; y += math.sin(a) * .8; a += (math.sin(k * .2 + i) * .03); w = max(1, int(3.2 * (1 - k / 220))); t.c.put(int(x) + np.arange(w), np.full(w, int(y)), pal(RT, 3.4 - np.arange(w) * .9))
    MU = ramp("4a1a4a 8a3a8a c870c8 f0b0f0")
    for (x, y, r) in ((-30, 398, 5), (-20, 400, 3.5), (33, 398, 4.5), (24, 400, 3), (-24, 296, 3)): X, Y, rr = t.X(x), t.px(y), t.px(r); ball(t.c, X, Y - rr * 1.2, rr * 1.3, rr * .8, MU, top=Y - rr * 1.1); t.c.put(np.full(int(rr), int(X)), int(Y) - np.arange(int(rr)), hx("c8c0b0"))
    from bghd import foliage
    LA = ramp("081c22 0e2c2c 184234 28603e 45864a 7cb060 bcd888"); rs = np.random.RandomState(2); cx = t.cx; U = t.U
    B = [(cx + rs.uniform(-1, 1) * 30 * U, (150 + rs.uniform(-1, 1) * 34) * U, rs.uniform(9, 15) * U, rs.uniform(7, 11) * U) for _ in range(12)] + [(cx - 30 * U, 300 * U, 10 * U, 7 * U), (cx + 32 * U, 260 * U, 9 * U, 6 * U)]
    B.sort(key=lambda b: b[1]); foliage(t.c, [(cx, 152 * U, 34 * U, 26 * U)] + B, LA, rs)
    t.win([(0, 76, 2, 4), (-7, 236, 2, 5), (3, 266, 2, 5)], ramp("2a6a2a 5ab040 a8ec6a e8ffc0"), "0a1a10"); t.glowdots([(-14, 140), (12, 170), (-4, 120), (20, 140)], ramp("6ab040 c8ff6a f0ffc0"))
    t.beacon(); t.fog("4a7060", .55)
def sand(t):      # 사막: 큰 사암 블록, 양파 지붕, 천 깃발, 모래에 반쯤 묻힘
    S = ramp("3a1e3c 562c48 7a4052 a05c5a c47e66 e0a47c f4cc9c"); DM = ramp("1e2c58 2a4478 3a62a0 5a8ec4 9ac0e0 e8f4ff")
    for sg in (-1, 1): t.cyl(250, 400, 10, 12, S, -.3 * (sg > 0), "block", ox=sg * 29); t.dome(214, 252, 12, DM) if False else None
    for sg in (-1, 1):
        q = t.cx; t.cx = q + int(t.px(29) * sg); t.dome(220, 252, 11, DM); t.cx = q
    t.cyl(296, 400, 30, 36, S, 0, "block"); t.ring(290, 33, S, teeth=False); t.cyl(184, 290, 22, 27, S, 0, "block"); t.ring(178, 28, S, teeth=False); t.cyl(108, 178, 17, 20, S, 0, "block"); t.ring(102, 22, S, teeth=False)
    t.dome(30, 104, 24, DM); t.cone(16, 34, 3, ramp("6a4a20 a87a30 e0b450 fff0a0"))
    BN = ramp("5a1a24 8a2a30 c04a40 e47a5a"); [t.flag(x, y, 18, 9, BN, sg) for (x, y, sg) in ((-29, 222, -1), (29, 222, 1))]
    for (Y, r) in ((290, 33), (178, 28)):           # 줄에 걸린 천
        for X in range(int(-t.px(r)), int(t.px(r))): q = abs(math.sin(X / t.px(r) * 3.14 * 2)); t.c.put(np.array([t.cx + X]), np.array([int(t.px(Y) + 6 + q * 4 * t.k)]), pal(ramp("8a6a2a c8a040 f0d070"), np.array([2.4 - X / t.px(r)])))
    t.win([(x * 1.1, y, w, h) for (x, y, w, h) in WINS if abs(x) < 20] + [(-9, 330, 2, 6), (9, 330, 2, 6)])
    yy, xx = np.mgrid[0:t.c.h, 0:t.c.w]; dn = (yy > t.c.h - t.px(20) + np.sin(xx * .05) * 3 * t.k + np.abs(xx - t.cx) * -.03); SD = ramp("7a4a3a a06a4a c48e5e e0b07a f4d098"); t.c.c[dn] = pal(SD, 3 - (yy[dn] - (t.c.h - t.px(20))) * .12 + np.sin(xx[dn] * .3) * .3); t.c.a[dn] = 1
    t.beacon(); t.fog("f0c088", .35)
def snow(t):      # 설원: 얼음 덩어리 탑, 눈 덮인 띠, 고드름, 얼음 가시 지붕
    S = ramp("16264a 223a62 34527e 5072a0 7698be a4c0d8 d8e8f4"); IC = ramp("2a4a7a 4a78aa 7ab0d8 b0dcf0 e8f8ff ffffff"); SN = ramp("8aa4c8 b4c8e0 dce8f4 ffffff")
    for sg in (-1, 1): t.cyl(236, 400, 9, 11, S, -.3 * (sg > 0), "ice", ox=sg * 27); t.cone(186, 238, 12, IC, X=sg * 27, p=1.6)
    t.cyl(300, 400, 27, 34, S, 0, "ice"); t.ring(294, 31, S, teeth=False); t.cyl(180, 294, 21, 25, S, 0, "ice"); t.ring(176, 26, S, teeth=False); t.cyl(96, 176, 16, 19, S, 0, "ice"); t.ring(90, 21, S, teeth=False); t.cyl(66, 90, 11, 12, S, 0, "ice"); t.cone(10, 68, 15, IC, p=1.7)
    for (Y, r, ox) in ((294, 32, 0), (176, 27, 0), (90, 22, 0), (236, 11, -27), (236, 11, 27)):
        for X in range(int(-t.px(r)) - 1, int(t.px(r)) + 2): h = int(2 + 1.5 * abs(math.sin(X * .5)) * t.k); t.c.put(np.full(h, t.cx + int(t.px(ox)) + X), int(t.px(Y)) - np.arange(h), pal(SN, 3.2 - X / t.px(r) * 1.2 - np.arange(h) * .2))
    t.drip(300, 31, IC, 16, 16); t.drip(182, 26, IC, 11, 13); t.drip(96, 21, IC, 8, 10)
    t.crystals(-30, 400, 34, IC, 4, -.3); t.crystals(32, 400, 28, IC, 3, .3); t.crystals(-14, 294, 16, IC, 3, -.2); t.crystals(-24, 176, 14, IC, 3, -.7); t.crystals(22, 90, 12, IC, 2, .6); t.crystals(34, 300, 18, IC, 3, .9)
    t.win(WINS, ramp("3a6aa8 6ab0e8 bce8ff ffffff"), "0e1a33"); t.beacon(); t.fog("d4e8f8", .45)
def lava(t):      # 화산: 현무암 기둥 탑, 금 간 틈으로 용암 빛, 흘러내리는 용암
    S = ramp("100810 1c0e14 2a161a 3e2222 58302a 7a4434 a06048"); LV = ramp("6a1a0a b8380c f06a1a ffaa3a ffe08a fffadc")
    for sg in (-1, 1): t.cyl(240, 400, 10, 13, S, -.3 * (sg > 0), "basalt", ox=sg * 28); t.spikes(242, 12, S, 3, 26)
    for sg in (-1, 1): pass
    t.cyl(300, 400, 28, 36, S, 0, "basalt"); t.ring(294, 32, S); t.cyl(180, 294, 21, 26, S, 0, "basalt"); t.ring(176, 27, S); t.cyl(96, 176, 16, 20, S, 0, "basalt"); t.ring(90, 21, S); t.cyl(66, 90, 11, 12, S, 0, "basalt"); t.cone(18, 68, 17, S)
    rs = np.random.RandomState(5)
    for i in range(16):           # 용암 금
        x = t.cx + rs.uniform(-.7, .5) * t.px(26); y = t.px(rs.uniform(110, 390)); a = 1.57 + rs.uniform(-.6, .6)
        for k in range(int(t.px(rs.uniform(18, 46)))): x += math.cos(a); y += math.sin(a) * .9; a += rs.uniform(-.4, .4); t.c.put(np.array([int(x), int(x) + 1]), np.array([int(y)] * 2), pal(LV, np.array([3.9 - k * .03, 2.6 - k * .03])))
    t.drip(300, 32, LV, 9, 20, rs=rs); t.drip(182, 26, LV, 6, 14, rs=rs); t.win(WINS, ramp("8a1a0a e0501a ff9a3a ffe08a"), "0a0406")
    for i in range(10): X = t.X(rs.uniform(-30, 30)); Y = t.px(rs.uniform(60, 300)); t.c.put(np.array([int(X)]), np.array([int(Y)]), hx("ffb04a"), .9)
    t.beacon(); t.fog("7a2a1a", .4)
def grave(t):     # 묘지: 꼭대기가 부러진 고딕 탑, 큰 첨탑들, 보랏빛 유령불, 박쥐
    S = ramp("1e1a2a 302a3e 4a4258 6c6478 948ca0 bcb4c4 e4dcdc"); CN = ramp("0e0a1c 181430 26204a 3a3266 564c88 8076ac"); GH = ramp("5a2a8a 9a5ae0 d0a0ff f4e8ff")
    for sg in (-1, 1): t.cyl(206, 400, 9, 12, S, -.3 * (sg > 0), ox=sg * 31); t.cone(140, 208, 12, CN, X=sg * 31, p=.85, stripe=4)
    t.cyl(300, 400, 27, 34, S); t.ring(294, 31, S); t.cyl(180, 294, 20, 25, S); t.ring(176, 26, S); t.cyl(96, 176, 15, 19, S); t.ring(90, 21, S); t.cyl(60, 90, 12, 13, S)
    yy, xx = np.mgrid[0:t.c.h, 0:t.c.w]                           # 부러진 꼭대기: 들쭉날쭉한 끝
    top = t.px(60) - (np.abs(np.sin((xx - t.cx) * 1.3)) * t.px(10) + (xx - t.cx) * .25)
    t.c.a[(yy < top) & (yy > t.px(30)) & (np.abs(xx - t.cx) < t.px(14))] = 0
    X0, Y0 = t.X(-4), t.px(56); a = -2.3; L_ = t.px(44); W_ = t.px(15)      # 부러져 옆으로 기운 지붕 조각
    tx, ty = X0 + math.cos(a) * L_, Y0 + math.sin(a) * L_; nx, ny = -math.sin(a), math.cos(a)
    poly(t.c, [(X0 - nx * W_, Y0 - ny * W_), (tx, ty), (X0 + nx * W_, Y0 + ny * W_)], ramp("26204a 3e3466 5c5088 8476b0 b0a4d4"), lambda a_, b_: 3.4 - ((a_ - X0) * nx + (b_ - Y0) * ny > 0) * 1.6 - ((a_ + b_).astype(int) % 5 == 0) * .7)
    t.c.put(np.full(int(t.px(54)), t.cx), np.arange(int(t.px(54))) + 6, hx("3a3448"))     # 쇠 장대에 걸린 주사위 불빛
    for (Y, r, h) in ((294, 31, 74), (176, 26, 60), (90, 21, 40)):    # 큰 첨탑
        for sg in (-1, 1):
            if Y == 176 and sg > 0: continue     # 하나는 부러졌어요
            q = t.cx; t.cx = q + int(t.px(r - 2) * sg); t.cyl(Y - h * .45, Y + 2, 5, 6, S, -.4 * (sg > 0)); t.cone(Y - h, Y - h * .45 + 1, 8, CN, p=.8, stripe=4); t.cx = q
    for (x, y, w, h) in ((0, 210, 7, 22), (0, 330, 6, 18)):          # 보랏빛 아치 창
        X, Y = t.X(x), t.px(y); W_, H_ = t.px(w), t.px(h); poly(t.c, [(X - W_, Y + H_), (X - W_, Y), (X, Y - W_ * 1.3), (X + W_, Y), (X + W_, Y + H_)], GH, lambda a, b, Y=Y, H_=H_: 3.3 - (b - Y) / H_ * 1.8)
        t.c.put(np.full(int(H_ + W_), int(X)), int(Y - W_) + np.arange(int(H_ + W_)), hx("1a1430"))
    for (x, y, r) in ((-22, 250, 5), (19, 140, 4)):   # 무너진 구멍
        yy, xx = np.mgrid[-int(t.px(r)):int(t.px(r)) + 1, -int(t.px(r)):int(t.px(r)) + 1]; e = (xx ** 2 + yy ** 2 * 1.4 + np.sin(xx * 2) * 3 < t.px(r) ** 2); t.c.put(xx[e] + int(t.X(x)), yy[e] + int(t.px(y)), hx("0a0816"))
    t.win([w_ for w_ in WINS if w_[0] != 0], GH, "0a0818")
    for (x, y) in ((-44, 100), (-52, 80), (46, 130), (40, 40), (-36, 30), (54, 70)):     # 박쥐
        X, Y = int(t.X(x)), int(t.px(y)); t.c.put(np.array([X - 4, X - 3, X - 2, X - 1, X, X + 1, X + 2, X + 3, X + 4, X]), np.array([Y - 2, Y - 1, Y, Y, Y, Y, Y, Y - 1, Y - 2, Y + 1]), hx("0c0a14"))
    t.vines(300, 400, 30, ramp("121a1a 1e3028 30483a 4a6a4c"), 5)
    for (x, y) in ((-44, 200), (44, 120), (-40, 300), (14, 40), (-12, 50)): ball(t.c, t.X(x), t.px(y), 2, 2, GH, .6)
    t.beacon(); t.fog("3e3668", .3)
def crystal(t):   # 수정협곡: 몸통을 뚫고 커다란 수정이 솟은 탑, 지붕도 큰 수정
    S = ramp("120e2a 1e1840 2e265a 443a78 625898 8a80b8 b8b0dc"); CR = ramp("3a1a6a 6a2ab0 a050e8 d090ff f4d8ff ffffff"); CB = ramp("1a4a7a 2a80c0 4ac0f0 a0f0ff f0ffff")
    for sg in (-1, 1): t.cyl(240, 400, 9, 11, S, -.3 * (sg > 0), ox=sg * 27); t.crystals(sg * 27, 242, 40, CR if sg < 0 else CB, 3, sg * .15)
    t.cyl(300, 400, 27, 34, S); t.ring(294, 31, S); t.cyl(180, 294, 21, 25, S); t.ring(176, 26, S); t.cyl(96, 176, 16, 19, S); t.ring(90, 21, S); t.cyl(66, 90, 11, 12, S)
    t.crystals(0, 72, 66, CR, 5)
    for (x, y, h, R, n, lean) in ((-20, 150, 52, CB, 3, -1.05), (20, 120, 44, CR, 3, 1.0), (-24, 270, 58, CR, 4, -1.1), (24, 225, 50, CB, 3, 1.05), (-30, 360, 40, CB, 3, -1.0), (30, 340, 44, CR, 3, 1.1)): t.crystals(x, y, h, R, n, lean)
    t.crystals(-34, 400, 34, CR, 4, -.4); t.crystals(36, 400, 28, CB, 3, .4)
    t.win(WINS, ramp("4a2a9a 9a6ae8 d8b0ff fff0ff"), "0e0a22")
    for (x, y) in ((-58, 120), (58, 90), (-62, 250), (60, 220), (-6, 30), (8, 40)): ball(t.c, t.X(x), t.px(y), 1.5, 1.5, CB, 1)
    t.beacon(); t.fog("7a6aa8", .25)
def coast(t):     # 폭풍해안: 붉은 띠 등대 탑, 아래엔 파도 부서지는 바위
    S = ramp("0e141e 182230 26344a 3a4c64 546a80 7a909e a8bcc4"); RD = ramp("2a0c10 4a141a 7a2028 a83434 cc5a4a e48a70 f4b8a0")
    yy, xx = np.mgrid[0:t.c.h, 0:t.c.w]; RK = ramp("0a1018 141e2a 222e3c 34404e 4a5662")
    for sg in (-1, 1): t.cyl(250, 372, 9, 11, S, -.3 * (sg > 0), ox=sg * 27); t.cone(214, 252, 12, RD, X=sg * 27)
    for i, (a, b) in enumerate(((96, 150), (150, 204), (204, 258), (258, 312), (312, 372))):
        r0 = 18 + (a - 96) / 276 * 14; r1 = 18 + (b - 96) / 276 * 14; t.cyl(a, b, r0, r1, RD if i % 2 == 0 else S, 0, "brick")
    t.ring(90, 23, S); t.cyl(56, 90, 14, 15, S, .5, "none")       # 등불 방
    for X in range(-int(t.px(13)), int(t.px(13)), max(2, int(t.px(5)))): t.c.put(np.full(int(t.px(28)), t.cx + X), int(t.px(60)) + np.arange(int(t.px(28))), hx("1a2230"))
    t.cone(26, 58, 18, RD); t.glowdots([(-6, 70), (5, 74), (0, 80)], WIN)
    rock = yy > t.c.h - t.px(34) + np.abs(np.sin(xx * .09)) * t.px(12) - np.abs(xx - t.cx) * .0; t.c.c[rock] = pal(RK, 3.2 - (xx[rock] - t.cx) / t.c.w * 2 - (yy[rock] - t.c.h + t.px(34)) * .05); t.c.a[rock] = 1
    rs = np.random.RandomState(8)
    for i in range(int(90 * t.k)):        # 물보라
        X = rs.randint(t.c.w); Y = int(t.c.h - t.px(30) - rs.rand() ** 2 * t.px(40)); t.c.put(np.array([X]), np.array([Y]), hx("e8f4f8"), rs.uniform(.4, .9))
    t.win([(x, y, w, h) for (x, y, w, h) in WINS if y > 110 and abs(x) < 20]); t.beacon(); t.fog("a8c0cc", .4)
def cloud(t):     # 구름다리: 하늘에 떠 있는 바위섬 위의 탑, 섬에서 떨어지는 폭포, 아래에 구름
    S = ramp("1e2a56 2c3c70 40528e 5a70a8 8094c4 b0c0e0 e0e8f8"); CL = ramp("6274a4 8494c0 a8b4d8 ccd4ec eef2fa ffffff"); RK = ramp("1a1830 2a2644 3e3858 5a5070 7a6e88 a094a8")
    classic(t, S, ramp("1a1a48 262a64 383e84 5058a4 7a80c4 aab0e0"), "block")
    for sg in (-1, 1): t.flag(sg * 27, 196, 20, 9, ramp("a08030 d0b040 f0d870 fff4c0"), sg)
    t.win(WINS)
    B = t.px(400); yy, xx = np.mgrid[0:t.c.h, 0:t.c.w]; u = (xx - t.cx) / t.px(54)          # 바위섬 (아래가 뾰족)
    dep = t.px(70) * np.clip(1 - u * u, 0, 1) ** .8 * (.75 + .25 * np.sin(xx * .35))
    isl = (np.abs(u) < 1) & (yy >= B - 2) & (yy < B + dep); t.c.c[isl] = pal(RK, 3.6 - u[isl] * 1.4 - (yy[isl] - B) / t.px(16) - ((xx[isl] + (yy[isl] // 4) * 3) % 9 == 0) * .6); t.c.a[isl] = 1
    gr = (np.abs(u) < 1) & (yy >= B - 3) & (yy < B + 1); t.c.c[gr] = pal(ramp("2a5a3a 4a8a4a 7ab860 b0e080"), 2.5 - u[gr]); t.c.a[gr] = 1
    WF = ramp("4a6aa0 8ab0e0 cce4f8 ffffff")
    for x0 in (-40, 38):     # 폭포
        X = int(t.X(x0))
        for j in range(int(t.c.h - B)): w = 2 + j // 40; xs = np.arange(X, X + w); t.c.put(xs, np.full(len(xs), int(B) + j), pal(WF, 3 - (xs - X) * .6 - ((j + xs * 3) % 7 == 0) * 1.2), max(.15, .95 - j / (t.c.h - B) * .8))
    for (x, y, r) in ((-66, 300, 7), (68, 250, 6), (-62, 170, 5), (64, 400, 6)):          # 떠다니는 돌
        X, Y, R_ = t.X(x), t.px(y), t.px(r); pts = [(X - R_ * 1.4, Y), (X + R_ * 1.4, Y), (X + R_ * .2, Y + R_ * 2)]; poly(t.c, pts, RK, lambda a, b, X=X: 3.2 - (a > X) * 1.3); t.c.put(np.arange(int(X - R_ * 1.4), int(X + R_ * 1.4)), np.full(int(X + R_ * 1.4) - int(X - R_ * 1.4), int(Y)), hx("6aa05a"))
    rs = np.random.RandomState(3)
    for (Y, w) in ((262, 56),):                                     # 허리 구름
        for i in range(10): X = t.cx + rs.uniform(-1, 1) * t.px(w); ry = t.px(rs.uniform(5, 8)); ball(t.c, X, t.px(Y) + rs.uniform(-1, 1) * t.px(5), ry * 1.6, ry, CL, -.2)
    t.beacon(); t.fog("8494c0", .15, 40)
def swamp(t):     # 역병늪: 썩은 판자로 덧댄 탑, 늘어진 이끼, 독버섯, 초록 창
    S = ramp("0c120a 162012 223018 32441e 4a5e2e 6e7e4e 98a478"); WD = ramp("100c08 1e1810 2e2618 423822 5a4c30 786640"); MO = ramp("1a2a10 2a401a 3e5a24 587a32 7a9a48 a8c070")
    for sg in (-1, 1): t.cyl(236, 400, 9, 11, WD, -.3 * (sg > 0), "wood", ox=sg * 27); t.cone(200, 238, 13, WD, X=sg * 27, p=.9)
    t.cyl(300, 400, 27, 34, S); t.ring(294, 31, WD, teeth=False); t.cyl(180, 294, 21, 25, WD, 0, "wood"); t.ring(176, 26, WD, teeth=False); t.cyl(96, 176, 16, 19, S); t.ring(90, 21, WD, teeth=False); t.cyl(66, 90, 11, 12, WD, 0, "wood"); t.cone(18, 68, 17, WD, p=.9, stripe=3)
    t.drip(300, 31, MO, 18, 26); t.drip(182, 26, MO, 12, 22); t.drip(96, 21, MO, 9, 16); t.drip(240, 11, MO, 3, 10, ox=-27); t.drip(240, 11, MO, 3, 10, ox=27)
    t.win(WINS, ramp("2a5a0a 6aa81a b8f04a f4ffb0"), "080c04")
    MU = ramp("3a0a2a 6a1a4a a8306a e0609a ffb0d0")
    for (x, y, r) in ((-33, 396, 6), (-24, 399, 4), (31, 396, 5), (40, 399, 3.5), (-26, 294, 3.5), (22, 176, 3)):
        X, Y, rr = t.X(x), t.px(y), t.px(r); t.c.put(np.full(int(rr * 1.2), int(X)), int(Y) - np.arange(int(rr * 1.2)), hx("d8d0b8")); ball(t.c, X, Y - rr * 1.3, rr * 1.4, rr * .8, MU, top=Y - rr * 1.15); t.glowdots([(x - r * .4, y - r * 1.6), (x + r * .3, y - r * 1.4)], ramp("c8c8b0 ffffe8 ffffff"))
    rs = np.random.RandomState(6)
    for i in range(int(14 * t.k)): X = int(t.cx + rs.uniform(-1.4, 1.4) * t.px(34)); Y = int(t.c.h - rs.rand() * t.px(200)); t.c.put(np.array([X]), np.array([Y]), hx("c8ff6a"), .9)
    t.beacon(); t.fog("4a5e2e", .5)
def shadow(t):    # 그림자성: 검은 유리 탑, 가시 돋친 띠와 뿔, 붉은 창, 쇠사슬
    S = ramp("100810 1c0e1a 2a1626 3e2236 58304a 784462 a06480"); SP = ramp("08040a 140a12 22121e 341c2e 4e2a44"); RD = ramp("5a0a14 a81a24 f0403a ff9a7a")
    for sg in (-1, 1): t.cyl(226, 400, 9, 12, S, -.3 * (sg > 0), "obsidian", ox=sg * 28); t.cone(170, 228, 11, SP, X=sg * 28, p=.8)
    t.cyl(300, 400, 28, 35, S, 0, "obsidian"); t.ring(294, 31, S, teeth=False); t.spikes(294, 33, SP, 7, 14); t.cyl(180, 294, 21, 26, S, 0, "obsidian"); t.ring(176, 26, S, teeth=False); t.spikes(176, 28, SP, 6, 12); t.cyl(96, 176, 16, 19, S, 0, "obsidian"); t.ring(90, 21, S, teeth=False); t.spikes(90, 22, SP, 5, 10); t.cyl(66, 90, 11, 12, S, 0, "obsidian")
    for sg in (-1, 1):       # 뿔
        X0, Y0 = t.X(sg * 10), t.px(70)
        for k in range(int(t.px(40))): f = k / t.px(40); X = X0 + sg * (math.sin(f * 1.6) * t.px(16)); Y = Y0 - f * t.px(46); w = max(1, int(t.px(4) * (1 - f))); t.c.put(int(X) + np.arange(-w, w + 1), np.full(2 * w + 1, int(Y)), pal(SP, 3.6 - np.arange(-w, w + 1) * sg * .5 - f))
    t.cone(16, 68, 15, SP, p=.8, stripe=99)
    for (y0, y1) in ((200, 286),):           # 쇠사슬
        for k in range(int(t.px(y1 - y0))): X = int(t.X(-21 + k / t.px(y1 - y0) * 42)); Y = int(t.px(y0) + math.sin(k / t.px(y1 - y0) * 3.14) * t.px(24) + k * .2); (k % 3 != 0) and t.c.put(np.array([X]), np.array([Y]), hx("8a7a8a"))
    t.win(WINS, RD, "0a0204"); t.beacon(); t.fog("2a1626", .45)
def spire(t):     # 탑의 문턱: 바로 그 탑. 흰 돌과 금테, 많은 창, 긴 깃발
    S = ramp("1a1a40 262a58 363c74 4a5490 6a76b0 98a4d0 d8d4e8"); GD = ramp("5a3a10 9a6a20 d0a040 f0d070 fff4c0"); CN = ramp("101440 1a2060 283090 3a48b8 6070d8 a0b0f0")
    for sg in (-1, 1): t.cyl(220, 400, 10, 12, S, -.3 * (sg > 0), "block", ox=sg * 30); t.ring(220, 12, GD, 4, ox=sg * 30); t.cone(168, 222, 13, CN, X=sg * 30, p=1.4)
    t.cyl(300, 400, 28, 35, S, 0, "block"); t.ring(294, 32, GD); t.cyl(180, 294, 21, 26, S, 0, "block"); t.ring(176, 27, GD); t.cyl(96, 176, 16, 20, S, 0, "block"); t.ring(90, 21, GD); t.cyl(66, 90, 11, 12, S, 0, "block"); t.ring(62, 13, GD, 3, teeth=False); t.cone(12, 64, 16, CN, p=1.4)
    for sg in (-1, 1): t.flag(sg * 30, 168, 30, 12, ramp("1a3a8a 2a5ac0 4a86e4 a0c8ff"), sg)
    for (Y0, Y1, r) in ((300, 400, 30), (180, 294, 23)):       # 금빛 세로 띠
        for u in (-.5, .5):
            X = int(t.cx + u * t.px(r)); t.c.put(np.full(int(t.px(Y1 - Y0)), X), int(t.px(Y0)) + np.arange(int(t.px(Y1 - Y0))), pal(GD, np.full(int(t.px(Y1 - Y0)), 2.8 - u * 1.5)))
    t.win(WINS + [(-12, 330, 2, 6), (12, 330, 2, 6), (-10, 215, 2, 5), (9, 130, 2, 5), (0, 360, 3, 8)]); t.beacon(); t.fog("6a76b0", .4)
ZT = dict(grass=grass, moss=moss, sand=sand, snow=snow, lava=lava, grave=grave, crystal=crystal, coast=coast, cloud=cloud, swamp=swamp, shadow=shadow, spire=spire)
WU = {}
HU = dict(cloud=500)   # 구름다리 탑은 땅에서 떠 있어요 (아래 100단위는 폭포와 빈 하늘)
if __name__ == "__main__":
    O = sys.argv[1]
    for z in sys.argv[2:] or list(ZT):
        t = T(K[z], WU.get(z, 176), HU.get(z, 400)); ZT[z](t); t.c.outline(hx("080a14"), .55) if False else None; t.save(os.path.join(O, z + "_tower.png")); print(z, t.c.w, t.c.h)
