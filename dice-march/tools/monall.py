# 다이스 원정대 몬스터 그림 한 번에 다시 만들기 (2027-01-03 작은 디테일 고치기)
# 사용: python3 monall.py <assets/a> [id ...]
#   World.kt 의 ZONES 에서 보통·정예·보스를 읽어 크기(HERO_K)를 골라, monpix4 (heropix·monpix·monpix2·monpix3 를 모두 불러와요) 로 그려요.
#   보통 .72, 정예 1.06 (고블린왕·거미여왕 1.2), 보스 1.45. 같은 K 끼리 한 번에 돌려요
#   칸 둘레 여유 MON_PAD = K x 11 px (보통 8, 보스 16): 꼬리·날개·뿔이 잘리지 않게. 게임은 a/m/pad.json 으로 원래 칸 크기를 알아요
import os, re, sys, subprocess
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "..", "app/src/main/java/com/dicemarch/game/World.kt"), encoding="utf-8").read()
K = {}
for m in re.finditer(r'Zone\("(\w+)", "[^"]*", listOf\(([^)]*)\), "(\w+)" to "[^"]*", "(\w+)" to', src):
    for n in re.findall(r'"(\w+)" to', m.group(2)): K[n] = .72
    K[m.group(3)] = 1.2 if m.group(3) in ("goblin_king", "spider_queen") else 1.06
    K[m.group(4)] = 1.45
only = sys.argv[2:]
groups = {}
for n, k in K.items():
    if not only or n in only: groups.setdefault(k, []).append(n)
for k, ids in sorted(groups.items()):
    print("K", k, len(ids), flush=True)
    subprocess.check_call([sys.executable, os.path.join(here, "monpix4.py"), "--game", sys.argv[1], "0"] + ids, env=dict(os.environ, HERO_K=str(k), MON_PAD=os.environ.get("MON_PAD", str(round(k * 11)))), cwd=here)

# 게임이 원래 칸 크기를 알 수 있게 여유 칸 수를 적어 둬요 (Sprites.mpad)
import json
pj = os.path.join(sys.argv[1], "m", "pad.json")
pad = json.load(open(pj)) if os.path.exists(pj) else {}
for k, ids in groups.items():
    for n in ids: pad[n] = int(os.environ.get("MON_PAD", str(round(k * 11))))
json.dump(dict(sorted(pad.items())), open(pj, "w"), indent=0)
