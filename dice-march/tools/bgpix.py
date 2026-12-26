# 다이스 원정대 배경 도트 그림 (2026-12-26 "밤의 탑" 개편)
# 사용: python3 bgpix.py <assets/a/bg 폴더>
# 층: far(먼 산·탑 쪽 풍경) → mid(뒷줄 나무, 흐릿) → trees(앞줄, 크기·모양 제각각, 앞뒤로 겹침) → ground(땅 윗면) → deep(땅 속 층: 흙층·뿌리·돌)
# 모든 층은 도트 1칸 = 세상 2단위 (캐릭터와 같은 크기의 도트). 가로로 이어 붙여도 이음새가 안 보이게 양끝을 감아서 그려요.
import sys, math, random, os
from PIL import Image
OUT = sys.argv[1]
TW = 480          # 나무·산 층 가로 길이 (도트)
GW = 240          # 땅 층 가로 길이

def C(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

class Can:
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); s.px = s.im.load()
    def put(s, x, y, c, a=255, wrap=True):
        x = int(x); y = int(y)
        if wrap: x %= s.w
        if 0 <= x < s.w and 0 <= y < s.h:
            if a >= 255: s.px[x, y] = c + (255,)
            else:
                o = s.px[x, y]
                if o[3] == 0: s.px[x, y] = c + (a,)
                else: s.px[x, y] = mix(o[:3], c, a / 255) + (max(o[3], a),)
    def get(s, x, y):
        x = int(x) % s.w
        return s.px[x, y] if 0 <= y < s.h else (0, 0, 0, 0)

# ---------- 모양: 0/1 칸 지도로 만들고 테두리·빛을 입혀서 찍어요 ----------
TEX = random.Random(77)
def shape_paint(cv, cells, base, dark, lit, outline=None, rim_top=True):
    """도트 덩어리 칠하기: 위·왼쪽은 밝게, 아래·오른쪽은 어둡게, 안쪽은 작은 무늬(잎·돌 결)로"""
    S = set(cells)
    if not S: return
    ys = [y for _, y in S]; xs = [x for x, _ in S]
    y0, y1 = min(ys), max(ys); x0, x1 = min(xs), max(xs)
    sh = mix(dark, (0, 0, 0), .35)
    for (x, y) in S:
        up = (x, y - 1) not in S; lf = (x - 1, y) not in S; rt = (x + 1, y) not in S; dn = (x, y + 1) not in S
        if rt or dn: c = sh if dn else dark
        elif up and rim_top: c = lit
        elif lf: c = mix(base, lit, .45)
        else:
            ty = (y - y0) / max(1, y1 - y0); tx = (x - x0) / max(1, x1 - x0)
            k = ty * .75 + tx * .35 + (TEX.random() - .5) * .25
            c = mix(mix(base, lit, .35), dark, max(0, min(1, k - .15)))
            if ((x // 2 + y // 2 * 3) % 5 == 0) and TEX.random() < .55: c = mix(c, dark, .55)   # 잎 덩이 결
            if (x + y * 2) % 7 == 0 and ty < .5 and TEX.random() < .5: c = mix(c, lit, .5)
        cv.put(x, y, c)

def disc(cx, cy, rx, ry=None):
    ry = ry or rx; out = []
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x - cx) / max(.5, rx)) ** 2 + ((y - cy) / max(.5, ry)) ** 2 <= 1: out.append((x, y))
    return out

def tree_round(R, x, b, h, pal):
    cells = []
    tr = max(1, h // 14)
    for y in range(b - h // 3, b + 1):
        for xx in range(x - tr, x + tr + 1): cells.append((xx, y))
    trunk = set(cells); cells = []
    r = h * .36
    for k in range(R.randint(3, 5)):
        cells += disc(x + R.uniform(-r * .7, r * .7), b - h + r + R.uniform(0, r * .6), r * R.uniform(.55, .85))
    cells += disc(x, b - h + r, r * .8)
    return trunk, cells

def tree_pine(R, x, b, h, pal):
    trunk = set((xx, y) for y in range(b - 3, b + 1) for xx in (x, x + 1))
    cells = []; tiers = R.randint(3, 4)
    for t in range(tiers):
        top = b - h + int(t * h * .22); hh = int(h * .42); w = h * (.18 + t * .07)
        for i in range(hh):
            ww = int(w * (i / hh)) + 1
            for xx in range(x - ww, x + ww + 2): cells.append((xx, top + i))
    return trunk, cells

def tree_dead(R, x, b, h, pal):
    cells = []
    def br(x0, y0, ang, L, wdt):
        for i in range(int(L)):
            xx = x0 + math.cos(ang) * i; yy = y0 - math.sin(ang) * i
            for d in range(-wdt // 2, wdt - wdt // 2): cells.append((int(xx + d), int(yy)))
        if L > 4 and wdt >= 1:
            ex = x0 + math.cos(ang) * L; ey = y0 - math.sin(ang) * L
            for s in (-1, 1):
                if R.random() < .85: br(ex, ey, ang + s * R.uniform(.4, .8), L * R.uniform(.45, .65), max(1, wdt - 1))
    br(x, b, math.pi / 2 + R.uniform(-.12, .12), h * .55, max(2, h // 10))
    return set(), cells

def tree_twist(R, x, b, h, pal):     # 독안개숲: 굽은 나무 + 늘어진 잎덩이
    cells = []; cx = x
    for i in range(int(h * .6)):
        cx += math.sin(i * .25) * .5
        for d in range(-1, 2): cells.append((int(cx + d), b - i))
    trunk = set(cells); cells = []
    top = b - int(h * .6)
    for k in range(4):
        cells += disc(cx + R.uniform(-h * .25, h * .25), top - R.uniform(0, h * .2), h * R.uniform(.14, .22), h * R.uniform(.1, .15))
    return trunk, cells

def spire(R, x, b, h, pal):
    w = max(3, h // 5) + R.randint(0, 3); cells = []
    lean = R.uniform(-.15, .15)
    for i in range(h):
        hw = max(0, int(w * (1 - (i / h) ** 1.3)))
        cx = x + lean * i
        for xx in range(int(cx - hw), int(cx + hw) + 1): cells.append((xx, b - i))
    return set(), cells

def rock(R, x, b, h, pal):
    cells = disc(x, b - h * .45, h * R.uniform(.8, 1.3), h * .55)
    return set(), [(cx, cy) for (cx, cy) in cells if cy <= b]

def cactus(R, x, b, h, pal):
    cells = [(xx, y) for y in range(b - h, b + 1) for xx in range(x - 1, x + 2)]
    for s in (-1, 1):
        if R.random() < .8:
            ay = b - int(h * R.uniform(.35, .6)); al = R.randint(3, 5)
            cells += [(x + s * i, ay) for i in range(2, al)] + [(x + s * i, ay + 1) for i in range(2, al)]
            cells += [(x + s * al + d, y) for y in range(ay - int(h * .3), ay + 2) for d in (-1, 0)]
    return set(), cells

def mushroom(R, x, b, h, pal):
    stem = set((xx, y) for y in range(b - int(h * .6), b + 1) for xx in range(x - 1, x + 1))
    cap = [(cx, cy) for (cx, cy) in disc(x, b - h * .6, h * .45, h * .32) if cy <= b - h * .5]
    return stem, cap

def tomb(R, x, b, h, pal):
    w = max(3, h // 2); cells = []
    if R.random() < .5:
        cells = [(xx, y) for y in range(b - h + w // 2, b + 1) for xx in range(x - w // 2, x + w // 2 + 1)] + [c for c in disc(x, b - h + w // 2, w / 2) if c[1] <= b - h + w // 2]
    else:
        cells = [(xx, y) for y in range(b - h, b + 1) for xx in (x, x + 1)] + [(xx, y) for y in (b - h + 3, b - h + 4) for xx in range(x - 3, x + 5)]
    return set(), cells

def pillar(R, x, b, h, pal):     # 사막 유적 기둥 (부서진 윗부분)
    w = R.randint(3, 4); cells = []
    top = b - h
    for y in range(top, b + 1):
        for xx in range(x - w, x + w + 1):
            if y < top + 3 and R.random() < .35: continue
            cells.append((xx, y))
    cells += [(xx, b - h + 4) for xx in range(x - w - 1, x + w + 2)]
    return set(), cells

SH = dict(round=tree_round, pine=tree_pine, dead=tree_dead, twist=tree_twist, spire=spire, rock=rock, cactus=cactus, mushroom=mushroom, tomb=tomb, pillar=pillar)

def stamp(cv, R, kind, x, b, h, pal, layer):
    trunk, leaves = SH[kind](R, x, b, h, pal)
    tb, td, tl = pal["trunk"]
    if trunk: shape_paint(cv, trunk, tb, td, tl)
    lb, ld, ll = pal["leaf"] if kind not in ("rock", "tomb", "pillar", "spire") else pal["stone"]
    if kind == "dead": lb, ld, ll = pal["trunk"]
    if kind == "mushroom": lb, ld, ll = R.choice(pal["caps"])
    if kind == "cactus": lb, ld, ll = pal["leaf"]
    shape_paint(cv, leaves, lb, ld, ll)
    if kind == "spire" and pal.get("glow"):
        cx = x
        for i in range(2, int(h * .55)):
            if R.random() < .75: cv.put(cx, b - i, pal["glow"], 220)
            if R.random() < .2: cx += R.choice((-1, 1))
    if kind == "mushroom" and pal.get("spot"):
        for k in range(R.randint(1, 3)):
            cv.put(x + R.randint(-int(h * .3), int(h * .3)), b - int(h * .6) - R.randint(0, max(1, int(h * .2))), pal["spot"], 230)

def row(cv, R, kinds, b, hmin, hmax, gap, pal, layer):
    x = R.randint(0, gap)
    items = []
    while x < cv.w:
        k = R.choices([k for k, _ in kinds], [w for _, w in kinds])[0]
        h = R.randint(hmin, hmax)
        if k == "rock": h = max(4, h // 6)
        if k == "tomb": h = max(8, h // 3)
        if k == "mushroom": h = max(6, h // 2)
        if k == "cactus": h = max(8, int(h * .6))
        items.append((k, x, b + R.randint(-1, 1), h))
        x += R.randint(int(gap * .4), int(gap * 1.6))
    items.sort(key=lambda t: -t[3])   # 큰 것 먼저 → 작은 게 앞에 겹쳐 보이게
    for (k, x, bb, h) in items: stamp(cv, R, k, x, bb, h, pal, layer)

def ridge(cv, R, base, amp, col, rim, step, seed):
    r = random.Random(seed); pts = [r.random() for _ in range(cv.w // step + 1)]; pts[-1] = pts[0]
    for x in range(cv.w):
        i = x // step; t = (x % step) / step; t = t * t * (3 - 2 * t)
        v = pts[i] * (1 - t) + pts[(i + 1) % len(pts)] * t
        v += .25 * math.sin(x * 2 * math.pi / cv.w * 3 + seed)
        top = int(base - amp * v)
        for y in range(top, cv.h): cv.put(x, y, col)
        cv.put(x, top, rim)

# ---------- 지역별 색 ----------
Z = {
 "grass": dict(far=[("2c4a6a", "5a7fa0"), ("24405a", "4a6a88")], mid="1f3a3c", midrim="3f6a5a",
              trunk=(C("4a3326"), C("2e1f18"), C("6a4a36")), leaf=(C("2a5a40"), C("16362a"), C("6a9a78")),
              stone=(C("5a5e66"), C("3a3e46"), C("8a909a")),
              kinds=[("round", 5), ("pine", 3), ("rock", 1)], top=C("3e6e3e"), top2=C("6a9a5e"), soil=[C("4a3324"), C("3c2a1e"), C("2e2018"), C("221812")], flower=[C("e8d870"), C("d88aa0"), C("c0d8ff")]),
 "moss": dict(far=[("2a3a44", "4a6066"), ("22303a", "3e5258")], mid="1c2a2a", midrim="3e5a4e",
              trunk=(C("3a2e2c"), C("241c1c"), C("5a4840")), leaf=(C("2e4a3a"), C("1c3026"), C("4e7a58")),
              stone=(C("4a4a52"), C("30303a"), C("6e6e7a")),
              caps=[(C("7a4aa0"), C("4e2e6a"), C("b48ad8")), (C("4a9a6a"), C("2e6a48"), C("8ad8a0")), (C("a05a4a"), C("6a3a30"), C("d88a6a"))], spot=C("f0e8ff"),
              kinds=[("twist", 4), ("round", 2), ("mushroom", 3), ("rock", 1)], top=C("3e6a4a"), top2=C("6a9a6a"), soil=[C("3a3030"), C("2e2626"), C("241e20"), C("1a1618")], flower=[C("b48ad8"), C("8ad8a0")]),
 "sand": dict(far=[("8a5a5a", "c08a6a"), ("70484e", "a87060")], mid="6a4a3e", midrim="a8805a",
              trunk=(C("6a5a3a"), C("4a3e28"), C("8a7a50")), leaf=(C("5a8a4a"), C("3a6030"), C("8ab070")),
              stone=(C("a08060"), C("705840"), C("d0b088")),
              kinds=[("cactus", 3), ("rock", 3), ("pillar", 2), ("dead", 1)], top=C("b08a5a"), top2=C("d8b07a"), soil=[C("8a6a48"), C("74583c"), C("5e4632"), C("443226")], flower=[]),
 "snow": dict(far=[("3a4a70", "8aa0c8"), ("2e3e60", "6a80a8")], mid="24344a", midrim="8aa0c0",
              trunk=(C("3a3036"), C("241e22"), C("5a4a50")), leaf=(C("2a4a52"), C("1a3038"), C("e0ecf8")),
              stone=(C("7a8aa0"), C("4a5a70"), C("dce8f8")),
              kinds=[("pine", 6), ("rock", 2), ("dead", 1)], top=C("b8c8e0"), top2=C("eaf2ff"), soil=[C("5e7090"), C("4a5a78"), C("3a4662"), C("2a3248")], flower=[]),
 "lava": dict(far=[("4a1c22", "7a2e28"), ("381418", "5e2220")], mid="2a1214", midrim="a04a30",
              trunk=(C("2a1a1a"), C("1a1010"), C("4a2a24")), leaf=(C("3a1c1c"), C("241010"), C("c05a3a")),
              stone=(C("442222"), C("221010"), C("c8603a")), glow=C("ff9a4a"),
              kinds=[("spire", 6), ("rock", 3), ("dead", 1)], top=C("4a2420"), top2=C("ff8a40"), soil=[C("2e1618"), C("261214"), C("1e0e10"), C("160a0c")], flower=[]),
 "grave": dict(far=[("2e2a44", "5a5480"), ("26223a", "4a4468")], mid="1e1a2a", midrim="5a5070",
              trunk=(C("3a3238"), C("221c22"), C("5e5260")), leaf=(C("3a3a4a"), C("24242e"), C("6a6a80")),
              stone=(C("5e5a6e"), C("3a3646"), C("9a94b0")),
              kinds=[("dead", 4), ("tomb", 4), ("rock", 1)], top=C("3e3a4a"), top2=C("6a6478"), soil=[C("2e2830"), C("262028"), C("1e1a20"), C("161218")], flower=[C("a0a0c8")]),
}

def make(zn, P, seed):
    R = random.Random(seed)
    # far: 두 겹 산등성이 (안쪽은 더 흐리게)
    far = Can(TW, 90)
    (c1, r1), (c2, r2) = P["far"]
    ridge(far, R, 70, 34, C(c1), C(r1), 60, seed + 1)
    ridge(far, R, 84, 22, C(c2), C(r2), 34, seed + 2)
    if zn == "lava":          # 먼 화산: 작은 분화구 불빛 + 연기
        vx = 320
        for y in range(40, 90):
            hw = int(6 + (y - 40) * .9)
            for x in range(vx - hw, vx + hw): far.put(x, y, mix(C(c1), C("2a0e12"), .4))
        for x in range(vx - 6, vx + 6): far.put(x, 40, C("ff8a40")); far.put(x, 41, C("c05030"))
        for k in range(26):
            for (dx, dy) in disc(vx - k * 1.2, 36 - k * 1.3, 2 + k * .25, 1.5 + k * .18): far.put(dx, dy, C("5a2a30"), 70)
    far.im.save(os.path.join(OUT, zn + "_far.png"))
    # mid: 뒷줄 (실루엣 + 위쪽 테두리 빛 한 줄)
    mid = Can(TW, 90)
    mp = dict(P); m = C(P["mid"]); mr = C(P["midrim"])
    mp["trunk"] = (m, m, mix(m, mr, .5)); mp["leaf"] = (m, mix(m, (0, 0, 0), .2), mix(m, mr, .6)); mp["stone"] = mp["leaf"]
    mp["caps"] = [mp["leaf"]]; mp["glow"] = None; mp["spot"] = None
    row(mid, R, P["kinds"], 89, 26, 64, 22, mp, "mid")
    for y in range(mid.h):     # 땅 쪽은 안개로 살짝 묻히게
        for x in range(mid.w):
            p = mid.px[x, y]
            if p[3]: mid.px[x, y] = p[:3] + (int(p[3] * (.85 - .25 * max(0, (y - 70) / 20))),)
    mid.im.save(os.path.join(OUT, zn + "_mid.png"))
    # trees: 앞줄 (크기·종류 제각각, 큰 것 뒤 / 작은 것 앞)
    tr = Can(TW, 140)
    row(tr, R, P["kinds"], 137, 40, 118, 30, P, "front")
    # 덤불·풀 덩이: 나무 사이 아래쪽을 채워서 한 줄로 서 있는 느낌을 줄여요
    for i in range(16):
        x = R.randrange(TW); r = R.uniform(1.5, 3.5)
        lb, ld, ll = P["leaf"] if zn not in ("lava", "grave", "sand") else P["stone"]
        shape_paint(tr, [(a, b) for (a, b) in disc(x, 137 - r * .5, r * 1.4, r) if b <= 139], lb, ld, ll)
    tr.im.save(os.path.join(OUT, zn + "_trees.png"))
    # ground: 윗면 (풀/눈/돌 껍질 + 가장자리 들쭉날쭉)
    g = Can(GW, 24); top, top2 = P["top"], P["top2"]; soil = P["soil"]
    for x in range(GW):
        edge = 2 + int(1.5 * math.sin(x * .3) + R.random() * 1.5)
        for y in range(24):
            if y < edge: c = top2 if y == 0 else top
            else:
                c = soil[0] if y < 16 else soil[1]
                if R.random() < .08: c = mix(c, (0, 0, 0), .25)
            g.put(x, y, c)
        if R.random() < .35: g.put(x, edge, mix(top, soil[0], .5))
    for i in range(14):    # 박힌 돌
        x = R.randrange(GW); y = R.randint(8, 20); r = R.uniform(1, 2.4)
        sb, sd, sl = P["stone"]; shape_paint(g, disc(x, y, r * 1.3, r), sb, sd, sl)
    if zn == "lava":       # 가로로 퍼지는 용암 금 (세로 줄무늬 말고)
        for i in range(7):
            x = R.randrange(GW); y = R.randint(5, 18)
            for k in range(R.randint(10, 26)):
                g.put(x, y, C("ff8a40")); g.put(x, y - 1, C("c04a28"), 150)
                x += 1; y += R.choice((-1, 0, 0, 1)); y = max(4, min(22, y))
    g.im.save(os.path.join(OUT, zn + "_ground.png"))
    # blades: 땅 위 풀잎/작은 것들 (캐릭터 발 앞)
    bl = Can(GW, 8)
    for x in range(GW):
        if zn in ("grass", "moss") and R.random() < .45:
            h = R.randint(1, 5)
            for y in range(8 - h, 8): bl.put(x, y, top2 if y == 8 - h else top)
        elif zn == "snow" and R.random() < .1: bl.put(x, 7, C("ffffff"))
        elif zn == "lava" and R.random() < .05: bl.put(x, 7, C("ff9a4a"))
    for i in range(10 if P["flower"] else 0):
        x = R.randrange(GW); c = R.choice(P["flower"]); bl.put(x, 3, c); bl.put(x - 1, 4, c, 180); bl.put(x + 1, 4, c, 180)
    bl.im.save(os.path.join(OUT, zn + "_blades.png"))
    # deep: 땅 속 층 (물결치는 흙층 경계, 뿌리, 돌, 지역별 특이한 것)
    D = Can(GW, 300)
    bounds = [0, 70, 150, 230, 300]
    for x in range(GW):
        w1 = [int(b + 3 * math.sin(x * 2 * math.pi / GW * (2 + i) + i) + 1.5 * math.sin(x * .21 + i)) for i, b in enumerate(bounds)]
        for y in range(300):
            li = 0
            while li < 3 and y >= w1[li + 1]: li += 1
            c = soil[min(3, li)]
            n = R.random()
            if n < .07: c = mix(c, (0, 0, 0), .2)
            elif n > .97: c = mix(c, (255, 255, 255), .06)
            if y in w1[1:4]: c = mix(c, (0, 0, 0), .3)
            D.put(x, y, c)
    for i in range(46):
        x = R.randrange(GW); y = R.randint(4, 290); r = R.uniform(1, 3.5) * (1 - y / 600)
        sb, sd, sl = P["stone"]; k = .25 + .5 * y / 300
        shape_paint(D, disc(x, y, r * 1.3, r), mix(sb, soil[3], k), mix(sd, soil[3], k), mix(sl, soil[3], k))
    if zn in ("grass", "moss", "grave"):   # 뿌리
        for i in range(9):
            x = R.randrange(GW); y = 0
            for k in range(R.randint(14, 40)):
                D.put(x, y, mix(P["trunk"][1], soil[0], .3)); y += 1; x += R.choice((-1, 0, 0, 1))
                if R.random() < .12:
                    bx, by = x, y
                    for j in range(R.randint(3, 8)): bx += R.choice((-1, 1)); by += 1; D.put(bx, by, mix(P["trunk"][1], soil[0], .45))
    if zn == "grave":
        for i in range(5):
            x = R.randrange(GW); y = R.randint(60, 220); bc = C("b8b0c0")
            for d in range(-3, 4): D.put(x + d, y, bc)
            D.put(x - 4, y - 1, bc); D.put(x - 4, y + 1, bc); D.put(x + 4, y - 1, bc); D.put(x + 4, y + 1, bc)
    if zn == "lava":
        for i in range(6):
            x = R.randrange(GW); y = R.randint(70, 260); r = R.uniform(4, 9)
            shape_paint(D, disc(x, y, r * 1.6, r * .5), C("a03a1c"), C("6a2010"), C("ff9a4a"))
    if zn == "snow":
        for i in range(8):
            x = R.randrange(GW); y = R.randint(30, 200)
            for (a, b) in [(0, 0), (1, 0), (0, -1), (1, -1), (0, -2)]: D.put(x + a, y + b, C("bfe8ff"))
    if zn == "sand":
        for i in range(4):
            x = R.randrange(GW); y = R.randint(60, 240)
            for (a, b) in [(0, 0), (1, 0), (2, 0), (1, -1)]: D.put(x + a, y + b, C("e8d8b8"))
    if zn == "moss":
        for i in range(10):
            x = R.randrange(GW); y = R.randint(40, 260); D.put(x, y, C("8ad8a0")); D.put(x + 1, y, C("4a9a6a"), 160)
    D.im.save(os.path.join(OUT, zn + "_deep.png"))

for i, zn in enumerate(Z): make(zn, Z[zn], 100 + i * 17)

# 구름: 작은 덩이, 아래쪽이 밝게 (색은 코드에서 지역마다 곱해요)
for k in range(3):
    R = random.Random(900 + k); w = [34, 48, 26][k]
    cv = Can(w + 6, 16); S = set()
    for i in range(6):
        S |= set(disc(3 + R.uniform(w * .2, w * .8), 9 + R.uniform(-2, 1), R.uniform(w * .13, w * .22), R.uniform(3, 5)))
    S = {(x, y) for (x, y) in S if y <= 12 and 0 <= x < cv.w and 0 <= y < 16}
    for (x, y) in S:
        dn = (x, y + 1) not in S; up = (x, y - 1) not in S
        c = (236, 236, 240) if up else ((150, 150, 165) if dn else (200, 200, 212))
        cv.put(x, y, c, 255, wrap=False)
    cv.im.save(os.path.join(OUT, "cloud_%d.png" % k))

# 먼 탑 (이야기: 탑 꼭대기에서 황금 주사위를 되찾자) — 실루엣은 흰색, 코드에서 지역 색을 곱해요
tw = Can(24, 150, )
for y in range(26, 150):
    w = 4 + int((y - 26) / 124 * 3)
    for x in range(12 - w, 12 + w): tw.put(x, y, (255, 255, 255), 255, False)
for yy in (50, 82, 116):
    for x in range(12 - 8, 12 + 8): tw.put(x, yy, (255, 255, 255), 255, False); tw.put(x, yy + 1, (255, 255, 255), 255, False)
for y in range(10, 26):
    w = 1 + (y - 10) // 4
    for x in range(12 - w, 12 + w): tw.put(x, y, (255, 255, 255), 255, False)
tw.im.save(os.path.join(OUT, "tower.png"))
tl = Can(24, 150)   # 창문 불빛 (따로 더해서 그려요)
for (x, y) in [(11, 34), (12, 62), (11, 96), (12, 128)]:
    for d in range(2): tl.put(x + d % 2, y + d, (255, 200, 120), 255, False)
tl.put(12, 6, (255, 220, 120), 255, False); tl.put(12, 7, (255, 220, 120), 255, False)
tl.im.save(os.path.join(OUT, "tower_lit.png"))
print("ok")
