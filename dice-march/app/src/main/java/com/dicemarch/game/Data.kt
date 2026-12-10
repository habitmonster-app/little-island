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
    }
}
