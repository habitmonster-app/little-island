# 다이스 원정대 타격 효과음 (2027-01-01): 짧고 가벼운 "탁" 소리. 잔잔한 게임이라 작고 부드럽게.
# 사용: python3 make_sfx.py <res/raw 폴더>   (ffmpeg 로 ogg 변환)
import sys, os, math, random, wave, struct, subprocess, tempfile
OUT = sys.argv[1]; SR = 44100
def tak(seed, f0, ms, body, click, lp):
    random.seed(seed); n = int(SR * ms / 1000); s = []; y = 0.0; ph = 0.0
    for i in range(n):
        t = i / SR; env = math.exp(-t * 1000 / (ms * .28))
        y += lp * (random.uniform(-1, 1) - y)                          # 걸러낸 잡음 = 나무 "탁"
        f = f0 * (1 + 1.2 * math.exp(-t * 90)); ph += 2 * math.pi * f / SR  # 살짝 내려가는 낮은 톡
        v = click * y * math.exp(-t * 1000 / (ms * .12)) + body * math.sin(ph) * env
        s.append(v * min(1, i / 30))
    pk = max(abs(v) for v in s) or 1
    return [v / pk * .7 for v in s]
def save(name, s):
    tmp = tempfile.mktemp(suffix=".wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"".join(struct.pack("<h", int(v * 32767)) for v in s))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:a", "libvorbis", "-q:a", "4", os.path.join(OUT, name + ".ogg")], check=True); os.remove(tmp)
save("sfx_hit1", tak(1, 420, 70, .55, .9, .35))
save("sfx_hit2", tak(2, 360, 75, .6, .8, .28))
save("sfx_crit", tak(3, 260, 120, .8, 1.0, .45))
print("sfx ok")
