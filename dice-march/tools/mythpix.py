# 다이스 원정대 처음 이야기 "다이스 원정대 전설" 신화책 그림 (2027-01-01)
#   전투 화면과 같은 도트(영웅 1칸 = 그림 1칸)로 장면 그림판을 만들어요. 움직이는 것(주사위, 영웅, 몬스터, 빛, 조각)은
#   게임 코드(MainActivity.Splash)가 같은 칸 크기로 위에 그려요.
# 사용: python3 mythpix.py <assets/a>   → assets/a/story/p1..p9.png (240x270, p6 은 240x560 세로로 긴 탑), page.png, leather.png
#   배경 조각은 구역 배경(bg/<구역>_sky, far, trees, ground)과 towerpix 의 탑을 그대로 잘라 써요.
import sys, os, math
import numpy as np
from PIL import Image, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bghd import hx, ramp, pal, Can
from bgzone import poly, ball
import towerpix as TP
A = sys.argv[1]; BG = os.path.join(A, "bg"); O = os.path.join(A, "story"); os.makedirs(O, exist_ok=True)
W, H = 240, 270
def L(n): return Image.open(os.path.join(BG, n + ".png")).convert("RGBA")
def tint(im, k=1.0, col=None, a=0.0):
    """밝기 k 배, col 색을 a 만큼 섞기 (투명도는 그대로)"""
    arr = np.array(im).astype(float); arr[..., :3] *= k
    if col is not None: arr[..., :3] = arr[..., :3] * (1 - a) + hx(col) * a
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
def can2im(c): return Image.fromarray(np.dstack([np.clip(c.c, 0, 255), c.a * 255]).astype(np.uint8), "RGBA")
def plate(sky, sx=0, h=H):
    s = L(sky + "_sky"); im = Image.new("RGBA", (W, h), s.getpixel((2, 0)))
    y0 = max(0, s.height - h); im.alpha_composite(s.crop((sx, y0, sx + W, s.height)), (0, max(0, h - s.height))); return im
def strip(im, name, y, sx=0, k=1.0, col=None, a=0.0):
    """구역 배경 띠 한 줄: y = 띠 아래 끝"""
    l = L(name); l = l.crop((sx, 0, sx + W, l.height)); l = tint(l, k, col, a); im.alpha_composite(l, (0, y - l.height)) if y - l.height >= 0 else im.alpha_composite(l.crop((0, l.height - y, W, l.height)), (0, 0))
def ground(im, zone, y, k=1.0, col=None, a=0.0):
    g = L(zone + "_ground"); g = tint(g.crop((0, 0, W, im.height - y)), k, col, a); im.alpha_composite(g, (0, y))
def tower(fn, k, beacon=False, pals=None):
    t = TP.T(k); b = t.beacon
    if not beacon: t.beacon = lambda *a, **kw: None
    fn(t); t.beacon = b; return can2im(t.c)
def put(im, sp, cx, bottom): im.alpha_composite(sp, (int(cx - sp.width / 2), int(bottom - sp.height)))
def outlined(c, col="0c0810"): c.outline(hx(col), 1.0); return can2im(c)
# ---------- 집: 회벽, 나무 뼈대, 비늘 지붕, 굴뚝, 불 켜진 창 ----------
WALL = ramp("3a3040 5a4a58 86707a b09a96 d8c4b4"); TIM = ramp("1a120e 2e2018 4a3424 6a4c30"); RF = [ramp("2a0e12 4a1a1c 74302a a04a38 c8704e"), ramp("14182a 223050 34487a 4e68a0 7a94c4"), ramp("1a1a0e 34300e 5a5018 8a7a2a b8a444")]
WIN = ramp("a8501e e08a30 ffc65a fff0b0")
def house(w, h, roof=0, lit=True, fire=False, rs=None):
    rs = rs or np.random.RandomState(w * 7 + h); rh = int(w * .55); c = Can(w + 8, h + rh + 10); x0 = 4; y0 = rh + 8; R = RF[roof]
    for y in range(y0, y0 + h):       # 벽: 왼쪽이 밝아요 (달빛)
        xs = np.arange(x0, x0 + w); u = (xs - x0) / w; c.put(xs, np.full(w, y), pal(WALL if not fire else tint_r(WALL), 3.2 - u * 1.8 - ((y - y0) < 2) * 1.2 + (rs.rand(w) < .06) * -.5))
    for X in (x0, x0 + w - 1, x0 + w // 2): c.put(np.full(h, X), np.arange(y0, y0 + h), pal(TIM, np.full(h, 2.0)))
    c.put(np.arange(x0, x0 + w), np.full(w, y0 + h // 2), pal(TIM, np.full(w, 1.6)))
    cx = x0 + w / 2
    poly(c, [(x0 - 3, y0 + 1), (cx, y0 - rh), (x0 + w + 3, y0 + 1)], R, lambda xx, yy: 3.0 - (xx > cx) * 1.3 - ((yy.astype(int) % 3) == 0) * .8 + ((xx.astype(int) + yy.astype(int) // 3 * 2) % 5 == 0) * .4)
    chx = int(cx + w * .22); c.put(np.repeat(np.arange(chx, chx + 4), 7), np.tile(np.arange(y0 - rh + 4, y0 - rh + 11), 4), pal(TIM if not fire else RF[0], np.tile(np.array([2.6, 2.2, 1.8, 1.2]).repeat(1), 7)))
    wc = [(x0 + 3, y0 + 3), (x0 + w - 9, y0 + 3)]
    for (wx, wy) in wc:
        yy, xx = np.mgrid[0:5, 0:5]; col = pal(WIN, 3.0 - yy.ravel() * .5) if (lit or fire) else np.array([[20, 16, 24]] * 25, float)
        c.put(xx.ravel() + wx, yy.ravel() + wy, col); c.put(np.full(5, wx + 2), np.arange(wy, wy + 5), pal(TIM, np.full(5, 1.0)))
    dx = int(cx) - 2; yy, xx = np.mgrid[0:8, 0:5]; c.put(xx.ravel() + dx, yy.ravel() + y0 + h - 8, pal(TIM, 2.4 - xx.ravel() * .3))
    return outlined(c)
def tint_r(R): return R * .6 + hx("401010") * .4
def wheat(im, y0, y1, rs, gold=True):
    """밭: 금빛 이삭 줄"""
    c = Can(W, im.height); R = ramp("3a2a10 6a5018 a88428 d8b440 f4dc7a") if gold else ramp("1a1a10 2a2a16 3a3a1e 4e4a26")
    for y in range(y0, y1, 3):
        for x in range(0, W, 2):
            hh = 2 + rs.randint(3); c.put(np.full(hh, x), np.arange(y - hh, y), pal(R, np.full(hh, 1.5 + (y - y0) / (y1 - y0) * 2 + rs.rand() * .8)))
    im.alpha_composite(can2im(c))
def shardpit(im, pts, R=ramp("6a3a10 c08a28 ffd86a fff4c0")):
    """땅에 박힌 빛나는 조각 (도트 마름모 + 금 간 틈)"""
    c = Can(W, im.height)
    for (x, y, s) in pts:
        yy, xx = np.mgrid[-s:s + 1, -s:s + 1]; e = np.abs(xx) + np.abs(yy) <= s; c.put(xx[e] + x, yy[e] + y, pal(R, 3.2 - (xx[e] + yy[e]) * .4))
        for d in (-1, 1):
            X, Y = x, y + s
            for k in range(10 + s * 3): X += d * (1 if k % 3 else 0); Y += (k % 2); c.put(np.array([X]), np.array([Y]), R[1] * .7)
    im.alpha_composite(can2im(c))
def dark(im, k): return tint(im, k)
# ================= 장면 =================
def p1():   # 여섯 별이 떨어져 황금 주사위가 되다: 아무것도 없던 밤, 빈 언덕
    im = plate("spire"); strip(im, "snow_far", 232, 0, .35, "1a1440", .5); strip(im, "grave_far", 250, 300, .3, "120c24", .6)
    ground(im, "sand", 246, .22, "0e0a18", .6); return im
def p2():   # 하늘에 닿는 탑, 꼭대기에 주사위
    im = plate("grass", 250); strip(im, "grass_far", 236, 0, .9); put(im, tower(TP.spire, 1.0), W / 2, 246)
    strip(im, "grass_trees", 250, 380, 1.0); ground(im, "grass", 244); return im
def p3():   # 주사위가 구를 때마다 풍년: 마을, 금빛 밭
    im = plate("grass", 60); strip(im, "grass_far", 200, 200, .95); put(im, tower(TP.spire, .42), 196, 196)
    rs = np.random.RandomState(3); wheat(im, 204, 232, rs)
    ground(im, "grass", 228)
    for (x, w, h, r, b) in ((34, 30, 20, 0, 238), (88, 36, 24, 2, 244), (148, 30, 20, 1, 236), (204, 32, 22, 0, 246)): put(im, house(w, h, r), x, b)
    strip(im, "grass_blades", 270, 0); return im
def p4():   # 그림자가 깨어나 주사위를 깨뜨리다: 붉게 물든 하늘, 검게 물든 탑
    im = plate("shadow"); strip(im, "shadow_far", 236, 40, .8); t = tower(TP.spire, 1.0); t = tint(t, .42, "2a0612", .55); put(im, t, W / 2, 246)
    strip(im, "shadow_trees", 256, 100, .8); ground(im, "shadow", 246, .8); return im
def p5():   # 조각이 떨어진 곳마다 몬스터가 눈을 뜨다
    im = plate("grave", 160); strip(im, "grave_far", 214, 0, .8); strip(im, "grave_trees", 230, 200, .75)
    ground(im, "grave", 222, .85); shardpit(im, [(30, 234, 3), (96, 246, 4), (170, 238, 3), (214, 252, 2)]); return im
def p6():   # 조각을 품은 몬스터들이 탑을 오르고, 탑은 끝없이 자라나다 (세로로 긴 그림: 아래에서 위로 올려다봐요)
    HH = 560; im = Image.new("RGBA", (W, HH)); d = np.zeros((HH, W, 4))
    cols = [hx("04030a"), hx("120818"), hx("2a0e22"), hx("5a1a22"), hx("8a2e22")]
    for y in range(HH):      # 위는 별 없는 검은 하늘, 아래로 갈수록 붉은 불빛 (계단 띠)
        t = (y // 14 * 14) / HH * (len(cols) - 1); i = min(int(t), len(cols) - 2); f = t - i; d[y, :, :3] = cols[i] * (1 - f) + cols[i + 1] * f; d[y, :, 3] = 255
    im = Image.fromarray(d.astype(np.uint8), "RGBA"); rs = np.random.RandomState(8)
    for i in range(70): x, y = rs.randint(W), rs.randint(HH // 2); im.putpixel((x, y), (230, 220, 255, 255) if i % 6 else (255, 215, 106, 255))
    cl = tint(L("shadow_cloud"), .7); im.alpha_composite(cl.crop((0, 0, W, 180)), (0, 40))
    # 끝없는 탑: 같은 층을 위로 계속 쌓고, 맨 위는 구름 속으로 사라져요
    S = ramp("100810 1c0e1a 2a1626 3e2236 58304a 784462 a06480"); RD = ramp("5a0a14 a81a24 f0403a ff9a7a")
    t = TP.T(1.0, 176, 1000); base = 1000
    for i in range(12):
        y1 = base - i * 80; y0 = y1 - 74; r = 30 - i * .9
        t.cyl(y0, y1, r - 2, r, S, 0, "obsidian"); t.ring(y0 - 6, r + 1, S, teeth=True)
        t.win([(-10, y0 + 30, 2, 6), (10, y0 + 30, 2, 6), (0, y0 + 50, 2, 5)], RD, "0a0204")
    t.fog("120818", .0); tw = can2im(t.c)
    put(im, tw, W / 2, HH - 20)
    cl2 = tint(L("shadow_cloud"), .5, "0c0612", .4); im.alpha_composite(cl2.crop((300, 0, 300 + W, 200)), (0, 0))
    g = tint(L("shadow_ground"), .7); im.alpha_composite(g.crop((0, 0, W, 40)), (0, HH - 40)); strip(im, "shadow_trees", HH - 18, 300, .6); return im
def p7():   # 모두 잠든 밤, 마지막 작은 주사위
    im = plate("grass", 300); im = tint(im, .45, "05060e", .3); strip(im, "grass_far", 226, 100, .35, "060812", .4); strip(im, "grass_trees", 240, 700, .3, "04060c", .5)
    ground(im, "grass", 234, .45, "060810", .3); return im
def p8():   # 같은 빛이 모이면: 탑 꼭대기 하늘, 빛줄기
    im = plate("spire", 100); strip(im, "spire_far", 270, 0, .7); return im
def p9():   # 원정대의 출발: 노을 진 들판 저 멀리 탑
    im = plate("sand", 0); put(im, tower(TP.spire, .5, True), 186, 196)
    strip(im, "grass_far", 214, 500, .7, "5a2a40", .4); strip(im, "grass_trees", 232, 0, .6, "3a1a30", .45); ground(im, "grass", 226, .7, "4a2030", .35); return im
# ---------- 책: 양피지 쪽, 가죽 바탕 ----------
def page(w=262, h=600):
    rs = np.random.RandomState(5); y, x = np.mgrid[0:h, 0:w]; P = ramp("5a3a1e 8a6438 b89464 d8bc8a ecd8aa f6e8c4")
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)).astype(float)
    n = rs.rand(h // 6 + 2, w // 6 + 2); nn = n[y // 6, x // 6] * .6 + rs.rand(h, w) * .4
    l = 4.6 - np.clip(6 - e, 0, 6) * .35 - (nn > .82) * .9 - (rs.rand(h, w) < .015) * 1.4 - np.clip(3 - e, 0, 3) * .5
    for (sx, sy, sr) in ((40, 90, 26), (210, 430, 34), (70, 520, 18), (190, 160, 14)): l -= np.clip(1 - np.hypot(x - sx, y - sy) / sr, 0, 1) * .8   # 얼룩
    c = pal(P, l); a = np.ones((h, w)) * 255
    for (cx, cy) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): a[np.hypot(x - cx, y - cy) < 2.5] = 0
    Image.fromarray(np.dstack([c, a]).astype(np.uint8), "RGBA").save(os.path.join(O, "page.png"))
def leather(w=270, h=600):
    rs = np.random.RandomState(6); y, x = np.mgrid[0:h, 0:w]; P = ramp("120806 24120c 361c12 4a2818 603622")
    n = rs.rand(h // 4 + 2, w // 4 + 2); l = 2.0 + (n[y // 4, x // 4] - .5) * 1.2 + (rs.rand(h, w) - .5) * .6
    Image.fromarray(np.dstack([pal(P, l), np.full((h, w), 255)]).astype(np.uint8), "RGBA").save(os.path.join(O, "leather.png"))
def smalldie(n=16):
    """탑 꼭대기에 놓일 작은 황금 별 주사위 (그림과 같은 칸 크기)"""
    STAR = ["....#....", "....#....", "...###...", "#########", ".#######.", "..#####..", "..##.##..", ".##...##.", ".#.....#."]   # dicepix.py 와 같은 별
    im = Image.new("RGBA", (n, n)); ink = (20, 14, 22, 255); G = ["fff0a0", "f0c44a", "c8962e", "8a6420"]; g = lambda k: tuple(int(G[k][i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    for y in range(n):
        for x in range(n):
            e = x in (0, n - 1) or y in (0, n - 1)
            if (x in (0, n - 1)) and (y in (0, n - 1)): continue
            im.putpixel((x, y), ink if e else (g(2) if (y >= n - 3 or x >= n - 3) else (g(0) if (y == 1 or x == 1) else g(1))))
    o = (n - 9) // 2
    for j, row in enumerate(STAR):
        for i, ch in enumerate(row):
            if ch == "#": im.putpixel((o + i, o + j), (255, 252, 240, 255) if j < 5 else (255, 236, 190, 255))
    im.save(os.path.join(O, "die_s.png"))
if __name__ == "__main__":
    smalldie()
    for i, f in enumerate([p1, p2, p3, p4, p5, p6, p7, p8, p9], 1): im = f(); im.save(os.path.join(O, "p%d.png" % i)); print("p%d" % i, im.size)
    page(); leather()
