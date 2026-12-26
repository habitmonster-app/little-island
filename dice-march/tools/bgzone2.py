# 다이스 원정대 촘촘한 배경 7~12구역 (2026-12-27): 탑으로 가는 길
#   crystal 수정협곡 → coast 폭풍해안 → cloud 구름다리 → swamp 역병늪 → shadow 그림자성 → spire 탑의 문턱
# 구역이 지날수록 멀리 보이던 탑이 점점 커져요 (가까워져요).
# 사용: python3 bgzone2.py <assets/a/bg> [지역...]   bghd.py --game, bgzone.py 를 먼저 돌려요 (1구역 구름을 색만 바꿔 써요)
import sys, os, math
import numpy as np
from PIL import Image
import bghd
from bghd import W, GT, Z, hx, ramp, pal, noise, Can, foliage, trunk, oak, pine
from bgzone import H, TW, TH, MW, MH, grid, fill, haze, poly, ball, dead, rock, spire, crystal, dots, moon, sky_, peaks, ground, mist, remap, scatter
TOWER_K = dict(crystal=1.15, coast=1.3, cloud=1.5, swamp=1.7, shadow=1.95, spire=2.4)
def tower(k, path):
    """1구역 탑 그리는 법을 k배 크게 (도트 크기는 그대로, 칸 수가 늘어요)"""
    s = open(bghd.__file__, encoding="utf-8").read(); a = s.index("    # 탑:"); b = s.index("    # 뒷줄 숲")
    blk = s[a:b].replace("U = .62 * Z; TW, TH = 94,", "U = .62 * Z * TK; TW, TH = int(94 * TK) | 1,").replace("47", "CX0").replace("c.save(P(\"tower\"))", "c.save(OUT)")
    blk = blk.replace("c = Can(TW, TH);", "c = Can(TW, TH); CX0 = TW // 2;")
    import textwrap; g = dict(vars(bghd)); g.update(TK=k, OUT=path, rs=np.random.RandomState(11)); exec(textwrap.dedent(blk), g)
def waves(c, y0, y1, R, rs, foam):
    """먼 바다: 가로 물결 띠, 아래로 갈수록 밝게"""
    y, x = grid(c.w, c.h); n = noise(c.w, c.h, 40, 12, rs); e = y >= y0
    l = 1 + (y - y0) / max(1, y1 - y0) * 2.4 + (np.sin(x * .35 + y * 1.7 + n * 6) > .7) * .8 + (n - .5) * .8; fill(c, e, pal(R, l))
    m = e & (np.sin(x * .21 + y * 2.3 + n * 9) > .93) & (rs.rand(c.h, c.w) < .6); c.c[m] = hx(foam)
def bricks(c, x0, y0, x1, y1, R, bw=9, bh=5, k=0):
    """돌 벽돌 벽: 줄마다 엇갈린 벽돌, 틈은 어둡게"""
    y, x = np.mgrid[int(y0):int(y1), int(x0):int(x1)]; r = (y - int(y0)) // bh; gx = (x + (r % 2) * (bw // 2)) % bw == 0; gy = (y - int(y0)) % bh == 0
    g = np.random.RandomState(7).rand(400)[((x + (r % 2) * (bw // 2)) // bw + r * 37) % 400]; c.put(x.ravel(), y.ravel(), pal(R, (3.0 - gx * 1.6 - gy * 1.4 + g * .9 + k).ravel()))
def banner(c, X, Y, w, h, m, trim, rs):
    for j in range(int(h)):
        sw = math.sin(j * .2) * 1.2; xs = np.arange(int(X - w + sw), int(X + w + sw) + 1); u = (xs - X - sw) / w; l = 3 - u * 1.2 - (np.abs(u) > .78) * -1.4; c.put(xs, np.full(len(xs), int(Y + j)), pal(trim if j < 2 else m, l))
    for d in range(int(w) + 1): c.put(np.array([int(X - w + d), int(X + w - d)]), np.array([int(Y + h + d * .6)] * 2), m[1])
def brazier(c, X, Y, ST, rs):
    poly(c, [(X - 2, Y), (X - 2, Y - 18), (X + 2, Y - 18), (X + 2, Y)], ST, lambda x, y: 3.4 - (x - X + 2) * .5); poly(c, [(X - 6, Y - 18), (X + 6, Y - 18), (X + 4, Y - 23), (X - 4, Y - 23)], ST, lambda x, y: 3.8 - (x - X) * .15)
    FL = ramp("8a2a14 d8562a ff9a3a ffd86a fff8d0")
    for i in range(20): a = rs.uniform(-4, 4); h = rs.uniform(4, 10) * (1 - abs(a) / 6); c.put(np.full(int(h), int(X + a)), int(Y - 24) - np.arange(int(h)), pal(FL, 3.8 - np.arange(int(h)) / h * 3))
def statue(c, X, Y, h, ST, rs, wing=False):
    """기사 석상: 받침, 몸, 머리, 칼"""
    poly(c, [(X - 9, Y), (X - 9, Y - 8), (X + 9, Y - 8), (X + 9, Y)], ST, lambda x, y: 3.6 - (x - X + 9) / 18 * 2 - (y < Y - 6.5) * -.6)
    b = Y - 8; poly(c, [(X - 6, b), (X - 4, b - h * .6), (X + 4, b - h * .6), (X + 6, b)], ST, lambda x, y: 3.2 - (x - X + 6) / 12 * 2); ball(c, X, b - h * .6 - 4, 4.2, 4.6, ST, .2)
    poly(c, [(X + 5, b - h * .3), (X + 6, b - h * 1.0), (X + 7.4, b - h * 1.0), (X + 8, b - h * .3)], ST, lambda x, y: np.full(len(x), 3.8)); poly(c, [(X + 3, b - h * .32), (X + 10, b - h * .32), (X + 10, b - h * .28), (X + 3, b - h * .28)], ST, lambda x, y: np.full(len(x), 3.2))
    if wing:
        for sg in (-1, 1): poly(c, [(X + sg * 3, b - h * .55), (X + sg * 18, b - h * .95), (X + sg * 14, b - h * .5), (X + sg * 6, b - h * .3)], ST, lambda x, y: 2.6 - sg * .6 - (((x - X) * .5 + y).astype(int) % 4 == 0) * .6)
# ================= 7 수정협곡 =================
def crystal_(rs):
    s = sky_([(0, "08061a"), (.3, "120c30"), (.58, "22164e"), (.8, "3a2a72"), (.94, "6a4ea0"), (1, "a084c8")]); dots(s, rs, 300, 1.0); moon(s, 150, 230, 20, "8a7ab8 a898d0 c4b8e4 e0d8f4 f4f0ff ffffff", "c8a8ff", .8)
    y, x = grid(W, H)
    for (y0, a, col, k) in ((250, 1, "6af0e0", .2), (200, 3, "b87aff", .2)): c0 = y0 + np.sin(x * .014 + a) * 30; v = np.where(y < c0, np.exp(-((y - c0) / 46) ** 2), np.exp(-((y - c0) / 8) ** 2)) * (.6 + .4 * np.sin(x * .17)); s += (np.round(v * 10) / 10)[..., None] * hx(col) * k
    far = Can(900, 200); peaks(far, [(4, 120, 70, ramp("2a2050 382a66 4a3880 6450a0 8a74c0"), None, "6a4ea0"), (12, 158, 40, ramp("201840 2c2256 3a2e6e 4e4088 6a5aa4"), None, "6a4ea0")])
    IC = ramp("1a2a6a 2a5aa8 4a98e0 8ad8f8 d4f8ff ffffff"); IV = ramp("2a1a5a 4a2a90 7a4ac8 b07af0 e0c0ff fff0ff")
    for i in range(14): crystal(far, rs.randint(900), 199, rs.uniform(18, 40), [IC, IV][i % 2] * .7, rs, rs.randint(3, 5))
    haze(far, 70, 200, "6a4ea0", .5)
    mid = Can(MW, MH); R2 = ramp("1e1638 2a204c 3a2e64 504480 6e60a0")
    for i in range(50): spire(mid, i * MW / 50 + rs.uniform(-9, 9), 90, rs.uniform(6, 14), rs.uniform(26, 76) * Z, R2, rs)
    for i in range(12): crystal(mid, rs.randint(MW), 89, rs.uniform(14, 26) * Z, IV * .8, rs, rs.randint(3, 5))
    haze(mid, 10, 90, "5a4a8a", .5)
    t = Can(TW, TH); BA = ramp("100c1e 1c162e 2c2442 403658 5c5074 847aa0"); SR = ramp("1a1430 2a2248 403666 5a5086 7c72a8 a8a0c8")
    for X in scatter(rs, 0, TW, 80): spire(t, X, 229, rs.uniform(8, 18), rs.uniform(40, 110) * Z, BA, rs)
    for X in scatter(rs, 0, TW, 58): crystal(t, X, 228, rs.uniform(30, 64) * Z, IV if rs.rand() < .55 else IC, rs, rs.randint(3, 7))
    for X in scatter(rs, 0, TW, 260): dead(t, X, 228, rs.uniform(70, 96) * Z, BA, rs)
    for i in range(24): rock(t, rs.randint(TW), 227, rs.uniform(4, 12), rs.uniform(3, 9), SR, rs)
    t.outline(hx("07051a"), .8); haze(t, 176, 230, "2a2060", .25)
    g, b = ground(ramp("0c0a18 181428 26203a 383050 4e4468 6c6288"), ramp("2a2048 403470 5a4a98 7a6ac0 a898e0 d8ccf8"), (6, 5, 1), SR, rs, [(120, 2, 5, IV), (60, 3, 8, IC), (30, 4, 10, IV)], veins=IC,
                  extra=lambda c, r: [crystal(c, r.randint(720), r.randint(60, 300), r.uniform(9, 22), [IC, IV][i % 2] * .85, r, r.randint(2, 5)) for i in range(18)])
    return s, far, mid, t, g, b, ramp("2a2250 3a3068 52468a 7062aa 9688c8 c0b4e4"), .8, ramp("120e2a 1e1840 2e265a 443a78 625898 8a80b8 b8b0dc"), mist("b8a0f0", .4)
# ================= 8 폭풍해안 =================
def coast(rs):
    s = sky_([(0, "060a12"), (.3, "0e1824"), (.58, "1c2a3c"), (.8, "324a5e"), (.94, "5a7486"), (1, "8a9ea8")]); dots(s, rs, 90, .5); moon(s, 400, 200, 16, "6a7a8a 8a9aa8 aab8c4 cad4dc e8eef2 ffffff", "a8c0d8", .5)
    y, x = grid(W, H); n = noise(W, H, 5, 10, rs) * .6 + noise(W, H, 14, 30, rs) * .4; k = np.round(np.clip((n - .42) * 3, 0, 1) * np.clip(1 - np.abs(y - 300) / 300, 0, 1) * 7) / 7; s = s * (1 - k[..., None] * .55) + hx("1a2430") * k[..., None] * .55
    far = Can(900, 200); peaks(far, [(6, 120, 50, ramp("1a2430 222e3c 2e3c4c 3e5060 566a78"), None, "4a6070")]); haze(far, 40, 150, "4a6070", .4); waves(far, 150, 200, ramp("0e2030 163044 1e4258 2c5a70 4a7a8a 7aa0a8"), rs, "c8dce4")
    for X0 in (220, 700): poly(far, [(X0 - 4, 150), (X0 - 3, 108), (X0 + 3, 108), (X0 + 4, 150)], ramp("2a2a34 6a6a74 c8c8d0 f0f0f4"), lambda x, y: 2.6 - (x > X0) * 1.4 + ((y.astype(int) // 6) % 2) * .8); ball(far, X0, 104, 4, 3, ramp("8a6a2a e8b84a fff0a0 ffffff"), .8)
    mid = Can(MW, MH); R2 = ramp("141c26 1c2632 263442 344658 4a5e72")
    for i in range(26): spire(mid, i * MW / 26 + rs.uniform(-12, 12), 90, rs.uniform(8, 20), rs.uniform(24, 70) * Z, R2, rs)
    haze(mid, 10, 90, "4a6070", .55)
    t = Can(TW, TH); BA = ramp("0e1218 182028 263240 384a5a 506878 7a92a0"); WD = ramp("1a120e 2e2018 46301e 664628 8a6438 b08a54"); SW = ramp("0e2014 183a22 265632 3a7444 5a9458")
    for X in scatter(rs, 0, TW, 70): spire(t, X, 229, rs.uniform(9, 22), rs.uniform(30, 90) * Z, BA, rs)
    for X in scatter(rs, 0, TW, 330):       # 부서진 배
        h = rs.uniform(90, 120) * Z; poly(t, [(X - 40, 216), (X - 30, 229), (X + 34, 229), (X + 46, 210), (X + 20, 218), (X - 10, 214)], WD, lambda x, y: 3.2 - ((x.astype(int)) % 7 == 0) * 1.2 - (y - 210) * .08)
        for (dx, hh, a) in ((-6, h, .12), (22, h * .7, -.2)):
            for j in range(int(hh)): c_ = X + dx + j * a; t.put(np.array([int(c_), int(c_) + 1, int(c_) + 2]), np.full(3, int(222 - j)), pal(WD, np.array([3.4, 2.6, 1.6])))
            t.put(np.arange(int(X + dx + hh * a * .7) - 14, int(X + dx + hh * a * .7) + 14), np.full(28, int(222 - hh * .7)), WD[3])
            for j in range(int(hh * .5)): t.put(np.arange(int(X + dx + hh * a * .7) - 12 + j % 3, int(X + dx + hh * a * .7) + 2), np.full(14 - j % 3, int(222 - hh * .7 + 2 + j)), pal(ramp("4a4440 7a7068 a8a094 d8d0c0"), np.full(14 - j % 3, 2.6 - j / hh)), .8 if j % 4 else .4)
    for X in scatter(rs, 0, TW, 40):        # 해초
        for k_ in range(rs.randint(2, 5)):
            hh = rs.uniform(10, 26) * Z; ph = rs.rand() * 6
            for j in range(int(hh)): t.put(np.array([int(X + k_ * 3 + math.sin(j * .3 + ph) * 2)]) + np.arange(2), np.full(2, int(228 - j)), pal(SW, np.array([1.6 + j / hh * 2.4] * 2)))
    for i in range(30): rock(t, rs.randint(TW), 227, rs.uniform(5, 14), rs.uniform(4, 11), BA, rs, tr=SW)
    t.outline(hx("050a10"), .8); haze(t, 176, 230, "1e3444", .26)
    SH = ramp("8a6a5a c89a84 f0d0b8 fff4e8")
    def shells(c, r):
        for i in range(14): X, Y = r.randint(720), r.randint(30, 300); ball(c, X, Y, r.uniform(1.6, 3), r.uniform(1.2, 2.2), SH, .2)
    g, b = ground(ramp("0e1218 1a2028 2a323a 3e4648 5a5e5a 7a7a6e"), ramp("2a3a3a 3e5250 587068 7a9080 a4b49c d0d8c0"), (6, 4, 1), BA, rs, [(80, 2, 5, SW), (40, 4, 10, SW)], extra=shells, waves=(30, 84, 150, 230, 320))
    return s, far, mid, t, g, b, ramp("1a2430 26323e 384656 52626e 788890 a4b0b4"), .9, ramp("0e141e 182230 26344a 3a4c64 546a80 7a909e a8bcc4"), mist("a8c0cc", .5)
# ================= 9 구름다리 =================
def cloud(rs):
    s = sky_([(0, "040618"), (.3, "0a1234"), (.58, "18285a"), (.8, "36508a"), (.94, "7a8cb8"), (1, "d8c8d8")]); dots(s, rs, 420, 1.2); moon(s, 120, 380, 28, "b8a890 d0c4a8 e4dac4 f4eedc fffaf0 ffffff", "ffe0b8", 1.0)
    CL = ramp("3a4a7a 52649a 7484b8 9aa8d0 c4cce4 eef0f8")
    far = Can(900, 200)
    for i in range(70): X = rs.randint(900); r = rs.uniform(10, 30); ball(far, X, 150 + rs.uniform(-14, 14) + r * .3, r * 1.6, r * .8, CL * .8, -.2)
    fill(far, grid(900, 200)[0] > 170, pal(CL * .8, np.full((200, 900), 2.2)))
    for X in (160, 520, 790):       # 떠 있는 섬
        r = rs.uniform(26, 40); poly(far, [(X - r, 118), (X + r, 118), (X + r * .4, 150), (X, 168), (X - r * .5, 146)], ramp("1e1a3a 2c2850 3e3868 564e86"), lambda x, y: 2.6 - (x > X) * 1.2 - (y - 118) * .02); ball(far, X, 116, r * 1.05, 6, ramp("1e3a3a 2c5a4a 3e7a5a 5a9a6a"), .3, 119)
    haze(far, 60, 200, "7a8cb8", .45)
    mid = Can(MW, MH)
    for i in range(70): X = rs.randint(MW); r = rs.uniform(8, 22); ball(mid, X, 70 + rs.uniform(-10, 10), r * 1.7, r * .9, CL, .2)
    fill(mid, grid(MW, MH)[0] > 78, pal(CL, np.full((MH, MW), 2.8)))
    t = Can(TW, TH); ST = ramp("2a2840 3e3c58 5a5878 7c7a9a a4a2bc d0d0e0"); L = ramp("0c2030 143034 1e4a40 2e664c 4a8a5a 7ab070")
    for X in scatter(rs, 0, TW, 150):       # 다리 기둥과 줄
        h = rs.uniform(110, 160) * Z; poly(t, [(X - 7, 229), (X - 6, 229 - h), (X + 6, 229 - h), (X + 7, 229)], ST, lambda x, y: 3.4 - (x - X + 7) / 14 * 2.2 - (y.astype(int) % 8 == 0) * .7); poly(t, [(X - 10, 229 - h), (X - 10, 225 - h), (X + 10, 225 - h), (X + 10, 229 - h)], ST, lambda x, y: np.full(len(x), 3.8)); ball(t, X, 220 - h, 4, 4, ramp("8a6a2a e8b84a fff0a0 ffffff"), .6)
    for i in range(int(TW / 150) + 2):
        for X in range(0, TW):
            a = (X % 150) / 150; t.put(np.array([X]), np.array([int(229 - 110 * Z + 50 * Z * (1 - (2 * a - 1) ** 2))]), ST[3])
    for X in scatter(rs, 0, TW, 120):       # 작은 떠 있는 바위와 나무
        Y = rs.uniform(90, 170); r = rs.uniform(12, 20); poly(t, [(X - r, Y), (X + r, Y), (X + r * .8, Y + r * .3), (X + r * .5, Y + r * .5), (X + r * .2, Y + r * .9), (X - r * .1, Y + r * .7), (X - r * .5, Y + r * .55), (X - r * .85, Y + r * .25)], ST, lambda x, y: 2.8 - (x > X) * 1.2 - (y - Y) * .06); oak(t, X, Y, r * 2.4, L, ST, rs) if rs.rand() < .6 else None
    for i in range(60): X = rs.randint(TW); r = rs.uniform(6, 16); ball(t, X, 226, r * 1.8, r * .7, CL, .6, 229)
    t.outline(hx("080a1c"), .7); haze(t, 180, 230, "36508a", .2)
    def tiles(c, r):
        bricks(c, 0, 10, 720, 300, ramp("1a1a2a 2a2a3e 3c3c54 52526c 6c6c88 8a8aa4"), 18, 9, -.6)
    g, b = ground(ramp("1a1a2c 2a2a40 3c3c56 54546e 70708a 9090a8"), ramp("4a4a68 64648a 8282a8 a4a4c4 c8c8dc ececf6"), (5, 2, 0), ST, rs, [(40, 2, 5, CL), (20, 3, 6, CL)], extra=tiles)
    return s, far, mid, t, g, b, ramp("4a5a8a 6274a4 8494c0 a8b4d8 ccd4ec eef2fa"), .9, ramp("141c40 1e2a56 2c3c70 40528e 5a70a8 8094c4 b0c0e0"), mist("e8ecf8", .55)
# ================= 10 역병늪 =================
def swamp(rs):
    s = sky_([(0, "060a06"), (.3, "0e160c"), (.58, "1c2a14"), (.8, "34461e"), (.94, "5e6e2e"), (1, "8a9a4a")]); dots(s, rs, 80, .5); moon(s, 410, 240, 22, "8a9a4a a8b85a c4d47a dce89a f0f8c0 ffffe8", "c8f06a", .7)
    far = Can(900, 200); DK = ramp("1a2014 24301a 304022 40522a 566a36")
    for i in range(30): dead(far, i * 30 + rs.uniform(-10, 10), 199, rs.uniform(80, 150), DK, rs, w=rs.uniform(2, 4))
    haze(far, 40, 200, "5e6e2e", .6)
    mid = Can(MW, MH); D2 = ramp("141a10 1e2816 2a3a1e 3a4e28 506436")
    for X in scatter(rs, 0, MW, 22): dead(mid, X, 89, rs.uniform(40, 80) * Z, D2, rs)
    haze(mid, 10, 90, "4e5e2a", .55)
    t = Can(TW, TH); T3 = ramp("0e100a 1a1e12 2a301c 3e4428 586040 7a8460"); MO = ramp("0e1a0a 1a2e12 2a4a1a 3e6a26 5e8e36 8ab44e"); PU = ramp("1a2a0a 2e5014 4a8a1e 7ac02a b8f04a e8ffa0"); RD = ramp("2a2a14 4a4a1e 6a6a2a 8a8a3a b0b058")
    for X in scatter(rs, 0, TW, 100):       # 늘어진 버드나무
        h = rs.uniform(90, 120) * Z; dead(t, X, 228, h, T3, rs)
        for d in rs.uniform(-h * .4, h * .4, 14): q = rs.randint(10, 36); t.put(np.full(q, int(X + d)), int(228 - h * .62) + np.arange(q), pal(MO, 3.2 - np.arange(q) / q * 2.4))
    for X in scatter(rs, 0, TW, 90):        # 독 웅덩이
        w = rs.uniform(16, 34); yy, xx = np.mgrid[-3:3, int(-w):int(w)]; e = (xx / w) ** 2 + (yy / 3) ** 2 < 1; t.put(xx[e] + int(X), yy[e] + 227, pal(PU, 2.2 + (np.sin(xx[e] * .7) > .7) * 1.5 - yy[e] * .2))
        for i in range(3): ball(t, X + rs.uniform(-w * .6, w * .6), 222 - rs.uniform(0, 10), rs.uniform(1.2, 2.4), rs.uniform(1.2, 2.4), PU, .6)
    for X in scatter(rs, 0, TW, 24):        # 갈대
        for k_ in range(rs.randint(3, 7)):
            hh = rs.uniform(12, 30) * Z; a = rs.uniform(-.15, .15)
            for j in range(int(hh)): t.put(np.array([int(X + k_ * 2 + j * a)]), np.array([228 - j]), pal(RD, np.array([1.2 + j / hh * 2.6])))
            t.put(np.array([int(X + k_ * 2 + hh * a)] * 4), 228 - int(hh) - np.arange(4), RD[1])
    t.outline(hx("060804"), .8); haze(t, 176, 230, "1e2a10", .26)
    g, b = ground(ramp("0a0c08 14180e 202616 303820 444e2c 5e683c"), MO, (6, 5, 2), ramp("141a10 22281a 343c26 4a5236 646c4a 848c66"), rs, [(260, 2, 6, MO), (60, 4, 9, RD), (20, 2, 4, PU)], veins=PU, roots=T3)
    return s, far, mid, t, g, b, ramp("1e2614 2c381c 3e4e26 56663a 74845a 9aa47e"), .8, ramp("0c120a 162012 223018 32441e 4a5e2e 6e7e4e 98a478"), mist("b8d88a", .55)
# ================= 11 그림자성 =================
def shadow(rs):
    s = sky_([(0, "08040a"), (.3, "140812"), (.58, "28101e"), (.8, "4a1a2a"), (.94, "7a2a34"), (1, "a85a4a")]); dots(s, rs, 140, .7); moon(s, 130, 260, 30, "8a1e1e b02a26 d0443a e86a50 f8a080 ffd8c0", "ff4a3a", .9)
    far = Can(900, 200); R = ramp("120812 1e0e1c 2c1628 3e2036 563048"); peaks(far, [(9, 170, 20, ramp("1e0e1a 2a1624 3a2030 4e2c3e"), None, "7a2a34")])
    for (X0, sc) in ((250, 1.0), (680, .8)):        # 성
        for (dx, w, h, k) in ((-70, 10, 80, 1), (-40, 16, 60, 0), (-12, 12, 130, 1), (14, 22, 90, 0), (46, 12, 110, 1), (74, 9, 70, 1), (0, 80, 44, 0)):
            X = X0 + dx * sc; w *= sc; h *= sc; poly(far, [(X - w, 199), (X - w, 199 - h), (X + w, 199 - h), (X + w, 199)], R, lambda x, y: 2.8 - (x - X + w) / (2 * w) * 1.6)
            if k: poly(far, [(X - w - 3, 199 - h), (X, 199 - h - w * 2.8), (X + w + 3, 199 - h)], R, lambda x, y: 2.2 - (x > X) * 1.2)
            for j in range(int(h / 16)): far.put(np.array([int(X - 1), int(X)] * 3), np.repeat(np.arange(3), 2) + int(199 - h + 10 + j * 16), hx("ffb04a" if rs.rand() < .6 else "4a2030"))
    haze(far, 110, 200, "7a2a34", .5)
    mid = Can(MW, MH); W2 = ramp("140a12 1e1018 2c1822 3e2230 543044")
    bricks(mid, 0, 44, MW, 90, W2, 8, 4, -.6)
    for X in range(0, MW, 10): poly(mid, [(X, 44), (X, 38), (X + 5, 38), (X + 5, 44)], W2, lambda x, y: np.full(len(x), 2.2))
    for X in scatter(rs, 0, MW, 120): poly(mid, [(X - 10, 90), (X - 10, 20), (X + 10, 20), (X + 10, 90)], W2, lambda x, y: 2.6 - (x - X + 10) / 20 * 1.4); poly(mid, [(X - 13, 20), (X, 0), (X + 13, 20)], W2, lambda x, y: 2.4 - (x > X)); mid.put(np.array([int(X)] * 4), np.arange(4) + 40, hx("ffb04a"))
    haze(mid, 10, 90, "6a2430", .5)
    t = Can(TW, TH); ST = ramp("0e0a10 1a1420 2a2232 3e344a 584c66 7c7088"); IR = ramp("0a080c 16121a 241e2a 342c3c 4a4058"); RB = ramp("2a0810 4a0e1a 6e1622 961e2a c03038 e05a50")
    for X in scatter(rs, 0, TW, 160): dead(t, X, 228, rs.uniform(80, 110) * Z, IR, rs)
    for X in scatter(rs, 0, TW, 210): statue(t, X, 228, rs.uniform(40, 56) * Z, ST, rs, True)
    for X in scatter(rs, 0, TW, 170):        # 깃발 기둥
        h = rs.uniform(100, 130) * Z; poly(t, [(X - 1.5, 228), (X - 1.5, 228 - h), (X + 1.5, 228 - h), (X + 1.5, 228)], IR, lambda x, y: 3 - (x - X + 1.5)); banner(t, X + 9, 228 - h + 4, 7, h * .4, RB, ramp("6a4a1a c8962a ffd86a"), rs)
    for X in range(0, TW, 7):       # 철창 울타리
        t.put(np.array([X, X + 1] * 30), 228 - np.repeat(np.arange(30), 2), IR[2]); t.put(np.array([X, X + 1, X]), np.array([197, 197, 196]), IR[4])
    t.put(np.arange(TW), np.full(TW, 206), IR[3]); t.put(np.arange(TW), np.full(TW, 222), IR[3])
    t.outline(hx("060408"), .8); haze(t, 176, 230, "3a1420", .28)
    def cobble(c, r): bricks(c, 0, 8, 720, 260, ramp("0e0a10 1a1420 2a2232 3a3044 4e4458 6a607a"), 12, 7, -.4)
    g, b = ground(ramp("0a080c 141018 201a26 2e2636 403650 5a4e6a"), ramp("2a2232 3e344a 584c66 7c7088 a498b0"), (5, 3, 0), ST, rs, [(40, 2, 5, IR), (14, 3, 6, RB)], extra=cobble)
    return s, far, mid, t, g, b, ramp("2a0e1a 3e1626 5a2234 7a3444 a04e58 c8786e"), .85, ramp("100810 1c0e1a 2a1626 3e2236 58304a 784462 a06480"), mist("c88a9a", .4)
# ================= 12 탑의 문턱 =================
def spire_(rs):
    s = sky_([(0, "05061a"), (.3, "0c1036"), (.58, "1c205a"), (.8, "3a3a7a"), (.94, "8a7a90"), (1, "e8c88a")]); dots(s, rs, 360, 1.1); y, x = grid(W, H)
    for i in range(7): a = -1.2 + i * .4; d = np.abs(np.sin(np.arctan2(y - GT, x - W * .76) - a)); s += (np.round(np.clip(1 - d * 9, 0, 1) * np.clip(1 - np.hypot(x - W * .76, y - GT) / 700, 0, 1) * 6) / 6)[..., None] * hx("ffe0a0") * .12
    far = Can(900, 200); peaks(far, [(13, 160, 30, ramp("181a3a 222650 30346a 444a86 606aa4"), None, "8a7a90")]); haze(far, 80, 200, "8a7a90", .5)
    mid = Can(MW, MH); W2 = ramp("141a3a 1e2650 2c3468 3e4884 5a66a4")
    for i in range(12): bricks(mid, i * 70, 90 - (i % 3 + 1) * 14, i * 70 + 70, 90, W2, 10, 5, -.4)
    for X in range(0, MW, 70): mid.put(np.array([X + 34, X + 35] * 6), np.repeat(np.arange(6), 2) + 40, hx("ffd86a"))
    haze(mid, 10, 90, "6a6a9a", .5)
    t = Can(TW, TH); ST = ramp("141a32 222a48 343e60 4a567e 6a78a0 96a4c4"); GD = ramp("3b1d1c 6f3b1f a9682a d79d3c f3cd63 fff2b0"); BL = ramp("0e1440 1a2466 263890 3a52b8 5a78d8 8aa4f0")
    for X in scatter(rs, 0, TW, 130):       # 금테 두른 돌기둥
        h = rs.uniform(120, 170) * Z; poly(t, [(X - 8, 229), (X - 8, 229 - h), (X + 8, 229 - h), (X + 8, 229)], ST, lambda x, y: 3.4 - (x - X + 8) / 16 * 2.2 - (np.abs(((x - X + 8) % 5)) < 1) * .6)
        for yy_ in (229 - h, 229 - h + 6, 224): poly(t, [(X - 11, yy_), (X - 11, yy_ - 4), (X + 11, yy_ - 4), (X + 11, yy_)], GD, lambda x, y: 3.6 - (x - X) * .12)
        brazier(t, X, 225 - h, GD, rs)
        if rs.rand() < .5: banner(t, X, 233 - h, 6, h * .3, BL, GD, rs)
    for X in scatter(rs, 0, TW, 190): statue(t, X, 228, rs.uniform(46, 60) * Z, ST, rs, rs.rand() < .5)
    t.outline(hx("05081a"), .8); haze(t, 176, 230, "2a2a5a", .2)
    def floor_(c, r):
        bricks(c, 0, 8, 720, 300, ramp("0e1228 1a2040 28304e 3a4466 525e82 7480a4"), 24, 10, -.3)
        for X in range(0, 720, 48): c.put(np.full(4, X + 12), np.arange(4) + 12, GD[3])
    g, b = ground(ramp("0a0c1c 141a30 222a44 343e5c 4a567a 6a789c"), ramp("343e60 4a567e 6a78a0 96a4c4 c8d0e4"), (5, 2, 0), ST, rs, [(20, 2, 4, GD)], extra=floor_)
    return s, far, mid, t, g, b, ramp("2a2a5a 3e3e74 5a5890 7c76aa a49cc0 d8c8c8"), .8, ramp("1a1a40 262a58 363c74 4a5490 6a76b0 98a4d0 d8d4e8"), mist("d8c8e8", .4)
Z_ = dict(crystal=crystal_, coast=coast, cloud=cloud, swamp=swamp, shadow=shadow, spire=spire_)
if __name__ == "__main__":
    O = sys.argv[1]
    for z in sys.argv[2:] or list(Z_):
        P = lambda n: os.path.join(O, z + "_" + n + ".png"); s, far, mid, t, g, b, CR, ca, TR, mi = Z_[z](np.random.RandomState(21)); Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).save(P("sky"))
        for n, c in (("far", far), ("mid", mid), ("trees", t), ("ground", g), ("blades", b)): c.save(P(n))
        remap(Image.open(os.path.join(O, "grass_cloud.png")).convert("RGBA"), CR, 1.05, a=ca).save(P("cloud"))
        tower(TOWER_K[z], P("tower")); remap(Image.open(P("tower")).convert("RGBA"), TR, 1.0, True).save(P("tower")); mi.save(P("mist"))
        print(z, "ok")
