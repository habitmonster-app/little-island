# 다이스 원정대 탑 안 세 곳을 힘줘서 다시 그려요 (2027-01-03 사용자 "첫번째 이곳도 두번째처럼 힘을 주자")
#   태엽 시계탑 clock, 무너진 회랑 ruin, 잠든 서고 library
# 밤빛으로 바로 그린 뒤 tools/bg_day/<곳>_sky|far|mid|tower.png 에 쓰고 (nightpix 가 그대로 옮겨요),
# 앞줄 나무(trees)·땅(ground)은 게임에서 등불 빛으로 칠하니 제 색으로 assets/a/bg 에 써요.
# 사용: python3 towerin.py <assets/a/bg> [곳...]  그다음 python3 nightpix.py <assets/a/bg> <곳...>
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nightpix as NP
HERE = os.path.dirname(os.path.abspath(__file__)); DAY = os.path.join(HERE, 'bg_day')
hexc = NP.hexc
class Can:
    def __init__(s, w, h, bg=None):
        s.w, s.h = w, h; s.c = np.zeros((h, w, 3), np.float32); s.a = np.zeros((h, w), np.float32)
        if bg is not None: s.c[:] = hexc(bg); s.a[:] = 1
    def put(s, m, col, a=1.0):
        col = np.asarray(col, np.float32)
        if col.ndim == 1: col = np.broadcast_to(col, s.c.shape)
        am = m.astype(np.float32) * a
        s.c = s.c * (1 - am[..., None]) + col * am[..., None]; s.a = np.maximum(s.a, am)
    def add(s, m, col, k):   # 빛 더하기
        s.c = np.clip(s.c + m[..., None] * hexc(col) * k, 0, 1)
    def rgba(s): return np.dstack([np.clip(s.c, 0, 1), s.a])
    def grid(s): return np.mgrid[0:s.h, 0:s.w].astype(np.float32)
def ramp(cols, t):
    """t 0..1 → 도트 색 (칸으로 끊어서)"""
    cs = np.array([hexc(c) for c in cols]); i = np.clip((t * len(cols)).astype(int), 0, len(cols) - 1); return cs[i]
BRASS = ['3a2410', '6a4418', '9a6a24', 'c8963a', 'e8c26a', 'fff0b0']
IRON = ['101418', '1e262c', '2e3a42', '46565e', '6a7c84', '9aacb2']
COPPER = ['2a120c', '5a2a16', '8a4420', 'b86a34', 'e09a5a', 'ffd0a0']
STONE = ['0e1016', '171a22', '20242e', '2a2f3a', '353b48', '444b5a']
WOOD = ['1a0e08', '2e1a0e', '4a2a16', '6a3e20', '8e5a30', 'b07a44']
def noise(h, w, cell, seed, oct=3): return NP.fbm(h, w, cell, seed, oct)
def bricks(cv, x0, y0, x1, y1, pal=STONE, bw=18, bh=8, seed=1, k=1.0):
    y, x = cv.grid(); m = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    row = ((y - y0) // bh).astype(int); off = (row % 2) * (bw // 2); col = ((x - x0 + off) // bw).astype(int)
    r = np.random.RandomState(seed); tab = r.rand(400, 400)
    v = tab[row % 400, col % 400]
    lx = (x - x0 + off) % bw; ly = (y - y0) % bh
    mortar = (lx == 0) | (ly == 0)
    t = .25 + v * .35 + (ly == 1) * .18 - (ly == bh - 1) * .12 + (lx == 1) * .08
    t = t + (noise(cv.h, cv.w, 6, seed + 5, 2) - .5) * .25
    t = np.where(mortar, .02, t) * k
    cv.put(m, ramp(pal, np.clip(t, 0, .999)))
    # 부서진 작은 틈
    crack = m & (tab[(y * 7 % 400).astype(int), (x * 3 % 400).astype(int)] > .995)
    cv.put(crack, hexc(pal[0]))
def gear(cv, cx, cy, r, teeth, pal=BRASS, spokes=6, hub=.28, rot=0.0, shade=1.0, rim=.22):
    y, x = cv.grid(); dx = x - cx; dy = y - cy; d = np.hypot(dx, dy); a = np.arctan2(dy, dx) - rot
    tw = r * .16; tooth = (np.cos(a * teeth) > .1); R0 = r - tw
    body = (d <= R0) | ((d <= r) & tooth)
    inner = d < R0 * (1 - rim)
    sp = np.abs(((a * spokes / (2 * np.pi)) % 1) - .5) < .09 * (R0 / np.maximum(d, 1)) * 1.6
    hole = inner & ~sp & (d > R0 * hub)
    m = body & ~hole
    # 빛: 왼쪽 위에서
    lit = .55 - (dx + dy) / (2.6 * r) * .5
    bev = np.where((d > R0 - 2) & (d <= R0), -.12, 0) + np.where((d < R0 * (1 - rim)) & (d > R0 * (1 - rim) - 2), .12, 0)
    t = np.clip((lit + bev) * shade, 0, .999)
    ol = (d <= r + 1) & ~m & ((d > r - tw - 1) | hole) & (np.hypot(dx, dy) > 0)
    near = np.zeros_like(m)
    for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)): near |= np.roll(np.roll(m, ddy, 0), ddx, 1)
    cv.put(near & ~m, hexc(pal[0]))
    cv.put(m, ramp(pal, t))
    hubm = d < R0 * hub * .55; cv.put(hubm, ramp(pal, np.clip(lit * .9 + .25, 0, .999)))
    cv.put((d < 1.6), hexc(pal[0]))
def pipe(cv, x0, x1, y, th, pal=COPPER, flange=60):
    yy, xx = cv.grid(); m = (xx >= x0) & (xx < x1) & (yy >= y) & (yy < y + th)
    t = 1 - np.abs((yy - y - th * .35) / th) * 1.6
    fl = ((xx - x0) % flange < 4) & (yy >= y - 2) & (yy < y + th + 2) & (xx >= x0) & (xx < x1)
    cv.put(m, ramp(pal, np.clip(t * .9, 0, .999)))
    cv.put(fl, ramp(pal, np.clip(1 - np.abs((yy - y - th * .3) / (th + 4)) * 1.4, 0, .999) * .95))
def arch(cv, x0, y0, w, h):
    y, x = cv.grid(); cx = x0 + w / 2; r = w / 2
    m = (x >= x0) & (x < x0 + w) & (y < y0 + h) & ((y >= y0 + r) | (np.hypot(x - cx, y - (y0 + r)) <= r))
    return m
def beam(cv, pts, col, k):
    y, x = cv.grid(); m = np.zeros((cv.h, cv.w), bool); n = len(pts)
    for i in range(n):
        (a, b), (d, e) = pts[i], pts[(i + 1) % n]
        if b != e: m ^= ((b > y) != (e > y)) & (x < (d - a) * (y - b) / (e - b) + a)
    f = np.clip((y - min(p[1] for p in pts)) / (max(p[1] for p in pts) - min(p[1] for p in pts) + 1), 0, 1)
    al = np.round((1 - f * .7) * 5) / 5 * k
    cv.c = cv.c + (m * al)[..., None] * hexc(col); cv.c = np.clip(cv.c, 0, 1)
def halo(cv, cx, cy, r, col, k, steps=8):
    y, x = cv.grid(); d = np.hypot(x - cx, y - cy); g = np.round(np.clip(1 - d / r, 0, 1) ** 2 * steps) / steps
    cv.add(g, col, k)
def window_sky(w, h, seed=3):
    p = dict(NP.P['grass']); p.update(mx=w * .6, my=h * .3, mr=7)
    s = NP.sky_out(p)
    return s[:h, int(NP.W / 2 - w / 2):int(NP.W / 2 - w / 2) + w, :3] if w <= NP.W else None
def outline(cv, m, col):
    near = np.zeros_like(m)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): near |= np.roll(np.roll(m, dy, 0), dx, 1)
    cv.put(near & ~m, hexc(col))
def save(a, p): NP.save(a, p)
# ---------------- 태엽 시계탑 ----------------
def clock(bg):
    W, H = 540, 608
    cv = Can(W, H, STONE[1])
    bricks(cv, 0, 0, W, H, STONE, 18, 8, 11, 1.0)
    y, x = cv.grid()
    # 위아래 어둡게 (천장·바닥 그늘)
    cv.c = cv.c * (1 - np.clip((60 - y) / 60, 0, 1)[..., None] * .5)
    # 창 두 개: 은하수 밤하늘
    ws = window_sky(70, 230)
    for wx in (40, 430):
        m = arch(cv, wx, 90, 70, 230); yy, xx = np.nonzero(m)
        cv.c[yy, xx] = ws[np.clip(yy - 90, 0, 229), np.clip(xx - wx, 0, 69)]; cv.a[m] = 1
        fr = arch(cv, wx - 5, 85, 80, 240) & ~m; cv.put(fr, ramp(STONE, np.clip(.75 - (x - wx) / 160, 0, .999)))
        mull = m & ((np.abs(x - (wx + 35)) < 1.5) | (np.abs(y - 200) < 1.5) | (np.abs(y - 260) < 1))
        cv.put(mull, hexc(IRON[1]))
        sill = (x >= wx - 8) & (x < wx + 78) & (y >= 320) & (y < 326); cv.put(sill, ramp(STONE, np.clip(.9 - (y - 320) / 8, 0, .999)))
        # 달빛 줄기: 창에서 바닥으로
        beam(cv, [(wx + 4, 322), (wx + 66, 322), (wx + 150, H), (wx + 60, H)], '4a5aa0', .16)
    # 뒤 톱니들 (어둡게, 겹쳐서)
    gear(cv, 120, 250, 70, 18, IRON, 6, shade=.55); gear(cv, 420, 150, 58, 16, IRON, 5, shade=.5); gear(cv, 470, 300, 40, 12, IRON, 5, shade=.55)
    # 구리 관
    pipe(cv, 0, W, 372, 9, COPPER, 72); pipe(cv, 0, 200, 60, 6, COPPER, 50); pipe(cv, 360, W, 60, 6, COPPER, 50)
    # 큰 시계: 뒤에서 새어 나오는 따뜻한 빛
    CX, CY, R = 270, 200, 96
    halo(cv, CX, CY, R * 1.8, 'ffb050', .28, 10)
    d = np.hypot(x - CX, y - CY)
    gear(cv, CX, CY, R + 10, 40, BRASS, 8, hub=.2, shade=1.0, rim=.08)
    bez = d <= R; cv.put(bez, ramp(BRASS, np.clip(.62 - (x - CX + y - CY) / (3.2 * R), 0, .999)))
    ring = (d <= R - 8); cv.put(ring, ramp(BRASS, np.clip(.3 + (x - CX + y - CY) / (4 * R), 0, .999)))
    face = d <= R - 12
    fc = ramp(['1e3a3c', '2a4e50', '37625f', '467670', '5a8a80'], np.clip(.75 - d / (R * 1.4) - (y - CY) / (R * 3), 0, .999))
    cv.put(face, fc)
    # 달빛 비친 유리 반사 (왼쪽 위 초승달 모양)
    refl = face & (np.hypot(x - CX + 22, y - CY + 22) < R - 20) & (np.hypot(x - CX + 8, y - CY + 8) > R - 26)
    cv.add(refl, '9fd8d0', .22)
    # 눈금과 로마 숫자 자리
    ang = np.arctan2(y - CY, x - CX)
    for i in range(60):
        a0 = i / 60 * 2 * np.pi; big = i % 5 == 0
        tx, ty = CX + np.cos(a0) * (R - 20), CY + np.sin(a0) * (R - 20)
        s_ = 3 if big else 1
        m = (np.abs(x - tx) <= s_) & (np.abs(y - ty) <= s_) & face
        cv.put(m, hexc('f0d890') if big else hexc('a8b8a8'))
        if big:
            ox, oy = CX + np.cos(a0) * (R - 34), CY + np.sin(a0) * (R - 34)
            cv.put((np.abs(x - ox) <= 2) & (np.abs(y - oy) <= 4) & face, hexc('d8c070'))
    def hand(a0, L, wd, col):
        ux, uy = math.cos(a0), math.sin(a0); t = (x - CX) * ux + (y - CY) * uy; n = np.abs(-(x - CX) * uy + (y - CY) * ux)
        m = (t > -10) & (t < L) & (n < wd * (1 - np.clip(t / L, 0, 1) * .6)); cv.put(m, hexc('1a1008')); cv.put(m & (n < wd * .5), hexc(col))
    hand(-math.pi / 2 + 2.05, R * .55, 5, 'e8c26a'); hand(-math.pi / 2 - .9, R * .78, 3.5, 'fff0b0')
    cv.put(d < 7, ramp(BRASS, np.clip(.8 - (x - CX + y - CY) / 20, 0, .999))); cv.put(d < 2, hexc('3a2410'))
    # 리벳
    for i in range(16):
        a0 = i / 16 * 2 * np.pi; rx, ry = CX + np.cos(a0) * (R - 4), CY + np.sin(a0) * (R - 4)
        m = np.hypot(x - rx, y - ry) < 2.2; cv.put(m, hexc('5a3c14')); cv.put(np.hypot(x - rx + .8, y - ry + .8) < 1, hexc('fff0b0'))
    # 아래 선반 난간 그림자 (바닥 가까이 어둡게)
    cv.c = cv.c * (1 - np.clip((y - 440) / 168, 0, 1)[..., None] * .55)
    s = cv.rgba(); save(s, os.path.join(DAY, 'clock_sky.png'))
    # far: 먼 톱니 무리 (더 어둡게, 금속 명암)
    f = Can(900, 200); r = np.random.RandomState(5)
    for i in range(14):
        gx = r.randint(0, 900); gy = r.randint(70, 200); gr = r.randint(16, 46)
        gear(f, gx, gy, gr, int(gr / 2.6) + 6, IRON, r.randint(4, 7), rot=r.rand() * 6, shade=.42)
    save(f.rgba(), os.path.join(DAY, 'clock_far.png'))
    # 앞줄 (trees): 돌기둥 + 가스등 + 놋쇠 톱니 + 관 (제 색, 게임에서 등불로 칠해요)
    t = Can(1080, 230); y, x = t.grid(); r = np.random.RandomState(8)
    pipe(t, 0, 1080, 40, 7, COPPER, 90)
    for px in range(40, 1080, 150):
        m = (x >= px) & (x < px + 18) & (y >= 50) & (y < 230)
        t.put(m, ramp(STONE, np.clip(.85 - (x - px) / 22 + (noise(230, 1080, 4, 9, 2) - .5) * .2, 0, .999)))
        cap = (x >= px - 5) & (x < px + 23) & (y >= 46) & (y < 56); t.put(cap, ramp(STONE, np.clip(1 - (y - 46) / 12, 0, .999)))
        base = (x >= px - 6) & (x < px + 24) & (y >= 214) & (y < 230); t.put(base, ramp(STONE, np.clip(.8 - (y - 214) / 20, 0, .999)))
        outline(t, m | cap | base, STONE[0])
    for i, gx in enumerate(range(110, 1080, 150)):
        big = i % 2 == 0; gr = 38 if big else 26
        gear(t, gx, 150 if big else 170, gr, 14 if big else 11, BRASS if i % 3 else IRON, 6 if big else 5, rot=i * .7, shade=.95)
        gear(t, gx + 40, 208, 14, 9, BRASS, 4, rot=i, shade=.9)
    for lx in range(95, 1080, 300):   # 가스등 (스스로 빛나요)
        post = (np.abs(x - lx) < 2) & (y >= 120) & (y < 230); t.put(post, hexc(IRON[2]))
        arm = (x >= lx) & (x < lx + 12) & (np.abs(y - 121) < 1.5); t.put(arm, hexc(IRON[2]))
        glass = (np.abs(x - (lx + 12)) <= 3) & (y >= 122) & (y < 132); t.put(glass, hexc('ffd27a')); t.put(glass & (y < 126), hexc('fff6d0'))
        cap = (np.abs(x - (lx + 12)) <= 4) & (y >= 119) & (y < 122); t.put(cap, hexc(IRON[3]))
    save(t.rgba(), os.path.join(bg, 'clock_trees.png'))
    # 땅: 놋쇠 띠 + 어두운 바닥 타일 + 바닥 밑 톱니 그림자
    g = Can(720, 562, STONE[1]); y, x = g.grid()
    bricks(g, 0, 14, 720, 562, STONE, 24, 12, 21, .8)
    rail = y < 14; g.put(rail, ramp(BRASS, np.clip(.85 - np.abs(y - 4) / 8, 0, .999)))
    g.put((y >= 14) & (y < 17), hexc('140c06'))
    for i in range(0, 720, 48): g.put((np.abs(x - i - 24) < 2) & (np.abs(y - 7) < 2), hexc('fff0b0'))
    gg = Can(720, 562)
    for i, (gx, gy, gr) in enumerate([(80, 110, 60), (260, 150, 44), (430, 100, 70), (620, 160, 50)]): gear(gg, gx, gy, gr, int(gr / 3) + 8, IRON, 6, rot=i, shade=.35)
    m = gg.a > .5; g.c[m] = g.c[m] * .45 + gg.c[m] * .55
    g.c = g.c * (1 - np.clip((y - 30) / 500, 0, 1)[..., None] * .6)
    save(g.rgba(), os.path.join(bg, 'clock_ground.png'))
if __name__ == '__main__':
    bg = sys.argv[1]; which = sys.argv[2:] or ['clock']
    for w in which: globals()[w](bg)
