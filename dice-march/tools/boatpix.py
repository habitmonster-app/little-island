# 다이스 원정대 배 (배 타는 길): python3 boatpix.py <assets/a/bg>  → boat.png
# 도트 1칸 = 세상 2단위. 갑판 줄은 아래에서 15칸 (World.drawBoat 가 갑판을 전투 줄에 맞춰요)
import sys, math
import numpy as np
from PIL import Image
W, H = 150, 76; DECK = H - 15
def hexc(s): return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], np.uint8)
im = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
def put(m, c): im[m, :3] = hexc(c); im[m, 3] = 255
# 돛대와 활대
put((abs(X - 108) < 1.5) & (Y > 2) & (Y < DECK), '5a3a20')
put((abs(Y - 9) < 1.2) & (X > 62) & (X < 112), '5a3a20')
# 돛: 바람에 살짝 부푼 네모 돛, 달빛 받는 면은 밝게. 가운데 금빛 주사위
bul = np.sin(np.clip((Y - 10) / 46, 0, 1) * math.pi) * 6
sm = (Y > 10) & (Y < 56) & (X > 64 - bul * .3) & (X < 106 - bul * .2)
put(sm, 'd8ccb0'); put(sm & (X > 92 - bul * .5), 'b8aa8a'); put(sm & (Y > 52), 'a09478'); put(sm & (((Y.astype(int) - 10) % 12) == 0), 'c4b898')
dm = (abs(X - 84) < 7) & (abs(Y - 32) < 7) & sm; put(dm, 'e0a830'); put(dm & ((abs(X - 84) > 5.5) | (abs(Y - 32) > 5.5)), 'a87420')
for ox, oy in ((-3, -3), (0, 0), (3, 3)): put((abs(X - 84 - ox) < 1.2) & (abs(Y - 32 - oy) < 1.2), '3a2010')
# 배 몸: 뱃머리(오른쪽)가 올라간 둥근 나무배, 판자 줄, 금빛 둥근 창
deck = DECK - np.clip((X - 118) / 30, 0, 1) ** 2 * 10 - np.clip((18 - X) / 18, 0, 1) ** 2 * 4
keel = H - 1 - np.clip((X - 120) / 30, 0, 1) * 6 - np.clip((20 - X) / 20, 0, 1) * 5
hull = (Y >= deck) & (Y <= keel) & (X > 2 + (Y - deck) * .4) & (X < 148 - (Y - deck) * .9)
put(hull, '6a3e22'); put(hull & (((Y - deck).astype(int) % 5) == 4), '4a2a16')
put(hull & (Y < deck + 2), 'b07840'); put(hull & (Y > keel - 3), '3a2010'); put(hull & (X > 75) & (((Y - deck).astype(int) % 5) != 4) & (Y > deck + 2) & (Y < keel - 3), '7a4a2a')
for px in range(24, 132, 18): put((abs(X - px) < 1.6) & (abs(Y - DECK - 7) < 1.6) & hull, 'e0b050')
# 뱃머리 기둥 + 작은 등
put((abs(X - 141) < 1) & (Y > 38) & (Y < deck + 1) & (X < 143), '5a3a20')
put((abs(X - 141) < 2) & (abs(Y - 37) < 2), 'ffd070')
# 테두리 (어두운 1칸)
a = im[..., 3] > 0; o = np.zeros_like(a); o[1:] |= a[:-1]; o[:-1] |= a[1:]; o[:, 1:] |= a[:, :-1]; o[:, :-1] |= a[:, 1:]; o &= ~a
im[o, :3] = hexc('0a0a14'); im[o, 3] = 255
Image.fromarray(im, 'RGBA').save(sys.argv[1] + '/boat.png')
