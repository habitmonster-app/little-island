package com.dicemarch.game

import org.json.JSONArray
import org.json.JSONObject

/** 매일 새로 시작하는 것들: 오늘의 임무 3개, 무료 장비 뽑기, 무료 황금 주사위, 오늘의 현상금 보스. 자정(폰 시간)에 새로 시작 */
object Daily {
    class M(val nm: String, val need: Int, val cry: Int)
    val MISSIONS = listOf(M("보스 5마리 잡기", 5, 100), M("강화 10번 하기", 10, 100), M("몬스터 200마리 잡기", 200, 100))
    const val ALL_CRY = 300; const val ALL_BLESS = 2; const val ALL_PROTECT = 1; const val ALL_STONE = 20
    const val B_CRY = 500; const val B_BLESS = 3; const val B_PROTECT = 2; const val B_STONE = 30
    const val B_SEC = 60f

    var day = 0L
    val prog = IntArray(3); val got = BooleanArray(3)
    var allGot = false; var freeBox = false; var freeRoll = false
    /** 현상금: 0 아직 안 함, 1 이김, 2 졌음(광고 보고 다시 도전) */
    var bounty = 0

    fun today() = (System.currentTimeMillis() + java.util.TimeZone.getDefault().getOffset(System.currentTimeMillis())) / 86_400_000L
    fun check() {
        val t = today()
        if (t != day) { day = t; prog.fill(0); got.fill(false); allGot = false; freeBox = false; freeRoll = false; bounty = 0; Game.shopVer++ }
    }
    fun done(i: Int) = prog[i] >= MISSIONS[i].need
    fun add(i: Int, n: Int = 1) {
        check()
        if (n <= 0 || done(i)) return
        prog[i] = minOf(MISSIONS[i].need, prog[i] + n)
        if (done(i)) { World.toast(null, "오늘의 임무 완료 · " + MISSIONS[i].nm, 0xFFFFD76A.toInt()); Game.shopVer++ }
    }
    fun claim(i: Int): Boolean {
        check()
        if (!done(i) || got[i]) return false
        got[i] = true; Game.crystals += MISSIONS[i].cry
        World.banner("임무 보상! 결정 +" + MISSIONS[i].cry, 0xFFC9A2FF.toInt()); Game.shopVer++; Game.save()
        return true
    }
    fun canAll() = got.all { it } && !allGot
    fun claimAll(): Boolean {
        check()
        if (!canAll()) return false
        allGot = true; Game.crystals += ALL_CRY; Game.bless += ALL_BLESS; Game.protect += ALL_PROTECT; Game.stones += ALL_STONE
        World.banner("오늘의 임무 모두 완료! 결정 +" + ALL_CRY, 0xFFFFD76A.toInt()); Game.shopVer++; Game.invVer++; Game.save()
        return true
    }
    fun bountyWin() {
        bounty = 1; Journal.mark(4); Game.crystals += B_CRY; Game.bless += B_BLESS; Game.protect += B_PROTECT; Game.stones += B_STONE
        Game.shopVer++; Game.invVer++; Game.save()
    }
    fun bountyLost() { if (bounty != 1) bounty = 2; Game.shopVer++; Game.save() }
    /** 지금 받을 수 있는 보상·할 수 있는 일의 개수 (강화 탭 맨 위 줄에 보여 줘요) */
    fun waiting(): Int {
        check()
        var n = 0
        for (i in 0..2) if (done(i) && !got[i]) n++
        if (canAll()) n++
        if (!freeBox) n++
        if (!freeRoll) n++
        if (bounty == 0) n++
        return n
    }

    fun toJson() = JSONObject().apply {
        put("d", day); put("p", JSONArray(prog.toList())); put("g", JSONArray(got.toList())); put("a", allGot); put("fb", freeBox); put("fr", freeRoll); put("b", bounty)
    }
    fun fromJson(o: JSONObject?) {
        if (o == null) return
        day = o.optLong("d")
        o.optJSONArray("p")?.let { for (i in 0 until minOf(3, it.length())) prog[i] = it.optInt(i) }
        o.optJSONArray("g")?.let { for (i in 0 until minOf(3, it.length())) got[i] = it.optBoolean(i) }
        allGot = o.optBoolean("a"); freeBox = o.optBoolean("fb"); freeRoll = o.optBoolean("fr"); bounty = o.optInt("b")
    }
}
