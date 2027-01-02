# 다이스 원정대 13~15구역을 하늘 아래 바깥 장소로 다시 그려요 (2027-01-03, 탑 대신 끝없는 길)
#   ruin    무너진 회랑: 언덕 위 부서진 수도교 아치, 큰 부서진 원형 탑
#   library 잠든 서고: 지붕 없는 폐허 서고 마당, 창틀만 남은 벽, 불 켜진 서고 탑
#   clock   태엽 시계탑: 불 켜진 창의 태엽 마을 지붕들, 멀리 큰 시계탑
# 낮 색으로 tools/bg_day/<곳>_far|mid|tower|cloud|mist|sky.png 에 쓰고 (밤빛은 nightpix 가 구워요),
# 앞줄(trees)·땅(ground)은 제 색으로 assets/a/bg 에 써요.
# 사용: python3 outdoor3.py <assets/a/bg> [곳...]  그다음 python3 nightpix.py <assets/a/bg> <곳...>
import math, os, shutil, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nightpix as NP
import towerin as TI
from towerin import Can, ramp, bricks, gear, BRASS, IRON, WOOD
HERE = os.path.dirname(os.path.abspath(__file__)); DAY = os.path.join(HERE, 'bg_day')
hexc = NP.hexc
# 가로로 이어 붙이는 그림이라 잡결 노이즈도 이음새 없이 (2027-01-03 사용자 "작은 게 어긋나면 불편")
def WF(h, w, cell, seed, oct=3): return NP.fbm(h, w, cell, seed, oct, True)
TI.noise = lambda h, w, cell, seed, oct=3: WF(h, w, cell, seed, oct)
def fold(cv, W):
    """W 보다 넓게 그린 것을 접어 왼쪽에 이어요 (오른쪽 끝 집이 잘리지 않게)"""
    o = Can(W, cv.h); o.c = cv.c[:, :W].copy(); o.a = cv.a[:, :W].copy(); ex = cv.w - W
    m = cv.a[:, W:] > 0; oc = o.c[:, :ex]; oa = o.a[:, :ex]
    oc[m] = cv.c[:, W:][m]; oa[m] = cv.a[:, W:][m]; return o
MARBLE = ['4a4640', '6e685e', '8e887a', 'aca496', 'c8c0b0', 'e4dccc']
SANDST = ['4a3a2e', '6a5444', '8a705a', 'a68c72', 'c2a88c', 'dcc4a6']
BRICK = ['2a1a16', '4a2c24', '6a3e30', '8a5440', 'a86c52', 'c48a6a']
SLATE = ['1a1e2a', '262c3c', '343c50', '465068', '5a6680', '7080a0']
GRASS = ['1e3a1e', '2a4e26', '3a6430', '4e7a3a', '66924a']
IVY = ['1a3018', '24421e', '2e5426', '3c6a30']
LIT = 'ffc860'; LIT2 = 'fff0b8'
def outline(cv, m, col):
    """테두리 1칸 (가장자리에서 반대편으로 넘어가지 않게)"""
    P_ = np.pad(m, 1); near = np.zeros_like(P_)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): near |= np.roll(np.roll(P_, dy, 0), dx, 1)
    cv.put((near & ~P_)[1:-1, 1:-1], hexc(col))
def grounded(m, seed):
    """땅(아래 줄)이나 seed 에 이어진 조각만 남겨요: 허공에 뜬 줄·사슬 빼기"""
    k = seed & m
    while True:
        P_ = np.pad(k, 1); n = P_.copy()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)): n |= np.roll(np.roll(P_, dy, 0), dx, 1)
        n = n[1:-1, 1:-1] & m
        if (n == k).all(): return k
        k = n
def poly(cv, pts):
    y, x = cv.grid(); m = np.zeros((cv.h, cv.w), bool); n = len(pts)
    for i in range(n):
        (a, b), (d, e) = pts[i], pts[(i + 1) % n]
        if b != e: m ^= ((b > y) != (e > y)) & (x < (d - a) * (y - b) / (e - b) + a)
    return m
def rect(cv, x0, y0, x1, y1):
    y, x = cv.grid(); return (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
def arch_m(cv, x0, y0, w, h): return TI.arch(cv, x0, y0, w, h)
def shade_x(cv, m, pal, x0, x1, k=1.0, base=.15, seed=1):
    """왼쪽 밝고 오른쪽 어두운 세 칸 명암 + 잔결"""
    y, x = cv.grid(); u = np.clip((x - x0) / max(1, x1 - x0), 0, 1)
    t = (base + (1 - np.round(u * 3) / 3) * .55 + (WF(cv.h, cv.w, 6, seed, 2) - .5) * .18) * k
    cv.put(m, ramp(pal, np.clip(t, 0, .999)))
def tile_x(a, W):
    """가로로 이어지게: 오른쪽 넘친 부분을 왼쪽으로"""
    return a
def beacon(cv, cx, ytop):
    """모든 탑 꼭대기의 금빛 주사위 불빛 (World.drawBg 가 여기서 빛나요)"""
    y, x = cv.grid()
    cv.put(rect(cv, cx - 5, ytop + 8, cx + 5, ytop + 12), ramp(BRASS, np.full((cv.h, cv.w), .3)))
    d = rect(cv, cx - 4, ytop, cx + 4, ytop + 8); cv.put(d, hexc('ffd27a')); cv.put(rect(cv, cx - 4, ytop, cx, ytop + 4), hexc('fff0b0'))
    cv.put(rect(cv, cx - 1, ytop + 3, cx + 1, ytop + 5), hexc('8a5a18'))
def tufts(cv, y0, seed, dens=.5, pal=GRASS, hmax=6):
    """땅 위 풀 포기"""
    r = np.random.RandomState(seed); y, x = cv.grid()
    for gx in range(0, cv.w, 3):
        if r.rand() > dens: continue
        h = r.randint(2, hmax); col = hexc(pal[r.randint(1, len(pal))])
        m = (np.abs(x - gx) < 1) & (y >= y0 - h) & (y < y0); cv.put(m, col)
# ================= 무너진 회랑 =================
def ruin(bg):
    # far: 언덕 위로 이어진 2단 수도교 (부서진 칸이 있어요), 900 가로로 이어짐
    f = Can(900, 200); y, x = f.grid(); r = np.random.RandomState(3)
    hill = y > 168 + np.sin(x / 900 * 2 * np.pi * 2) * 8 + np.sin(x / 900 * 2 * np.pi * 5 + 1) * 4
    f.put(hill, ramp(['3e5a3a', '4a6a44', '587a50'], np.clip(.9 - (y - 160) / 60, 0, .999)))
    P = 36; n = 900 // P
    broken = r.rand(n) < .28; top_broken = r.rand(n) < .45
    for i in range(n):
        x0 = i * P
        if broken[i] and broken[(i - 1) % n]: continue
        # 아래 단: 기둥 + 아치
        pier = rect(f, x0, 112, x0 + 8, 176); f.put(pier, ramp(SANDST, np.clip(.75 - (x - x0) / 16, 0, .999)))
        if not broken[i]:
            ar = rect(f, x0, 112, x0 + P, 124) & ~arch_m(f, x0 + 8, 116, P - 8, 60)
            f.put(ar, ramp(SANDST, np.clip(.62 - (y - 112) / 60, 0, .999)))
            f.put(rect(f, x0, 110, x0 + P, 113), hexc(SANDST[4]))
            # 위 단: 작은 아치 두 개
            if not top_broken[i]:
                h2 = 78 + r.randint(0, 6)
                up = rect(f, x0, h2, x0 + P, 110) & ~arch_m(f, x0 + 5, h2 + 8, 12, 40) & ~arch_m(f, x0 + 21, h2 + 8, 12, 40)
                f.put(up, ramp(SANDST, np.clip(.55 - (y - h2) / 90 + (WF(200, 900, 5, i, 2) - .5) * .2, 0, .999)))
                f.put(rect(f, x0, h2 - 3, x0 + P, h2), hexc(SANDST[5]))
            else:   # 부서진 윗단 조각
                hh = r.randint(94, 106); f.put(rect(f, x0, hh, x0 + r.randint(6, 20), 110), ramp(SANDST, np.full((200, 900), .5)))
        else:
            hh = r.randint(120, 150); f.put(rect(f, x0, hh, x0 + 8, 176), ramp(SANDST, np.clip(.7 - (x - x0) / 16, 0, .999)))
    # 사이프러스 나무 몇 그루
    for cx in r.randint(0, 900, 9):
        h = r.randint(34, 60); dxw = (x - cx + 450) % 900 - 450; m = (np.abs(dxw) < 4.5 * np.clip((y - (176 - h)) / h * 1.6, 0, 1) ** .6) & (y > 176 - h) & (y < 180)
        f.put(m, ramp(['1e3420', '2a4628', '365830'], np.clip(.8 - (dxw + 4) / 10, 0, .999)))
    NP.save(f.rgba(), os.path.join(DAY, 'ruin_far.png'))
    # mid: 쓰러진 기둥 토막, 반쯤 남은 아치, 풀
    m_ = Can(840, 90); y, x = m_.grid(); r = np.random.RandomState(7)
    gnd = y > 80 + np.sin(x / 840 * 2 * np.pi * 3) * 3; m_.put(gnd, ramp(GRASS, np.clip(.8 - (y - 76) / 20, 0, .999)))
    for i, cx in enumerate(range(30, 840, 105)):
        k = r.randint(0, 3)
        if k == 0:   # 서 있는 부서진 기둥 (홈 파인 대리석)
            h = r.randint(36, 70); w = 12; top = 82 - h + (x - cx) * r.choice([-.5, .5])
            col = rect(m_, cx, 0, cx + w, 84) & (y > top)
            fl = ((x - cx) % 4 == 3) & col
            m_.put(col, ramp(MARBLE, np.clip(.85 - (x - cx) / 16, 0, .999))); m_.put(fl, hexc(MARBLE[1]))
            m_.put(rect(m_, cx - 3, 80, cx + w + 3, 85), hexc(MARBLE[2]))
        elif k == 1:   # 쓰러진 기둥 토막
            for j in range(r.randint(2, 4)):
                dx = cx + j * 15; d = np.hypot((x - dx - 6) / 7, (y - 76) / 7) < 1; m_.put(d, ramp(MARBLE, np.clip(.8 - (x - dx) / 14 - (y - 70) / 30, 0, .999)))
        else:   # 반쪽 아치
            a = arch_m(m_, cx, 30, 44, 56) & ~arch_m(m_, cx + 8, 38, 28, 50) & (x < cx + 30 + r.randint(0, 14))
            m_.put(a, ramp(SANDST, np.clip(.8 - (x - cx) / 60 - (y - 30) / 120, 0, .999)))
        tufts(m_, 82, i * 3 + 1, .35, GRASS, 8)
    m_.a[m_.a > 0] = 1; NP.save(m_.rgba(), os.path.join(DAY, 'ruin_mid.png'))
    # tower: 꼭대기가 부서진 큰 원형 탑 (담쟁이, 층마다 아치 창, 금빛 주사위)
    T = Can(120, 290); y, x = T.grid(); cx = 60
    body = rect(T, 20, 60, 100, 290) | (rect(T, 14, 270, 106, 290))
    jag = 60 + (np.sin(x * .9) * 4 + np.sin(x * 2.1) * 3 + (x - 20) * .28)
    body &= (y > jag) | (y > 60 + 40 * (x > 74))
    shade_x(T, body, MARBLE, 20, 100, 1.0, .12, 4)
    for ty in (100, 160, 220):    # 층 띠
        T.put(rect(T, 18, ty, 102, ty + 4) & body, hexc(MARBLE[4]))
        for wx in (32, 54, 76):
            w = arch_m(T, wx, ty + 12, 12, 30)
            T.put(w & body, hexc('1a1a22'))
            if (wx + ty) % 3 == 1: T.put(arch_m(T, wx + 3, ty + 20, 6, 18) & body, hexc(LIT))
    # 꼭대기 남은 기둥 둘 + 금빛 불
    T.put(rect(T, 24, 30, 32, 80), ramp(MARBLE, np.clip(.8 - (x - 24) / 12, 0, .999)))
    T.put(rect(T, 46, 14, 74, 20), hexc(MARBLE[4])); T.put(rect(T, 50, 20, 70, 62), ramp(MARBLE, np.clip(.85 - (x - 50) / 24, 0, .999)))
    beacon(T, cx, 2)
    ivy = body & (WF(290, 120, 10, 9, 3) > .58) & (y > 120); T.put(ivy, ramp(IVY, np.clip(WF(290, 120, 3, 5, 2), 0, .999)))
    outline(T, T.a > .5, '1a1816'); NP.save(T.rgba(), os.path.join(DAY, 'ruin_tower.png'))
    # 앞줄: 원래 회랑 기둥에서 천장에 달린 것(덩굴 줄, 깃발)만 빼고, 기둥 밑에 풀·담쟁이
    t = src(bg, 'ruin_trees'); h, w = t.shape[:2]
    red = (t[..., 0] > t[..., 1] * 1.6) & (t[..., 0] > .25); t[red] = 0; t[:46] = 0
    op = t[..., 3] > .1; em = NP.emis(t[..., :3]) > .3
    # 천장에서 늘어졌던 가는 사슬 줄(폭 1~2칸)도 빼요 (2027-01-03 게임 화면에서 기둥 위로 삐죽 보였어요)
    P_ = np.pad(op, ((0, 0), (3, 3))); wide = np.zeros_like(op)
    for k in range(3):
        run = np.ones_like(op)
        for j in range(3): run &= P_[:, k + j + 1:k + j + 1 + op.shape[1]]
        wide |= run
    thin = op & ~wide & ~em & (np.arange(h)[:, None] < h - 40); t[thin] = 0; op &= ~thin
    sd = np.zeros_like(op); sd[-6:] = True; sd |= em
    keep = grounded(op, sd); t[~keep] = 0
    free = keep & ~grounded(op, np.pad(np.ones((6, w), bool), ((h - 6, 0), (0, 0))))   # 허공 횃불: 밑에 쇠 받침대
    ys, xs_ = np.nonzero(free); cols_ = np.unique(xs_); groups = []
    for cxx in cols_:
        if groups and cxx - groups[-1][-1] <= 3: groups[-1].append(cxx)
        else: groups.append([cxx])
    for gcol in groups:   # 횃불 하나에 받침대 하나
        mx = int(round((gcol[0] + gcol[-1]) / 2)); yb = ys[np.isin(xs_, gcol)].max() + 1
        t[yb:h - 3, mx - 1:mx + 1, :3] = hexc(IRON[2]); t[yb:h - 3, mx - 1:mx + 1, 3] = 1; t[yb:h - 3, mx - 1, :3] = hexc(IRON[3])
        t[h - 3:h, mx - 3:mx + 3, :3] = hexc(IRON[1]); t[h - 3:h, mx - 3:mx + 3, 3] = 1
    cv = Can(w, h); cv.c = t[..., :3].copy(); cv.a = t[..., 3].copy(); Y, X = cv.grid()
    colm = cv.a > .5
    iv = colm & (WF(h, w, 8, 21, 3) > .6) & (Y > 80); cv.put(iv, ramp(IVY, np.clip(WF(h, w, 3, 2, 2), 0, .999)))
    tufts(cv, h, 31, .55, GRASS, 9)
    NP.save(cv.rgba(), os.path.join(bg, 'ruin_trees.png'))
    # 땅: 돌길 위에 풀이 비집고 나와요
    g = src(bg, 'ruin_ground'); cv = Can(*g.shape[1::-1]); cv.c = g[..., :3].copy(); cv.a = g[..., 3].copy(); Y, X = cv.grid()
    moss = (Y < 30) & (WF(cv.h, cv.w, 8, 41, 3) > .56); cv.put(moss, ramp(GRASS, np.clip(WF(cv.h, cv.w, 3, 4, 2) * .8, 0, .999)))
    cv.put(Y < 3, ramp(GRASS, np.full((cv.h, cv.w), .6)))
    NP.save(cv.rgba(), os.path.join(bg, 'ruin_ground.png'))
# ================= 잠든 서고 =================
def library(bg):
    # far: 지붕 없는 큰 서고 벽들 (창틀만 남음, 안쪽 책장), 부서진 둥근 지붕 뼈대
    f = Can(900, 200); y, x = f.grid(); r = np.random.RandomState(11)
    f.put(y > 184 + np.sin(x / 900 * 4 * np.pi) * 4, ramp(['3a4a36', '465840'], np.clip(.9 - (y - 180) / 20, 0, .999)))
    for i, x0 in enumerate(range(0, 900, 150)):
        wtop = 70 + r.randint(0, 30); wall = rect(f, x0 + 8, wtop, x0 + 142, 188)
        wall &= y > wtop + np.abs(np.sin((x - x0) * .21)) * 10 + ((x - x0) > 100) * r.randint(0, 40)
        holes = np.zeros_like(wall)
        for wx in range(x0 + 22, x0 + 130, 30): holes |= arch_m(f, wx, wtop + 18, 16, 56)
        sh = holes & rect(f, 0, 0, 900, 200)
        shade_x(f, wall & ~holes, SANDST, x0 + 8, x0 + 142, .95, .2, i + 3)
        # 창 너머 책장 (안쪽 그늘 + 책 줄)
        inner = holes & (y > wtop + 46)
        bk = ((x // 2) % 5 < 4) & inner; f.put(inner, hexc('2a1e1a')); f.put(bk & ((y % 7) > 1), ramp(['5a2a2a', '2a3a5a', '4a4a2a', '3a2a4a'], (np.sin(x * 3.7) * .5 + .5) * .999))
        if i % 2 == 0: f.put(arch_m(f, x0 + 52, wtop + 26, 16, 20) & holes, hexc(LIT))   # 불 켜진 창 하나
    # 부서진 돔 뼈대
    cx, cy, R = 450, 96, 70
    d = np.hypot(x - cx, (y - cy) * 1.1); ang = np.arctan2(y - cy, x - cx)
    ribs = (np.abs(d - R) < 3) & (y < cy) & (ang < -.5) | ((np.abs(((ang + np.pi) * 6 / np.pi) % 1 - .5) < .06) & (d < R) & (y < cy) & (x < cx + 30))
    f.put(ribs, ramp(SANDST, np.clip(.8 - (x - cx + R) / (2.5 * R), 0, .999)))
    NP.save(f.rgba(), os.path.join(DAY, 'library_far.png'))
    # mid: 낮은 무너진 벽 + 쌓인 책 더미 + 담쟁이
    m_ = Can(840, 90); y, x = m_.grid(); r = np.random.RandomState(13)
    m_.put(y > 82, ramp(GRASS, np.full((90, 840), .5)))
    for i, cx in enumerate(range(10, 840, 120)):
        h = r.randint(26, 50); w = r.randint(50, 80)
        wl = rect(m_, cx, 84 - h, cx + w, 86) & (y > 84 - h + np.abs(np.sin((x - cx) * .3)) * 8 + (x - cx > w * .6) * 12)
        m_.put(wl, ramp(SANDST, np.clip(.8 - (x - cx) / (w * 1.3) + ((y // 6 + (x // 12)) % 2) * .06, 0, .999)))
        bx = cx + w + 6
        for j in range(r.randint(3, 7)):   # 책 더미
            bw = r.randint(10, 16); by = 84 - (j + 1) * 3; off = r.randint(-2, 3)
            m_.put(rect(m_, bx + off, by, bx + off + bw, by + 3), hexc(['8a3a3a', '3a5a8a', '8a7a3a', '5a3a7a', '3a6a4a'][r.randint(0, 5)]))
        iv = wl & (WF(90, 840, 6, i + 50, 2) > .6); m_.put(iv, ramp(IVY, np.full((90, 840), .6)))
        tufts(m_, 84, 70 + i, .4, GRASS, 6)
    NP.save(m_.rgba(), os.path.join(DAY, 'library_mid.png'))
    # tower: 팔각 서고 탑 (층마다 불 켜진 아치 창, 둥근 지붕, 꼭대기 책 더미 + 금빛 주사위)
    T = Can(110, 300); y, x = T.grid(); cx = 55
    body = rect(T, 22, 96, 88, 300) | rect(T, 16, 280, 94, 300)
    shade_x(T, body, SANDST, 22, 88, 1.0, .15, 6)
    for ty in range(110, 280, 44):
        T.put(rect(T, 18, ty - 4, 92, ty), hexc(SANDST[5]))
        for wx in (32, 58):
            T.put(arch_m(T, wx, ty + 8, 14, 26), hexc('2a1e1a'))
            T.put(arch_m(T, wx + 2, ty + 10, 10, 22) & ((x + ty) % 4 != 0), hexc(LIT))
    dome = (np.hypot((x - cx) / 38, (y - 96) / 40) < 1) & (y < 96)
    T.put(dome, ramp(['2a3a5a', '3a5078', '4a6890', '6a88b0'], np.clip(.9 - (x - cx + 38) / 90 - (96 - y) / 160, 0, .999)))
    T.put(dome & ((np.abs(x - cx) < 1) | (np.abs(x - cx + 18) < 1) | (np.abs(x - cx - 18) < 1)), hexc(BRASS[3]))
    for j, (bw, col) in enumerate([(26, '8a3a3a'), (22, '3a5a8a'), (24, '8a7a3a'), (18, '5a3a7a')]):   # 꼭대기 책 더미
        by = 52 - j * 7; T.put(rect(T, cx - bw // 2, by, cx + bw // 2, by + 6), hexc(col)); T.put(rect(T, cx - bw // 2, by + 2, cx + bw // 2, by + 3), hexc('e8c26a'))
    T.put(rect(T, cx - 1, 24, cx + 1, 56), hexc(BRASS[3])); beacon(T, cx, 10)
    ivy = body & (WF(300, 110, 9, 19, 3) > .62) & (y > 180); T.put(ivy, ramp(IVY, np.full((300, 110), .5)))
    outline(T, T.a > .5, '1a1614'); NP.save(T.rgba(), os.path.join(DAY, 'library_tower.png'))
    # 앞줄: 책장은 그대로 (하늘 아래 마당에 선 책장) + 위에 담쟁이, 밑에 풀
    t = src(bg, 'library_trees'); h, w = t.shape[:2]
    op = t[..., 3] > .1; sd = np.zeros_like(op); sd[-6:] = True; t[~grounded(op, sd)] = 0   # 허공에 뜬 촛불 빼기
    cv = Can(w, h); cv.c = t[..., :3].copy(); cv.a = t[..., 3].copy(); Y, X = cv.grid()
    sh = cv.a > .5; top = np.where(sh.any(0), sh.argmax(0), h)
    ivy = sh & (Y < top[None, :] + 6 + WF(h, w, 6, 3, 2) * 14) & (WF(h, w, 5, 8, 2) > .45); cv.put(ivy, ramp(IVY, np.clip(WF(h, w, 3, 9, 2), 0, .999)))
    tufts(cv, h, 17, .5, GRASS, 8); NP.save(cv.rgba(), os.path.join(bg, 'library_trees.png'))
    # 땅: 금 간 돌 타일 + 흩어진 책장(종이) + 틈새 풀
    g = Can(720, 562, SANDST[1]); Y, X = g.grid()
    bricks(g, 0, 6, 720, 562, SANDST, 30, 14, 51, .75)
    g.put(Y < 6, ramp(GRASS, np.clip(.9 - Y / 8, 0, .999)))
    crack = (Y < 60) & (WF(562, 720, 6, 61, 3) > .6); g.put(crack, ramp(GRASS, np.full((562, 720), .4)))
    r = np.random.RandomState(71)
    for i in range(26):
        px, py = r.randint(0, 716), r.randint(8, 70); g.put(rect(g, px, py, px + 4, py + 3), hexc('e8dcc0')); g.put(rect(g, px, py + 2, px + 4, py + 3), hexc('b0a488'))
    g.c = g.c * (1 - np.clip((Y - 30) / 500, 0, 1)[..., None] * .6)
    NP.save(g.rgba(), os.path.join(bg, 'library_ground.png'))
# ================= 태엽 시계탑 마을 =================
def clock(bg):
    # far: 마을 지붕들 (박공 지붕, 굴뚝, 불 켜진 창), 900 가로로 이어짐
    f = Can(1000, 200); y, x = f.grid(); r = np.random.RandomState(21)
    xs = 0
    while xs < 900:
        w = r.randint(34, 64); h = r.randint(40, 90); top = 196 - h; peak = r.randint(12, 26)
        roof = poly(f, [(xs - 3, top), (xs + w / 2, top - peak), (xs + w + 3, top)]) | rect(f, xs - 3, top - 2, xs + w + 3, top + 2)
        house = rect(f, xs, top, xs + w, 200)
        shade_x(f, house, BRICK, xs, xs + w, .9, .2, xs)
        f.put(roof, ramp(SLATE, np.clip(.75 - (x - xs) / (w * 1.4), 0, .999)))
        if r.rand() < .6:   # 굴뚝
            cx_ = xs + r.randint(6, w - 10); f.put(rect(f, cx_, top - peak, cx_ + 6, top), ramp(BRICK, np.full(f.a.shape, .4)))
        for wy in range(top + 10, 190, 18):
            for wx in range(xs + 6, xs + w - 8, 14):
                if r.rand() < .45: f.put(rect(f, wx, wy, wx + 5, wy + 7), hexc(LIT)); f.put(rect(f, wx, wy, wx + 5, wy + 2), hexc(LIT2))
                else: f.put(rect(f, wx, wy, wx + 5, wy + 7), hexc('2a2026'))
        xs += w + r.randint(0, 6)
    # 지붕 위 작은 톱니 바람개비
    f = fold(f, 900); NP.save(f.rgba(), os.path.join(DAY, 'clock_far.png'))
    # mid: 가까운 낮은 지붕 줄 + 굴뚝 + 철 울타리
    m_ = Can(960, 90); y, x = m_.grid(); r = np.random.RandomState(23); xs = 0
    while xs < 840:
        w = r.randint(50, 90); top = 84 - r.randint(20, 40); pk = r.randint(10, 18)
        m_.put(rect(m_, xs, top, xs + w, 90), ramp(BRICK, np.clip(.6 - (x - xs) / (w * 2), 0, .999)))
        m_.put(poly(m_, [(xs - 4, top + 1), (xs + w / 2, top - pk), (xs + w + 4, top + 1)]), ramp(SLATE, np.clip(.8 - (x - xs) / (w * 1.5), 0, .999)))
        if r.rand() < .5: m_.put(rect(m_, xs + w - 14, top - pk, xs + w - 8, top), hexc(BRICK[2]))
        for wx in range(xs + 8, xs + w - 10, 20):
            m_.put(rect(m_, wx, top + 8, wx + 7, top + 17), hexc(LIT if r.rand() < .5 else '2a2026'))
        xs += w + r.randint(-6, 4)
    m_ = fold(m_, 840); y, x = m_.grid()
    fence = ((x % 6 < 2) & (y > 74)) | (np.abs(y - 78) < 1); m_.put(fence & (y < 90), hexc(IRON[2]))
    NP.save(m_.rgba(), os.path.join(DAY, 'clock_mid.png'))
    # tower: 멀리 큰 시계탑 (벽돌 몸통, 빛나는 큰 시계판, 뾰족 지붕, 금빛 주사위)
    T = Can(150, 380); y, x = T.grid(); cx = 75
    body = rect(T, 38, 150, 112, 380) | rect(T, 30, 356, 120, 380)
    shade_x(T, body, BRICK, 38, 112, 1.0, .15, 8)
    T.put(rect(T, 32, 150, 118, 158) | rect(T, 34, 240, 116, 246), ramp(SLATE, np.full((380, 150), .7)))
    for ty in range(260, 350, 30):
        for wx in (52, 88): T.put(arch_m(T, wx, ty, 9, 18), hexc(LIT if (wx + ty) % 60 else '2a2026'))
    head = rect(T, 30, 80, 120, 152); shade_x(T, head, BRICK, 30, 120, 1.0, .2, 9)
    d = np.hypot(x - cx, y - 116)
    T.put(d < 32, ramp(BRASS, np.clip(.75 - (x - cx + y - 116) / 90, 0, .999)))
    T.put(d < 27, hexc('fff0c8')); T.put((d < 27) & (d > 24), hexc('e8c26a'))
    for i in range(12):
        a = i / 12 * 2 * np.pi; T.put((np.abs(x - cx - np.cos(a) * 21) < 1.5) & (np.abs(y - 116 - np.sin(a) * 21) < 1.5), hexc('5a3c14'))
    def hand(a0, L, wd):
        ux, uy = math.cos(a0), math.sin(a0); t = (x - cx) * ux + (y - 116) * uy; n = np.abs(-(x - cx) * uy + (y - 116) * ux)
        T.put((t > -2) & (t < L) & (n < wd), hexc('2a1a0a'))
    hand(-math.pi / 2 + .5, 17, 1.5); hand(-math.pi / 2 - 2.0, 12, 2)
    T.put(d < 3, hexc('2a1a0a'))
    roof = poly(T, [(24, 82), (cx, 18), (126, 82)]); T.put(roof, ramp(SLATE, np.clip(.85 - (x - 24) / 110, 0, .999)))
    T.put(rect(T, cx - 1, 6, cx + 1, 20), hexc(BRASS[3])); beacon(T, cx, 0)
    for gx, gy, gr in ((50, 200, 11), (100, 188, 9)): gear(T, gx, gy, gr, 10, BRASS, 5, shade=.9)   # 벽에 박힌 톱니 (허공에 뜨지 않게)
    outline(T, T.a > .5, '1a1412'); NP.save(T.rgba(), os.path.join(DAY, 'clock_tower.png'))
    # 앞줄: 가스등 + 철 울타리 + 놋쇠 톱니 기둥 (천장 관 없이)
    t = Can(1080, 230); y, x = t.grid()
    fence = (((x % 9) < 2) & (y > 180)) | ((np.abs(y - 186) < 1.5) | (np.abs(y - 214) < 1.5)) & (y > 170)
    tip = ((x % 9) < 2) & (y > 176) & (y <= 180) & ((x % 9) == 0)
    t.put((fence | tip) & (y < 230), hexc(IRON[2]))
    for i, px in enumerate(range(40, 1080, 180)):
        post = rect(t, px, 150, px + 16, 230); t.put(post, ramp(BRICK, np.clip(.8 - (x - px) / 22, 0, .999)))
        cap = rect(t, px - 3, 144, px + 19, 152); t.put(cap, ramp(SLATE, np.clip(.9 - (y - 144) / 12, 0, .999))); outline(t, post | cap, BRICK[0])
        gear(t, px + 8, 128, 18 if i % 2 else 24, 11, BRASS if i % 3 else IRON, 5, rot=i * .7, shade=.95)
    for lx in range(130, 1080, 360):   # 가스등 (기둥 사이 가운데) (스스로 빛나요)
        t.put((np.abs(x - lx) < 2) & (y >= 100) & (y < 230), hexc(IRON[2]))
        t.put(rect(t, lx - 6, 92, lx + 7, 98), hexc(IRON[3]))
        gl = rect(t, lx - 4, 98, lx + 5, 110); t.put(gl, hexc('ffd27a')); t.put(gl & (y < 102), hexc('fff6d0'))
        t.put(rect(t, lx - 5, 110, lx + 6, 113), hexc(IRON[3]))
    NP.save(t.rgba(), os.path.join(bg, 'clock_trees.png'))
    # 땅: 둥근 돌 깔린 마을 길
    g = Can(720, 562, SLATE[1]); Y, X = g.grid()
    bricks(g, 0, 8, 720, 562, SLATE, 16, 9, 81, .85)
    g.put(Y < 8, ramp(SLATE, np.clip(.95 - Y / 10, 0, .999))); g.put((Y >= 8) & (Y < 10), hexc('141820'))
    g.c = g.c * (1 - np.clip((Y - 30) / 500, 0, 1)[..., None] * .6)
    NP.save(g.rgba(), os.path.join(bg, 'clock_ground.png'))
def src(bg, n):
    """예전 탑 안 그림 원본 (두 번 돌려도 덧칠되지 않게 bg_day/<이름>0.png 로 한 번 떠 둬요)"""
    k = os.path.join(DAY, n + '0.png')
    if not os.path.exists(k): shutil.copy(os.path.join(bg, n + '.png'), k)
    return NP.load(k)
def common(z):
    # 구름·안개는 1구역 낮 원본을 빌려요 (nightpix 가 곳마다 색을 입혀요). 낮 sky 는 안 써요.
    for n in ('cloud', 'mist', 'sky'): shutil.copy(os.path.join(DAY, f'grass_{n}.png'), os.path.join(DAY, f'{z}_{n}.png'))
if __name__ == '__main__':
    bg = sys.argv[1]; which = sys.argv[2:] or ['ruin', 'library', 'clock']
    for w in which: common(w); globals()[w](bg)
