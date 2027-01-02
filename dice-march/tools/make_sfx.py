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
# 보스·정예를 기술로 "맞히는 순간" 속성별 소리 (2027-01-02). 모두 짧고 부드럽게, 크게 들리지 않게.
def mix(*parts):
    n = max(len(p) for p in parts); out = [0.0] * n
    for p in parts:
        for i, v in enumerate(p): out[i] += v
    pk = max(abs(v) for v in out) or 1
    return [v / pk * .7 for v in out]
def tone(f0, ms, fall, dec, seed=0, noise=0.0, lp=.3, fm=0.0):
    random.seed(seed); n = int(SR * ms / 1000); s = []; ph = 0.0; y = 0.0
    for i in range(n):
        t = i / SR; f = f0 * (1 + fall * math.exp(-t * 40)) * (1 + fm * math.sin(2 * math.pi * 31 * t)); ph += 2 * math.pi * f / SR
        y += lp * (random.uniform(-1, 1) - y)
        s.append((math.sin(ph) + noise * y) * math.exp(-t * 1000 / dec) * min(1, i / 40))
    return s
save("sfx_el0", mix(tone(150, 160, 1.5, 45), tone(0, 140, 0, 35, 10, 1.0, .5)))            # 불: 낮은 "퍽" + 타닥
save("sfx_el1", mix(tone(230, 140, .6, 40, fm=.15), tone(0, 110, 0, 25, 11, .8, .15)))     # 독: 둥근 "폭"
save("sfx_el2", mix(tone(330, 220, .3, 70), [v * .5 for v in tone(495, 220, .3, 60)]))     # 보라: 속 빈 "동"
save("sfx_el3", mix(tone(880, 120, .2, 30), [v * .6 for v in tone(1320, 110, .1, 22)], tone(0, 60, 0, 12, 13, .6, .7)))  # 얼음: 맑은 "챙"
save("sfx_el4", mix(tone(520, 130, .8, 30, fm=.4), tone(0, 120, 0, 28, 14, 1.0, .8)))      # 번개: "찌직"
save("sfx_stagger", mix(tone(110, 420, .9, 140), [v * .4 for v in tone(165, 420, .5, 120)], tone(0, 120, 0, 30, 15, .7, .25)))  # 휘청: 낮고 둥근 "쿵"
# 짐 내리기 (2027-01-03): 작고 맑은 "짤랑" 금화 소리 세 번 (살짝 어긋나게)
def delay(s, ms): return [0.0] * int(SR * ms / 1000) + s
save("sfx_coin", mix(tone(1568, 160, .05, 50), [v * .5 for v in tone(2350, 140, .05, 40)], delay(tone(1760, 150, .05, 45), 60), delay([v * .7 for v in tone(2093, 150, .05, 45)], 120)))
print("sfx ok")
