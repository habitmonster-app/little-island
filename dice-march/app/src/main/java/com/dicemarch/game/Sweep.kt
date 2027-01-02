package com.dicemarch.game

import android.os.Debug
import android.os.SystemClock
import android.util.Log
import java.io.File

/**
 * 시험용(디버그 빌드만): 영웅 25명 + 몬스터 동료 36마리를 차례로 파티에 넣고 몇 초씩 싸우게 해요.
 * 구간마다 에러, 한 장면 그리는 시간(tick+render), 화면 사이 끊김(50ms 넘는 틈), GC 횟수, 메모리를 적어요.
 * adb shell am start ... --es sweep 1   (배경화면 모드: --es wp 1 --es sweep 1)
 * 결과: logcat 태그 DMSWEEP + /sdcard/Android/data/com.dicemarch.game/files/sweep/report.tsv, 구간마다 그림 한 장.
 */
object Sweep {
    const val TAG = "DMSWEEP"
    class Seg(val name: String, val party: List<String>, val tf: Boolean, val skin: Int, val zone: Int, val extra: String = "")

    var on = false
    var segSec = 10f
    val segs = ArrayList<Seg>()
    var idx = -1; private var segStart = 0L; private var lastFrame = 0L
    private val work = ArrayList<Long>(); private var gaps50 = 0; private var gaps100 = 0; private var maxGap = 0L
    private var decN = 0; private var decMs = 0.0; private var decMax = 0.0; private val decLate = ArrayList<String>(); private val missing = HashSet<String>(); private var skipGap = false
    var kills = 0; private var saves = 0; private var saveMs = 0.0; private var saveMax = 0.0
    fun saved(ns: Long) { saves++; val ms = ns / 1e6; saveMs += ms; if (ms > saveMax) saveMax = ms }
    private var errs = 0; private var gc0 = 0L; private var shotDone = false; private var evDone = 0
    var totalErrs = 0
    var outDir: File? = null
    var onTab: ((Int) -> Unit)? = null
    var onShot: ((File) -> Unit)? = null
    var onDone: (() -> Unit)? = null
    private val lines = ArrayList<String>()

    /** 그림 파일을 처음 읽을 때 (전투 중이면 그 순간 화면이 멈칫해요) */
    fun decoded(name: String, ns: Long, miss: Boolean) {
        val ms = ns / 1e6
        if (miss) { if (missing.add(name)) Log.w(TAG, "MISSING seg=" + current() + " a/" + name + ".png"); return }
        if (android.os.Looper.myLooper() != android.os.Looper.getMainLooper()) return
        if (SystemClock.uptimeMillis() - segStart > 1000) { decN++; decMs += ms; if (ms > decMax) decMax = ms; if (decLate.size < 12) decLate.add(name + ":" + "%.0f".format(ms)) }
    }

    fun current(): String = segs.getOrNull(idx)?.name ?: "-"

    fun start(dir: File?, only: String?) {
        segs.clear()
        val hs = Data.heroes
        for ((i, h) in hs.withIndex()) {
            val p = hs[(i + 1) % hs.size].id
            segs.add(Seg(h.id + "_기본", listOf(h.id, p), false, 0, i % World.ZONES.size))
            segs.add(Seg(h.id + "_변신_전설스킨", listOf(h.id, p), true, 3, (i + 3) % World.ZONES.size, if (i % 5 == 0) "bounty" else if (i % 5 == 2) "die" else ""))
            segs.add(Seg(h.id + "_스킨1", listOf(p, h.id), false, 1, (i + 7) % World.ZONES.size))
        }
        val ms = Data.mates
        var k = 0
        while (k < ms.size) {
            val g = ms.subList(k, min(k + 3, ms.size)).map { it.id }
            val zi = Data.mates[k].cls.let { c -> World.ZONES.indexOfFirst { c.startsWith(it.nm) } }.coerceAtLeast(0)
            segs.add(Seg("동료_" + g.joinToString("+") { it.removePrefix("m_") }, listOf(hs[k % hs.size].id, hs[(k + 7) % hs.size].id) + g, k % 2 == 0, 0, zi + (if (k % 2 == 0 && zi >= World.ROAD) World.LOOP.size else 0)))
            k += 3
        }
        if (only != null && only != "1") segs.retainAll { s -> only.split(",").any { s.name.startsWith(it) } }
        outDir = dir?.also { it.mkdirs(); it.listFiles()?.forEach { f -> f.delete() } }
        lines.clear(); lines.add("seg\tname\tparty\twork_p50_ms\twork_p95_ms\twork_max_ms\tgaps50\tgaps100\tmaxgap_ms\tframes\terrors\tgc\theap_mb\tmons\tlate_decodes\tlate_decode_ms\tlate_decode_max_ms\tkills\tsaves\tsave_ms_total\tsave_ms_max\tlate_list")
        on = true; idx = -1; totalErrs = 0
        Thread.getDefaultUncaughtExceptionHandler().let { prev ->
            Thread.setDefaultUncaughtExceptionHandler { t, e -> Log.e(TAG, "CRASH seg=" + current() + " thread=" + t.name, e); flush(); prev?.uncaughtException(t, e) }
        }
        next()
    }

    private fun min(a: Int, b: Int) = if (a < b) a else b

    private fun next() {
        if (idx >= 0) finishSeg()
        idx++
        if (idx >= segs.size) { on = false; Log.i(TAG, "DONE segs=" + segs.size + " errors=" + totalErrs); flush(); File(outDir, "done.txt").writeText("ok " + totalErrs); onDone?.invoke(); return }
        val s = segs[idx]
        try {
            Game.party.clear(); Game.party.addAll(s.party); Game.owned.addAll(s.party)
            for (id in s.party) { Game.promo[id] = 5; if (s.tf && !Data.isMate(id)) Game.tf.add(id) else Game.tf.remove(id)
                if (s.skin > 0 && !Data.isMate(id)) { Game.skinOwned.add(id + ":" + s.skin); Game.skinOn[id] = s.skin } else Game.skinOn.remove(id) }
            Game.zone = s.zone; Game.step = 3
            World.mons.clear(); World.dead = false
            World.heroHp = Game.maxHp(); World.keepArt(); Game.heroVer++
            World.castEvery = 3f
            onTab?.invoke(idx % 6)
        } catch (e: Throwable) { errs++; totalErrs++; Log.e(TAG, "ERR setup seg=" + s.name, e) }
        Log.i(TAG, "SEG " + idx + "/" + segs.size + " " + s.name + " party=" + s.party.joinToString(",") + " zone=" + s.zone)
        kills = 0; saves = 0; saveMs = 0.0; saveMax = 0.0; decN = 0; decMs = 0.0; decMax = 0.0; decLate.clear(); work.clear(); gaps50 = 0; gaps100 = 0; maxGap = 0; errs = 0; shotDone = false; evDone = 0
        gc0 = gcCount(); segStart = SystemClock.uptimeMillis(); lastFrame = 0
    }

    private fun gcCount() = try { Debug.getRuntimeStat("art.gc.gc-count").toLong() } catch (e: Throwable) { 0L }

    private fun finishSeg() {
        val s = segs[idx]
        val w = work.sorted()
        fun pct(p: Double) = if (w.isEmpty()) 0.0 else w[((w.size - 1) * p).toInt()] / 1e6
        val rt = Runtime.getRuntime(); val heap = (rt.totalMemory() - rt.freeMemory()) / 1048576.0
        val ln = listOf(idx.toString(), s.name, s.party.joinToString(","), "%.2f".format(pct(.5)), "%.2f".format(pct(.95)), "%.2f".format(pct(1.0)),
            gaps50.toString(), gaps100.toString(), maxGap.toString(), w.size.toString(), errs.toString(), (gcCount() - gc0).toString(), "%.1f".format(heap), World.mons.size.toString(), decN.toString(), "%.0f".format(decMs), "%.0f".format(decMax), kills.toString(), saves.toString(), "%.1f".format(saveMs), "%.1f".format(saveMax), decLate.joinToString(" ")).joinToString("\t")
        lines.add(ln); Log.i(TAG, "RES " + ln)
    }

    private fun flush() { try { outDir?.let { File(it, "report.tsv").writeText(lines.joinToString("\n") + "\n") } } catch (e: Throwable) { } }

    /** GameView.onDraw 에서 불러요: 한 장면 그리기를 감싸 시간과 에러를 재요 */
    inline fun frame(body: () -> Unit) {
        if (!on) { body(); return }
        val t0 = System.nanoTime()
        try { body() } catch (e: Throwable) { err(e) }
        after(System.nanoTime() - t0)
    }
    fun err(e: Throwable) { errs++; totalErrs++; if (errs <= 3) Log.e(TAG, "ERR seg=" + current(), e) }
    fun after(ns: Long) {
        val now = SystemClock.uptimeMillis()
        // 첫 1초는 그림 읽기·자리 잡기라 빼고 재요
        if (now - segStart > 1000) {
            work.add(ns)
            if (lastFrame > 0 && !skipGap) { val g = now - lastFrame; if (g > 50) gaps50++; if (g > 100) gaps100++; if (g > maxGap) maxGap = g }
        }
        lastFrame = now; skipGap = false
        val t = (now - segStart) / 1000f
        val s = segs.getOrNull(idx) ?: return
        try {
            if (evDone == 0 && t > 3.6f) { evDone = 1; World.rollNow() }
            if (evDone == 1 && t > 6f) { evDone = 2; if (s.extra == "bounty") World.startBounty(); if (s.extra == "die") World.debugDie() }
            if (evDone == 2 && t > 8f) { evDone = 3; World.addFever(100.0) }
        } catch (e: Throwable) { err(e) }
        if (!shotDone && t > 2.8f) { shotDone = true; skipGap = true; outDir?.let { d -> onShot?.invoke(File(d, "%03d_%s.png".format(idx, s.name))) } }
        if (t > segSec) next()
    }
}
