# 다이스 원정대 끝없는 탑 안 배경 (2026-12-28): 12구역 "탑의 문턱" 다음, 탑 안으로 들어가 층을 올라요
#   ruin 무너진 회랑 (1~10층) → library 잠든 서고 (11~20층) → clock 태엽 시계탑 (21~30층) → 다시 회랑부터 (더 센 몬스터)
# 탑 안이라 하늘 자리에 높은 안쪽 벽과 큰 창(밖은 밤하늘)을 그려요. "tower" 자리에는 장소마다 큰 장식 하나 (기둥 화로, 촛대 책탑, 큰 시계)
# 사용: python3 bgtower.py <assets/a/bg> [장소...]   (bghd.py, bgzone.py 와 같은 크기·도트 규칙)
import sys, os, math
import numpy as np
from PIL import Image
from bghd import W, GT, Z, hx, ramp, pal, noise, Can
from bgzone import H, TW, TH, MW, MH, grid, fill, haze, poly, ball, rock, dots, ground, mist, scatter
from bgzone2 import bricks, banner, brazier, statue
sin, cos, pi = math.sin, math.cos, math.pi
# ---------- 같이 쓰는 그림 ----------
def arch(c, X, Y0, Y1, w, R, lvf):
    """위가 둥근 창/문 모양 (X 가운데, Y0 꼭대기, Y1 바닥, w 반폭)"""
    y, x = np.mgrid[int(Y0):int(Y1), int(X - w):int(X + w) + 1].astype(float); e = (y >= Y0 + w) | (((x - X) / w) ** 2 + ((y - Y0 - w) / w) ** 2 <= 1)
    c.put(x[e].astype(int), y[e].astype(int), pal(R, lvf(x[e], y[e])))
def wall(Rb, bw, bh, win, NS, light, rs, moonp=None, dark=.55):
    """안쪽 벽(하늘 자리): 벽돌 + 큰 창 (창 밖은 밤하늘과 별) + 창에서 비스듬히 들어오는 빛"""
    c = Can(W, H); bricks(c, 0, 0, W, H, Rb, bw, bh, -.2); y, x = grid(W, H)
    c.c *= (1 - dark * np.clip(1 - y / H, 0, 1) ** 1.6)[..., None]       # 천장 쪽은 어둡게
    for (X, Y0, Y1, w) in win:
        arch(c, X, Y0 - 5, Y1 + 5, w + 5, Rb, lambda x, y: 3.6 - (x - X + w + 5) / (2 * w + 10) * 1.6 + (np.abs(x - X) > w) * .3)       # 돌 테두리
        y_, x_ = np.mgrid[int(Y0):int(Y1), int(X - w):int(X + w) + 1].astype(float); e = (y_ >= Y0 + w) | (((x_ - X) / w) ** 2 + ((y_ - Y0 - w) / w) ** 2 <= 1)
        t = np.round((y_ - Y0) / (Y1 - Y0) * 12) / 12; col = np.dstack([np.interp(t, [a for a, _ in NS], [hx(b)[k] for _, b in NS]) for k in range(3)])
        st = (rs.rand(*x_.shape) < .012) * rs.uniform(.3, 1, x_.shape); col += st[..., None] * np.array([230, 235, 255]) * (1 - t[..., None] * .7)
        mul = (np.abs(x_ - X) < 1.2) | ((np.abs(y_ - (Y0 + w + (Y1 - Y0 - w) * .45)) < 1.2) & (y_ > Y0 + w * .6))       # 창살
        col[mul] = hx("0c0a14"); c.c[y_[e].astype(int), x_[e].astype(int)] = col[e]
        if moonp and moonp[0] == X: ball(c, X + w * .25, Y0 + w * 1.1, w * .32, w * .32, ramp("8a8aa8 b8b8d0 e0e0f0 fafaff ffffff"), .6)
    for (X, Y0, Y1, w) in win:      # 빛줄기: 창에서 오른쪽 아래로
        sl = .55; d = (x - X) - (y - Y1) * sl; m = (y > Y0 + w) & (np.abs(d) < w * (1 + (y - Y1).clip(0) / 260)); k = np.clip(1 - (y - Y1).clip(0) / 420, 0, 1) * (y > Y1 - 4)
        c.c += (np.round(m * k * 5) / 5 * .14)[..., None] * hx(light)
    return np.clip(c.c, 0, 255)
def pillar(c, X, Y, w, h, R, cap, rs, broken=False):
    """기둥: 홈 파인 몸통, 위아래 받침 (broken 이면 위가 부러져 있어요)"""
    top = Y - h
    if broken:
        k = rs.uniform(-1, 1); pts = [(X - w, Y), (X - w, top + 8 + k * 4), (X - w * .3, top + 3), (X + w * .2, top + 9), (X + w, top + 1 - k * 3), (X + w, Y)]
    else: pts = [(X - w, Y), (X - w, top), (X + w, top), (X + w, Y)]
    poly(c, pts, R, lambda x, y: 3.3 - (x - X + w) / (2 * w) * 2.0 - ((np.abs((x - X + w) % 4)) < 1) * .7 + (rs.rand(len(x)) < .04) * -.8)
    for (yy, ww) in ((Y, 3), (Y - 4, 2)): poly(c, [(X - w - ww, yy), (X - w - ww, yy - 4), (X + w + ww, yy - 4), (X + w + ww, yy)], cap, lambda x, y: 3.6 - (x - X) * .1)
    if not broken:
        for (yy, ww) in ((top, 2), (top - 4, 4)): poly(c, [(X - w - ww, yy), (X - w - ww, yy - 4), (X + w + ww, yy - 4), (X + w + ww, yy)], cap, lambda x, y: 3.6 - (x - X) * .1)
def gear(c, X, Y, r, R, teeth=None, rot=0.0, hole=True, spokes=5):
    """톱니바퀴: 톱니, 바퀴살, 가운데 축"""
    n = teeth or max(8, int(r * .9)); yy, xx = np.mgrid[int(-r) - 4:int(r) + 5, int(-r) - 4:int(r) + 5].astype(float); d = np.hypot(xx, yy); a = np.arctan2(yy, xx) + rot
    tooth = (np.cos(a * n) > .2) & (d < r + 3); body = (d < r) | tooth
    ring_ = d > r * .72; sp = np.zeros_like(body)
    for i in range(spokes): b = rot * 0 + i * 2 * pi / spokes - rot; sp |= np.abs(np.sin(np.arctan2(yy, xx) - b)) * d < max(1.6, r * .09)
    e = body & (ring_ | sp | (d < r * .22)) & ~((d < r * .1) & hole)
    l = 2.6 - (xx * .5 + yy * .7) / max(1, r) * 1.2 + (np.abs(d - r * .72) < 1.1) * -.8 + (np.abs(d - r) < 1.1) * .7 + tooth * (d > r) * .3
    c.put(xx[e].astype(int) + int(X), yy[e].astype(int) + int(Y), pal(R, l[e]))
def shelf(c, X, Y, w, h, WD, rs, cols, rows=None):
    """책장: 나무 틀, 칸마다 색 다른 책등 (가끔 기운 책, 빈 칸)"""
    poly(c, [(X - w, Y), (X - w, Y - h), (X + w, Y - h), (X + w, Y)], WD, lambda x, y: np.full(len(x), 1.0))
    rows = rows or max(3, int(h / 22)); rh = (h - 6) / rows
    for r_ in range(rows):
        y1 = Y - 3 - r_ * rh; y0 = y1 - rh + 3; x = X - w + 3
        while x < X + w - 4:
            bw = rs.randint(2, 5); bh = rh - 3 - rs.randint(0, 5); col = cols[rs.randint(len(cols))]
            if rs.rand() < .07: x += rs.randint(4, 9); continue
            poly(c, [(x, y1), (x, y1 - bh), (x + bw, y1 - bh), (x + bw, y1)], col, lambda xx, yy: 3.0 - (xx - x) / max(1, bw) * 1.4 + (np.abs(yy - (y1 - bh * .7)) < 1) * 1.0)
            x += bw + 1
        poly(c, [(X - w, y1 + 3), (X - w, y1), (X + w, y1), (X + w, y1 + 3)], WD, lambda x, y: 3.4 - (y - y1) * .5)
    for sx in (-1, 1): poly(c, [(X + sx * w - 3, Y), (X + sx * w - 3, Y - h - 4), (X + sx * w + 3, Y - h - 4), (X + sx * w + 3, Y)], WD, lambda x, y: 3.2 - (x - X - sx * w + 3) / 6 * 1.6)
    poly(c, [(X - w - 6, Y - h), (X - w - 6, Y - h - 6), (X + w + 6, Y - h - 6), (X + w + 6, Y - h)], WD, lambda x, y: 3.8 - (y - Y + h + 6) * .3)
def candle(c, X, Y, h, WX, rs):
    poly(c, [(X - 1.5, Y), (X - 1.5, Y - h), (X + 1.5, Y - h), (X + 1.5, Y)], WX, lambda x, y: 3.6 - (x - X + 1.5) * .8)
    FL = ramp("c8562a ff9a3a ffd86a fff8d0")
    for j in range(5): c.put(np.array([int(X) - (j < 2), int(X)]), np.full(2, int(Y - h - 1 - j)), pal(FL, np.full(2, 3.2 - j * .6)))
def lamp(c, X, Y, h, PO, GL, rs):
    """가로등: 쇠기둥 끝에 매달린 둥근 등"""
    poly(c, [(X - 1.5, Y), (X - 1.5, Y - h), (X + 1.5, Y - h), (X + 1.5, Y)], PO, lambda x, y: 3.2 - (x - X + 1.5) * .9)
    poly(c, [(X - 1, Y - h), (X - 1, Y - h - 3), (X + 12, Y - h - 3), (X + 12, Y - h)], PO, lambda x, y: np.full(len(x), 3.0))
    ball(c, X + 11, Y - h + 6, 4, 5, GL, .8); poly(c, [(X + 7, Y - h + 2), (X + 15, Y - h + 2), (X + 13, Y - h - 1), (X + 9, Y - h - 1)], PO, lambda x, y: np.full(len(x), 3.4))
def pipe(c, x0, y0, x1, y1, r, R):
    """굵은 관 (가로 또는 세로), 이음매 고리"""
    if abs(x1 - x0) > abs(y1 - y0):
        ys = np.arange(int(-r), int(r) + 1)
        for X in range(int(min(x0, x1)), int(max(x0, x1))): ring_ = (X % 26) < 3; c.put(np.full(len(ys), X), ys + int(y0), pal(R, 3.0 - ys / r * 1.6 + ring_ * .8 - (np.abs(ys) == int(r)) * .8))
    else:
        xs = np.arange(int(-r), int(r) + 1)
        for Y in range(int(min(y0, y1)), int(max(y0, y1))): ring_ = (Y % 26) < 3; c.put(xs + int(x0), np.full(len(xs), Y), pal(R, 3.0 - xs / r * 1.6 + ring_ * .8 - (np.abs(xs) == int(r)) * .8))
def motes(c, rs, n, col, ymin, ymax, a=(.25, .7), big=.15):
    for i in range(n):
        X, Y = rs.randint(c.w), rs.randint(ymin, ymax); q = rs.uniform(*a); c.put(np.array([X]), np.array([Y]), hx(col), q)
        if rs.rand() < big: c.put(np.array([X + 1, X - 1, X, X]), np.array([Y, Y, Y + 1, Y - 1]), hx(col), q * .5)
def rail(c, y0, y1, R, step=9, cap=None):
    """난간: 위아래 가로대 + 둥근 난간동자"""
    for X in range(0, c.w, step):
        for Y in range(int(y0) + 3, int(y1)):
            t = (Y - y0) / (y1 - y0); r = 1.6 + abs(sin(t * pi * 2)) * 1.2; xs = np.arange(int(-r), int(r) + 1); c.put(xs + X, np.full(len(xs), Y), pal(R, 2.8 - xs / max(1, r) * 1.2))
    for (Y, h) in ((y0, 4), (y1 - 2, 3)): poly(c, [(0, Y), (0, Y + h), (c.w, Y + h), (c.w, Y)], cap if cap is not None else R, lambda x, y: 3.6 - (y - Y) * .5)
def cloth(c, rs, n, R, ymin, ymax, w=(4, 8)):
    """떠다니는 책장(종이): 조금 기운 작은 사각형, 한쪽 그늘"""
    for i in range(n):
        X, Y = rs.randint(c.w), rs.randint(ymin, ymax); a = rs.uniform(-.7, .7); ww, hh = rs.uniform(*w), rs.uniform(w[0] * .7, w[1] * .8); ca, sa = cos(a), sin(a)
        P = [(X + dx * ca - dy * sa, Y + dx * sa + dy * ca) for dx, dy in ((-ww, -hh), (ww, -hh), (ww, hh), (-ww, hh))]
        poly(c, P, R, lambda x, y: 3.4 - (x - X) / ww * .7 - (y - Y) / hh * .5)
        for k in range(2): yy = Y - hh * .3 + k * hh * .5; c.put(np.arange(int(X - ww * .6), int(X + ww * .5)), np.full(int(X + ww * .5) - int(X - ww * .6), int(yy)), R[1], .6)
    c.outline(hx("2a2030"), .4)
def steam(c, rs, n, col, ymin, ymax):
    """증기 덩이: 흐린 둥근 점 무리"""
    for i in range(n):
        X, Y = rs.randint(c.w), rs.randint(ymin, ymax); s = rs.uniform(6, 16)
        for k in range(10): ox, oy = rs.uniform(-s, s), rs.uniform(-s * .5, s * .5); r = s * rs.uniform(.35, .6); yy, xx = np.mgrid[int(-r):int(r) + 1, int(-r):int(r) + 1]; e = xx ** 2 + yy ** 2 <= r * r; c.put(xx[e] + int(X + ox), yy[e] + int(Y + oy), hx(col), .12)
def fit_tower(t):
    """빈 위아래·옆을 잘라요 (탑 그림은 화면 오른쪽에 바닥을 맞춰 놓아요)"""
    b = np.argwhere(t.a > 0); y0 = b[:, 0].min(); x0, x1 = b[:, 1].min(), b[:, 1].max() + 1; c = Can(x1 - x0, t.h - y0); c.c = t.c[y0:, x0:x1]; c.a = t.a[y0:, x0:x1]; return c
# ================= 탑 1~10층 무너진 회랑 =================
def ruin(rs):
    RB = ramp("0c0e16 161a24 222834 323a48 46505e 606a78"); NS = [(0, "0a1030"), (.5, "1a2a5a"), (.85, "3a5a8a"), (1, "6a88aa")]
    s = wall(RB, 14, 7, [(70, 120, 420, 34), (270, 80, 400, 44), (470, 120, 420, 34)], NS, "a8c8ff", rs, moonp=(270,))
    # 무너진 벽 틈으로 덩굴과 금
    s = s.astype(float)
    far = Can(900, 200); A = ramp("10141e 1a202c 262e3c 343e4e 48546a")
    for X in range(0, 900, 60):       # 먼 회랑 아치 줄
        arch(far, X + 30, 70, 200, 26, A, lambda x, y: 2.6 - (np.abs(x - X - 30) > 22) * -.8 - ((y.astype(int) // 6) % 2) * .2)
        arch(far, X + 30, 78, 200, 20, ramp("0a0c14 0e121c 141a26"), lambda x, y: np.full(len(x), 1.2 + (y > 150) * .5))
        if rs.rand() < .5: brazier(far, X + 30, 199, ramp("2a2a34 4a4a54 6a6a74 8a8a94"), rs)
    poly(far, [(0, 70), (0, 56), (900, 56), (900, 70)], A, lambda x, y: np.full(len(x), 3.0)); haze(far, 50, 200, "2a3448", .45)
    tw = Can(200, 520); ST = ramp("14161e 20242e 2e343e 40485a 586274 7a8494"); GD = ramp("3b1d1c 6f3b1f a9682a d79d3c f3cd63 fff2b0")
    pillar(tw, 100, 519, 26, 400, ST, ST, rs)
    for k in range(5): yy = 470 - k * 80; poly(tw, [(74, yy), (74, yy - 3), (126, yy - 3), (126, yy)], ST, lambda x, y: np.full(len(x), 1.0))        # 금
    statue(tw, 100, 110, 70, ST, rs, True); brazier(tw, 100, 32, GD, rs)
    tw.outline(hx("080a10"), .8); tw = fit_tower(tw)
    mid = Can(MW, MH); W2 = ramp("10121a 181c26 242a36 343c4a 4a5466")
    rail(mid, 40, 90, W2, 9)
    for X in scatter(rs, 0, MW, 110): x0 = X; poly(mid, [(x0, 40), (x0 + 6, 52), (x0 + 30, 47), (x0 + 38, 40)], ramp("0a0c12 0a0c12"), lambda x, y: np.zeros(len(x)))       # 부서진 난간 틈
    haze(mid, 10, 90, "28324a", .45)
    t = Can(TW, TH); SR = ramp("14161e 20242c 2e343e 424a58 5e6878 828c9a"); MO = ramp("0e1a12 16281a 223a24 30502e 486c3e")
    for X in scatter(rs, 0, TW, 150): pillar(t, X, 229, rs.uniform(10, 14), rs.uniform(150, 215) * Z, SR, SR, rs, broken=rs.rand() < .45)
    for X in scatter(rs, 0, TW, 200): statue(t, X, 228, rs.uniform(40, 54) * Z, SR, rs, rs.rand() < .4)
    for X in scatter(rs, 0, TW, 120):       # 벽걸이 횃불
        brazier(t, X, 160, ramp("2a2a34 4a4a54 6a6a74 8a8a94"), rs)
    for X in scatter(rs, 0, TW, 260): banner(t, X, 30, 10, 70, ramp("2a0e10 4a1418 6e1e22 8e2a2a b04038"), ramp("6a4a1a c8962a ffd86a"), rs)
    for i in range(40): rock(t, rs.randint(TW), 227, rs.uniform(3, 10), rs.uniform(2, 7), SR, rs, tr=MO if rs.rand() < .4 else None)
    for X in scatter(rs, 0, TW, 70):        # 늘어진 덩굴
        n = rs.randint(10, 50)
        for j in range(n): t.put(np.array([int(X + sin(j * .3) * 2)]), np.array([j]), pal(MO, np.array([2.6 - j / n * 1.4])))
    t.outline(hx("06070c"), .8); haze(t, 176, 230, "1a2030", .25)
    def tiles(c, r):
        bricks(c, 0, 8, 720, 300, ramp("0c0e14 161a22 222832 30384a 444e60 5c6678"), 26, 12, -.3)
        for i in range(30): X, Y = r.randint(720), r.randint(14, 120); L = r.randint(6, 20)
        for i in range(26):     # 금
            X, Y = float(r.randint(720)), float(r.randint(12, 200)); a = r.uniform(-1, 1)
            for k in range(r.randint(8, 26)): X += cos(a); Y += sin(a) * .6; a += r.uniform(-.5, .5); c.put(np.array([int(X)]), np.array([int(Y)]), hx("080a0e"))
    g, b = ground(ramp("0a0c12 141820 20262e 2c3440 3e4858 56627a"), ramp("2e343e 40485a 586274 7a8494 a0a8b4"), (5, 2, 0), SR, rs, [(60, 2, 4, SR), (50, 2, 5, MO)], extra=tiles)
    cl = Can(960, 440); motes(cl, rs, 260, "c8d8ff", 20, 430, (.15, .5))
    return s, cl, far, mid, tw, t, g, b, mist("8aa0c8", .35)
# ================= 탑 11~20층 잠든 서고 =================
def library(rs):
    RB = ramp("0e0a16 18122a 241a3a 34264e 483666 604a80"); NS = [(0, "100a30"), (.5, "2a1a5a"), (.85, "5a3a8a"), (1, "a07ac0")]
    s = wall(RB, 12, 6, [(270, 70, 300, 70)], NS, "e0c0ff", rs, moonp=(270,), dark=.6)
    c = Can(W, H); c.c = s; WD = ramp("140a08 24140e 3a2216 563420 7a4c2c a06c40"); BK = [ramp(q) * .72 for q in ("2a0e14 4a1820 6e2428 964038 b0604a", "0e1a2a 1a3048 26506e 3a7090 5a90a8", "1a2a10 263e18 365a22 4a7430 6a8e44", "2a1a08 4a3010 70481a 9a6c2a c09440", "1e0e2a 321848 4a2470 6a3c94 8a5ab0")]
    for X in (40, 500): shelf(c, X, H, 46, 520, WD, rs, BK, 22)
    for i in range(14): X, Y = rs.randint(10, W - 10), rs.randint(60, 360); candle(c, X, Y, 6, ramp("8a8070 c8c0a8 f0e8d0 fff8e8"), rs)
    s = np.clip(c.c, 0, 255)
    far = Can(900, 200)
    for X in range(0, 900, 90): shelf(far, X + 45, 199, 40, 150, ramp("0e0810 18101a 241820 302028"), rs, [ramp("1a1020 241628 2e1c30 382438 422a40")], 6)
    for i in range(30): candle(far, rs.randint(900), rs.randint(60, 190), 4, ramp("4a4038 6a5a48 8a7a60 a89878"), rs)
    haze(far, 30, 200, "3a2a5a", .55)
    tw = Can(220, 520); GD = ramp("3b1d1c 6f3b1f a9682a d79d3c f3cd63 fff2b0")
    for k in range(11):      # 쌓아 올린 큰 책 탑
        y1 = 519 - k * 36; ww = 40 - k * 2 + rs.randint(-4, 5); ox = rs.randint(-6, 7); R = BK[k % len(BK)]
        poly(tw, [(110 + ox - ww, y1), (110 + ox - ww, y1 - 32), (110 + ox + ww, y1 - 32), (110 + ox + ww, y1)], R, lambda x, y: 2.6 - (x - 110 - ox) / ww * 1.0 - ((y - y1 + 32) < 3) * -.8 - ((y1 - y) < 3) * .9)
        poly(tw, [(110 + ox + ww - 6, y1 - 4), (110 + ox + ww - 6, y1 - 28), (110 + ox + ww - 2, y1 - 28), (110 + ox + ww - 2, y1 - 4)], ramp("c8c0a8 e0d8c0 f4ecd8 fff8e8"), lambda x, y: 2.5 + ((y.astype(int)) % 3 == 0) * -.8)
        poly(tw, [(110 + ox - ww + 6, y1 - 14), (110 + ox - ww + 6, y1 - 17), (110 + ox + ww - 9, y1 - 17), (110 + ox + ww - 9, y1 - 14)], GD, lambda x, y: np.full(len(x), 3.4))
    poly(tw, [(110, 129), (66, 112), (110, 104), (154, 112)], ramp("c8c0a8 e0d8c0 f4ecd8 fff8e8"), lambda x, y: 3 - (x > 110) * .8)       # 펼친 책
    candle(tw, 110, 110, 26, ramp("8a8070 c8c0a8 f0e8d0 fff8e8"), rs)
    tw.outline(hx("0a0610"), .8); tw = fit_tower(tw)
    mid = Can(MW, MH); rail(mid, 44, 90, ramp("140a0a 24140e 3a2216 563420 7a4c2c"), 8, WD); haze(mid, 10, 90, "2a1e40", .4)
    t = Can(TW, TH)
    for X in scatter(rs, 0, TW, 130): shelf(t, X, 229, rs.uniform(34, 48), rs.uniform(150, 210) * Z, WD, rs, BK)
    for X in scatter(rs, 0, TW, 180):       # 사다리
        h = rs.uniform(120, 170) * Z
        for sx in (-6, 6): poly(t, [(X + sx - 1, 229), (X + sx - 1 + 8, 229 - h), (X + sx + 1 + 8, 229 - h), (X + sx + 1, 229)], WD, lambda x, y: np.full(len(x), 3.2))
        for j in range(int(h / 12)): yy = 226 - j * 12; xx = X + (229 - yy) / h * 8; t.put(np.arange(int(xx - 6), int(xx + 7)), np.full(13, int(yy)), WD[4])
    for X in scatter(rs, 0, TW, 60): candle(t, X, rs.uniform(40, 120), 7, ramp("8a8070 c8c0a8 f0e8d0 fff8e8"), rs)       # 떠 있는 촛불
    for i in range(30):     # 바닥에 쌓인 책
        X = rs.randint(TW); n = rs.randint(1, 5)
        for k in range(n): R = BK[rs.randint(len(BK))]; ww = rs.randint(7, 12); poly(t, [(X - ww, 229 - k * 4), (X - ww, 225 - k * 4), (X + ww, 225 - k * 4), (X + ww, 229 - k * 4)], R, lambda x, y: 3 - (x - X) / ww * .8)
    t.outline(hx("080408"), .8); haze(t, 176, 230, "24183a", .22)
    def carpet(c, r):
        for X in range(0, 720):
            for Y in range(8, 320): pass
        y, x = grid(720, 562); wood = pal(ramp("0c0604 160e08 22160c 301e12 402818 523420"), 2.6 + ((x.astype(int) // 3 + (y.astype(int) // 28) * 7) % 13 == 0) * -1.2 + (y.astype(int) % 28 == 0) * -1.4 + (noise(720, 562, 90, 20, r) - .5) * 1.6)
        m = (y > 8); c.c[m] = wood[m]
        cp = (y > 14) & (y < 48); RC = ramp("1a0408 2a0810 3e0e16 561420 6e1c26"); cc = pal(RC, 2.6 + (((x.astype(int) // 8 + y.astype(int) // 8) % 2) * .4) - ((y > 44) | (y < 18)) * -1.0 + (noise(720, 562, 60, 20, r) - .5)); c.c[cp] = cc[cp]
        for Y in (16, 46): c.put(np.arange(720), np.full(720, Y), GD[3])
    g, b = ground(ramp("0c0806 18100a 241810 34221a 463024 5c4030"), ramp("3a2216 563420 7a4c2c a06c40 c89060"), (5, 2, 0), WD, rs, [(30, 2, 4, BK[3]), (20, 2, 5, BK[0])], extra=carpet)
    cl = Can(960, 440); cloth(cl, rs, 40, ramp("6a6050 a89a80 d8ccb0 f0e8d0 fff8ec"), 40, 420); motes(cl, rs, 120, "e8c8ff", 20, 430, (.2, .6))
    return s, cl, far, mid, tw, t, g, b, mist("b89ae0", .35)
# ================= 탑 21~30층 태엽 시계탑 =================
def clock(rs):
    RB = ramp("0a0c0e 141818 1e2424 2c3432 3e4844 56625a"); NS = [(0, "08101e"), (.5, "142a3a"), (.85, "2a5060"), (1, "5a8a8a")]
    s = wall(RB, 16, 8, [(90, 140, 400, 30), (450, 140, 400, 30)], NS, "a8f0e0", rs, dark=.6)
    c = Can(W, H); c.c = s; BR = ramp("2a160a 4a2a10 7a4a1a a8742a d8a848 f8d880"); IR = ramp("0c0e10 181c1e 262c2e 384040 4e5856 6a7670")
    gear(c, 270, 230, 120, ramp("1e140a 34220e 4e3414 6a4a1e 8a6428"), 48, .1)       # 벽에 박힌 큰 시계 톱니
    yy, xx = np.mgrid[-90:91, -90:91]; d = np.hypot(xx, yy); e = d < 88; c.put(xx[e] + 270, yy[e] + 230, pal(ramp("1a2a2a 2a4040 3a5a58 5a8078 8ab0a0 c8e0d0"), 3.2 - (xx[e] * .4 + yy[e] * .6) / 88 + (np.abs(d[e] - 80) < 2) * -1.6))
    for i in range(12): a = i / 12 * 2 * pi; X, Y = 270 + cos(a) * 70, 230 + sin(a) * 70; ball(c, X, Y, 3.4, 3.4, BR, .5)
    for (a, L, w) in ((-1.0, 58, 2.6), (.9, 40, 3.4)):
        for k in range(int(L)): c.put(np.arange(int(-w), int(w) + 1) + int(270 + cos(a) * k), np.full(int(w) * 2 + 1, int(230 + sin(a) * k)), BR[4])
    ball(c, 270, 230, 7, 7, BR, .8)
    for X in (20, 520): pipe(c, X, 0, X, H, 9, IR)
    pipe(c, 0, 470, W, 470, 7, BR); pipe(c, 0, 60, W, 60, 6, IR)
    s = np.clip(c.c, 0, 255)
    far = Can(900, 200)
    for i in range(14): gear(far, rs.randint(900), rs.randint(70, 200), rs.uniform(24, 60), ramp("0e1214 161c1e 202828 2c3634 3a4644"), None, rs.rand())
    haze(far, 20, 200, "1e3a40", .5)
    tw = Can(220, 520)
    poly(tw, [(80, 519), (80, 150), (140, 150), (140, 519)], IR, lambda x, y: 3.0 - (x - 80) / 60 * 1.8 - (((y.astype(int)) % 40) < 3) * -.9)       # 시계탑 기둥
    yy, xx = np.mgrid[-62:63, -62:63]; d = np.hypot(xx, yy); e = d < 60; tw.put(xx[e] + 110, yy[e] + 110, pal(ramp("3a2a14 6a4a1e a8742a d8a848 f0dca0 fff4d8"), 4.4 - (np.abs(d[e] - 56) < 3) * 2.8 - (d[e] > 50) * .8 - (xx[e] * .3 + yy[e] * .5) / 60))
    for i in range(12): a = i / 12 * 2 * pi; tw.put(np.array([int(110 + cos(a) * 46), int(110 + cos(a) * 46) + 1] * 2), np.array([int(110 + sin(a) * 46)] * 2 + [int(110 + sin(a) * 46) + 1] * 2), hx("2a1a0a"))
    for (a, L, w) in ((-1.9, 34, 1.6), (-.3, 44, 1.0)):
        for k in range(int(L)): tw.put(np.arange(int(-w), int(w) + 1) + int(110 + cos(a) * k), np.full(int(w) * 2 + 1, int(110 + sin(a) * k)), hx("1a1008"))
    gear(tw, 64, 168, 26, BR, 14, .3); gear(tw, 160, 186, 20, BR, 12, .1)
    poly(tw, [(110, 22), (66, 52), (154, 52)], IR, lambda x, y: 3 - (x > 110) * 1.2); ball(tw, 110, 34, 4, 4, ramp("2a6a6a 5ac8c0 aaf8f0 ffffff"), .8)
    for k in range(int(60)): tw.put(np.array([110, 111]), np.full(2, 170 + k), BR[3])       # 추
    ball(tw, 110, 236, 12, 12, BR, .4)
    tw.outline(hx("060808"), .8); tw = fit_tower(tw)
    mid = Can(MW, MH); rail(mid, 46, 90, IR, 6, BR)
    for X in scatter(rs, 0, MW, 90): pipe(mid, X, 10, X, 90, 4, IR)
    haze(mid, 10, 90, "1a3034", .4)
    t = Can(TW, TH)
    for X in scatter(rs, 0, TW, 170): gear(t, X, rs.uniform(80, 150), rs.uniform(34, 56) * Z, BR if rs.rand() < .6 else IR, None, rs.rand())
    for X in scatter(rs, 0, TW, 140): pipe(t, X, 229 - rs.uniform(140, 210) * Z, X, 229, rs.randint(4, 7), IR)
    for X in scatter(rs, 0, TW, 220): lamp(t, X, 229, rs.uniform(110, 150) * Z, IR, ramp("2a6a6a 5ac8c0 aaf8f0 e8fffc ffffff"), rs)
    for X in scatter(rs, 0, TW, 90): gear(t, X, 226 - rs.uniform(4, 10), rs.uniform(8, 14), BR, None, rs.rand())
    for X in scatter(rs, 0, TW, 300): pipe(t, X - 120, 40, X + 120, 40, 5, BR)
    t.outline(hx("040606"), .8); haze(t, 176, 230, "142a2c", .22)
    def plate(c, r):
        bricks(c, 0, 8, 720, 300, ramp("0a0c0c 141818 1e2424 2a3230 3a4442 505c58"), 36, 18, -.2)
        for X in range(10, 720, 36):
            for Y in range(16, 300, 18): c.put(np.array([X, X + 22]), np.array([Y, Y]), BR[3])
    g, b = ground(ramp("0a0c0c 121616 1c2222 283030 384240 4e5a56"), ramp("384040 4e5856 6a7670 8a9690 b0bab2"), (5, 2, 0), IR, rs, [(30, 2, 4, BR), (16, 2, 3, IR)], extra=plate)
    cl = Can(960, 440); steam(cl, rs, 26, "d8f0f0", 60, 400); motes(cl, rs, 90, "ffd88a", 20, 430, (.3, .8))
    return s, cl, far, mid, tw, t, g, b, mist("9ad0cc", .4)
Z_ = dict(ruin=ruin, library=library, clock=clock)
if __name__ == "__main__":
    O = sys.argv[1]
    for z in sys.argv[2:] or list(Z_):
        P = lambda n: os.path.join(O, z + "_" + n + ".png"); s, cl, far, mid, tw, t, g, b, mi = Z_[z](np.random.RandomState(21))
        Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).save(P("sky"))
        for n, c in (("cloud", cl), ("far", far), ("mid", mid), ("tower", tw), ("trees", t), ("ground", g), ("blades", b)): c.save(P(n))
        mi.save(P("mist")); print(z, "ok")
