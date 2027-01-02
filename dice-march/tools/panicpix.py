# 다이스 원정대: "짐이 꽉 찼어요" 소동 동작 (2027-01-03 사용자 "케릭터가 손들고 무거우니 우리좀 해결해줘, 소리지르면서 좌우로 뛰어다니는")
# 한 손을 번쩍 들고 허둥지둥 달리는 6칸. heropix.py 의 뼈대·색·테두리를 그대로 써요 (같은 굵은 도트).
# 사용: HERO_K=.72 python3 panicpix.py <assets/a> [id ...]   → a/h/<id>_panic.png (한 줄, 52칸, 오른쪽을 봐요)
import os, sys, math
os.environ.setdefault("HERO_K", ".72")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heropix as hp
from PIL import Image
CX, FY = hp.CX, hp.FY; N = 6
def panic(i, c, n=N):
    t = i / n * 2 * math.pi
    def foot(ph): s = math.sin(ph); k = math.cos(ph); return (CX + 1 + k * 8.6, FY - max(0, -s) * 7), (-.4 if k > .6 and s <= 0 else .55 if s < -.2 and k < 0 else 0)
    ff, ft = foot(t); bf, bt = foot(t + math.pi)
    h = (CX, FY - 19 - abs(math.sin(t)) * 2.6 + c.get("crouch", 0))
    w = math.sin(t * 2)      # 손을 번갈아 흔들어요
    return dict(hip=h, ff=ff, ft=ft, bf=bf, bt=bt, fh=(CX + 13 + w * 1.6, h[1] - 23 + abs(w) * 1.5), bh=(CX - 5 - w * 1.6, h[1] - 24 + abs(w) * 1.5),
                sw=hp.hold(c)[2] - .55 + w * .22, wave=t * 1.5, lift=.5, plume=t * 2, lean=-.06, sway=1, roll=i, stride=3, tilt=-.12, pounce=0)
def frames(id, C=52):
    if "_s" in id: b, n = id.rsplit("_s", 1); hp.H[id] = hp.H.get(id) or hp.recolor(b, int(n))
    c = hp.H[id]; out = []
    for i in range(N):
        im = (c.get("make") or hp.human)(c, panic(i, c)).out()
        if c.get("aura"): im = hp.aura(im, c["aura"])
        out.append(hp.cellof(im, C))
    return out
# 금자루 (짐 더미): 아래가 넓적한 천 자루 + 잘록한 목 + 동전 무늬, 검은 테두리. python3 panicpix.py --sack <assets/a>
def sack(w=15, h=13):
    OUT = (40, 22, 10, 255); im = Image.new("RGBA", (w, h)); p = im.load(); cx = (w - 1) / 2; neck = int(h * .28)
    for y in range(h):
        if y < 2: r = w * .26
        elif y < neck: r = w * .16
        else:
            t = (y - neck) / (h - neck); r = (w / 2 - .5) * (.62 + .38 * math.sin(min(1, t * 1.6) * math.pi / 2))
            if t > .85: r *= 1 - (t - .85) * 1.2
        for x in range(w):
            if abs(x - cx) <= r:
                sh = (x - cx) / max(1, r); col = (250, 206, 96) if sh < -.3 else (222, 160, 52) if sh < .4 else (170, 104, 32)
                if 2 <= y < neck: col = (140, 80, 30)
                if y < 2: col = (200, 140, 60)
                p[x, y] = col + (255,)
    ey = neck + int((h - neck) * .5); ex = int(cx)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): p[ex + dx, ey + dy] = (255, 236, 140, 255)
    p[ex, ey] = (196, 120, 30, 255)
    o = Image.new("RGBA", (w + 2, h + 2)); op = o.load()
    for y in range(h):
        for x in range(w):
            if p[x, y][3]:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): op[x + 1 + dx, y + 1 + dy] = OUT
    o.alpha_composite(im, (1, 1)); return o
if __name__ == "__main__":
    if sys.argv[1] == "--sack": sack().save(os.path.join(sys.argv[2], "e", "fuss_sack.png")); sys.exit()
    a = sys.argv[1]; ids = sys.argv[2:]
    if not ids:
        ids = sorted(f[:-9] for f in os.listdir(os.path.join(a, "h")) if f.endswith("_walk.png") and not f.startswith("pengpet"))
    for id in ids:
        try: fs = frames(id)
        except Exception as e: print("건너뜀", id, e); continue
        C = fs[0].width; o = Image.new("RGBA", (C * N, C))
        for i, f in enumerate(fs): o.paste(f, (i * C, 0))
        o.save(os.path.join(a, "h", id + "_panic.png"))
