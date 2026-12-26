# 다이스 원정대 "밤의 탑" UI 도트 그림: 전투 진행 칸(u/steps), 메뉴판(res/drawable-nodpi pix_*), 주사위(a/d)
# 사용: python3 uipix.py <app/src/main 폴더>
import sys, os, math, random
from PIL import Image, ImageDraw
M = sys.argv[1]
def C(s, a=255): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)
GOLD = C("c9a85e"); GOLD_L = C("f1e2b8"); GOLD_D = C("7a6436"); SLATE = C("232a36"); SLATE_L = C("3a4252"); INK = C("0b0e13")

# ---------- 전투 진행 칸: 9장 (보통/정예/보스 × 빈칸/지남/지금) 20x16 ----------
st = Image.new("RGBA", (180, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
for ty in range(3):
    for s in range(3):
        ox = (ty * 3 + s) * 20
        body = [SLATE, GOLD, GOLD_L][s]; edge = [SLATE_L, GOLD_D, GOLD][s]
        if ty == 0:
            d.rectangle([ox + 4, 10, ox + 15, 13], fill=INK); d.rectangle([ox + 5, 11, ox + 14, 12], fill=body)
            if s: d.line([ox + 5, 11, ox + 14, 11], fill=GOLD_L if s == 1 else (255, 255, 255, 255))
        elif ty == 1:   # 정예: 마름모 끝 막대
            pts = [(ox + 2, 11), (ox + 5, 8), (ox + 14, 8), (ox + 17, 11), (ox + 14, 14), (ox + 5, 14)]
            d.polygon(pts, fill=INK); d.polygon([(ox + 4, 11), (ox + 6, 9), (ox + 13, 9), (ox + 15, 11), (ox + 13, 13), (ox + 6, 13)], fill=body if s else C("2e2a3e"))
            d.line([ox + 6, 9, ox + 13, 9], fill=edge if s else C("4a4460"))
        else:           # 보스: 작은 방패 문장
            red = [C("4a1c1c"), C("a0784a"), C("c0503a")][s]
            d.polygon([(ox + 3, 2), (ox + 16, 2), (ox + 16, 9), (ox + 9.5, 15), (ox + 3, 9)], fill=INK)
            d.polygon([(ox + 4, 3), (ox + 15, 3), (ox + 15, 9), (ox + 9.5, 14), (ox + 4, 9)], fill=red)
            d.line([ox + 4, 3, ox + 15, 3], fill=GOLD if s else C("6a3030"))
            eye = GOLD_L if s == 2 else C("1a0c0c")
            d.rectangle([ox + 6, 6, ox + 7, 7], fill=eye); d.rectangle([ox + 12, 6, ox + 13, 7], fill=eye)
            d.line([ox + 3, 2, ox + 2, 0], fill=INK); d.line([ox + 16, 2, ox + 17, 0], fill=INK)
st.save(os.path.join(M, "assets/a/u/steps.png"))

# ---------- 메뉴판: 어두운 판 + 금색 가는 선 ----------
R = random.Random(4)
wood = Image.new("RGBA", (256, 160), C("141920")); px = wood.load()
for y in range(160):
    for x in range(256):
        n = R.random()
        if n < .06: px[x, y] = C("10141a")
        elif n > .985: px[x, y] = C("1a2029")
for y in (39, 79, 119, 159):
    for x in range(256): px[x, y] = C("181d25")
wood.save(os.path.join(M, "res/drawable-nodpi/pix_wood.png"))

def nine(w, h, sx, sy, pad, draw):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); body = Image.new("RGBA", (w - 2, h - 2), (0, 0, 0, 0))
    draw(ImageDraw.Draw(body), w - 2, h - 2); im.paste(body, (1, 1))
    k = (0, 0, 0, 255); d = ImageDraw.Draw(im)
    d.line([sx[0], 0, sx[1], 0], fill=k); d.line([0, sy[0], 0, sy[1]], fill=k)
    d.line([pad[0], h - 1, pad[1], h - 1], fill=k); d.line([w - 1, pad[2], w - 1, pad[3]], fill=k)
    return im
# 큰 틀 (130): 바깥 어두운 띠 + 금색 선 2줄 + 모서리 작은 마름모. 안쪽은 비워요 (판 무늬가 보이게)
def frame(d, w, h):
    d.rectangle([0, 0, w - 1, h - 1], outline=C("06080b"), width=2)
    d.rectangle([2, 2, w - 3, h - 3], outline=C("0f1319"), width=20)
    d.rectangle([8, 8, w - 9, h - 9], outline=GOLD_D, width=1)
    d.rectangle([22, 22, w - 23, h - 23], outline=GOLD, width=2)
    d.rectangle([24, 24, w - 25, h - 25], outline=C("0a0d12"), width=2)
    for (cx, cy) in [(15, 15), (w - 16, 15), (15, h - 16), (w - 16, h - 16)]:
        d.polygon([(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)], fill=GOLD, outline=GOLD_D)
nine(130, 130, (37, 92), (37, 92), (29, 100, 29, 100), frame).save(os.path.join(M, "res/drawable-nodpi/pix_stone.9.png"))
def slot(d, w, h):
    d.rounded_rectangle([0, 0, w - 1, h - 1], 6, fill=C("0c1015"), outline=C("2a3240"), width=2)
    d.line([4, 3, w - 5, 3], fill=C("06080b"), width=2)
nine(58, 58, (17, 40), (17, 40), (13, 44, 13, 44), slot).save(os.path.join(M, "res/drawable-nodpi/pix_slot.9.png"))
def card(d, w, h):
    d.rounded_rectangle([0, 0, w - 1, h - 1], 6, fill=C("171d26"), outline=C("2c3442"), width=2)
    d.line([6, 3, w - 7, 3], fill=C("222a36"), width=1)
nine(58, 58, (17, 40), (17, 40), (13, 44, 13, 44), card).save(os.path.join(M, "res/drawable-nodpi/pix_card.9.png"))
def cardg(d, w, h):
    d.rounded_rectangle([0, 0, w - 1, h - 1], 6, fill=C("1c1e22"), outline=GOLD, width=2)
    d.rounded_rectangle([3, 3, w - 4, h - 4], 4, outline=C("4a3e26"), width=1)
nine(58, 58, (17, 40), (17, 40), (13, 44, 13, 44), cardg).save(os.path.join(M, "res/drawable-nodpi/pix_card_gold.9.png"))
# 버튼 (흰색, 코드에서 색을 곱해요): 납작하게, 가는 테두리 + 위 밝은 줄 + 얇은 아래 턱
def btn(d, w, h):
    d.rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=C("6e6e6e"))
    d.rounded_rectangle([1, 1, w - 2, h - 4], 6, fill=C("e6e6e6"))
    d.rounded_rectangle([2, 2, w - 3, h - 5], 5, fill=C("d2d2d2"))
    d.line([6, 2, w - 7, 2], fill=C("ffffff"), width=1)
nine(50, 50, (13, 36), (13, 36), (9, 36, 9, 36), btn).save(os.path.join(M, "res/drawable-nodpi/pix_btn.9.png"))
print("ok")

# ---------- 주사위: 어두운 돌 주사위 + 금빛 눈, 색은 테두리로만 (176 입체 / 120 납작) ----------
from PIL import ImageFont, ImageFilter
FONT = os.path.join(M, "assets/body.ttf")
COL = {"red": "c25a44", "yellow": "c9a84a", "blue": "4f86a8", "purple": "8068b0", "green": "5e9a70", "gold": "c9a85e", "xp": "4fa898", "empty": "5a6070"}
PIPS = {1: [(.5, .5)], 2: [(.27, .27), (.73, .73)], 3: [(.25, .25), (.5, .5), (.75, .75)], 4: [(.27, .27), (.73, .27), (.27, .73), (.73, .73)],
        5: [(.25, .25), (.75, .25), (.5, .5), (.25, .75), (.75, .75)], 6: [(.27, .22), (.73, .22), (.27, .5), (.73, .5), (.27, .78), (.73, .78)]}
def mixc(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)
def face(d, x0, y0, s, col, mark, K):
    c = C(COL[col])
    d.rounded_rectangle([x0, y0, x0 + s, y0 + s], 12 * K, fill=mixc(c, (8, 10, 14), .38))
    d.rounded_rectangle([x0 + 4 * K, y0 + 4 * K, x0 + s - 4 * K, y0 + s - 4 * K], 9 * K, fill=C("1b2028"))
    d.rounded_rectangle([x0 + 6 * K, y0 + 6 * K, x0 + s - 6 * K, y0 + s - 6 * K], 8 * K, fill=C("20262f"))
    d.line([x0 + 14 * K, y0 + 7 * K, x0 + s - 14 * K, y0 + 7 * K], fill=C("323a46"), width=2 * K)
    if isinstance(mark, int):
        r = s * .085
        for (px_, py_) in PIPS[mark]:
            cx = x0 + s * px_; cy = y0 + s * py_
            d.ellipse([cx - r - 2 * K, cy - r - 2 * K, cx + r + 2 * K, cy + r + 2 * K], fill=C("0e1116"))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C("e6cf96"))
            d.ellipse([cx - r * .5, cy - r * .6, cx + r * .1, cy - r * .05], fill=C("fbf0d0"))
    elif mark == "star":
        cx = x0 + s / 2; cy = y0 + s / 2 + 2 * K; R1 = s * .3; R2 = R1 * .45
        pts = [(cx + (R1 if i % 2 == 0 else R2) * math.sin(i * math.pi / 5), cy - (R1 if i % 2 == 0 else R2) * math.cos(i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=C("e6cf96"), outline=C("7a6436"))
    else:
        f = ImageFont.truetype(FONT, int(s * (.34 if mark == "EXP" else .5)))
        d.text((x0 + s / 2, y0 + s / 2), mark, font=f, anchor="mm", fill=C("7fd0c0") if mark == "EXP" else C("8a90a0"))
def die3d(col, mark):
    K = 4; S = 176 * K; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = C(COL[col]); x0, y0, s, dx, dy = 32 * K, 50 * K, 88 * K, 26 * K, 24 * K
    d.ellipse([18 * K, 140 * K, 150 * K, 162 * K], fill=(0, 0, 0, 90))
    d.polygon([(x0 + 8 * K, y0), (x0 + dx + 6 * K, y0 - dy), (x0 + s + dx, y0 - dy), (x0 + s, y0)], fill=mixc(c, (30, 34, 42), .7))
    d.line([(x0 + dx + 6 * K, y0 - dy), (x0 + s + dx, y0 - dy)], fill=mixc(c, (255, 255, 255), .1), width=2 * K)
    d.polygon([(x0 + s, y0 + 6 * K), (x0 + s + dx, y0 - dy + 4 * K), (x0 + s + dx, y0 + s - dy - 6 * K), (x0 + s, y0 + s - 4 * K)], fill=mixc(c, (8, 10, 14), .78))
    face(d, x0, y0, s, col, mark, K)
    return im.resize((176, 176), Image.LANCZOS)
def flat(col, mark):
    K = 4; im = Image.new("RGBA", (120 * K, 120 * K), (0, 0, 0, 0)); face(ImageDraw.Draw(im), 0, 0, 120 * K - 1, col, mark, K)
    return im.resize((120, 120), Image.LANCZOS)
DD = os.path.join(M, "assets/a/d")
for col in ("red", "yellow", "blue", "purple", "green"):
    for n in range(1, 7): die3d(col, n).save(os.path.join(DD, "%s_%d.png" % (col, n)))
    flat(col, "").save(os.path.join(DD, "flat_%s.png" % col))
flat("gold", "star").save(os.path.join(DD, "flat_gold.png")); flat("xp", "XP").save(os.path.join(DD, "flat_xp.png")); flat("empty", "?").save(os.path.join(DD, "flat_empty.png"))
die3d("gold", "star").save(os.path.join(DD, "gold.png")); die3d("xp", "EXP").save(os.path.join(DD, "xp.png")); die3d("empty", "?").save(os.path.join(DD, "empty.png"))
print("dice ok")

# ---------- 메뉴 아이콘: 가는 선 그림 (금빛). 0 강화 1 영웅 2 장비 3 상점 4 주사위 5 패시브 ----------
def icon(n):
    K = 8; S = 48 * K; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = C("e0c483"); w = int(3.2 * K)
    def L(*p): d.line([(x * K, y * K) for x, y in p], fill=col, width=w, joint="curve")
    def dotc(x, y, r): d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=col)
    if n == 0:   # 강화: 위 화살표 두 겹
        L((14, 26), (24, 16), (34, 26)); L((14, 36), (24, 26), (34, 36))
    elif n == 4: # 주사위
        d.rounded_rectangle([10 * K, 10 * K, 38 * K, 38 * K], 6 * K, outline=col, width=w)
        dotc(18, 18, 2.6); dotc(24, 24, 2.6); dotc(30, 30, 2.6)
    elif n == 1: # 영웅: 투구
        d.arc([12 * K, 10 * K, 36 * K, 34 * K], 180, 360, fill=col, width=w); L((12, 22), (12, 36), (36, 36), (36, 22)); L((24, 22), (24, 36)); L((18, 28), (30, 28))
    elif n == 3: # 상점: 주머니
        d.ellipse([11 * K, 18 * K, 37 * K, 40 * K], outline=col, width=w); L((18, 18), (16, 10), (32, 10), (30, 18)); L((19, 18), (29, 18))
    elif n == 2: # 장비: 방패
        L((24, 8), (37, 13), (36, 26), (24, 40), (12, 26), (11, 13), (24, 8)); L((24, 15), (24, 32))
    elif n == 5: # 패시브: 별
        cx, cy, R1, R2 = 24, 25, 15, 6.5
        pts = [(cx + (R1 if i % 2 == 0 else R2) * math.sin(i * math.pi / 5), cy - (R1 if i % 2 == 0 else R2) * math.cos(i * math.pi / 5)) for i in range(11)]
        L(*pts)
    return im.resize((48, 48), Image.LANCZOS)
for n in range(6): icon(n).save(os.path.join(M, "assets/a/u/tab_%d.png" % n))
print("icons ok")
