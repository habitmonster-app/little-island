package com.dicemarch.game

import org.json.JSONArray
import org.json.JSONObject
import kotlin.math.min
import kotlin.random.Random

/**
 * 진화 주사위: 영웅마다 6면 주사위. 보스를 잡을 때마다 파티가 함께 굴려서
 * 나온 면의 진화가 +1 (끝없이). ★전설면이 6개 쌓이면 각성하고 다시 처음부터 쌓아요.
 */
object Dice {
    class Face(val k: String, val nm: String, val col: Int, val desc: String)
    val FACES = linkedMapOf(
        "atk" to Face("atk", "공격", 0xFFFF7A6E.toInt(), "이 영웅 피해 +10%"),
        "spd" to Face("spd", "속도", 0xFF7EE0D0.toInt(), "이 영웅 공격 속도 +4%"),
        "hp" to Face("hp", "체력", 0xFF7EE08A.toInt(), "파티 체력 +3%"),
        "sk" to Face("sk", "특성", 0xFFC9A2FF.toInt(), "피해 +5%, 변신 기술 +20%"),
        "gold" to Face("gold", "골드", 0xFFFFD23F.toInt(), "골드 +4%"),
        "crit" to Face("crit", "치명", 0xFFFF9A3C.toInt(), "치명타 확률 +3%"),
        "star" to Face("star", "★전설", 0xFFFFE9A0.toInt(), "피해 +5%, 6개면 각성"),
    )
    const val AWAKE_NEED = 6
    val AW_NAMES = listOf("", "각성", "2차 각성", "3차 각성", "초월", "신화")
    /** 각성 단계별 오라 색 (glow_spark 줄: 3 파랑, 1 초록, 2 보라, 0 주황, 4 금빛) */
    val AW_ROWS = intArrayOf(3, 1, 2, 0, 4)

    val faces = HashMap<String, Array<String>>()     // 바꾼 면 (없으면 기본)
    val evo = HashMap<String, HashMap<String, Int>>() // 면별 진화 단계
    val aw = HashMap<String, Int>()                  // 각성 단계
    val lock = HashMap<String, Int>()                // 다음 굴림에 고정할 면 번호
    var rolls = 0
    var ver = 0

    /** 영웅 성격에 맞춘 기본 6면 (6번 눈은 늘 ★전설) */
    fun baseFaces(h: Data.Hero): Array<String> {
        val f = arrayOf("atk", "spd", "hp", "sk", "gold", "star")
        val extra = ArrayList<String>()
        if (h.dp >= 6) extra.add("atk")
        if (h.ar > 0 || h.dp >= 10) extra.add("crit")
        if (h.hp >= 120) extra.add("hp")
        if (h.mg >= 15) extra.add("gold")
        if (h.sp > 0 || h.cd >= 1.8) extra.add("spd")
        if (h.xp > 0 || h.f >= 1.2) extra.add("sk")
        if (extra.isEmpty()) extra.add("crit")
        // 바꿀 자리: 골드 → 체력 순서 (특화와 겹치지 않게)
        val slots = mutableListOf(4, 2, 1, 0).filter { f[it] !in extra }.toMutableList()
        for (e in extra.distinct().take(2)) { val s = slots.removeFirstOrNull() ?: break; f[s] = e }
        return f
    }
    fun facesOf(id: String) = faces[id] ?: baseFaces(Data.heroById[id]!!)
    fun lvOf(id: String, k: String) = evo[id]?.get(k) ?: 0
    fun total(id: String) = evo[id]?.filterKeys { it != "star" }?.values?.sum() ?: 0
    fun awOf(id: String) = aw[id] ?: 0
    fun awMul(id: String) = 1 + .5 * awOf(id)
    fun awName(id: String) = AW_NAMES[min(awOf(id), AW_NAMES.size - 1)].let { if (awOf(id) >= AW_NAMES.size) it + " " + (awOf(id) - AW_NAMES.size + 2) else it }

    // ---------- 능력치에 주는 효과 ----------
    fun dmgMul(id: String): Double { val a = awMul(id); return (1 + .10 * lvOf(id, "atk") * a) * (1 + .05 * lvOf(id, "sk") * a) * (1 + .05 * lvOf(id, "star") * a) * (1 + .5 * awOf(id)) }
    fun spdMul(id: String) = 1 + .04 * lvOf(id, "spd") * awMul(id)
    fun skMul(id: String) = 1 + .2 * lvOf(id, "sk") * awMul(id)
    fun crit(id: String) = min(.6, .03 * lvOf(id, "crit") * awMul(id))
    fun hpMul() = 1 + Game.party.sumOf { .03 * lvOf(it, "hp") * awMul(it) }
    fun goldMul() = 1 + Game.party.sumOf { .04 * lvOf(it, "gold") * awMul(it) }

    // ---------- 결정으로 손대기 ----------
    fun changeCost(id: String) = 60.0 + 20 * (faces[id]?.let { cur -> cur.indices.count { cur[it] != baseFaces(Data.heroById[id]!!)[it] } } ?: 0)
    const val LOCK_COST = 40.0
    fun change(id: String, idx: Int, k: String): Boolean {
        if (idx == 5 || k == "star") return false
        val c = changeCost(id); if (Game.crystals < c) return false
        Game.crystals -= c; val f = facesOf(id).copyOf(); f[idx] = k; faces[id] = f; ver++; Game.save(); return true
    }
    fun setLock(id: String, idx: Int): Boolean {
        if (lock[id] == idx) { lock.remove(id); Game.crystals += LOCK_COST; ver++; Game.save(); return true }
        if (lock.containsKey(id)) { lock[id] = idx; ver++; Game.save(); return true }
        if (Game.crystals < LOCK_COST) return false
        Game.crystals -= LOCK_COST; lock[id] = idx; ver++; Game.save(); return true
    }

    // ---------- 굴림 ----------
    class Result(val ids: List<String>, val eyes: List<Int>, val gains: List<Int>, val combo: String, val comboCol: Int, val cry: Double, val awoke: List<String>)

    fun roll(): Result? {
        val ids = Game.party.take(3)
        if (ids.isEmpty()) return null
        val eyes = ids.map { id -> lock.remove(id)?.let { it + 1 } ?: (Random.nextInt(6) + 1) }
        val n = ids.size
        val counts = eyes.groupingBy { it }.eachCount()
        val sorted = eyes.sorted()
        var combo = "꽝"; var col = 0xFFBFBFD0.toInt(); var cry = 5.0
        val gains = MutableList(n) { 1 }
        when {
            n == 3 && counts.size == 1 && eyes[0] == 6 -> { combo = "전설 트리플!!"; col = 0xFFFFE9A0.toInt(); cry = 300.0; for (i in 0 until n) gains[i] = 3 }
            n == 3 && counts.size == 1 -> { combo = "트리플!"; col = 0xFFFF7AD9.toInt(); cry = 100.0; for (i in 0 until n) gains[i] = 3 }
            n == 3 && sorted[1] == sorted[0] + 1 && sorted[2] == sorted[1] + 1 -> { combo = "스트레이트!"; col = 0xFF7EC8FF.toInt(); cry = 40.0; for (i in 0 until n) gains[i] = 2 }
            counts.values.any { it >= 2 } -> { combo = "페어"; col = 0xFF7EE08A.toInt(); cry = 15.0; val e = counts.entries.first { it.value >= 2 }.key; for (i in 0 until n) if (eyes[i] == e) gains[i] = 2 }
        }
        val awoke = ArrayList<String>()
        for (i in 0 until n) {
            val id = ids[i]; val k = facesOf(id)[eyes[i] - 1]
            val m = evo.getOrPut(id) { HashMap() }
            m[k] = (m[k] ?: 0) + gains[i]
            if (k == "star") while ((m["star"] ?: 0) >= AWAKE_NEED) { m["star"] = (m["star"] ?: 0) - AWAKE_NEED; aw[id] = awOf(id) + 1; awoke.add(id) }
        }
        Game.crystals += cry; rolls++; ver++; Game.heroVer++
        Game.save()
        return Result(ids, eyes, gains, combo, col, cry, awoke)
    }

    // ---------- 저장 ----------
    fun toJson(): JSONObject {
        val o = JSONObject()
        o.put("f", JSONObject().apply { for ((k, v) in faces) put(k, JSONArray(v.toList())) })
        o.put("e", JSONObject().apply { for ((k, v) in evo) put(k, JSONObject(v as Map<*, *>)) })
        o.put("a", JSONObject(aw as Map<*, *>)); o.put("l", JSONObject(lock as Map<*, *>)); o.put("r", rolls)
        return o
    }
    fun fromJson(o: JSONObject?) {
        faces.clear(); evo.clear(); aw.clear(); lock.clear(); rolls = 0
        if (o == null) return
        o.optJSONObject("f")?.let { f -> for (k in f.keys()) { val a = f.getJSONArray(k); if (a.length() == 6 && Data.heroById.containsKey(k)) faces[k] = Array(6) { a.getString(it) } } }
        o.optJSONObject("e")?.let { e -> for (k in e.keys()) { val m = HashMap<String, Int>(); val x = e.getJSONObject(k); for (f in x.keys()) m[f] = x.getInt(f); evo[k] = m } }
        o.optJSONObject("a")?.let { a -> for (k in a.keys()) aw[k] = a.getInt(k) }
        o.optJSONObject("l")?.let { a -> for (k in a.keys()) lock[k] = a.getInt(k) }
        rolls = o.optInt("r")
    }
}
