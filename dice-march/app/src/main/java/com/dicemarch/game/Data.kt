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
    class MateAtk(val st: Char, val nm: String, val desc: String, val mul: Double, val hits: Int, val psn: Double, val frz: Float, val splash: Double, val col: Int)
    val mateAtk = HashMap<String, MateAtk>()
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
        // 몬스터 동료 고유 공격 (2026-12-22). 방식: d 몸으로 날아가 부딪침, n 침·가시, o 구슬, t 포물선 던지기, f 불덩이. 수치는 대략 공격 한 번 값이 비슷하게 잡은 것
        fun A(k: String, st: Char, nm: String, desc: String, mul: Double, hits: Int = 1, psn: Double = 0.0, frz: Float = 0f, splash: Double = 0.0, col: Int = 0xFFFFFFFF.toInt()) { mateAtk[k] = MateAtk(st, nm, desc, mul, hits, psn, frz, splash, col) }
        A("slime", 'd', "통통 박치기", "몸을 날려 맨 앞 적에게 부딪쳐요.", 1.0)
        A("blue_slime", 'd', "물컹 박치기", "부딪친 적을 잠깐 굳게 해요.", .85, frz = .4f)
        A("goblin", 't', "돌팔매", "돌을 높이 던져요. 옆의 적도 조금 맞아요.", .9, splash = .4, col = 0xFF9A9186.toInt())
        A("goblin_spear", 'n', "창 던지기", "창을 곧게 던져 한 마리를 세게 찔러요.", 1.15, col = 0xFFD9C7A3.toInt())
        A("wolf", 'd', "두 번 물기", "달려들어 빠르게 두 번 물어요.", .55, hits = 2)
        A("goblin_shaman", 'o', "주술 구슬", "번개 구슬을 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFFFE066.toInt())
        A("mushroom", 'n', "포자 날리기", "포자를 날려 3초 동안 독을 걸어요.", .7, psn = .25, col = 0xFFD9B38C.toInt())
        A("poison_mushroom", 'n', "독 포자", "약하게 맞히지만 독이 세요.", .5, psn = .4, col = 0xFFB06BE0.toInt())
        A("spider", 'n', "거미줄 침", "거미줄을 쏴서 적을 잠깐 묶어요.", .85, frz = .5f, col = 0xFFEDEDED.toInt())
        A("toxic_frog", 't', "독 침 뱉기", "독을 높이 뱉어요. 옆의 적도 맞고 독에 걸려요.", .6, psn = .2, splash = .4, col = 0xFF7EE08A.toInt())
        A("moth", 'o', "독가루", "독가루 구슬을 날려 독을 걸어요.", .75, psn = .25, col = 0xFFC9A2FF.toInt())
        A("maneater_flower", 'd', "덥석 물기", "크게 한 입 물어요. 느리지만 세요.", 1.15)
        A("scorpion", 'n', "독침 쏘기", "꼬리 독침을 쏴서 독을 걸어요.", .7, psn = .25, col = 0xFFE0A84A.toInt())
        A("jackal", 'd', "두 번 물기", "달려들어 빠르게 두 번 물어요.", .55, hits = 2)
        A("mummy", 'o', "붕대 저주", "저주 구슬로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFFE8DDB5.toInt())
        A("snake", 'n', "독니", "독니를 날려요. 독이 세요.", .55, psn = .35, col = 0xFF7EE08A.toInt())
        A("soldier_ant", 't', "모래알 던지기", "모래 덩이를 던져요. 옆의 적도 조금 맞아요.", .9, splash = .4, col = 0xFFE0C27A.toInt())
        A("rat", 'd', "잽싼 박치기", "작게 세 번 빠르게 부딪쳐요.", .37, hits = 3)
        A("snow_rabbit", 'd', "깡충 박치기", "깡충 뛰어 부딪쳐요.", 1.0)
        A("snowman", 't', "눈덩이", "눈덩이를 던져 적을 잠깐 얼려요.", .8, frz = .5f, splash = .3, col = 0xFFF2F8FF.toInt())
        A("frost_wolf", 'd', "서리 물기", "두 번 물고 적을 잠깐 얼려요.", .48, hits = 2, frz = .3f)
        A("ice_golem", 'n', "얼음 조각", "얼음 조각을 쏴서 적을 얼려요.", .8, frz = .6f, col = 0xFF8FE4FF.toInt())
        A("penguin", 'd', "배 미끄럼", "배로 미끄러져 부딪쳐요.", 1.0)
        A("yeti", 't', "큰 눈덩이", "큰 눈덩이를 던져요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFDCEBFF.toInt())
        A("fire_slime", 'd', "불똥 박치기", "부딪친 적을 3초 동안 태워요.", .75, psn = .2)
        A("lava_crab", 't', "용암 방울", "용암을 던져요. 옆의 적도 맞고 불이 붙어요.", .65, psn = .15, splash = .4, col = 0xFFFF7A3A.toInt())
        A("magma_blob", 'f', "용암 덩이", "큰 불덩이예요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFFF7A3A.toInt())
        A("salamander", 'f', "불 뿜기", "불덩이로 적을 3초 동안 태워요.", .7, psn = .3, col = 0xFFFFA64A.toInt())
        A("imp", 'o', "작은 불구슬", "불구슬을 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFFF6B5A.toInt())
        A("hellhound", 'd', "불 물기", "두 번 물고 적을 태워요.", .45, hits = 2, psn = .2)
        A("skeleton", 't', "뼈다귀 던지기", "뼈를 던져요. 옆의 적도 조금 맞아요.", .9, splash = .4, col = 0xFFEDE6D2.toInt())
        A("zombie", 'd', "덥석 물기", "크게 한 입 물어요. 느리지만 세요.", 1.15)
        A("ghost", 'o', "서늘한 혼불", "혼불로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFF9FD8FF.toInt())
        A("ghoul", 'd', "두 번 할퀴기", "달려들어 빠르게 두 번 할퀴어요.", .55, hits = 2)
        A("wraith", 'o', "원혼 구슬", "원혼 구슬을 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFC9A2FF.toInt())
        A("tombstone", 't', "묘비 조각", "묘비 조각을 던져요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFF8C8C9A.toInt())
        val way = mapOf('d' to "몸으로 부딪치기", 'n' to "침 쏘기", 'o' to "구슬 쏘기", 't' to "높이 던지기", 'f' to "불덩이")
        val bon = listOf("이동 속도 +6%", "공격 속도 +5%", "골드 +15%", "체력 +20%", "피해 +8%", "경험치 +8%")
        for ((zi, z) in World.ZONES.withIndex()) for (m in z.n) {
            val ma = mateAtk[m.first]
            val h = Hero("m_" + m.first, m.second, z.nm + " 몬스터", "", ma?.nm ?: "몸으로 부딪치기", way[ma?.st] ?: "근접", z.c, .6, 1.2, false,
                if (zi == 3) 120.0 else 100.0, if (zi == 4) 8.0 else 0.0, if (zi == 1) 5.0 else 0.0, 0.0, if (zi == 2) 15.0 else 0.0, if (zi == 5) 8.0 else 0.0, if (zi == 0) 6.0 else 0.0,
                bon[zi], ma?.nm ?: "몬스터 동료", ma?.desc ?: "",
                "", "none", 1e18, "", "", 3.0, 1.6, intArrayOf(100, 200, 350, 550, 800), intArrayOf(2000, 4000, 6000), 100 + mates.size)
            mates.add(h); heroById[h.id] = h
        }
    }
}
