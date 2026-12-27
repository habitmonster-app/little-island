# 다이스 원정대 메뉴 도트 그림 (2026-12-27 "메뉴 화면 깔끔하게"): 강화 탭 줄 아이콘 + 입체 버튼
# 사용: python3 menupix.py <app/src/main 폴더> [--view out.png]
#  - assets/a/u/ico_daily.png (두루마리), ico_book.png (몬스터 도감), ico_goal.png (트로피): 36x36, 1칸 = 1도트
#  - res/drawable-nodpi/pix_btn.9.png: 흰색 버튼 (코드에서 색을 곱해요). 위가 밝은 그라데이션 + 윗줄 빛 + 아래 턱
# uipix.py 의 버튼보다 이 파일이 나중이에요 (uipix.py 를 다시 돌렸다면 이것도 다시 돌려요)
import sys, os
import numpy as np
from PIL import Image, ImageDraw
M = sys.argv[1]
def C(s, a=255): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)
INK = C("0b0e13")
S = 36

class Pix:
    """작은 도트 판: 모양을 칠하고, 빛(왼쪽 위)과 바깥 테두리를 자동으로 넣어요"""
    def __init__(s): s.a = np.zeros((S, S, 4), np.uint8)
    def put(s, x, y, c):
        if 0 <= x < S and 0 <= y < S: s.a[y, x] = c
    def rect(s, x0, y0, x1, y1, ramp, horiz=False):
        """ramp: 밝은 것 → 어두운 것. 위(또는 왼쪽)가 밝아요"""
        n = len(ramp)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                t = (x - x0) / max(1, x1 - x0) if horiz else (y - y0) / max(1, y1 - y0)
                s.put(x, y, C(ramp[min(n - 1, int(t * n))]))
    def disc(s, cx, cy, r, ramp):
        n = len(ramp)
        for y in range(S):
            for x in range(S):
                dx, dy = x + .5 - cx, y + .5 - cy
                if dx * dx + dy * dy <= r * r:
                    l = ((dx + r * .45) ** 2 + (dy + r * .45) ** 2) ** .5 / (r * 1.6)   # 왼쪽 위가 밝게
                    s.put(x, y, C(ramp[min(n - 1, int(l * n))]))
    def poly(s, pts, col):
        im = Image.new("L", (S, S)); ImageDraw.Draw(im).polygon(pts, fill=255)
        m = np.array(im) > 0; s.a[m] = C(col)
    def outline(s, col=INK):
        k = s.a[..., 3] > 0; e = k.copy()
        e[1:] |= k[:-1]; e[:-1] |= k[1:]; e[:, 1:] |= k[:, :-1]; e[:, :-1] |= k[:, 1:]
        s.a[e & ~k] = col
    def shadow(s):
        """바닥 그림자 (아래 가운데 납작한 타원)"""
        sh = np.zeros((S, S), bool)
        for y in range(S - 4, S - 1):
            for x in range(5, S - 5):
                if ((x + .5 - S / 2) / 13) ** 2 + ((y + .5 - (S - 2.5)) / 1.8) ** 2 <= 1: sh[y, x] = True
        m = sh & (s.a[..., 3] == 0); s.a[m] = (0, 0, 0, 110)
    def img(s): return Image.fromarray(s.a)

# ---------- 두루마리 (오늘 할 일) ----------
def daily():
    p = Pix()
    PAPER = ["f4ead0", "eadcb8", "dccaa0", "c8b285"]
    ROLL = ["f0e2c0", "d8c296", "b39a6c", "7e6a48"]
    p.rect(9, 8, 26, 27, PAPER)
    for x in range(10, 26):                      # 종이 결
        if x % 5 == 2: p.put(x, 12, C("e0d2ae"))
    for y0 in (5, 26):                           # 위아래 말린 부분 (원통)
        p.rect(7, y0, 28, y0 + 3, ROLL)
        p.put(7, y0, C("00000000", 0)); p.put(28, y0, C("00000000", 0)); p.put(7, y0 + 3, C("00000000", 0)); p.put(28, y0 + 3, C("00000000", 0))
        for x in (6, 29): p.rect(x, y0 + 1, x, y0 + 2, ["8a6a3a"])   # 손잡이 끝
    for i, y in enumerate((12, 16, 20)):         # 할 일 3줄: 체크 + 글줄
        done = i < 2
        p.rect(11, y, 13, y + 2, ["c9a85e" if done else "b8a47c"])
        if done: p.put(11, y + 1, C("3f6e58")); p.put(12, y + 2, C("3f6e58")); p.put(13, y, C("3f6e58"))
        p.rect(15, y + 1, 24 - (i * 3) % 5, y + 1, ["6a5a40"])
    p.disc(24.5, 25.5, 4.2, ["e0705a", "c0503a", "9a3a2c", "6a2420"])     # 밀랍 도장
    p.put(23, 24, C("f0a080")); p.put(24, 25, C("e6cf96")); p.put(25, 25, C("e6cf96")); p.put(24, 26, C("e6cf96"))
    p.rect(22, 29, 23, 32, ["c9a85e", "8a6a3a"]); p.rect(26, 29, 27, 31, ["c9a85e", "8a6a3a"])   # 끈
    p.outline(); p.shadow(); return p.img()

# ---------- 몬스터 도감 (두꺼운 책 + 금 모서리 + 슬라임 문장) ----------
def book():
    p = Pix()
    COVER = ["5a4a8e", "4a3c78", "3c3064", "2e2450"]
    p.rect(26, 8, 29, 30, ["f4ead0", "dccaa0", "b8a47c"], horiz=True)    # 오른쪽 종이 단면
    for y in range(9, 30, 2): p.put(27, y, C("c8b285"))
    p.rect(8, 6, 26, 29, COVER)
    p.rect(8, 6, 10, 29, ["2a2046", "3a2e5e", "2a2046"], horiz=True)    # 책등
    p.rect(9, 30, 28, 31, ["dccaa0", "b8a47c"])                         # 아래 종이
    for (x, y) in [(11, 7), (24, 7), (11, 27), (24, 27)]:                # 금 모서리
        p.rect(x, y, x + 1, y + 1, ["e6cf96", "c9a85e"])
    for y in (9, 26): p.rect(12, y, 23, y, ["8a7448"])                  # 금 줄
    # 문장: 금빛 슬라임 얼굴
    p.disc(17.5, 21.5, 6.2, ["f1e2b8", "e0c483", "c9a85e", "8a7040"])
    p.a[23:, :, :] = np.where((p.a[23:, :, 3:4] > 0) & (np.arange(S)[None, :, None] > 10) & (np.arange(S)[None, :, None] < 25) & (np.arange(23, S)[:, None, None] < 26), np.array(C("2e2450"), np.uint8), p.a[23:])
    p.rect(11, 22, 24, 23, ["a8884a", "7a6436"])                        # 납작한 아래
    for x in (14, 19): p.rect(x, 19, x + 1, 20, ["2a2046"])
    p.put(14, 19, C("ffffff")); p.put(19, 19, C("ffffff"))
    p.rect(16, 22, 17, 22, ["5a4a30"])
    p.outline(); p.shadow(); return p.img()

# ---------- 목표 (금 트로피 + 별) ----------
def goal():
    p = Pix()
    G = ["fbf0d0", "f1e2b8", "e0c483", "c9a85e", "a8884a", "7a6436"]
    for y in range(5, 20):                       # 잔: 위가 넓고 아래로 둥글게
        w = 9 if y < 14 else int(9 - (y - 13) ** 1.35)
        if w <= 0: continue
        p.rect(18 - w, y, 17 + w, y, G, horiz=True)
    p.rect(9, 4, 26, 5, ["fbf0d0", "e0c483"])     # 입술
    for (x0, x1) in ((5, 8), (27, 30)):          # 손잡이
        p.rect(x0, 7, x1, 8, ["e0c483", "a8884a"]); p.rect(x0 if x0 == 5 else x1 - 1, 7, x0 + 1 if x0 == 5 else x1, 13, ["c9a85e", "7a6436"]); p.rect(x0, 12, x1, 13, ["c9a85e", "7a6436"])
    p.rect(16, 20, 19, 24, ["e0c483", "a8884a"])  # 줄기
    p.rect(12, 25, 23, 26, ["f1e2b8", "c9a85e"])
    p.rect(10, 27, 25, 31, ["4a3a2a", "3a2c20", "2a2018"])      # 받침 (검은 나무)
    p.rect(14, 28, 21, 29, ["c9a85e"])            # 이름판
    # 별 (빨강 보석)
    import math
    cx, cy, R1, R2 = 17.5, 11.5, 4.6, 2.0
    pts = [(cx + (R1 if i % 2 == 0 else R2) * math.sin(i * math.pi / 5), cy - (R1 if i % 2 == 0 else R2) * math.cos(i * math.pi / 5)) for i in range(10)]
    p.poly(pts, "c0503a"); p.put(16, 10, C("f0a080")); p.put(17, 10, C("e0705a"))
    p.rect(11, 6, 11, 12, ["fffaf0"]); p.rect(12, 6, 12, 8, ["fffaf0"])   # 빛 반사
    p.outline(); p.shadow(); return p.img()

U = os.path.join(M, "assets/a/u")
icons = dict(daily=daily(), book=book(), goal=goal())
for k, im in icons.items(): im.save(os.path.join(U, "ico_%s.png" % k))

# ---------- 버튼 (흰색, 코드에서 색을 곱해요) ----------
def nine(w, h, sx, sy, pad, body):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); im.paste(body, (1, 1))
    k = (0, 0, 0, 255); d = ImageDraw.Draw(im)
    d.line([sx[0], 0, sx[1], 0], fill=k); d.line([0, sy[0], 0, sy[1]], fill=k)
    d.line([pad[0], h - 1, pad[1], h - 1], fill=k); d.line([w - 1, pad[2], w - 1, pad[3]], fill=k)
    return im
def btn():
    w = h = 48; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=C("3c3c3c"))            # 바깥 어두운 테
    d.rounded_rectangle([1, 1, w - 2, h - 2], 6, fill=C("8a8a8a"))            # 아래 턱
    top = Image.new("RGBA", (w - 4, h - 7)); g = np.zeros((h - 7, w - 4, 4), np.uint8)
    for y in range(h - 7):                                                    # 위 밝게 → 아래 조금 어둡게
        v = int(250 - 40 * (y / (h - 8)) ** 1.2); g[y, :] = (v, v, v, 255)
    top = Image.fromarray(g); mask = Image.new("L", top.size); ImageDraw.Draw(mask).rounded_rectangle([0, 0, top.width - 1, top.height - 1], 5, fill=255)
    im.paste(top, (2, 2), mask)
    d.line([6, 3, w - 7, 3], fill=C("ffffff"), width=1)                        # 윗줄 빛
    d.line([4, h - 5, w - 5, h - 5], fill=C("a8a8a8"), width=1)                # 턱 위 그늘
    return im
nine(50, 50, (13, 36), (13, 36), (9, 36, 9, 34), btn()).save(os.path.join(M, "res/drawable-nodpi/pix_btn.9.png"))

if "--view" in sys.argv:
    out = sys.argv[sys.argv.index("--view") + 1]; k = 6
    sheet = Image.new("RGBA", (len(icons) * (S * k + 12) + 12, S * k + 24), C("171d26"))
    for i, im in enumerate(icons.values()): sheet.alpha_composite(im.resize((S * k, S * k), Image.NEAREST), (12 + i * (S * k + 12), 12))
    sheet.save(out)
print("menu ok")
