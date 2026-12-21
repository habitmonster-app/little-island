package com.dicemarch.game

import android.content.Context
import org.json.JSONObject

/** assets/data.json: 다이스 서바이버에서 뽑은 캐릭터·장비·보스 기술 (방치형에 맞게 조금 다듬음). */
object Data {
    class Hero(
        val id: String, val nm: String, val cls: String, val line: String,
        val wn: String, val wtk: String, val ess: Int, val f: Double, val cd: Double, val aoe: Boolean,
        val hp: Double, val dp: Double, val cr: Double, val ar: Double, val mg: Double, val xp: Double, val sp: Double,
        val bonus: String, val ua: String, val uad: String,
        val tf: String, val ck: String, val cv: Double, val ct: String, val sk: String, val scd: Double, val sx: Double,
        val pc: IntArray, val stc: IntArray, val idx: Int)
    class ItemDef(val key: String, val slot: String, val slotKo: String, val g: Int, val nm: String, val ic: String,
                  val m: String, val mv: Double, val u: String, val uv: Double, val ro: Int)
    class Grade(val g: String, val color: Int, val mul: Double, val w: Double, val ro: Int)
    class Stat(val nm: String, val unit: String, val base: Double)
    class BossSkill(val nm: String, val desc: String, val mul: Double, val every: Double)

    val heroes = ArrayList<Hero>()
    val heroById = HashMap<String, Hero>()
    val items = ArrayList<ItemDef>()
    val itemByKey = HashMap<String, ItemDef>()
    val grades = ArrayList<Grade>()
    val stats = LinkedHashMap<String, Stat>()
    val slots = ArrayList<Pair<String, String>>()
    var enh = DoubleArray(10) { 1.0 }
    val bosses = HashMap<String, BossSkill>()
    /** 몬스터 동료: 일반 몬스터 36종이 영웅과 같은 틀(Hero)로 들어와요. id 는 "m_" + 몬스터 이름. 영웅 목록(heroes)에는 안 넣어요 */
    val mates = ArrayList<Hero>()
    fun isMate(id: String) = id.startsWith("m_")
    private var loaded = false

    fun load(c: Context) {
        if (loaded) return; loaded = true
        val o = JSONObject(c.assets.open("data.json").bufferedReader(Charsets.UTF_8).use { it.readText() })
        val hs = o.getJSONArray("heroes")
        for (i in 0 until hs.length()) {
            val h = hs.getJSONObject(i)
            fun ia(k: String) = h.getJSONArray(k).let { a -> IntArray(a.length()) { a.getInt(it) } }
            val hero = Hero(h.getString("id"), h.getString("nm"), h.getString("cls"), h.optString("line"),
                h.getString("wn"), h.getString("wtk"), h.getInt("ess"), h.getDouble("f"), h.getDouble("cd"), h.getBoolean("aoe"),
                h.getDouble("hp"), h.getDouble("dp"), h.getDouble("cr"), h.getDouble("ar"), h.getDouble("mg"), h.getDouble("xp"), h.getDouble("sp"),
                h.getString("bonus"), h.getString("ua"), h.getString("uad"),
                h.getString("tf"), h.getString("ck"), h.getDouble("cv"), h.getString("ct"), h.getString("sk"), h.getDouble("scd"), h.getDouble("sx"),
                ia("pc"), ia("stc"), i)
            heroes.add(hero); heroById[hero.id] = hero
        }
        val its = o.getJSONArray("items")
        for (i in 0 until its.length()) {
            val t = its.getJSONObject(i)
            val d = ItemDef(t.getString("k"), t.getString("s"), t.getString("sk"), t.getInt("g"), t.getString("nm"), t.getString("ic"),
                t.getString("m"), t.getDouble("mv"), t.getString("u"), t.getDouble("uv"), t.getInt("ro"))
            items.add(d); itemByKey[d.key] = d
        }
        val gs = o.getJSONArray("grades")
        for (i in 0 until gs.length()) { val g = gs.getJSONObject(i); grades.add(Grade(g.getString("g"), android.graphics.Color.parseColor(g.getString("c")), g.getDouble("m"), g.getDouble("w"), g.getInt("ro"))) }
        val st = o.getJSONObject("stats")
        for (k in st.keys()) { val s = st.getJSONObject(k); stats[k] = Stat(s.getString("nm"), s.getString("u"), s.getDouble("b")) }
        val sl = o.getJSONArray("slots")
        for (i in 0 until sl.length()) { val s = sl.getJSONObject(i); slots.add(Pair(s.getString("id"), s.getString("nm"))) }
        val e = o.getJSONArray("enh"); enh = DoubleArray(e.length()) { e.getDouble(it) }
        val bs = o.getJSONObject("bosses")
        for (k in bs.keys()) { val b = bs.getJSONObject(k); bosses[k] = BossSkill(b.getString("nm"), b.getString("desc"), b.getDouble("mul"), b.getDouble("ev")) }
        // 구역마다 다른 보너스: 초원 이동, 독숲 공격 속도, 사막 골드, 서리 체력, 용암 피해, 묘지 경험치
        val bon = listOf("이동 속도 +6%", "공격 속도 +5%", "골드 +15%", "체력 +20%", "피해 +8%", "경험치 +8%")
        for ((zi, z) in World.ZONES.withIndex()) for (m in z.n) {
            val h = Hero("m_" + m.first, m.second, z.nm + " 몬스터", "", "몸으로 부딪치기", "근접", z.c, .6, 1.2, false,
                if (zi == 3) 120.0 else 100.0, if (zi == 4) 8.0 else 0.0, if (zi == 1) 5.0 else 0.0, 0.0, if (zi == 2) 15.0 else 0.0, if (zi == 5) 8.0 else 0.0, if (zi == 0) 6.0 else 0.0,
                bon[zi], "몬스터 동료", "많이 잡다 보면 마음을 열고 따라와요. 영웅처럼 장비, 주사위, 동료 강화를 모두 쓸 수 있어요.",
                "", "none", 1e18, "", "", 3.0, 1.6, intArrayOf(100, 200, 350, 550, 800), intArrayOf(2000, 4000, 6000), 100 + mates.size)
            mates.add(h); heroById[h.id] = h
        }
    }
}
