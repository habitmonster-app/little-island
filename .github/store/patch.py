# 촬영용 APK에만 넣는 시험 장치: fixdt=<초> 이면 한 화면마다 게임 시간을 일정하게 (느린 에뮬레이터에서도 매끄러운 영상)
import sys
d = sys.argv[1] + '/dice-march/app/src/main/java/com/dicemarch/game/'
w = open(d + 'World.kt').read()
old = 'val dt = if (lastMs == 0L) .016f else min(.05f, (nowMs - lastMs) / 1000f)'
assert old in w
w = w.replace(old, 'val dt = if (fixDt > 0f) fixDt else if (lastMs == 0L) .016f else min(.05f, (nowMs - lastMs) / 1000f)', 1)
w = w.replace('    fun tick(nowMs: Long) {', '    @JvmField var fixDt = try { java.io.File("/sdcard/Android/data/com.dicemarch.game/files/fixdt").readText().trim().toFloat() } catch (e: Exception) { 0f }\n    fun tick(nowMs: Long) {', 1)
w = w.replace('    fun tick(nowMs: Long) {', '    @JvmField var clean = false\n    fun tick(nowMs: Long) {', 1)
assert '        drawHud(c)\n' in w and '        if (bannerT < 2.2f) {' in w
w = w.replace('        drawHud(c)\n', '        if (!clean) drawHud(c)\n', 1).replace('        if (bannerT < 2.2f) {', '        if (!clean && bannerT < 2.2f) {', 1)
open(d + 'World.kt', 'w').write(w)
m = open(d + 'MainActivity.kt').read()
old = '        intent?.getStringExtra("cast")?.toFloatOrNull()?.let { World.castEvery = it }'
assert old in m
m = m.replace(old, old + '\n        intent?.getStringExtra("fixdt")?.toFloatOrNull()?.let { World.fixDt = it }\n        World.clean = intent?.getStringExtra("clean") == "1"', 1)
open(d + 'MainActivity.kt', 'w').write(m)
print('patched')
