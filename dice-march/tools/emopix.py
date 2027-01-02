# 다이스 원정대: 영웅 감정 동작 (2027-01-03 사용자 "버튼도 이런 감정선이 다 있어야해 캐릭들까지", "낭만이 제일 중요", "힐링게임이 될 수 있도록")
# 전투 글씨를 늘리지 않고 몸짓으로만 마음을 보여 줘요. heropix.py 뼈대·색·테두리를 그대로 써요 (같은 굵은 도트).
#  0줄 올려다보기 4칸: 별똥별이 지나가면 고개를 들고 (대장은 뒤쪽 손으로 하늘을 가리켜요)
#  1줄 환호 6칸: 보스를 이기면 두 손 들고 폴짝
#  2줄 어깨 처짐 8칸: 보스에게 지면 고개 숙이고 무기를 끌며 천천히 걸어요
# 사용: HERO_K=.72 python3 emopix.py <assets/a> [id ...]  → a/h/<id>_emo.png (3줄 x 8칸, 52칸, 오른쪽을 봐요)
import os, sys, math
os.environ.setdefault("HERO_K", ".72")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heropix as hp
from PIL import Image
CX, FY = hp.CX, hp.FY
def lookup(i, c, n=4):
    t = i / n * 2 * math.pi; h = (CX, FY - 20.6 + c.get("crouch", 0) + .3 * math.sin(t)); x, y, a = hp.hold(c)
    return dict(hip=h, ff=(CX - 4, FY), bf=(CX + 5, FY), fh=(CX + x - 2, h[1] + y + 3), bh=(CX + 15, h[1] - 31 + math.sin(t) * .8), sw=a + .25,
                wave=t * .5, lift=.05, plume=t * .5, lean=-.16, tilt=-.75, pounce=0)
def cheer(i, c, n=6):
    t = i / n; up = math.sin(t * math.pi) * 7; h = (CX, FY - 20.6 - up + c.get("crouch", 0) + (1.2 if i == 0 else 0)); lf = max(0, up - 1.5) * .9
    return dict(hip=h, ff=(CX - 3, FY - lf), bf=(CX + 5, FY - lf * .8), ft=.2 if lf else 0, bt=.2 if lf else 0,
                fh=(CX + 14, h[1] - 23 - up * .15), bh=(CX - 5, h[1] - 25), sw=-2.0, wave=t * 6, lift=.3 + up * .05, plume=t * 6, lean=-.04, tilt=-.18, pounce=up)
def droop(i, c, n=8):
    t = i / n * 2 * math.pi
    def foot(ph): s = math.sin(ph); k = math.cos(ph); return (CX + 1 + k * 4.2, FY - max(0, -s) * 2.2), 0
    ff, ft = foot(t); bf, bt = foot(t + math.pi); h = (CX, FY - 18.6 - abs(math.sin(t)) * .6 + c.get("crouch", 0)); a = math.cos(t)
    return dict(hip=h, ff=ff, ft=ft, bf=bf, bt=bt, fh=(CX + 5 + a * .8, h[1] + 3), bh=(CX + 3 - a * .8, h[1] + 2), sw=1.15, wave=t * .5, lift=.08,
                plume=t * .5, lean=.26, tilt=.42, sway=.3, roll=i, stride=1, pounce=0)
def save_p(o, p):
    """색이 256개 이하면 그대로 팔레트 PNG로 (색은 한 점도 안 바뀌어요, 파일이 훨씬 작아요)"""
    import numpy as np
    a = np.asarray(o); fl = a.reshape(-1, 4).copy(); fl[fl[:, 3] == 0] = 0
    u, inv = np.unique(fl, axis=0, return_inverse=True)
    if len(u) > 256: o.save(p, optimize=True); return
    q = Image.fromarray(inv.reshape(a.shape[:2]).astype(np.uint8), "P"); q.putpalette(u[:, :3].flatten().tolist())
    q.save(p, optimize=True, transparency=bytes(u[:, 3].tolist()))
ROWS = [(lookup, 4), (cheer, 6), (droop, 8)]; C = 52
def frames(id):
    if "_s" in id: b, n = id.rsplit("_s", 1); hp.H[id] = hp.H.get(id) or hp.recolor(b, int(n))
    c = hp.H[id]; out = []
    for fn, n in ROWS:
        row = []
        for i in range(n):
            im = (c.get("make") or hp.human)(c, fn(i, c, n)).out()
            if c.get("aura"): im = hp.aura(im, c["aura"])
            row.append(hp.cellof(im, C))
        out.append(row)
    return out
if __name__ == "__main__":
    a = sys.argv[1]; ids = sys.argv[2:]
    if not ids: ids = sorted(f[:-10] for f in os.listdir(os.path.join(a, "h")) if f.endswith("_panic.png"))   # 소동 동작이 있는 영웅 = 사람 뼈대 영웅·변신·스킨
    for id in ids:
        try: rs = frames(id)
        except Exception as e: print("건너뜀", id, e); continue
        o = Image.new("RGBA", (C * 8, C * 3))
        for r, row in enumerate(rs):
            for i, f in enumerate(row): o.paste(f, (i * C, r * C))
        save_p(o, os.path.join(a, "h", id + "_emo.png"))
