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
    /** 몬스터 동료: 일반 몬스터 72종(1~12구역)이 영웅과 같은 틀(Hero)로 들어와요. id 는 "m_" + 몬스터 이름. 영웅 목록(heroes)에는 안 넣어요 */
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
        // 7~12구역 몬스터 (2026-12-27). 적으로 나올 때도 이 기술을 써요 (World.enemySkill)
        A("crystal_slime", 'd', "수정 박치기", "단단한 몸으로 부딪쳐 적을 잠깐 굳게 해요.", .9, frz = .3f)
        A("cave_bat", 'd', "초음파 물기", "날아들어 빠르게 두 번 물어요.", .5, hits = 2)
        A("kobold", 't', "곡괭이 던지기", "곡괭이를 높이 던져요. 옆의 적도 조금 맞아요.", .9, splash = .4, col = 0xFFB8C8D8.toInt())
        A("gem_spider", 'n', "보석 가시", "빛나는 가시를 쏴서 적을 잠깐 묶어요.", .85, frz = .4f, col = 0xFF8AF0FF.toInt())
        A("crystal_ant", 'n', "수정 조각", "수정 조각을 곧게 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFC9A2FF.toInt())
        A("crystal_golem", 't', "수정 바위", "수정 바위를 던져요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFB87AF0.toInt())
        A("sea_slime", 'd', "물방울 박치기", "부딪친 적을 잠깐 굳게 해요.", .85, frz = .4f)
        A("sea_crab", 'd', "집게 꼬집기", "집게로 두 번 꼬집어요.", .55, hits = 2)
        A("jellyfish", 'o', "찌릿 구슬", "전기 구슬로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFFFFB0F0.toInt())
        A("fishman", 'n', "작살 던지기", "작살을 곧게 던져 한 마리를 세게 찔러요.", 1.15, col = 0xFFE8F0F4.toInt())
        A("sea_snake", 'n', "바다 독니", "독니를 날려요. 독이 세요.", .55, psn = .35, col = 0xFF6AD8C8.toInt())
        A("pirate_skeleton", 't', "폭탄 던지기", "작은 폭탄을 던져요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFF4A4A5A.toInt())
        A("cloud_slime", 'd', "몽실 박치기", "구름 몸으로 통 튀어 부딪쳐요.", 1.0)
        A("harpy", 'd', "깃털 할퀴기", "날아들어 세 번 빠르게 할퀴어요.", .37, hits = 3)
        A("wind_spirit", 'o', "바람 구슬", "바람 구슬을 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFA8F0F8.toInt())
        A("storm_moth", 'o', "번개 가루", "번개 가루로 적을 잠깐 굳게 해요.", .85, frz = .4f, col = 0xFFFFE24A.toInt())
        A("sky_wolf", 'd', "바람 물기", "달려들어 빠르게 두 번 물어요.", .55, hits = 2)
        A("storm_imp", 'n', "번개 창", "번개 창을 곧게 던져요. 한 마리에게 세요.", 1.15, col = 0xFFFFE24A.toInt())
        A("bog_slime", 'd', "진흙 박치기", "부딪친 적에게 독을 걸어요.", .75, psn = .2)
        A("leech", 'd', "피 빨기", "달라붙어 세 번 빨아요.", .37, hits = 3)
        A("bog_frog", 't', "늪물 뱉기", "늪물을 높이 뱉어요. 옆의 적도 맞고 독에 걸려요.", .6, psn = .2, splash = .4, col = 0xFF9AB84A.toInt())
        A("plague_rat", 'd', "역병 물기", "물어서 독을 걸어요.", .7, psn = .25)
        A("swamp_ghoul", 'd', "늪 할퀴기", "달려들어 빠르게 두 번 할퀴어요.", .55, hits = 2)
        A("will_wisp", 'o', "도깨비 불꽃", "초록 불꽃으로 적을 3초 동안 태워요.", .75, psn = .3, col = 0xFF9AF06A.toInt())
        A("shadow_goblin", 't', "그림자 돌", "그림자 돌을 던져요. 옆의 적도 조금 맞아요.", .9, splash = .4, col = 0xFF6A5A8A.toInt())
        A("shadow_wolf", 'd', "그림자 물기", "그림자에서 뛰쳐나와 두 번 물어요.", .55, hits = 2)
        A("dark_knight", 'd', "암흑 베기", "크게 한 번 베어요. 느리지만 세요.", 1.2)
        A("gargoyle", 't', "돌 날개 바람", "돌 조각을 날려요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFF8A8A94.toInt())
        A("shade", 'o', "망령 구슬", "망령 구슬로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFFFF6A6A.toInt())
        A("vampire_bat", 'd', "흡혈", "날아들어 세 번 빠르게 물어요.", .37, hits = 3)
        A("stone_guard", 'd', "석상 내려치기", "무거운 칼로 크게 내려쳐요.", 1.2)
        A("living_armor", 'n', "창 찌르기", "창을 곧게 던져 한 마리를 세게 찔러요.", 1.15, col = 0xFFDFEAF4.toInt())
        A("tower_mage", 'o', "별빛 구슬", "별빛 구슬을 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFFFE27A.toInt())
        A("gold_slime", 'd', "황금 박치기", "번쩍이는 몸으로 부딪쳐요.", 1.0)
        A("star_wisp", 'o', "별 조각", "별 조각으로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFFF8E8A8.toInt())
        A("rune_bat", 'f', "룬 불덩이", "룬 불덩이를 날려요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFF8AF0FF.toInt())
        // 2026-12-28 탑 안: 무너진 회랑 · 잠든 서고 · 태엽 시계탑
        A("dust_slime", 'd', "먼지 박치기", "먼지를 일으키며 부딪쳐요.", 1.0)
        A("ruin_rat", 'd', "갉아 물기", "달려들어 빠르게 두 번 갉아요.", .55, hits = 2)
        A("stone_bat", 't', "돌 부스러기", "돌 조각을 떨어뜨려요. 옆의 적도 조금 맞아요.", .9, splash = .4, col = 0xFF9A9AA4.toInt())
        A("skel_guard", 'n', "녹슨 창 던지기", "녹슨 창을 곧게 던져 한 마리를 세게 찔러요.", 1.15, col = 0xFFB8B0A0.toInt())
        A("rubble_golem", 't', "돌덩이 던지기", "큰 돌덩이를 높이 던져요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFF8A8478.toInt())
        A("chain_ghost", 'o', "사슬 구슬", "사슬 구슬로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFF8ADCFF.toInt())
        A("ink_slime", 'o', "잉크 방울", "잉크 방울을 뱉어 서서히 아프게 해요.", .6, psn = .5, col = 0xFF5A5AA8.toInt())
        A("page_moth", 'n', "종이 날개", "날카로운 종이 조각을 날려요.", 1.1, col = 0xFFF0E4C4.toInt())
        A("scroll_snake", 'd', "두루마리 휘감기", "몸을 휘감아 세 번 조여요.", .37, hits = 3)
        A("lib_ghost", 'o', "쉿! 구슬", "조용히 하라는 구슬로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFFFFE27A.toInt())
        A("candle_imp", 'f', "촛불 불씨", "촛불 불씨를 날려요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFFFB84A.toInt())
        A("rune_spider", 'n', "룬 거미줄", "빛나는 거미줄 침을 쏴요. 서서히 아파요.", .7, psn = .4, col = 0xFF6AF0C8.toInt())
        A("oil_slime", 'o', "기름 방울", "끈적한 기름으로 적을 잠깐 굳게 해요.", .85, frz = .4f, col = 0xFF6A6A4A.toInt())
        A("brass_crab", 'd', "놋쇠 집게", "놋쇠 집게로 두 번 집어요.", .55, hits = 2)
        A("clock_spider", 'n', "태엽 침", "태엽 침을 곧게 쏴 한 마리를 세게 찔러요.", 1.15, col = 0xFF5AF0E0.toInt())
        A("steam_hound", 'd', "증기 돌진", "증기를 뿜으며 들이받아요.", 1.1)
        A("tin_soldier", 'n', "양철 창", "양철 창을 던져 한 마리를 세게 찔러요.", 1.15, col = 0xFFD8E0E8.toInt())
        A("spark_wisp", 'f', "불꽃 튀기기", "불꽃을 날려요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFFFB84A.toInt())
        // 2027-01-03 새 길 1묶음 (RoadMon, tools/monpix5.py): 단풍 숲길 · 구름 위 산길 · 반딧불 갈대늪 · 달빛 바닷가 · 밤바다 뱃길 · 등불 동굴
        A("acorn_sprite", 'd', "도토리 박치기", "몸을 동그랗게 굴려 부딪쳐요.", 1.0)
        A("maple_fox", 'o', "여우불", "단풍빛 여우불로 적을 3초 동안 태워요.", .75, psn = .3, col = 0xFFFF9A4A.toInt())
        A("leaf_hedgehog", 'd', "가시 구르기", "몸을 말아 굴러가 세 번 찔러요.", .37, hits = 3)
        A("moon_owl", 'o', "달빛 깃털", "달빛 깃털로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFFFFF0C0.toInt())
        A("goat_warrior", 'n', "산양 창 던지기", "창을 곧게 던져 한 마리를 세게 찔러요.", 1.15, col = 0xFFC8D0E0.toInt())
        A("rock_eagle", 'd', "급강하", "높이서 내리꽂혀 크게 한 번 할퀴어요.", 1.15)
        A("cloud_sheep", 'd', "몽글 박치기", "구름 털로 부딪쳐 적을 잠깐 굳게 해요.", .85, frz = .4f)
        A("pebble_spirit", 't', "조약돌 던지기", "조약돌을 높이 던져요. 옆의 적도 조금 맞아요.", .9, splash = .4, col = 0xFF9A9AAA.toInt())
        A("blue_wisp", 'o', "푸른 불꽃", "푸른 불꽃으로 적을 3초 동안 태워요.", .75, psn = .3, col = 0xFF6AD0FF.toInt())
        A("lotus_bud", 'o', "꽃잎 빛", "꽃잎을 열고 빛 구슬을 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFFFF0A0.toInt())
        A("firefly", 'n', "반짝 침", "반짝이는 침을 쏴서 적을 잠깐 묶어요.", .85, frz = .4f, col = 0xFFD8FF6A.toInt())
        A("heron", 'd', "부리 찌르기", "긴 부리로 크게 한 번 찔러요.", 1.15)
        A("hermit_crab", 'd', "소라 집게", "큰 집게로 두 번 집어요.", .55, hits = 2)
        A("starfish", 'd', "별 굴리기", "바퀴처럼 굴러와 세 번 부딪쳐요.", .37, hits = 3)
        A("pearl_clam", 'o', "진주 쏘기", "입을 열어 진주를 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFF8F4FF.toInt())
        A("baby_seal", 't', "물방울 공", "물방울 공을 통 던져요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFBFE8FF.toInt())
        A("flying_fish", 'd', "날치 돌진", "물 위를 날아와 부딪쳐요.", 1.0)
        A("lamp_angler", 'o', "등불 홀리기", "등불 빛으로 적을 잠깐 굳게 해요.", .9, frz = .4f, col = 0xFFFFE08A.toInt())
        A("dolphin", 'd', "물살 박치기", "뛰어올라 두 번 부딪쳐요.", .55, hits = 2)
        A("sea_gull", 'n', "깃털 날리기", "날카로운 깃털을 곧게 날려요.", 1.1, col = 0xFFF0F0F4.toInt())
        A("crystal_newt", 'n', "수정 가시", "수정 가시를 쏴서 적을 잠깐 굳게 해요.", .85, frz = .4f, col = 0xFF8ADCFF.toInt())
        A("glow_worm", 'o', "초록 빛방울", "빛방울을 떨어뜨려 서서히 아프게 해요.", .6, psn = .5, col = 0xFFA8FFB0.toInt())
        A("stalag_imp", 'd', "뾰족 찌르기", "뾰족한 끝으로 크게 한 번 찔러요.", 1.2)
        A("lamp_snail", 'f', "등불 불씨", "등불 불씨를 날려요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFFFD27A.toInt())
        // 2027-01-03 새 길 2묶음 (tools/monpix6.py): 오로라 얼음바다 · 별 모래언덕
        A("penguin_bandit", 'd', "배 미끄럼 기습", "얼음 위를 배로 미끄러져 와 단검으로 찔러요.", 1.1)
        A("frost_seal", 'n', "서리 창 던지기", "얼음 창을 던져요. 맞은 적은 느려져요.", .9, frz = .4f, col = 0xFFA8F0FF.toInt())
        A("blizzard_spirit", 'o', "눈보라 회오리", "작은 눈보라를 날려요. 맞은 적은 느려져요.", .75, frz = .5f, col = 0xFFCFE8FF.toInt())
        A("narwhal", 'd', "뿔 찌르기", "물살을 타고 뿔로 찔러요. 두 번 맞아요.", .55, hits = 2)
        A("frill_lizard", 'd', "목도리 펼치기", "목도리를 확 펼쳐 놀라게 하고 물어요.", 1.15)
        A("star_camel", 't', "별 등불 던지기", "등의 별 등불 불씨를 던져요. 옆의 적도 맞아요.", .85, splash = .5, col = 0xFFFFD27A.toInt())
        A("meerkat", 'n', "모래 차기", "모래를 차올려요. 맞은 적은 잠깐 느려져요.", .8, frz = .3f, col = 0xFFF0D8A8.toInt())
        A("star_scarab", 't', "별 구슬 굴리기", "빛나는 별 구슬을 굴려 보내요. 옆의 적도 맞아요.", .9, splash = .4, col = 0xFFFFE08A.toInt())
        // 2027-01-03 새 길 3묶음 (tools/monpix7.py): 폭포 계곡 · 갈대 강 나룻배
        A("drop_sprite", 'o', "물방울 톡", "물방울을 톡 쏴서 적을 잠깐 느리게 해요.", .8, frz = .3f, col = 0xFF8ADCFF.toInt())
        A("moss_tortoise", 'd', "등딱지 밀기", "단단한 등딱지로 천천히 크게 밀어요.", 1.2)
        A("kingfisher", 'd', "물총 급강하", "쏜살같이 내리꽂혀 부리로 찔러요.", 1.15)
        A("glide_squirrel", 'd', "바람 타기", "바람을 타고 내려와 두 번 할퀴어요.", .55, hits = 2)
        A("water_strider", 'n', "물결 튕기기", "긴 다리로 물결을 튕겨 보내요.", .9, col = 0xFFBFE8FF.toInt())
        A("otter_bandit", 't', "노로 물 튀기기", "노로 물을 철썩 쳐서 튀겨요. 옆의 적도 맞아요.", .8, splash = .6, col = 0xFFBFE8FF.toInt())
        A("koi", 'd', "잉어 뛰어오르기", "물 위로 뛰어올라 부딪쳐요.", 1.05)
        A("dragonfly", 'n', "날개 바람", "빠른 날갯짓 바람을 곧게 날려요.", 1.1, col = 0xFFE0F4FF.toInt())
        // 2027-01-03 새 길 4묶음 (tools/monpix8.py): 지하 버섯 숲 · 지하 수정 호수
        A("root_sprite", 'o', "새싹 빛", "머리의 새싹 빛을 쏴요. 한 마리에게 세요.", 1.05, col = 0xFFC8FF8A.toInt())
        A("spore_puff", 'o', "빛 포자", "빛 포자를 뿜어 적을 3초 동안 아프게 해요.", .65, psn = .45, col = 0xFFC8FFF0.toInt())
        A("cave_cricket", 'n', "귀뚜라미 노래", "음표를 날려 적을 잠깐 멈칫하게 해요.", .85, frz = .4f, col = 0xFFFFE8A0.toInt())
        A("pill_bug", 'd', "동글 굴러가기", "몸을 말아 굴러가 세 번 부딪쳐요.", .37, hits = 3)
        A("blind_fish", 'd', "물 위 뛰기", "물 위로 튀어 올라 부딪쳐요.", 1.05)
        A("glow_shrimp", 'd', "꼬리 튕기기", "꼬리를 튕겨 빠르게 두 번 찔러요.", .55, hits = 2)
        A("glow_squid", 'o', "빛 구름", "빛 구름을 뿜어 적을 잠깐 느리게 해요.", .8, frz = .4f, col = 0xFF8AF0FF.toInt())
        A("pufferfish", 't', "가시 부풀기", "가시를 세우고 튕겨 날아가요. 옆의 적도 맞아요.", .85, splash = .5, col = 0xFFF8F0D8.toInt())
        // 2027-01-03 새 길 5묶음 (tools/monpix9.py): 잊힌 지하 도시 · 깊은 광산
        A("lamp_keeper", 'o', "등불 흔들기", "등불 빛 구슬을 날려 적을 잠깐 느리게 해요.", .85, frz = .35f, col = 0xFFFFD27A.toInt())
        A("stone_lion", 'd', "돌사자 덮치기", "돌 앞발로 크게 덮쳐요.", 1.15)
        A("jar_imp", 't', "항아리 보물 던지기", "뚜껑을 열어 반짝이는 것을 던져요. 옆의 적도 맞아요.", .85, splash = .5, col = 0xFFFFD86A.toInt())
        A("bell_spirit", 'n', "종소리", "종소리 고리를 보내 적을 잠깐 멈칫하게 해요.", .85, frz = .4f, col = 0xFFFFE8B0.toInt())
        A("mole_miner", 'd', "곡괭이 찍기", "곡괭이로 크게 한 번 찍어요.", 1.2)
        A("coal_sprite", 'f', "석탄 불씨", "불씨를 튀겨요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFFF8A2E.toInt())
        A("mine_canary", 'n', "노란 깃털", "노란 깃털을 곧게 날려요.", 1.1, col = 0xFFF8D83A.toInt())
        A("pangolin", 'd', "비늘 구르기", "몸을 말아 굴러가 세 번 부딪쳐요.", .37, hits = 3)
        // 2027-01-03 새 길 6묶음 (tools/monpix10.py): 눈 덮인 소나무 숲 · 얼어붙은 호수
        A("pinecone_sprite", 't', "솔방울 던지기", "솔방울을 통 던져요. 옆의 적도 맞아요.", .85, splash = .5, col = 0xFFA86A3A.toInt())
        A("snow_sparrow", 'd', "콕 쪼기", "작은 부리로 빠르게 세 번 쪼아요.", .37, hits = 3)
        A("ermine", 'd', "흰담비 물기", "몸을 쭉 늘여 튀어 물어요.", 1.15)
        A("reindeer", 'd', "방울 뿔 받기", "방울을 울리며 뿔로 들이받아요.", 1.1)
        A("frost_fairy", 'o', "눈송이 마법", "눈송이를 날려 적을 잠깐 굳게 해요.", .8, frz = .5f, col = 0xFFBFF4FF.toInt())
        A("mammoth_calf", 't', "코로 눈 뿜기", "코로 눈을 훅 뿜어요. 옆의 적도 맞아요.", .85, splash = .5, col = 0xFFF4F8FF.toInt())
        A("ice_pike", 'd', "얼음 구멍 찌르기", "얼음 구멍에서 솟아 뾰족한 주둥이로 찔러요.", 1.2)
        A("skate_mouse", 'd', "빙글 꼬리치기", "빙글 돌며 꼬리로 두 번 쳐요.", .55, hits = 2)
        // 2027-01-03 새 길 7묶음 (tools/monpix11.py): 대나무 숲 · 벚꽃 강둑 · 반딧불 꽃밭
        A("tanuki_ninja", 'n', "나뭇잎 표창", "표창을 휙 던져 한 마리를 세게 맞혀요.", 1.1, col = 0xFFD8E0E8.toInt())
        A("bamboo_shoot", 'd', "죽순 찌르기", "땅을 뚫고 솟아 뾰족한 머리로 찔러요.", 1.15)
        A("red_panda", 'd', "벌떡 놀래키기", "벌떡 서서 양팔을 들고 덮쳐요.", 1.05)
        A("chochin", 'f', "등불 불씨", "불씨를 훅 뱉어요. 옆의 적도 많이 맞아요.", .8, splash = .6, col = 0xFFFFD27A.toInt())
        A("paper_crane", 'n', "종이 부리", "종이 부리로 곧게 날아와 콕 찔러요.", 1.1, col = 0xFFF8F4F0.toInt())
        A("petal_sprite", 'o', "꽃잎 바람", "꽃잎 바람으로 적을 잠깐 느리게 해요.", .8, frz = .4f, col = 0xFFF8B8D0.toInt())
        A("kasa_obake", 'd', "빙글 우산", "우산을 빙글 돌리며 두 번 부딪쳐요.", .55, hits = 2)
        A("drum_rabbit", 't', "둥둥 북소리", "북을 둥둥 울려요. 옆의 적도 맞아요.", .85, splash = .5, col = 0xFFF8B8D0.toInt())
        A("flower_bee", 'n', "꿀벌 침", "작은 침을 쏴서 3초 동안 아프게 해요.", .7, psn = .4, col = 0xFFF8C83A.toInt())
        A("ladybug", 'd', "점박이 박치기", "날아와 동글 등딱지로 부딪쳐요.", 1.0)
        A("tulip_sprite", 'o', "꿀빛", "꽃잎을 열고 꿀빛을 쏴요. 한 마리에게 세요.", 1.1, col = 0xFFFFF0A0.toInt())
        A("dandelion_puff", 'o', "솜털 씨앗", "솜털 씨앗을 날려 적을 잠깐 느리게 해요.", .75, frz = .4f, col = 0xFFF4F4F0.toInt())
        addMates(World.ZONES)
    }
    private val way = mapOf('d' to "몸으로 부딪치기", 'n' to "침 쏘기", 'o' to "구슬 쏘기", 't' to "높이 던지기", 'f' to "불덩이")
    private val bon = listOf("이동 속도 +6%", "공격 속도 +5%", "골드 +15%", "체력 +20%", "피해 +8%", "경험치 +8%")
    /** 구역의 보통 몬스터마다 동료 하나 (새 길이 ZONES 에 들어오면 저절로 생겨요) */
    fun addMates(zones: List<World.Zone>) {
        for (z in zones) for (m in z.n) {
            if (heroById.containsKey("m_" + m.first)) continue
            val ma = mateAtk[m.first]
            val h = Hero("m_" + m.first, m.second, z.nm + " 몬스터", "", ma?.nm ?: "몸으로 부딪치기", way[ma?.st] ?: "근접", z.c, .6, 1.2, false,
                if (z.bt == 3) 120.0 else 100.0, if (z.bt == 4) 8.0 else 0.0, if (z.bt == 1) 5.0 else 0.0, 0.0, if (z.bt == 2) 15.0 else 0.0, if (z.bt == 5) 8.0 else 0.0, if (z.bt == 0) 6.0 else 0.0,
                bon[z.bt], ma?.nm ?: "몬스터 동료", ma?.desc ?: "",
                "", "none", 1e18, "", "", 3.0, 1.6, intArrayOf(100, 200, 350, 550, 800), intArrayOf(2000, 4000, 6000), 100 + mates.size)
            mates.add(h); heroById[h.id] = h
        }
    }
}
