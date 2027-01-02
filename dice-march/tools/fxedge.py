# 다이스 원정대 효과 그림 가장자리 다듬기 (2027-01-03 작은 디테일 고치기)
# 칸 가장자리에 걸린 빛·불꽃이 네모나게 뚝 잘려 보이던 것: 칸 테두리 몇 칸만 투명하게 부드럽게 줄여요 (가운데 그림은 그대로)
# 사용: python3 fxedge.py <assets/a>      여러 번 돌려도 같은 결과예요 (이미 0 이면 그대로 0)
import sys, os, json
import numpy as np
from PIL import Image
A = sys.argv[1]
def ramp(w, h, k):
    y = np.minimum(np.arange(h), np.arange(h)[::-1]) + .5; x = np.minimum(np.arange(w), np.arange(w)[::-1]) + .5
    d = np.minimum(y[:, None], x[None, :]); t = np.clip(d / k, 0, 1); return t * t * (3 - 2 * t)
def feather(path, cells, k):
    im = np.array(Image.open(path).convert("RGBA")).astype(float); ch = 0
    for (x, y, w, h) in cells:
        a = im[y:y + h, x:x + w, 3]
        if a.size == 0: continue
        m = ramp(a.shape[1], a.shape[0], k); n = a * m
        if (a - n).max() > 0: im[y:y + h, x:x + w, 3] = n; ch += 1
    if ch: Image.fromarray(np.round(im).astype(np.uint8)).save(path)
    return ch
sk = json.load(open(os.path.join(A, "sk", "sk.json")))
for h, v in sk.items():
    for key, m in v.items():
        p = os.path.join(A, "sk", "%s_%s.png" % (h, key))
        if not os.path.exists(p): continue
        cells = [((f % m["cols"]) * m["w"], (f // m["cols"]) * m["h"], m["w"], m["h"]) for f in range(m["n"])]
        n = feather(p, cells, max(3, min(m["w"], m["h"]) // 14))
        if n: print("sk", h, key, n)
for name, c, k in (("explosion", 128, 10), ("glow_spark", 32, 5)):
    p = os.path.join(A, "e", name + ".png"); im = Image.open(p)
    print("e", name, feather(p, [(x, y, c, c) for y in range(0, im.height, c) for x in range(0, im.width, c)], k))
