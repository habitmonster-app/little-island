package com.dicemarch.game

import android.util.Log
import java.io.File

/**
 * 시험용(디버그 빌드만): 새로 시작한 사람이 얼마나 빨리 나아가는지 재요.
 * adb shell am start ... --es ff 30   → 게임 시간을 30배로 돌리고, 자동 플레이어가 10초마다 "전체 강화"와 패시브를 눌러요.
 * 구역이 바뀔 때, 메뉴가 열릴 때, 영웅이 합류할 때, 보스에게 질 때, 그리고 1분마다 한 줄씩 적어요.
 * 결과: logcat 태그 DMPACE + files/pace/pace.tsv
 */
object Pace {
    const val TAG = "DMPACE"
    var on = false
    var gt = 0.0                 // 게임 시간(초)
    private var botT = 0.0; private var snapT = 0.0
    private var lastZone = -1; private var lastTabs = -1; private var lastOwned = -1
    var losses = 0; private var zoneLoss = 0; private var zoneStart = 0.0
    private var lastBuy = 0.0; private var buys = 0
    var out: File? = null
    private val lines = ArrayList<String>()

    private fun hms(s: Double): String { val t = s.toLong(); return "%d:%02d:%02d".format(t / 3600, t / 60 % 60, t % 60) }
    private fun log(kind: String, msg: String) {
        val l = hms(gt) + "\t" + kind + "\tz" + (Game.zone + 1) + "-" + Game.step + "\tlv" + Game.lv.joinToString("/") + "\tg" + Game.fmt(Game.gold) +
            "\tgps" + Game.fmt(Game.gps) + "\town" + Game.owned.count { !Data.isMate(it) } + "+" + Game.owned.count { Data.isMate(it) } +
            "\tparty" + Game.party.joinToString(",") + "\ttabs" + Game.tabsSeen + "\ttree" + Tree.total() + "\tcry" + Game.crystals.toLong() +
            "\tst" + Game.stones.toLong() + "\tday" + (Journal.dayNow() + 1) + "\tloss" + losses + "\tbuys" + buys + "\thl" + Game.hl + "\tdmg" + Game.fmt(Game.dmg()) + "\thp" + Game.fmt(Game.maxHp()) + "\tmhp" + Game.fmt(Game.mHp(Game.zone * 10 + Game.step)) + "\tmatk" + Game.fmt(Game.mAtk(Game.zone * 10 + Game.step)) + "\treal" + (android.os.SystemClock.uptimeMillis() / 1000) + "\traw" + rawT.toLong() + "\tfr" + frames + "\t" + msg
        Log.i(TAG, l); lines.add(l)
        if (lines.size % 5 == 0 || kind != "snap") flush()
    }
    fun flush() { try { out?.let { it.mkdirs(); File(it, "pace.tsv").writeText(lines.joinToString("\n") + "\n") } } catch (e: Exception) { } }

    var DAY = 1800.0   // 시험: 게임 시간으로 하루 (기본 30분, --es pday 초). 날이 바뀌면 자리 비운 8시간 골드를 줘요
    private var lastDay = 0
    var onGate: (() -> Unit)? = null; private var gateShown = false
    var rawT = 0.0; var frames = 0L
    fun frame(dt: Float, ff: Int) { if (on) { rawT += dt * ff; frames++ } }
    private var dmgSum = 0.0; private var dmgT = 0.0
    fun hit(d: Double) { if (on) dmgSum += d }
    fun lost() { if (!on) return; losses++; zoneLoss++; log("loss", "보스에게 짐 (이 구역 " + zoneLoss + "번째)") }

    fun tick(dt: Float) {
        if (!on) return
        gt += dt
        if (lastZone < 0) { lastZone = Game.zone; lastTabs = Game.tabsSeen; lastOwned = Game.owned.size; log("start", "새 게임") }
        if (Game.zone != lastZone) { log("zone", (lastZone + 1).toString() + "구역 통과 · 걸린 시간 " + hms(gt - zoneStart) + " · 진 횟수 " + zoneLoss); lastZone = Game.zone; zoneLoss = 0; zoneStart = gt }
        if (Game.tabsSeen != lastTabs) { lastTabs = Game.tabsSeen; log("tab", "메뉴 열림 " + Game.TAB_NAME[Game.TAB_ORDER[Game.tabsSeen.coerceIn(0, 5)]]) }
        if (Game.owned.size != lastOwned) { val nw = Game.owned.size > lastOwned; lastOwned = Game.owned.size; if (nw) log("join", "동료·영웅이 늘었어요") }
        val dn = Journal.dayNow(); if (dn != lastDay) { lastDay = dn; val og = Game.gps * 8 * 3600 * .5; Game.gold += og; log("day", (dn + 1).toString() + "일째 시작 · 자리 비운 8시간 골드 +" + Game.fmt(og)); Meet.check() }
        if (!gateShown && Game.dayGate()) { gateShown = true; log("gate", "오늘은 여기까지 (" + (Game.zone + 1) + "구역 보스는 내일)"); onGate?.invoke() }
        botT += dt; snapT += dt
        if (botT >= 10) { botT = 0.0
            val n = Game.buyAll(); if (n > 0) { buys += n; lastBuy = gt }
            var k = 0; while (k < 50 && Tree.NODES.any { Tree.buy(it) }) k++
        }
        dmgT += dt
        if (snapT >= 60) { snapT = 0.0; log("snap", "살 것 없이 지난 시간 " + hms(gt - lastBuy) + " · 초당 피해 " + Game.fmt(dmgSum / kotlin.math.max(1.0, dmgT)) + " · 보스 체력 " + Game.fmt(Game.mHp(Game.zone * 10 + 9) * 9)); dmgSum = 0.0; dmgT = 0.0 }
    }
}
