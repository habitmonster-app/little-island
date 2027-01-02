package com.dicemarch.game

import org.json.JSONObject

/**
 * 영웅 만나기 (2027-01-01 사용자: "영웅을 모집하는 게 다 돈이니까 특별할 게 없어", "다른 조건들로 영웅 소집이 됐으면" → '둘 다 섞기').
 * 골드로 사는 영입은 없어요. 이미 모은 영웅은 그대로예요.
 *  - 길에서 만나는 영웅 12명: 구역에 들어서면 부탁이 생겨요(영웅 메뉴에서 봐요). 부탁을 들어주면 합류해요. 한 번에 한 명씩.
 *    2027-01-02 사용자: 전투 화면의 검은 그림자·물음표·부탁 글자는 아예 없애기 ("검정 그림자랑 글자 아예 없애")
 *  - 주사위로 부르는 영웅 12명: 보스·피버 주사위에서 같은 색이 나오면 그 색 부름 칸이 차요 (페어 +1, 트리플 +3, 황금은 모든 색).
 *    5칸이 차면 그 색 영웅이 찾아와요.
 */
object Meet {
    /** z = 만나는 구역 번호(0부터), k = 부탁 종류: e 정예, b 보스, p 주사위 페어, t 주사위 트리플, f 피버 타임, k 몬스터 */
    class Road(val id: String, val z: Int, val k: Char, val n: Int)
    val ROAD = listOf(
        Road("rumi", 0, 'e', 1), Road("pori", 1, 'e', 3), Road("jar", 2, 'b', 1), Road("peng", 3, 'p', 1),
        Road("magma", 4, 'f', 2), Road("nyang", 5, 'e', 1), Road("aria", 6, 't', 1), Road("bone", 7, 'b', 1),
        Road("kai", 8, 'k', 300), Road("veno", 9, 'e', 5), Road("echo", 10, 'f', 3), Road("hoya", 11, 'b', 1))
    /** 주사위 색(Dice.FACES 키) → 부르는 영웅 순서 */
    val CALL = linkedMapOf(
        "atk" to listOf("orin", "phoenix"), "crit" to listOf("lilia", "gron", "pim"), "sk" to listOf("mor", "ramu"),
        "hp" to listOf("serin", "frost", "yeti"), "spd" to listOf("gob", "volt"))
    const val CALL_NEED = 5
    private val roadBy = ROAD.associateBy { it.id }
    fun road(id: String) = roadBy[id]
    fun colorOf(id: String) = CALL.entries.firstOrNull { it.value.contains(id) }?.key

    var cur = ""        // 지금 부탁 중인 길 영웅
    var prog = 0        // 그 부탁의 진행
    val call = HashMap<String, Int>()
    var joined = ""     // 방금 합류한 영웅 (앱이 열려 있으면 크게 보여 줘요)
    var ver = 0

    /** 내일 오는 영웅: 첫날엔 검은 모습으로 "내일 만나요" 약속만, 2일째 들어오면 바로 합류해요 */
    const val PROMISE = "pori"
    fun promiseWaiting() = !Game.owned.contains(PROMISE) && Journal.dayNow() < 1 && !Game.tabFree
    fun active(): Road? = ROAD.firstOrNull { !Game.owned.contains(it.id) && it.z <= Game.zone }?.takeIf { !(it.id == PROMISE && promiseWaiting()) }
    fun waiting(c: String) = CALL[c]?.firstOrNull { !Game.owned.contains(it) }

    /** 부탁 한 줄 (영웅 목록, 새 부탁 알림) */
    fun ask(r: Road): String {
        val zn = World.ZONES[r.z]
        return when (r.k) {
            'e' -> if (r.n == 1) zn.e.second + " 잡아 주기" else "정예 " + r.n + "마리 잡기"
            'b' -> zn.b.second + " 잡아 주기"
            'p' -> "주사위 페어 보여 주기"
            't' -> "주사위 트리플 보여 주기"
            'f' -> "피버 타임 " + r.n + "번"
            else -> "몬스터 " + r.n + "마리 잡기"
        }
    }
    fun progTxt(r: Road) = if (r.n > 1) " " + Math.min(prog, r.n) + "/" + r.n else ""

    /** 구역이 바뀌거나 영웅이 합류하면 다음 부탁으로 */
    fun check(): Road? {
        val r = active()
        if (r == null) { cur = ""; return null }
        if (r.id == PROMISE && !Game.tabFree && Journal.dayNow() >= 1) { join(PROMISE, "어제 약속대로 찾아왔어요!"); return active() }
        if (r.id == cur && prog >= r.n && join(r.id, "부탁을 들어줬어요!")) return active()   // 어제 다 들어줬는데 못 온 영웅
        for (c in CALL.keys) { val w = waiting(c) ?: continue; if ((call[c] ?: 0) >= CALL_NEED && join(w, "어제 주사위 소리를 듣고 찾아왔어요!")) call[c] = 0 }
        if (r.id != cur) {
            cur = r.id; prog = 0; ver++; Game.save()
            World.banner("새 부탁: " + ask(r), 0xFFBFE6FF.toInt()); World.toast(null, "부탁을 들어주면 새 영웅이 합류해요 (영웅 메뉴에서 확인)", 0xFFBFE6FF.toInt())
        }
        return r
    }

    private fun bump(k: Char, v: Int = 1) {
        val r = check() ?: return
        if (r.k != k) return
        prog += v; ver++; if (k != 'k' || prog % 10 == 0) Game.heroVer++
        if (prog >= r.n) join(r.id, "부탁을 들어줬어요!")
    }
    fun onKill(kind: Char) { when (kind) { 'e' -> bump('e'); 'b' -> bump('b') }; bump('k') }
    fun onFever() = bump('f')

    /** 주사위 결과: kind 2 페어, 3 트리플, 4 황금 트리플. key = 맞은 색 (황금이면 "star") */
    fun onRoll(kind: Int, key: String?) {
        if (kind >= 2) bump('p')
        if (kind >= 3) bump('t')
        if (kind < 2 || key == null) return
        if (Journal.dayNow() < 1 && !Game.tabFree) return   // 주사위로 부르기는 2일째부터 (첫날은 단순하게)
        val add = if (kind >= 3) 3 else 1
        val cs = if (key == "star") CALL.keys.toList() else listOf(key)
        for (c in cs) {
            if (!CALL.containsKey(c)) continue
            val id = waiting(c) ?: continue
            val v = (call[c] ?: 0) + add
            if (v >= CALL_NEED && join(id, Dice.FACES[c]!!.el + " 주사위 소리를 듣고 찾아왔어요!")) call[c] = v - CALL_NEED
            else call[c] = Math.min(v, CALL_NEED)
        }
        // 부를 영웅이 남지 않은 색은 칸을 비워 둬요
        for (c in CALL.keys) if (waiting(c) == null) call[c] = 0
        ver++; Game.heroVer++
    }

    /** 오늘은 더 못 오지만 기다리는 영웅이 있어요 (내일 카드에 "???") */
    fun waitingTomorrow() = promiseWaiting() || (!Game.canMeet(false) && (active()?.let { prog >= it.n } == true || CALL.keys.any { (call[it] ?: 0) >= CALL_NEED && waiting(it) != null }))
    fun join(id: String, why: String): Boolean {
        val h = Data.heroById[id] ?: return false
        if (Game.owned.contains(id)) return false
        if (!Game.canMeet(false)) return false   // 오늘 몫은 찼어요: 내일 와요
        Game.meetCount(false)
        Game.owned.add(id); if (Game.canJoin(id)) Game.party.add(id)
        joined = id; Game.heroVer++; ver++
        World.banner(h.nm + " 합류!", 0xFFFFD76A.toInt()); World.toast(null, why, 0xFFFFD76A.toInt())
        World.keepArt(); World.heroHp = Game.maxHp()
        Game.save()
        check()
        return true
    }

    fun toJson(): JSONObject = JSONObject().apply {
        put("c", cur); put("p", prog)
        put("call", JSONObject().apply { call.forEach { (k, v) -> put(k, v) } })
    }
    fun fromJson(o: JSONObject?) {
        cur = ""; prog = 0; call.clear(); joined = ""
        if (o == null) return
        cur = o.optString("c"); prog = o.optInt("p")
        o.optJSONObject("call")?.let { c -> c.keys().forEach { call[it] = c.optInt(it) } }
    }
}
