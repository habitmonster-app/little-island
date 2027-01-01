# 다이스 원정대 주사위 도트 그림 (2027-01-01): 영웅·몬스터와 같은 굵은 도트(4배), 몸통에 색을 칠하고 검은 테두리
# 사용: python3 dicepix.py <app/src/main 폴더>   → assets/a/d 의 입체 176px(44칸 x4) · 납작 120px(30칸 x4) 파일을 덮어써요
import sys, os
from PIL import Image, ImageDraw
M = sys.argv[1]; DD = os.path.join(M, "assets/a/d")
def C(s, a=255): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)
INK = C("140e16")
# 색: (밝은 윗면, 앞면, 앞면 아래 그늘, 옆면, 눈 색, 눈 그늘)
PAL = {
    "red":    ("f08a68", "d2543e", "a83a2e", "7a2626", "fff4e0", "e8c8a8"),
    "yellow": ("ffe07a", "e8b43c", "c08a28", "8a5e1e", "4a2a10", "2a160a"),
    "blue":   ("8ac4f0", "4a8ad0", "3668a8", "24467a", "fff4e0", "c8d8e8"),
    "purple": ("c0a0f0", "8a62d0", "6a48a8", "48307a", "fff4e0", "d8c8e8"),
    "green":  ("a8e08a", "5cb060", "40884a", "2a5e34", "fff4e0", "c8e0c0"),
    "gold":   ("fff0a0", "f0c44a", "c8962e", "8a6420", "fffcf0", "c8962e"),
    "xp":     ("8ae8d8", "3cb4a0", "2c8a7c", "1e5e56", "f4fff8", "a8d8d0"),
    "empty":  ("8a90a0", "5a6070", "464c5a", "30343e", "c8ccd8", "8a90a0"),
}
PIPS = {1: [(1, 1)], 2: [(0, 0), (2, 2)], 3: [(0, 0), (1, 1), (2, 2)], 4: [(0, 0), (2, 0), (0, 2), (2, 2)],
        5: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)], 6: [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2)]}
STAR = ["....#....", "....#....", "...###...", "#########", ".#######.", "..#####..", "..##.##..", ".##...##.", ".#.....#."]
FONT = {"E": ["###", "#..", "##.", "#..", "###"], "X": ["#.#", "#.#", ".#.", "#.#", "#.#"], "P": ["##.", "#.#", "##.", "#..", "#.."], "?": ["###", "..#", ".##", "...", ".#."]}
def px(d, x, y, c): d.point((x, y), fill=c)
def face(d, x0, y0, s, col, mark):
    hi, base, lo, side, pip, pipsh = [C(v) for v in PAL[col]]
    d.rectangle([x0, y0, x0 + s - 1, y0 + s - 1], fill=INK)
    d.rectangle([x0 + 1, y0 + 1, x0 + s - 2, y0 + s - 2], fill=base)
    d.rectangle([x0 + 1, y0 + s - 3, x0 + s - 2, y0 + s - 2], fill=lo)          # 아래 그늘
    d.rectangle([x0 + s - 3, y0 + 1, x0 + s - 2, y0 + s - 2], fill=lo)          # 오른쪽 그늘
    d.line([x0 + 2, y0 + 1, x0 + s - 4, y0 + 1], fill=hi); d.line([x0 + 1, y0 + 2, x0 + 1, y0 + s - 4], fill=hi)
    for (cx, cy) in [(x0, y0), (x0 + s - 1, y0), (x0, y0 + s - 1), (x0 + s - 1, y0 + s - 1)]: d.point((cx, cy), fill=(0, 0, 0, 0))
    inner = s - 4; ps = max(3, s // 7)
    if isinstance(mark, int):
        st = (inner - ps * 3) // 4
        for (gx, gy) in PIPS[mark]:
            X = x0 + 2 + st + gx * (ps + st); Y = y0 + 2 + st + gy * (ps + st)
            if mark == 1: X -= 1; Y -= 1; d.rectangle([X, Y, X + ps + 1, Y + ps + 1], fill=pip); d.line([X + 1, Y + ps + 1, X + ps + 1, Y + ps + 1], fill=pipsh); d.line([X + ps + 1, Y + 1, X + ps + 1, Y + ps + 1], fill=pipsh); continue
            d.rectangle([X, Y, X + ps - 1, Y + ps - 1], fill=pip)
            d.line([X + 1, Y + ps - 1, X + ps - 1, Y + ps - 1], fill=pipsh); d.line([X + ps - 1, Y + 1, X + ps - 1, Y + ps - 1], fill=pipsh)
    elif mark == "star":
        k = max(1, (s - 6) // 9); w = 9 * k; X = x0 + (s - w) // 2; Y = y0 + (s - w) // 2
        for j, r in enumerate(STAR):
            for i, ch in enumerate(r):
                if ch == "#": d.rectangle([X + i * k, Y + j * k, X + i * k + k - 1, Y + j * k + k - 1], fill=pip)
        for j, r in enumerate(STAR):   # 별 아래쪽 그늘
            for i, ch in enumerate(r):
                if ch == "#" and (j + 1 >= len(STAR) or STAR[j + 1][i] != "#"): d.rectangle([X + i * k, Y + j * k + k - 1, X + i * k + k - 1, Y + j * k + k - 1], fill=pipsh)
    else:
        k = 1 if len(mark) > 1 else max(1, (s - 6) // 7); gw = sum(4 * k for _ in mark) - k; X = x0 + (s - gw) // 2; Y = y0 + (s - 5 * k) // 2
        for ch in mark:
            for j, r in enumerate(FONT[ch]):
                for i, c in enumerate(r):
                    if c == "#": d.rectangle([X + i * k, Y + j * k, X + i * k + k - 1, Y + j * k + k - 1], fill=pip)
            X += 4 * k
def die3d(col, mark):
    hi, base, lo, side, _, _ = [C(v) for v in PAL[col]]
    im = Image.new("RGBA", (44, 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([5, 37, 38, 42], fill=(0, 0, 0, 80))                                # 바닥 그림자
    x0, y0, s, dx, dy = 7, 12, 25, 6, 6
    top = [(x0 + 1, y0), (x0 + dx + 1, y0 - dy), (x0 + s + dx - 1, y0 - dy), (x0 + s - 1, y0)]
    d.polygon(top, fill=hi, outline=INK)
    d.polygon([(x0 + s - 1, y0), (x0 + s + dx - 1, y0 - dy), (x0 + s + dx - 1, y0 + s - dy - 2), (x0 + s - 1, y0 + s - 1)], fill=side, outline=INK)
    d.line([x0 + dx + 2, y0 - dy + 1, x0 + s + dx - 3, y0 - dy + 1], fill=C("ffffff", 110))
    face(d, x0, y0, s, col, mark)
    return im.resize((176, 176), Image.NEAREST)
def flat(col, mark):
    im = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); face(ImageDraw.Draw(im), 0, 0, 30, col, mark)
    return im.resize((120, 120), Image.NEAREST)
for col in ("red", "yellow", "blue", "purple", "green"):
    for n in range(1, 7): die3d(col, n).save(os.path.join(DD, "%s_%d.png" % (col, n)))
    flat(col, "").save(os.path.join(DD, "flat_%s.png" % col))
flat("gold", "star").save(os.path.join(DD, "flat_gold.png")); flat("xp", "EXP").save(os.path.join(DD, "flat_xp.png")); flat("empty", "?").save(os.path.join(DD, "flat_empty.png"))
die3d("gold", "star").save(os.path.join(DD, "gold.png")); die3d("xp", "EXP").save(os.path.join(DD, "xp.png")); die3d("empty", "?").save(os.path.join(DD, "empty.png"))
print("dice ok")
