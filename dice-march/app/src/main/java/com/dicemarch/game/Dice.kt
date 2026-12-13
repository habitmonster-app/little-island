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
    /** c = 다이스 서바이버 주사위 색 (a/d/<c>_<눈>.png), el = 그 색 이름 */
    class Face(val k: String, val nm: String, val col: Int, val desc: String, val c: String, val el: String)
    val FACES = linkedMapOf(
        "atk" to Face("atk", "공격", 0xFFFF6A3D.toInt(), "이 영웅 피해 +10%", "red", "불꽃"),
        "spd" to Face("spd", "속도", 0xFFF5DC3C.toInt(), "이 영웅 공격 속도 +4%", "yellow", "번개"),
        "hp" to Face("hp", "체력", 0xFF5CC4FF.toInt(), "파티 체력 +3%", "blue", "서리"),
        "sk" to Face("sk", "특성", 0xFFB67BFF.toInt(), "피해 +5%, 변신 기술 +20%", "purple", "망령"),
        "crit" to Face("crit", "치명", 0xFF62D45A.toInt(), "치명타 확률 +3%", "green", "맹독"),
        "gold" to Face("gold", "경험치", 0xFF3FE0C5.toInt(), "골드 +4%, 경험치 +4%", "xp", "경험치"),
        "star" to Face("star", "★황금", 0xFFFFC94A.toInt(), "피해 +5%, 6개면 각성. 족보에서 어느 색으로도 쳐 줘요", "gold", "황금"),
    )
    /** 면 그림 이름 (눈 = 면 번호 + 1, 원작과 같은 규칙) */
    fun img(k: String, idx: Int): String { val c = FACES[k]!!.c; return if (c == "gold" || c == "xp") "d/$c" else "d/${c}_${idx + 1}" }
    fun glow(k: String) = "d/glow_" + FACES[k]!!.c.let { if (it == "xp") "blue" else it }
    const val AWAKE_NEED = 6
    val AW_NAMES = listOf("", "각성", "2차 각성", "3차 각성", "초월", "신화")
    /** 각성 단계별 오라 색 (glow_spark 줄: 3 파랑, 1 초록, 2 보라, 0 주황, 4 금빛) */
    val AW_ROWS = intArrayOf(3, 1, 2, 0, 4)

    val faces = HashMap<String, Array<String>>()     // 바꾼 면 (없으면 기본)
    val evo = HashMap<String, HashMap<String, Int>>() // 면별 진화 단계
    val aw = HashMap<String, Int>()                  // 각성 단계
    val lock = HashMap<String, Int>()                // 다음 굴림에 고정할 면 번호
    var rolls = 0
    var forceKind: String? = null   // 화면 확인용: 다음 굴림을 이 면으로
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
    /** kind: 3 트리플, 4 황금 트리플, 2 페어, 0 꽝. held = 고정해서 안 구른 칸 */
    class Result(val ids: List<String>, val eyes: List<Int>, val gains: List<Int>, val combo: String, val comboCol: Int, val cry: Double, val awoke: List<String>, val kind: Int, val held: List<Boolean>, val match: List<Boolean>)

    fun roll(): Result? {
        val ids = Game.party.take(3)
        if (ids.isEmpty()) return null
        val held = ids.map { lock.containsKey(it) }
        val fk = forceKind; forceKind = null
        val eyes = ids.map { id -> lock.remove(id)?.let { it + 1 } ?: fk?.let { k -> facesOf(id).indexOf(k).let { if (it < 0) 6 else it + 1 } } ?: (Random.nextInt(6) + 1) }
        val n = ids.size
        val ks = ids.mapIndexed { i, id -> facesOf(id)[eyes[i] - 1] }
        // 원작 규칙: 색이 같으면 족보, ★황금은 어느 색으로도 쳐 줌
        val stars = ks.count { it == "star" }
        val best = ks.filter { it != "star" }.groupingBy { it }.eachCount().maxByOrNull { it.value }
        val same = (best?.value ?: 0) + stars
        var combo = "꽝"; var col = 0xFFBFBFD0.toInt(); var cry = 5.0; var kind = 0
        val gains = MutableList(n) { 1 }; val match = MutableList(n) { false }
        when {
            n == 3 && stars == 3 -> { combo = "황금 트리플!!"; col = 0xFFFFC94A.toInt(); cry = 300.0; kind = 4; for (i in 0 until n) { gains[i] = 3; match[i] = true } }
            n == 3 && same == 3 -> { val f = FACES[best!!.key]!!; combo = f.el + " 트리플!"; col = f.col; cry = 100.0; kind = 3; for (i in 0 until n) { gains[i] = 3; match[i] = true } }
            same >= 2 -> { val k = best?.takeIf { it.value + stars >= 2 }?.key; combo = (if (k != null) FACES[k]!!.el + " " else "") + "페어!"; col = if (k != null) FACES[k]!!.col else 0xFFFFC94A.toInt(); cry = 15.0; kind = 2
                for (i in 0 until n) if (ks[i] == "star" || ks[i] == k) { gains[i] = 2; match[i] = true } }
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
        return Result(ids, eyes, gains, combo, col, cry, awoke, kind, held, match)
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
