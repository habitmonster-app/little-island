package com.dicemarch.game

import android.content.Context
import android.content.SharedPreferences
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Typeface
import org.json.JSONArray
import org.json.JSONObject
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.random.Random

/** 장비 하나 (다이스 서바이버 장비 공식 그대로: 등급 배율, 아이템 레벨, 흔들림, 강화 배율 x 0.5). */
class Item(val key: String, val ilvl: Int, val mr: Double, val sr: Double, val opts: List<Pair<String, Double>>, var enh: Int = 0) {
    val def get() = Data.itemByKey[key]!!
    private fun il() = 1 + .08 * (ilvl - 1)
    private fun enhMul() = 1 + .1 * min(enh, 6) + .15 * max(0, enh - 6)
    fun values(): List<Pair<String, Double>> {
        val d = def; val gm = Data.grades[d.g].mul; val e = enhMul() * .5
        val out = ArrayList<Pair<String, Double>>()
        out.add(Pair(d.m, d.mv * il() * mr * e))   // main/sub_value_base 에 등급 배율이 이미 들어 있음
        out.add(Pair(d.u, d.uv * il() * sr * e))
        for ((s, f) in opts) out.add(Pair(s, Data.stats[s]!!.base * gm * il() * f * e))
        return out
    }
    fun score() = values().sumOf { it.second / (Data.stats[it.first]?.base ?: 1.0) }
    fun line() = values().joinToString(" · ") { (s, v) -> val st = Data.stats[s]!!; st.nm + " +" + (if (v < 10) String.format("%.1f", v) else v.toInt().toString()) + (if (s == "hp") "%" else st.unit) }
    fun sellPrice() = 15 * Data.grades[def.g].mul * 1.12.pow(ilvl * Game.KG) * (1 + enh * .3)
    fun stoneValue() = (1 shl def.g).toDouble() * (1 + enh * .5)
    fun enhCost() = 40 * Data.grades[def.g].mul * 1.12.pow(ilvl * Game.KG) * 1.55.pow(enh)
    fun toJson() = JSONObject().put("k", key).put("l", ilvl).put("m", mr).put("s", sr).put("e", enh)
        .put("o", JSONArray(opts.map { JSONArray().put(it.first).put(it.second) }))
    companion object {
        fun fromJson(o: JSONObject): Item? {
            if (Data.itemByKey[o.optString("k")] == null) return null
            val oa = o.optJSONArray("o") ?: JSONArray()
            return Item(o.getString("k"), o.optInt("l", 1), o.optDouble("m", 1.0), o.optDouble("s", 1.0),
                (0 until oa.length()).map { Pair(oa.getJSONArray(it).getString(0), oa.getJSONArray(it).getDouble(1)) }, o.optInt("e"))
        }
        fun roll(def: Data.ItemDef, ilvl: Int): Item {
            val pool = Data.stats.keys.filter { it != def.m && it != def.u && it != "col" }.shuffled()
            val ro = Data.grades[def.g].ro
            return Item(def.key, ilvl, .85 + Random.nextDouble() * .3, .85 + Random.nextDouble() * .3, pool.take(ro).map { Pair(it, .3 + Random.nextDouble() * .35) })
        }
    }
}

/** 상점 물건 하나. cur: 0 골드, 1 결정 */
class Deal(val kind: String, val item: Item?, val price: Double, val cur: Int, val amount: Int, var sold: Boolean = false) {
    fun toJson() = JSONObject().put("k", kind).put("i", item?.toJson() ?: JSONObject.NULL).put("p", price).put("c", cur).put("a", amount).put("s", sold)
    companion object {
        fun fromJson(o: JSONObject) = try { Deal(o.getString("k"), o.optJSONObject("i")?.let { Item.fromJson(it) }, o.getDouble("p"), o.getInt("c"), o.getInt("a"), o.optBoolean("s")) } catch (e: Exception) { null }
    }
}

/** 저장되는 진행 상태와 숫자 공식. 앱 화면과 배경화면이 같은 것을 함께 쓴다. */
object Game {
    var gold = 0.0
    var crystals = 0.0
    val lv = intArrayOf(0, 0, 0, 0)          // 훈련: 공격력, 체력, 공격 속도, 골드 획득
    val owned = LinkedHashSet<String>()
    val party = ArrayList<String>()           // 앞에서부터 1~3번 자리
    val promo = HashMap<String, Int>()        // 승급 0~5
    val stars = HashMap<String, Int>()        // 별 0~3
    val tf = HashSet<String>()                // 변신한 영웅
    val cnt = HashMap<String, Double>()       // 변신 조건 진행 (승급 5단계 뒤부터)
    var tails = 0; var hoyaKills = 0.0
    /** 장비는 영웅마다 따로 껴요 (6칸씩). equip = 지금 장비 탭에서 고른 영웅의 장비 */
    val equipOf = HashMap<String, Array<Item?>>()
    var gearHero = ""
    fun gearSel() = if (gearHero.isNotEmpty() && owned.contains(gearHero)) gearHero else (party.firstOrNull() ?: "bolt")
    fun eq(id: String) = equipOf.getOrPut(id) { arrayOfNulls<Item>(6) }
    val equip: Array<Item?> get() = eq(gearSel())
    fun allEquipped() = equipOf.values.flatMap { it.filterNotNull() }
    val bag = ArrayList<Item>()
    var stones = 0.0                          // 강화석 (분해해서 얻음)
    var bless = 0; var protect = 0            // 축복 주문서(+20%p), 보호 주문서(실패해도 안 떨어짐)
    var useBless = true; var useProtect = true
    var noInterUntil = 0L                     // 이 시각까지 전면 광고 끄기
    var goldBuff = 0L; var goldBuffMul = 2.0; var atkBuff = 0L       // 물약 끝나는 시각
    val deals = ArrayList<Deal>(); var dealsUntil = 0L; var freeRefresh = 0L
    var shopVer = 0
    var invVer = 0                            // 장비가 바뀌면 +1 (목록 다시 그리기용)
    var heroVer = 0
    var zone = 0
    // ---------- 처음 안내 · 메뉴 차례로 열기 ----------
    /** 메뉴가 열리는 차례: 강화 → 주사위 → 영웅 → 상점 → 장비 → 패시브. n번째 메뉴는 n구역 보스를 잡으면 열려요 */
    val TAB_ORDER = intArrayOf(0, 4, 1, 3, 2, 5)
    val TAB_NAME = mapOf(0 to "강화", 4 to "주사위", 1 to "영웅", 3 to "상점", 2 to "장비", 5 to "패시브")
    const val ADS_OFF_MS = 86_400_000L   // 일반 광고 끄기 한 번 = 24시간
    /** 일반 광고(배너 + 전면)가 꺼져 있나. 보상 광고는 이것과 상관없이 늘 볼 수 있어요 */
    fun adsOff() = noInterUntil > System.currentTimeMillis()
    var guide = 0          // 0 환영, 1 훈련, 2 화면 누르기, 3 주사위, 4 배경화면, 5 영웅, 6 상점, 7 장비, 8 패시브, 99 끝
    var guideRw = 0        // 안내 보상을 받은 단계 (비트)
    const val GUIDE_STEP = 50.0; const val GUIDE_END = 300.0
    /** 막 시작한 사람: 아직 1구역도 못 깼어요 (화면에 꼭 필요한 것만 보여 줘요) */
    fun newbie() = !tabFree && !tabAll && tabsSeen < 1
    var tabsSeen = 0       // 지금까지 열린 메뉴 수 - 1 (한 번 열리면 다시 안 잠겨요)
    var tabFree = false    // 안내가 생기기 전부터 하던 사람은 전부 열림
    var tabAll = false     // 시험용: 전부 열기 (저장 안 함)
    fun tabNeed(i: Int) = TAB_ORDER.indexOf(i)
    /** 메뉴가 열리는 날 (0 = 첫날): 1일 강화·주사위, 2일 영웅·상점, 3일 장비·패시브. 처음은 단순하게, 날마다 새 것 하나씩 */
    val TAB_DAY = intArrayOf(0, 0, 1, 1, 2, 2)
    fun tabReach(): Int { var n = 0; while (n < 5 && zone >= n + 1 && Journal.dayNow() >= TAB_DAY[n + 1]) n++; return n }
    fun tabWait(n: Int): String { val nm = "[" + TAB_NAME[TAB_ORDER[n]] + "] 메뉴가 열려요"
        if (zone < n) return n.toString() + "구역 보스를 잡으면 " + nm
        val dd = TAB_DAY[n] - Journal.dayNow(); return (if (dd <= 1) "내일 " else dd.toString() + "일 뒤 ") + nm }
    /** 잠긴 메뉴 단추 글씨: 구역이 모자라면 "N구역", 날이 모자라면 "내일" 또는 "N일째" */
    fun tabLock(n: Int): String { if (zone < n) return n.toString() + "구역"; val dd = TAB_DAY[n] - Journal.dayNow(); return if (dd <= 1) "내일" else (TAB_DAY[n] + 1).toString() + "일째" }
    fun tabOpen(i: Int) = tabFree || tabAll || tabNeed(i) <= tabsSeen
    var step = 0
    var xp = 0.0
    var hl = 1
    var last = 0L
    var gps = 0.0; private var eco3 = false; private var eco4 = false; var ecoNote = false; var tvNote = false   // tvNote: 훈련 +3% 로 바꾼 예전 저장 안내 (한 번)
    private var prefs: SharedPreferences? = null

    fun init(c: Context) {
        if (prefs != null) return
        prefs = c.applicationContext.getSharedPreferences("save", 0)
        app = c.applicationContext
        Sprites.init(c.applicationContext)
        Data.load(c.applicationContext)
        load()
        if (owned.isEmpty()) owned.add("bolt")
        partyFix()
        if (party.isEmpty()) party.add(owned.first())
    }

    /** 숫자를 작게: 골드·비용·몬스터 체력이 커지는 속도를 전부 같은 비율로 줄여요 (1 = 예전 그대로) */
    const val K = .4
    /** 골드 쪽 숫자(버는 골드, 훈련·보물·장비 값)를 한 번 더 작게: 실제 폰 의견(2026-12-18) "금액 들어오는 것도" 너무 큼. easy(확인용)는 예전 그대로 */
    val KG get() = if (easy) K else K * .6
    private var goldOld = 0.0
    private fun load() {
        val s = prefs?.getString("s", null)
        if (s == null) { last = System.currentTimeMillis(); return }
        try {
            val o = JSONObject(s)
            gold = o.optDouble("gold", 0.0); crystals = o.optDouble("cry", 0.0)
            // 예전 저장(큰 숫자 시절)의 골드는 새 크기에 맞게 한 번만 줄여요. 예전 값은 따로 남겨 둬요
            goldOld = o.optDouble("gold0", 0.0)
            if (o.optInt("eco", 1) < 2 && gold > 1) { goldOld = gold; gold = gold.pow(K) }
            if (o.optInt("eco", 1) < 3 && gold > 1) { gold = gold.pow(.6); eco3 = true }
            // 작은 숫자 경제로 바뀌기 전 저장: 골드·훈련·보물·구역만 처음부터 (영웅·장비·주사위·패시브·스킨·결정·영웅 레벨은 그대로)
            eco4 = o.optInt("eco", 1) < 4; ecoNote = o.optBoolean("en", false) || eco4; tvNote = o.optBoolean("tvn", false)
            if (eco4) { gold = 0.0; try { prefs?.edit()?.putString("s_eco3", s)?.apply() } catch (e: Throwable) { } }   // 바꾸기 전 저장은 따로 남겨 둬요 (되돌릴 수 있게)   // 골드 숫자 줄이기: 가진 골드도 같은 비율로
            o.optJSONArray("lv")?.let { l -> for (i in 0 until min(4, l.length())) lv[i] = if (eco4) 0 else l.optInt(i) }
            // 훈련 +1% → +3% 바꾸기 전 저장: 힘이 같게 레벨을 1/3 로, 덜 쓰게 된 골드는 돌려줘요 (저장 "tv")
            // 2027-01-03 출시 준비: 고비 보상(10·25·50)까지 합친 예전 %보다 작아지지 않는 가장 낮은 레벨로 (힘이 줄지 않게)
            if (!o.has("tv")) for (i in intArrayOf(0, 1, 3)) { val old = lv[i]; if (old <= 0) continue
                val oldPct = old + (if (old >= 10) 10.0 else 0.0) + (if (old >= 25) 10.0 else 0.0) + (if (old >= 50) 10.0 else 0.0) + 5.0 * max(0, old / 50 - 1)
                var nl = 0; while (tPct(i, nl) < oldPct - 1e-9) nl++
                var spent = 0.0; for (k in 0 until old) spent += floor(doubleArrayOf(10.0, 10.0, 30.0, 20.0)[i] * (k + 1.0).pow(1.5))
                var now = 0.0; for (k in 0 until nl) now += cost(i, k)
                lv[i] = nl; tvNote = true; if (spent > now) gold += spent - now }
            appSeen = o.optLong("aps", 0L)
            o.optJSONArray("zl")?.let { l -> for (i in 0 until min(6, l.length())) zl[i] = l.optInt(i) }
            bossZ = o.optInt("bz", -1); bossLeft = o.optDouble("bl", 0.0); o.optJSONArray("blv")?.let { l -> for (i in 0 until min(3, l.length())) bossLv[i] = l.optInt(i) }
            optShake = o.optBoolean("os", true); optVib = o.optBoolean("ov", true); optWx = o.optBoolean("ow", true); optNum = o.optBoolean("on", true); skinOwned.clear(); skinOn.clear(); frameOwned.clear(); o.optJSONArray("pfw")?.let { for (i in 0 until it.length()) frameOwned.add(it.getInt(i)) }; skinRw = o.optInt("skr"); o.optJSONArray("sko")?.let { for (i in 0 until it.length()) { val k = it.getString(i); skinOwned.add(if (k.contains(':')) k else k + ":" + ((OLD_TIER[k] ?: 0) + 1)) } }   // 예전(영웅마다 1벌) 저장은 같은 옷의 새 번호로
            o.optJSONArray("skn")?.let { for (i in 0 until it.length()) { val k = it.getString(i); skinOn[k] = (OLD_TIER[k] ?: 0) + 1 } }
            o.optJSONObject("skn2")?.let { m -> for (k in m.keys()) skinOn[k] = m.optInt(k, 1) }; optFlash = o.optBoolean("ofl", true); optRed = o.optBoolean("ord", true); optSkill = o.optBoolean("osk", true); optBgm = o.optBoolean("obg", true); optSfx = o.optBoolean("osf", true); awayMates.clear(); o.optJSONArray("awm")?.let { x -> for (i in 0 until x.length()) awayMates.add(x.getString(i)) }; awayK = o.optInt("awk"); awayStone = o.optDouble("aws", 0.0); awayGear.clear(); o.optJSONArray("awg")?.let { x -> for (i in 0 until x.length()) awayGear.add(x.getString(i)) }; book.clear(); o.optJSONObject("bk")?.let { m -> for (k in m.keys()) book[k] = m.optInt(k) }; bookGot.clear(); o.optJSONObject("bkg")?.let { m -> for (k in m.keys()) bookGot[k] = m.optInt(k) }; heroPts.clear(); o.optJSONObject("hpt")?.let { m -> for (k in m.keys()) { val a = m.optJSONArray(k) ?: continue; heroPts[k] = IntArray(4) { i -> a.optInt(i) } } }; introSeen = o.optBoolean("ist", true)
            attDay = o.optInt("atd"); attLast = o.optLong("atl")
            pfHero = o.optString("pfh", ""); pfFrame = o.optInt("pff"); maxG = o.optInt("mxg", -1); att7 = o.optBoolean("at7")
            o.optJSONArray("pfo")?.let { a -> for (i in 0 until a.length()) pfOwned.add(a.getString(i)) }
            o.optJSONArray("rel")?.let { l -> for (i in 0 until min(relic.size, l.length())) relic[i] = l.optInt(i) }
            o.optJSONArray("own")?.let { a -> for (i in 0 until a.length()) if (Data.heroById.containsKey(a.getString(i))) owned.add(a.getString(i)) }
            o.optJSONArray("party")?.let { a -> for (i in 0 until a.length()) if (owned.contains(a.getString(i))) party.add(a.getString(i)) }
            o.optJSONObject("promo")?.let { p -> for (k in p.keys()) promo[k] = p.getInt(k) }
            o.optJSONObject("stars")?.let { p -> for (k in p.keys()) stars[k] = p.getInt(k) }
            o.optJSONObject("cnt")?.let { p -> for (k in p.keys()) cnt[k] = p.getDouble(k) }
            o.optJSONArray("tf")?.let { a -> for (i in 0 until a.length()) tf.add(a.getString(i)) }
            tails = o.optInt("tails"); hoyaKills = o.optDouble("hk", 0.0)
            equipOf.clear(); gearHero = ""
            val eh = o.optJSONObject("eqh")
            if (eh != null) { for (id in eh.keys()) { val a = eh.getJSONArray(id); val arr = eq(id); for (i in 0 until min(6, a.length())) arr[i] = a.optJSONObject(i)?.let { Item.fromJson(it) } } }
            else o.optJSONArray("eq")?.let { a -> val arr = eq(party.firstOrNull() ?: "bolt"); for (i in 0 until min(6, a.length())) arr[i] = a.optJSONObject(i)?.let { Item.fromJson(it) } }   // 예전 저장: 공용 장비는 대장에게
            o.optJSONArray("bag")?.let { a -> for (i in 0 until a.length()) Item.fromJson(a.getJSONObject(i))?.let { bag.add(it) } }
            stones = o.optDouble("stn", 0.0); bless = o.optInt("bls"); protect = o.optInt("prt")
            useBless = o.optBoolean("ub", true); useProtect = o.optBoolean("up", true)
            goldBuff = o.optLong("gb"); goldBuffMul = o.optDouble("gbm", 2.0); noInterUntil = o.optLong("niu"); atkBuff = o.optLong("ab"); dealsUntil = o.optLong("du"); freeRefresh = o.optLong("fr")
            o.optJSONArray("deals")?.let { a -> for (i in 0 until a.length()) Deal.fromJson(a.getJSONObject(i))?.let { deals.add(it) } }
            zone = o.optInt("zone"); step = o.optInt("step"); if (eco4) { zone = 0; step = 0; relic.fill(0) }
            xp = o.optDouble("xp", 0.0); hl = o.optInt("hl", 1); last = o.optLong("last", System.currentTimeMillis())
            gps = o.optDouble("gps", 0.0); if (eco3 && gps > 1) gps = gps.pow(.6); if (eco4) gps = 0.0
            Dice.fromJson(o.optJSONObject("dice")); Daily.fromJson(o.optJSONObject("day")); Journal.fromJson(o.optJSONObject("jr")); hardOn = o.optBoolean("hd", false); meetDay = o.optInt("mtd", -1); meetH = o.optInt("mth"); meetM = o.optInt("mtm"); tmrDay = o.optLong("tmr"); if (o.has("gd")) { guide = o.optInt("gd"); tabFree = o.optBoolean("tbf"); tabsSeen = o.optInt("tbs"); guideRw = o.optInt("grw"); if (!o.has("gv") && guide < 99) guide = when (guide) { 0 -> 0; 1 -> 3; else -> 5 } } else { guide = 99; tabFree = true; tabsSeen = 5 }; Tree.fromJson(o.optJSONObject("tree")); Meet.fromJson(o.optJSONObject("meet"))
            for (it in allEquipped() + bag) if (it.def.g > maxG) maxG = it.def.g
        } catch (e: Exception) { last = System.currentTimeMillis() }
    }

    /** 자주 바뀌는 것(몬스터 잡기)은 바로 저장하지 않고 표시만 해 두면, saveTick 이 10초에 한 번 저장해요 (앱을 닫거나 배경화면이 가려지면 바로 저장) */
    private var dirty = false; private var lastSaveMs = 0L
    fun saveSoon() { dirty = true; if (Sweep.on) Sweep.kills++ }
    fun saveTick() { if (dirty && android.os.SystemClock.uptimeMillis() - lastSaveMs > 10000) save() }
    fun save() {
        val t0 = System.nanoTime()
        dirty = false; lastSaveMs = android.os.SystemClock.uptimeMillis()
        last = System.currentTimeMillis()
        val o = JSONObject()
        o.put("gold", gold); o.put("awk", awayK); o.put("awm", JSONArray(awayMates)); o.put("aws", awayStone); o.put("awg", JSONArray(awayGear)); o.put("bk", JSONObject(book as Map<*, *>)); o.put("bkg", JSONObject(bookGot as Map<*, *>)); o.put("eco", 4); o.put("en", ecoNote); o.put("tvn", tvNote); o.put("gold0", goldOld); o.put("cry", crystals); o.put("lv", JSONArray(lv.toList())); o.put("zl", JSONArray(zl.toList())); o.put("aps", appSeen); o.put("tv", 2); o.put("bz", bossZ); o.put("bl", bossLeft); o.put("blv", JSONArray(bossLv.toList())); o.put("rel", JSONArray(relic.toList())); o.put("os", optShake); o.put("ov", optVib); o.put("ow", optWx); o.put("on", optNum); o.put("skr", skinRw); o.put("pfw", JSONArray(frameOwned.toList())); o.put("sko", JSONArray(skinOwned.toList())); o.put("skn2", JSONObject(skinOn as Map<*, *>)); o.put("ofl", optFlash); o.put("ord", optRed); o.put("osk", optSkill); o.put("obg", optBgm); o.put("osf", optSfx); o.put("hpt", JSONObject().apply { for ((k, v) in heroPts) put(k, JSONArray(v.toList())) }); o.put("ist", introSeen); o.put("atd", attDay); o.put("atl", attLast); o.put("pfh", pfHero); o.put("pfo", JSONArray(pfOwned.toList())); o.put("pff", pfFrame); o.put("mxg", maxG); o.put("at7", att7)
        o.put("own", JSONArray(owned.toList())); o.put("party", JSONArray(party))
        o.put("promo", JSONObject(promo as Map<*, *>)); o.put("stars", JSONObject(stars as Map<*, *>)); o.put("cnt", JSONObject(cnt as Map<*, *>))
        o.put("tf", JSONArray(tf.toList())); o.put("tails", tails); o.put("hk", hoyaKills)
        o.put("eqh", JSONObject().also { eh -> for ((id, arr) in equipOf) eh.put(id, JSONArray(arr.map { it?.toJson() ?: JSONObject.NULL })) }); o.put("bag", JSONArray(bag.map { it.toJson() }))
        o.put("stn", stones); o.put("bls", bless); o.put("prt", protect); o.put("ub", useBless); o.put("up", useProtect)
        o.put("gb", goldBuff); o.put("gbm", goldBuffMul); o.put("niu", noInterUntil); o.put("ab", atkBuff); o.put("du", dealsUntil); o.put("fr", freeRefresh); o.put("deals", JSONArray(deals.map { it.toJson() }))
        o.put("zone", zone); o.put("step", step); o.put("xp", xp); o.put("hl", hl); o.put("last", last); o.put("gps", gps); o.put("dice", Dice.toJson()); o.put("day", Daily.toJson()); o.put("jr", Journal.toJson()); o.put("tmr", tmrDay); o.put("gd", guide); o.put("hd", hardOn); o.put("mtd", meetDay); o.put("mth", meetH); o.put("mtm", meetM); o.put("gv", 2); o.put("grw", guideRw); o.put("tbf", tabFree); o.put("tbs", tabsSeen); o.put("tree", Tree.toJson()); o.put("meet", Meet.toJson())
        prefs?.edit()?.putString("s", o.toString())?.apply()
        if (Sweep.on) Sweep.saved(System.nanoTime() - t0)
    }

    // ---------- 장비 합계 ----------
    private var gearCacheVer = -1; private val gearSum = HashMap<String, Double>()
    /** 한 영웅이 낀 장비의 합 (피해·공격 속도·범위는 그 영웅에게만) */
    fun gearH(id: String, stat: String): Double {
        if (gearCacheVer != invVer) { gearSum.clear(); for ((hid, arr) in equipOf) for (it in arr) it?.values()?.forEach { (s, v) -> gearSum[hid + "/" + s] = (gearSum[hid + "/" + s] ?: 0.0) + v }; gearCacheVer = invVer }
        return gearSum[id + "/" + stat] ?: 0.0
    }
    /** 파티 전체에 걸리는 능력(체력·골드·경험치·이동·회복): 출전 3명 장비의 평균 */
    fun gear(stat: String): Double = party.sumOf { gearH(it, stat) } / 3.0
    fun inParty(id: String) = party.contains(id)
    // 부대 5자리 = 영웅 2 + 몬스터 3 (사용자 결정 2026-12-22). 자리가 3을 넘으면 적도 같이 강해져요 (수치는 대략 맞춘 것)
    const val HERO_MAX = 2; const val MATE_MAX = 3
    fun typeN(mate: Boolean) = party.count { Data.isMate(it) == mate }
    fun canJoin(id: String) = !party.contains(id) && typeN(Data.isMate(id)) < (if (Data.isMate(id)) MATE_MAX else HERO_MAX)
    fun partyFix() { var hn = 0; var mn = 0; val it = party.iterator()
        while (it.hasNext()) { val id = it.next(); if (Data.isMate(id)) { if (++mn > MATE_MAX) it.remove() } else if (++hn > HERO_MAX) it.remove() } }
    fun partyHpK() = 1 + .18 * max(0, party.size - 3)
    fun partyAtkK() = 1 + .1 * max(0, party.size - 3)

    // 앱을 꺼 둔 동안(배경화면이 대신 싸우는 동안) 얻은 것: 돌아오면 한 번에 보여 줘요
    var awayK = 0; var awayStone = 0.0; val awayGear = ArrayList<String>()
    fun awayReset() { awayK = 0; awayStone = 0.0; awayGear.clear(); awayMates.clear(); newMate = "" }
    fun awayAdd(key: String) { if (awayGear.size < 40) awayGear.add(key) }
    // 몬스터 동료: 도감 1단계(30마리)를 채운 일반 몬스터는 잡을 때마다 1% 확률로 따라와요
    const val MATE_NEED = 30; const val MATE_P = .01
    var newMate = ""; val awayMates = ArrayList<String>()
    fun mateTry(k: String, force: Boolean = false): Data.Hero? {
        val id = "m_" + k; val h = Data.heroById[id] ?: return null
        if (owned.contains(id)) return null
        if (!force && (bookN(k) < MATE_NEED || Math.random() >= MATE_P)) return null
        if (!force && hardOn && !tabFree && !easy && Journal.dayNow() < 1) return null   // 몬스터 동료는 2일째(새 친구가 오는 날)부터: 첫날은 단순하게
        if (!force && !canMeet(true)) return null
        meetCount(true)
        owned.add(id); if (canJoin(id)) party.add(id)
        newMate = id; if (awayMates.size < 12) awayMates.add(id); heroVer++; save()
        return h
    }
    // 몬스터 도감: 잡은 수를 적고, 세 번(일반 30·200·1000 / 정예 3·15·60 / 보스 1·5·20) 결정을 줘요
    val book = HashMap<String, Int>(); val bookGot = HashMap<String, Int>()
    val BOOK_NEED = mapOf('n' to intArrayOf(30, 200, 1000), 'e' to intArrayOf(3, 15, 60), 'b' to intArrayOf(1, 5, 20))
    val BOOK_CRY = mapOf('n' to intArrayOf(10, 30, 80), 'e' to intArrayOf(15, 40, 100), 'b' to intArrayOf(20, 50, 150))
    fun bookN(k: String) = book[k] ?: 0
    fun bookKill(k: String) { book[k] = bookN(k) + 1 }
    fun bookCan(k: String, kind: Char): Boolean { val got = bookGot[k] ?: 0; return got < 3 && bookN(k) >= BOOK_NEED[kind]!![got] }
    /** 받을 수 있는 단계를 한 번에 다 받고, 받은 결정 수를 돌려줘요 */
    fun bookClaim(k: String, kind: Char): Int { var n = 0; while (bookCan(k, kind)) { val got = bookGot[k] ?: 0; n += BOOK_CRY[kind]!![got]; bookGot[k] = got + 1 }; crystals += n; return n }
    fun bookAll(): List<Triple<String, String, Char>> = World.ZONES.flatMap { z -> z.n.map { Triple(it.first, it.second, 'n') } + Triple(z.e.first, z.e.second, 'e') + Triple(z.b.first, z.b.second, 'b') }
    fun bookWaiting() = bookAll().count { bookCan(it.first, it.third) }
    fun pr(id: String) = promo[id] ?: 0
    fun st(id: String) = stars[id] ?: 0

    // ---------- 주사위 보물 (거지키우기처럼: 올릴 때마다 +1%, 10레벨마다 +5% 보너스) ----------
    data class Relic(val nm: String, val col: String, val stat: String)
    val RELICS = listOf(Relic("황금 주사위", "gold", "골드"), Relic("붉은 주사위", "red", "공격력"), Relic("파란 주사위", "blue", "체력"),
        Relic("초록 주사위", "green", "경험치"), Relic("보라 주사위", "purple", "결정 획득"), Relic("노란 주사위", "yellow", "쉬는 동안 골드"))
    val relic = IntArray(6)
    // 프로필: 초상화(영웅 얼굴, 없는 영웅은 결정 50) + 프레임(조건을 채우면 열림)
    var pfHero = ""; val pfOwned = HashSet<String>(); var pfFrame = 0; var maxG = -1; var att7 = false
    class Frame(val nm: String, val col: Int, val how: String, val cost: Double = 0.0, val ok: () -> Boolean)
    val frameOwned = HashSet<Int>()
    /** 사용자가 준 원본 프로필 테두리 12종 (assets a/f/0..11, 256px, 가운데 50%가 초상화 창). 얻는 법은 이 게임에 맞춘 임시 조건 */
    val FRAMES: List<Frame> by lazy {
        val dec = java.util.Calendar.getInstance().get(java.util.Calendar.MONTH) == java.util.Calendar.DECEMBER
        listOf(
            Frame("기본", 0, "처음부터") { true },
            Frame("동", 0, "5구역 도착") { zone >= 4 },
            Frame("은", 0, "10구역 도착") { zone >= 9 },
            Frame("금", 0, "13구역 도착") { zone >= 12 },
            Frame("다이아", 0, "25구역 도착") { zone >= 24 },
            Frame("겨울 축제", 0, "12월에 접속") { dec || frameOwned.contains(5) },
            Frame("수집왕", 0, "스킨 10벌 모으기") { skinOwned.size >= 10 },
            Frame("개근", 0, "출석 7일 다 받기") { att7 },
            Frame("불꽃", 0, "결정 1,000", 1000.0) { frameOwned.contains(8) },
            Frame("얼음", 0, "결정 1,000", 1000.0) { frameOwned.contains(9) },
            Frame("밤하늘", 0, "결정 1,000", 1000.0) { frameOwned.contains(10) },
            Frame("숲", 0, "결정 1,000", 1000.0) { frameOwned.contains(11) })
    }
    fun pfId() = if (pfHero.isNotEmpty() && Data.heroById.containsKey(pfHero)) pfHero else (party.firstOrNull() ?: "bolt")
    // 설정
    var optShake = true; var optVib = true; var optWx = true; /** 스킨: 영웅마다 1벌, 결정으로 사요. 가진 벌 수만큼 공격력·골드 영구 +1% */
    /** 스킨 등급: 0 보통 · 1 화려(반짝이) · 2 전설(큰 장식 + 후광 + 반짝이). 값은 사용자가 정한 결정 2,000 / 3,000 / 5,000 */
    private val OLD_TIER = mapOf("rumi" to 2, "kai" to 0, "serin" to 1, "bolt" to 0, "bone" to 1, "orin" to 2, "mor" to 1, "pori" to 0, "aria" to 1, "lilia" to 0, "phoenix" to 2, "magma" to 1, "frost" to 2, "yeti" to 0, "gob" to 1, "jar" to 0, "echo" to 1, "ramu" to 1, "gron" to 0, "pim" to 0, "hoya" to 2, "veno" to 1, "nyang" to 0, "peng" to 0, "volt" to 1)
    val SKIN_TIER_NM = arrayOf("보통", "화려", "전설")
    /** 스킨 열쇠 = "영웅:번호" (1 보통 · 2 화려 · 3 전설) */
    fun skinTier(key: String) = ((key.substringAfter(':', "1").toIntOrNull() ?: 1) - 1).coerceIn(0, 2)
    fun skinCost(tier: Int) = doubleArrayOf(2000.0, 3000.0, 5000.0)[tier]
    /** 가진 스킨의 영구 보너스 %: 보통 +1 · 화려 +2 · 전설 +3 */
    fun skinPct() = skinOwned.sumOf { skinTier(it) + 1 }
    val skinOwned = HashSet<String>(); val skinOn = HashMap<String, Int>()   // 가진 스킨 열쇠들 / 영웅 → 입은 번호
/** 수집 보상: 벌 수 to 결정 (전용 테두리도 같이 열려요) */
    val SKIN_TIERS = listOf(5 to 200.0, 10 to 400.0, 15 to 700.0, 25 to 1500.0, 40 to 2500.0, 60 to 4000.0, 75 to 6000.0)
    var skinRw = 0
    /** 새로 채운 수집 단계 보상을 주고, 받은 결정 합을 돌려줘요 */
    fun skinReward(): Double { var got = 0.0; while (skinRw < SKIN_TIERS.size && skinOwned.size >= SKIN_TIERS[skinRw].first) { got += SKIN_TIERS[skinRw].second; skinRw++ }; crystals += got; return got }
    fun skinMul() = 1 + skinPct() * .01
    var optNum = true; var optFlash = true; var optRed = true; var optSkill = true; var optBgm = true; var optSfx = true; var introSeen = false
    var tmrDay = 0L   // "내일 또 와요" 카드를 마지막으로 보여 준 날
    /** 처음 7일은 하루에 새 영웅 1명, 몬스터 동료 2마리까지만 (한꺼번에 몰려오면 누가 누군지 몰라요. 남은 친구는 내일 와요) */
    var meetDay = -1; var meetH = 0; var meetM = 0
    fun canMeet(mate: Boolean): Boolean {
        if (!hardOn || tabFree || easy || Journal.dayNow() >= 7) return true
        if (meetDay != Journal.dayNow()) { meetDay = Journal.dayNow(); meetH = 0; meetM = 0 }
        return if (mate) meetM < 2 else meetH < 1
    }
    fun meetCount(mate: Boolean) { if (canMeet(mate)) { if (mate) meetM++ else meetH++ } }
    const val WALL_Z = 6; const val WALL_HP = 40.0; const val WALL_ATK = 5.0   // 7구역 보스: 처음으로 막히는 곳. 3일째 장비·나무로 힘이 6분에 2배 넘게 늘어서 12→20 으로는 약 8분뿐이었어요 → 40 (목표 약 30분, 2027-01-02)
    const val FIRST_BOSS_HP = .4; const val FIRST_BOSS_ATK = .6   // 1구역 첫 보스: 처음 잡을 때까지만 약하게 (첫 주사위를 꼭 보게)
    private var app: Context? = null
    fun vib(ms: Long) {
        if (!optVib) return
        try {
            val v = app?.getSystemService(Context.VIBRATOR_SERVICE) as? android.os.Vibrator ?: return
            v.vibrate(android.os.VibrationEffect.createOneShot(ms, android.os.VibrationEffect.DEFAULT_AMPLITUDE))
        } catch (e: Throwable) { }
    }
    var attDay = 0; var attLast = 0L          // 출석: 다음에 받을 칸(0~6), 마지막으로 받은 날
    fun relicPct(i: Int) = relic[i] * 1.0 + (relic[i] / 10) * 5.0
    fun relicMul(i: Int) = 1 + relicPct(i) / 100
    /** 보물을 mul 번 (0 = 살 수 있는 만큼) 올릴 때: 횟수 to 값 */
    fun relicPlan(i: Int, mul: Int): Pair<Int, Double> {
        var k = 0; var sum = 0.0; val want = if (mul == 0) 100000 else mul
        while (k < want) { val c = relicCost(i, relic[i] + k); if (mul == 0 && sum + c > gold) break; sum += c; k++ }
        if (k == 0) { k = 1; sum = relicCost(i) }
        return k to sum
    }
    /** 전체 강화: 훈련 4종 + 보물 6종 중 가장 싼 것부터 골드가 되는 만큼 계속 올려요. 올린 횟수를 돌려줘요 */
    fun buyAll(): Int {
        var n = 0
        while (n < 20000) {
            var best = -1; var bc = Double.MAX_VALUE
            for (i in 0..3) if (!maxed(i)) { val c = cost(i, lv[i]); if (c < bc) { bc = c; best = i } }
            for (i in RELICS.indices) { val c = relicCost(i); if (c < bc) { bc = c; best = 10 + i } }
            for (k in ZUPS.indices) if (zOpen(k) && !zMaxed(k)) { val c = zCost(k); if (c < bc) { bc = c; best = 100 + k } }
            if (best < 0 || bc > gold) break
            gold -= bc; if (best >= 100) zl[best - 100]++ else if (best < 10) lv[best]++ else relic[best - 10]++; n++
        }
        if (n > 0) { Daily.add(1, n); save() }
        return n
    }
    fun relicCost(i: Int, l: Int = relic[i]) = if (easy) floor((800.0 + i * 150) * 1.13.pow(l * KG) * (1 + l * .5)) else floor((300.0 + i * 50) * (l + 1.0).pow(1.5))

    // ---------- 공식 ----------
    /** 몬스터 체력·공격·골드 (ml = 구역*10 + 전투). 구역이 올라갈수록 훈련보다 빨리 세져서 벽이 생겨요.
     *  계산으로 맞춘 임시 값: 혼자서 1구역 4분, 5구역 20분쯤, 8구역부터는 몇 시간. 예전 값은 1.16 / 1.14 / 1.15 (12구역까지 7분) */
    var easy = false   // 시험용 화면(demo)은 예전 값 그대로
    fun mHp(ml: Int) = if (easy) 22 * 1.16.pow(ml * K) else 22 * (1 + ml / 20.0).pow(1.5) * ramp(ml) * hard(ml)   // 실제 폰 의견(2026-12-18): 초반인데 피해 숫자가 너무 큼 → 몬스터·영웅 성장 폭을 같이 낮춤
    fun mAtk(ml: Int) = if (easy) 5 * 1.14.pow(ml * K) else 5 * (1 + ml / 20.0).pow(.8) * ramp(ml) * hard(ml)
    /** 2027-01-02 "처음엔 단순하게, 점점 어렵게": 1~3구역은 그대로 쉽고, 4구역부터 몬스터가 한 칸마다 조금씩 더 세져요.
     *  예전엔 영웅이 몬스터보다 훨씬 빨리 커서 한 번도 지지 않았어요. 새로 시작한 게임만 (hardOn), 예전 저장은 그대로. 숫자는 임시 */
    var hardOn = true
    const val HARD = 1.05
    fun hard(ml: Int): Double = if (!hardOn || ml < 30) 1.0 else HARD.pow(min(ml, 120) - 30.0) * 1.03.pow(max(0, ml - 120).toDouble())
    /** 그날 잡을 수 있는 마지막 보스 (구역 번호 0부터): 1일째 3구역, 2일째 6구역까지. 3일째부터는 막지 않아요 (난이도로 천천히).
     *  배경화면도 계속 싸우니까, 날짜로 막지 않으면 밤새 다 지나가 버려요. 막힌 동안은 그 구역 몬스터를 계속 잡으며 골드·경험치를 모아요 */
    val DAY_CAP = intArrayOf(2, 5)
    fun dayGate() = hardOn && !easy && !tabFree && Journal.dayNow() < DAY_CAP.size && zone > DAY_CAP[Journal.dayNow()]
    /** 실제 폰 의견(2026-12-18): "골드가 너무 많이 나오니 광고를 볼 필요가 있을까? 골드를 확 줄여, 광고 2·3·4배가 있으니까" → 기본 골드를 40%로 (첫 구역은 그대로, 2구역은 70%: 처음 안내가 느려지지 않게) */
    fun goldCut(ml: Int) = if (easy || ml < 10) 1.0 else if (ml < 20) .7 else .4
    fun mGold(ml: Int) = if (easy) 3.0 * 1.15.pow(ml * KG) else 1 + ml / 20.0   // 한 마리에 1골드부터, 구역마다 +0.5   // 실제 폰 의견(2026-12-17): 초반 골드가 너무 많음 → 절반 + 느리게
    fun dmg() = skinMul() * relicMul(1) * (if (easy) (8 + lv[0] * 4) * 1.07.pow(lv[0] * K) else 8 * (1 + tPct(0) / 100)) * towerMul() * (1 + (hl - 1) * .05) * (if (atkBuff > System.currentTimeMillis()) 2.0 else 1.0) * (1 + Tree.f("r1")) * Dice.buffDmg()
    fun teamHpMul() = party.map { Data.heroById[it]!!.hp / 100 + min(pr(it), 4) * .05 }.average().let { if (it.isNaN()) 1.0 else it }
    fun maxHp() = relicMul(2) * (if (easy) (120 + lv[1] * 25) * 1.07.pow(lv[1] * K) else 120 * (1 + tPct(1) / 100)) * towerMul() * (1 + (hl - 1) * .05) * teamHpMul() * (1 + gear("hp") / 100) * Dice.hpMul() * (1 + Tree.f("b1")) * Dice.buffHp()
    fun baseIntv() = .9 / spdF(lv[2])
    /** 골드 배율. 2026-12-28 "돈이 너무 잘 벌려": 영구 보너스(스킨·황금 주사위 보물·골드 훈련·원정의 힘·영웅/장비·주사위 면·패시브)는
     *  서로 곱하지 않고 더해요. 잠깐 켜지는 것(물약·광고·피버·주사위 버프)만 곱해요. 그리고 전체에 GOLD_K. */
    const val GOLD_K = .6
    fun goldBonus() = skinPct() * .01 + relicPct(0) / 100 + tPct(3) / 100 + laps() * .05 + (party.sumOf { Data.heroById[it]!!.mg } + gear("mag")) / 200 + (Dice.goldMul() - 1) + Tree.f("g2")
    fun gmul() = (if (easy) skinMul() * relicMul(0) * (1 + lv[3] * .15) * 1.04.pow(lv[3] * KG) * (1 + (party.sumOf { Data.heroById[it]!!.mg } + gear("mag")) / 200) * Dice.goldMul() * (1 + Tree.f("g2"))
        else (1 + goldBonus()) * GOLD_K) * (if (goldBuff > System.currentTimeMillis()) goldBuffMul else 1.0) * Dice.buffGold()
    fun xpMul() = relicMul(3) * (1 + (party.sumOf { Data.heroById[it]!!.xp } + gear("xp")) / 100) * Dice.goldMul()
    fun walkMul() = 1 + (party.map { Data.heroById[it]!!.sp }.average().let { if (it.isNaN()) 0.0 else it } + gear("spd")) / 100 * (1 + Tree.f("y2"))
    fun xpNeed() = floor(10 * 1.18.pow(hl - 1))

    /** 영웅 한 명의 한 번 공격 피해 (무기 세기와 쿨타임, 고유 보너스, 승급, 장비 반영). */
    fun heroHit(h: Data.Hero): Double {
        val per = h.f.pow(.6) * (h.cd / .9)
        val bonus = 1 + (h.dp + pts(h.id, 0) + min(pr(h.id), 4) * 3 + gearH(h.id, "dmg") + (if (h.id == "hoya") tails * 3.0 else 0.0)) / 100
        return dmg() * per * bonus * Dice.dmgMul(h.id)
    }
    // ---------- 동료 강화: 영웅 레벨마다 영웅별 점수 5점, 네 능력에 찍고 공짜로 되돌려요 ----------
    val heroPts = HashMap<String, IntArray>()
    val PT_NAMES = arrayOf("피해량", "공격 속도", "치명타 확률", "치명타 피해")
    val PT_STEP = doubleArrayOf(1.0, .2, .03, .6)   // 1점에 +1%, +0.2%, +0.03%p, +0.6% (참고 게임처럼 조금씩만)
    fun pts(id: String, i: Int) = heroPts[id]?.get(i) ?: 0
    fun ptsMax() = (hl - 1) * 5   // 참고 게임과 같이 레벨마다 5점 (2026-12-22, 전에는 3점)
    fun ptsLeft(id: String) = ptsMax() - (heroPts[id]?.sum() ?: 0)
    fun ptAdd(id: String, i: Int, d: Int): Boolean {
        val a = heroPts.getOrPut(id) { IntArray(4) }
        if (d > 0 && ptsLeft(id) < d) return false
        if (d < 0 && a[i] + d < 0) return false
        a[i] += d; save(); return true
    }
    fun ptReset(id: String) { heroPts.remove(id); save() }
    fun heroIntv(h: Data.Hero) = h.cd * baseIntv() / .9 / (1 + pts(h.id, 1) * .002) / (1 + (h.cr + gearH(h.id, "cd")) / 100) / Dice.spdMul(h.id) / (1 + Tree.f("y1")) / Dice.buffSpd()
    fun area(h: Data.Hero) = 1 + (h.ar + gearH(h.id, "size")) / 100

    class Up(val nm: String, val base: Double, val g: Double, val max: Int)
    val UPS = listOf(Up("공격력 훈련", 10.0, 1.14, 0), Up("체력 훈련", 12.0, 1.14, 0), Up("공격 속도 훈련", 60.0, 1.32, 20), Up("골드 획득", 40.0, 1.2, 0))
    /** 작은 숫자 경제(2026-12-22, 실제 폰 88구역에서 골드가 표시 한계를 넘음): 값이 곱으로 불지 않게, 훈련은 한 번에 +1%, 값은 (레벨+1)^1.5 로 천천히 */
    private val UPB = doubleArrayOf(30.0, 30.0, 30.0, 60.0)   // 공격·체력·골드 값 3배 (한 번에 +3%), 속도는 그대로
    fun cost(i: Int, l: Int) = if (easy) UPS[i].base * UPS[i].g.pow(l * KG) else floor(UPB[i] * (l + 1.0).pow(1.5))
    fun maxed(i: Int) = UPS[i].max > 0 && lv[i] >= UPS[i].max
    fun plan(i: Int, mul: Int): Pair<Int, Double> {
        var l = lv[i]; var n = 0; var c = 0.0
        val lim = if (mul == 0) 100000 else mul
        while (n < lim && !(UPS[i].max > 0 && l >= UPS[i].max)) {
            val k = cost(i, l); if (mul == 0 && c + k > gold) break
            c += k; l++; n++
        }
        if (mul == 0 && n == 0) { n = 1; c = cost(i, lv[i]) }
        return Pair(n, c)
    }
    // ---------- 훈련 고비 보상 (2026-12-27 "강화 누르는 재미"): 평소엔 한 번에 +1%, 고비 레벨에 닿으면 한 번에 크게 ----------
    // 공격·체력·골드: Lv 10·25·50 에서 +10%씩, 그다음 100부터 50레벨마다 +5%. 더하기라서 높은 레벨에서도 숫자가 불지 않아요
    // (고비 없을 때보다 Lv100 에서 약 17%, Lv1000 에서 약 11% 더 셈). 공격 속도(최대 20): Lv 10·20 에서 +10%
    fun msNext(i: Int, l: Int = lv[i]): Int = if (i == 2) (if (l < 10) 10 else if (l < 20) 20 else -1) else if (l < 10) 10 else if (l < 25) 25 else if (l < 50) 50 else (l / 50 + 1) * 50
    fun msBonus(i: Int, l: Int): Double = if (i == 2) (if (l >= 10) 10.0 else 0.0) + (if (l >= 20) 10.0 else 0.0)
        else (if (l >= 10) 15.0 else 0.0) + (if (l >= 25) 15.0 else 0.0) + (if (l >= 50) 15.0 else 0.0) + 10.0 * max(0, l / 50 - 1)   // 한 번에 +3% 가 됐으니 고비도 +15% (뒤로는 50마다 +10%)
    /** 다음 고비에서 한 번에 더 받는 % */
    fun msGain(i: Int, l: Int = lv[i]): Double { val n = msNext(i, l); return if (n < 0) 0.0 else msBonus(i, n) - msBonus(i, n - 1) }
    /** 훈련으로 오른 % (고비 보상 포함) */
    /** 2027-01-02 "강화의 맛": 한 번에 +3% (예전 +1%), 값도 3배 → 골드당 세지는 양은 같고 누를 때마다 눈에 띄어요 */
    const val T_STEP = 3
    /** 리더 무기 빛 단계 (공격력 훈련 Lv 10 하얀 반짝 / 25 푸른 불꽃 / 50 금빛 불꽃) */
    fun wTier() = lv[0].let { if (it >= 50) 3 else if (it >= 25) 2 else if (it >= 10) 1 else 0 }
    /** 대성공: 한 번씩 살 때 8%로 한 번 값에 +3레벨 (실패·손해 없음, 2027-01-02). 시험용 big=1 은 다음 한 번을 대성공으로 */
    const val BIG_ON = true; const val BIG_P = .08; var bigForce = false
    fun tPct(i: Int, l: Int = lv[i]) = (if (i == 2) l else l * T_STEP) + msBonus(i, l)
    fun spdF(l: Int) = 1 + l * .07 + msBonus(2, l) / 100
    /** 훈련 배율: 공격·체력·속도 */
    fun tMul(i: Int, l: Int) = if (i == 2) spdF(l) else 1 + tPct(i, l) / 100
    /** a → b 레벨로 올릴 때 지나간 고비들의 보상 합 (0이면 고비 없음) */
    fun msHit(i: Int, a: Int, b: Int) = if (easy || b <= a) 0.0 else msBonus(i, b) - msBonus(i, a)

    // ---------- 구역 수련 (2026-12-28): 6~11구역 보스를 처음 잡을 때마다 새 강화가 하나씩 열려요 ----------
    // 1~5구역 보스는 메뉴(주사위·영웅·상점·장비·패시브)를 열고, 12구역 보스는 원정의 힘. 그래서 1~12구역 모두 보스를 잡으면 뭔가 열려요.
    // 값은 더하기로만 올라요 (작은 숫자 규칙). 숫자는 계산으로 맞춘 제 값이에요 (/tmp 시뮬레이션, 폰에서 해 보며 다시 맞춰요)
    class ZUp(val nm: String, val need: Int, val step: Double, val max: Int, val unit: String, val what: String)
    val ZUPS = listOf(
        ZUp("보스 사냥", 6, 2.0, 0, "%", "보스·정예에게 피해"),
        ZUp("급소 찌르기", 7, .2, 100, "%p", "치명타 확률"),
        ZUp("회복 수련", 8, 3.0, 100, "%", "체력 회복"),
        ZUp("주사위 감각", 9, 2.0, 50, "%", "피버 게이지 차는 속도"),
        ZUp("강화석 줍기", 10, 3.0, 100, "%", "강화석 얻는 양"),
        ZUp("쉬는 동안", 11, 2.0, 100, "%", "쉬는 동안 쌓이는 골드"))
    val zl = IntArray(6)
    fun zOpen(k: Int) = zone >= ZUPS[k].need
    fun zMaxed(k: Int) = ZUPS[k].max > 0 && zl[k] >= ZUPS[k].max
    fun zCost(k: Int, l: Int = zl[k]) = floor(300.0 * (1 + k * .2) * (l + 1.0).pow(1.5))
    /** 효과 (비율): 보스 피해 +0.02/lv … 열리지 않았으면 0 */
    fun zf(k: Int) = if (easy) 0.0 else zl[k] * ZUPS[k].step / 100
    fun zEff(k: Int): String { val u = ZUPS[k]; fun v(l: Int) = (if (u.unit == "%p") String.format("%.1f", l * u.step) else Math.round(l * u.step).toString()).let { if (l == 0) "0" else it }
        return u.what + " +" + v(zl[k]) + u.unit + (if (zMaxed(k)) " (최대)" else " → +" + v(zl[k] + 1) + u.unit) }
    fun zPlan(k: Int, mul: Int): Pair<Int, Double> {
        var l = zl[k]; var n = 0; var c = 0.0; val lim = if (mul == 0) 100000 else mul
        while (n < lim && !(ZUPS[k].max > 0 && l >= ZUPS[k].max)) { val x = zCost(k, l); if (mul == 0 && c + x > gold) break; c += x; l++; n++ }
        if (mul == 0 && n == 0) { n = 1; c = zCost(k) }
        return n to c
    }
    /** 다음에 열릴 구역 수련 (없으면 -1) */
    fun zNext() = ZUPS.indexOfFirst { zone < it.need }

    // ---------- "원정의 힘" (2026-12-28 이름은 탑의 힘): 사라지지 않아요. 단계마다 공격·체력·골드 +5% (더하기) ----------
    // 13구역에 들어서면 1단계, 그 뒤 6구역마다 1단계 (2027-01-03 끝없는 원정길: 규칙은 탑 때와 똑같아서 예전 저장의 단계가 그대로예요).
    // 예전(12구역마다 1단계)보다 자주 오르지만, 예전 저장도 단계가 줄지 않아요 (24구역 = 예전 2단계 → 지금 3단계)
    fun lapsAt(z: Int) = if (z < World.ROAD) 0 else 1 + (z - World.ROAD) / 6
    fun laps() = if (easy) 0 else lapsAt(zone)
    fun lapUpAt(z: Int) = z >= World.ROAD && lapsAt(z) > lapsAt(z - 1)
    /** 다음 원정의 힘 단계가 오르는 구역 (화면 번호, 1부터) */
    fun nextLapZone() = World.ROAD + laps() * 6 + 1

    fun towerMul() = 1 + laps() * .05
    /** 몬스터 세기 보정 (곱 아님, ml 에 대해 직선): 회차마다 +0.1 (원정의 힘 +5% 가 회차를 너무 빨리 끝내지 않게).
     *  2026-12-28 골드를 줄이면서 첫 바퀴 보정은 뺐어요. 시뮬레이션(/tmp, 대략): 12구역 약 26시간(줄이기 전과 비슷), 1~6구역은 조금 느려요 */
    fun ramp(ml: Int) = 1 + .1 * max(0.0, (ml - 120) / 120.0)   // 2026-12-28 골드를 줄인 만큼 첫 바퀴 보정(+25%)은 뺐어요

    // ---------- 추천 한 줄: 보스에게 졌을 때의 기록으로 "보스까지 약 N레벨"을 계산해요 ----------
    /** 지난 보스 도전: 구역, 남긴 보스 체력 비율, 그때의 훈련 레벨 (보스를 잡으면 지워요) */
    var bossZ = -1; var bossLeft = 0.0; val bossLv = intArrayOf(0, 0, 0)
    fun bossLost(left: Double) { bossZ = zone; bossLeft = left.coerceIn(0.0, 1.0); for (i in 0..2) bossLv[i] = lv[i]; save() }
    class Rec(val i: Int, val toBoss: Int, val why: String)
    /** 다음에 올릴 훈련 하나. 보스 기록이 있으면: 버티는 시간 × 피해(= 체력 × 공격 × 속도)가 보스를 잡을 만큼 될 때까지,
     *  골드 대비 가장 많이 오르는 것부터 사는 계산으로 남은 레벨 수를 세요. 기록이 없으면 골드 대비 가장 센 것. */
    fun recommend(): Rec? {
        if (easy) return null
        fun pw(l: IntArray) = tMul(0, l[0]) * tMul(1, l[1]) * tMul(2, l[2])
        fun bestStep(l: IntArray): Int { var b = -1; var bv = 0.0
            for (i in 0..2) { if (i == 2 && l[2] >= UPS[2].max) continue
                val n = l.copyOf(); n[i]++; val v = (pw(n) / pw(l) - 1) / cost(i, l[i]); if (v > bv) { bv = v; b = i } }
            return b }
        val l = intArrayOf(lv[0], lv[1], lv[2])
        val first = bestStep(l); if (first < 0) return null
        if (bossZ == zone && bossLeft > 0) {
            // 보스 체력을 (1-left) 만큼 깎았으니, 힘이 1/(1-left) 배 (+15% 여유) 되면 잡을 수 있다고 봐요
            val need = pw(intArrayOf(bossLv[0], bossLv[1], bossLv[2])) / max(.05, 1 - bossLeft) * 1.15
            var n = 0; val c = l.copyOf()
            while (pw(c) < need && n < 150) { val s = bestStep(c); if (s < 0) break; c[s]++; n++ }
            val pct = Math.round(bossLeft * 100)
            if (pw(c) >= need) return Rec(first, n, "지난 도전에서 보스 체력이 " + pct + "% 남았어요")
            return Rec(first, -1, "보스가 아직 많이 세요 (체력 " + pct + "% 남음) · 장비와 주사위도 같이 키워요")
        }
        // 고비가 3번 안에 오면 그걸 먼저
        for (i in 0..2) { val m = msNext(i); if (m > 0 && m - lv[i] <= 3 && !maxed(i)) return Rec(i, -2, "") }
        return Rec(first, -2, "")
    }

    // ---------- 강화 전후 미리 보기 (2027-01-02 "강화의 맛"): 지금 전투 기준으로 한 방·보스 잡는 시간이 어떻게 바뀌는지 ----------
    /** 파티가 1초에 넣는 피해 (대략: 영웅마다 한 방 / 공격 간격, 치명타 평균) */
    fun partyDps() = party.sumOf { id -> Data.heroById[id]?.let { h -> heroHit(h) / max(.05, heroIntv(h)) } ?: 0.0 } * 1.12
    /** 지금 구역 보스 체력 (World.spawn 과 같은 계산) */
    fun bossHp(): Double { val ml = zone * 10 + 9
        return mHp(ml) * partyHpK() * 9.0 * (1 - Tree.f("b4")) * (if (zone == 0) FIRST_BOSS_HP else 1.0) * (if (zone == WALL_Z && hardOn) WALL_HP else 1.0) }
    fun bossSec() = bossHp() / max(1e-9, partyDps())
    /** 훈련 i 를 k 번 올렸을 때 값 (잠깐 올려 보고 되돌려요) */
    fun <T> withLv(i: Int, k: Int, f: () -> T): T { lv[i] += k; try { return f() } finally { lv[i] -= k } }
    fun leadHit() = party.firstOrNull()?.let { Data.heroById[it] }?.let { heroHit(it) } ?: dmg()
    fun num1(v: Double) = if (v < 100) String.format("%.1f", v).removeSuffix(".0") else fmt(v)
    private fun secTxt(v: Double) = if (v >= 600) (Math.round(v / 60)).toString() + "분" else Math.round(v).toString() + "초"
    /** 둘째 줄 "한 방 14 → 15 · 보스 약 42초 → 39초" */
    fun preview(i: Int, k: Int = 1): String = when (i) {
        0 -> { val a = leadHit(); val b = withLv(0, k) { leadHit() }; val s0 = bossSec(); val s1 = withLv(0, k) { bossSec() }
            "한 방 " + num1(a) + " → " + num1(b) + (if (s0 < 3600) " · 보스 약 " + secTxt(s0) + " → " + secTxt(s1) else "") }
        1 -> "파티 체력 " + fmt(maxHp()) + " → " + fmt(withLv(1, k) { maxHp() })
        2 -> { val s0 = bossSec(); val s1 = withLv(2, k) { bossSec() }; "공격 속도 x" + String.format("%.2f", .9 / baseIntv()) + (if (s0 < 3600) " · 보스 약 " + secTxt(s0) + " → " + secTxt(s1) else "") }
        else -> { val ml = zone * 10 + 5; "한 마리 골드 " + num1(mGold(ml) * gmul()) + " → " + num1(withLv(3, k) { mGold(ml) * gmul() }) }
    }

    fun eff(i: Int) = when (i) {
        0 -> if (easy) "기본 공격 " + fmt(dmg()) else "공격 +" + fmtP(tPct(0)) + "% → +" + fmtP(tPct(0, lv[0] + 1)) + "%\n" + preview(0) + msLine(0)
        1 -> if (easy) "파티 체력 " + fmt(maxHp()) else "체력 +" + fmtP(tPct(1)) + "% → +" + fmtP(tPct(1, lv[1] + 1)) + "%\n" + preview(1) + msLine(1)
        3 -> if (easy) "골드 x" + String.format("%.2f", gmul()) else "골드 +" + fmtP(tPct(3)) + "% → +" + fmtP(tPct(3, lv[3] + 1)) + "%\n" + preview(3) + msLine(3)
        2 -> if (easy || maxed(2)) "공격 속도 x" + String.format("%.2f", .9 / baseIntv()) else preview(2) + msLine(2)
        else -> "골드 x" + String.format("%.2f", gmul())
    }
    private fun fmtP(v: Double) = Math.round(v).toString()
    /** 두 번째 줄: 다음 고비까지 몇 번 남았는지 */
    private fun msLine(i: Int): String { val m = msNext(i); if (m < 0 || easy) return ""; val left = m - lv[i]
        return "\n고비 Lv " + m + "까지 " + left + "번 · 한 번에 +" + fmtP(msGain(i)) + "%" }

    // ---------- 영웅 ----------
    fun recruitCost(h: Data.Hero): Double { val k = Data.heroes.filter { it.id != "bolt" }.indexOf(h); return if (easy) 500 * 2.1.pow(max(0, k) * 1.0) else floor(300 * (max(0, k) + 1.0).pow(1.7)) }
    fun promoCost(h: Data.Hero) = h.pc.getOrElse(pr(h.id)) { 0 }.toDouble()
    fun starCost(h: Data.Hero) = h.stc.getOrElse(st(h.id)) { 0 }.toDouble()
    fun need(h: Data.Hero) = h.cv * (1 - .1 * st(h.id))
    fun progress(h: Data.Hero): Double = when (h.ck) {
        "lvl" -> hl.toDouble(); "tails" -> tails.toDouble(); "peng" -> min(5, hl / 10).toDouble()
        else -> cnt[h.id] ?: 0.0
    }

    /** 2026-12-28 "몇 일 냅두니 돈이 막 올라가", "모을 수 있는 시간도 8시간", "8시간에 한 번씩은 접속하게", "꽉 찼어요":
     *  앱을 마지막으로 연 때부터 8시간까지만 방치 골드가 모여요 (쉬는 동안 + 배경화면이 버는 골드 둘 다). 앱을 열면 다시 8시간. */
    const val OFF_HOURS = 8
    const val IDLE_MS = OFF_HOURS * 3_600_000L
    var appSeen = 0L   // 앱을 마지막으로 보고 있던 때 (저장 "aps")
    fun idleEnd() = (if (appSeen > 0) appSeen else last) + IDLE_MS
    fun idleFull(now: Long = System.currentTimeMillis()) = now >= idleEnd()
    fun offlineGold(): Pair<Double, Long> {
        val now = System.currentTimeMillis()
        val away = (now - last) / 1000
        if (away < 300 || gps <= 0) return Pair(0.0, away)   // 5분은 지나야 "다녀오셨어요" (광고 보고 오거나 잠깐 나갔다 올 땐 안 떠요)
        // 마지막 저장(last)부터 8시간 끝(idleEnd)까지만 세요. 이미 배경화면에서 받은 시간은 last 가 앞당겨져서 두 번 안 세요
        val sec = max(0L, min(now, idleEnd()) - last) / 1000.0
        return Pair(gps * sec * .5 * (1 + Tree.f("y4")) * relicMul(5) * (1 + zf(5)), away)
    }

    /** 큰 수 단위: 만 억 조 경 해 자 양 구 간 정 재 극 … (4자리마다 바뀌어서 숫자는 늘 4자리 이하) */
    private val UNITS = listOf("만", "억", "조", "경", "해", "자", "양", "구", "간", "정", "재", "극", "항하사", "아승기", "나유타", "불가사의", "무량대수").mapIndexed { i, n -> Math.pow(10.0, 4.0 * (i + 1)) to n }.reversed()
    fun fmt(v: Double): String {
        val n = floor(v)
        if (n < 1e4) return String.format("%,d", n.toLong())
        val units = UNITS
        if (n >= 1e76 || n.isNaN()) return String.format("%.2e", n)   // 가장 큰 단위도 넘으면 줄여서 (화면 밖으로 안 나가게)
        for ((u, s) in units) if (n >= u) {
            val x = n / u
            return (if (x < 10) String.format("%.2f", x) else if (x < 100) String.format("%.1f", x) else String.format("%,d", x.toLong())) + s
        }
        return n.toLong().toString()
    }

    /** 화면 확인용 미리 만든 진행 상태 (adb 로 앱을 열 때 demo=1/2) */
    fun demo(n: Int) {
        easy = true; owned.clear(); party.clear(); promo.clear(); stars.clear(); tf.clear(); cnt.clear(); bag.clear()
        equipOf.clear(); gearHero = ""
        fun gearUp(g: Int, e: Int) { for ((pi, id) in party.withIndex()) for ((si, sl) in Data.slots.withIndex()) { if (pi == 2 && si % 2 == 1) continue; val d = Data.items.filter { it.slot == sl.first && it.g == min(6, max(0, g - pi) + si % 2) }.random(); eq(id)[si] = Item.roll(d, zone + 1).also { it.enh = max(0, e - pi * 2) } } }
        if (n == 1) {
            owned.addAll(listOf("bolt", "rumi", "serin", "kai", "pori")); party.addAll(listOf("bolt", "rumi", "serin"))
            gold = 52000.0; crystals = 820.0; lv[0] = 22; lv[1] = 25; lv[2] = 5; lv[3] = 6; zone = 1; step = 3; hl = 9; promo["bolt"] = 2; promo["rumi"] = 1
            gearUp(1, 2); bag.add(Item.roll(Data.items[3], 2)); bag.add(Item.roll(Data.items[40], 2))
        } else {
            owned.addAll(listOf("bolt", "mor", "phoenix", "peng", "orin", "rumi", "aria", "hoya")); party.addAll(listOf("mor", "bolt", "phoenix"))
            gold = 3.2e7; crystals = 5400.0; lv[0] = 70; lv[1] = 72; lv[2] = 14; lv[3] = 20; zone = 4; step = 9; hl = 41
            for (id in listOf("mor", "bolt", "phoenix", "peng")) promo[id] = 5
            tf.addAll(listOf("mor", "bolt", "phoenix")); stars["bolt"] = 2; stars["mor"] = 1; cnt["peng"] = 3.0
            gearUp(4, 6)
        }
        Dice.fromJson(null); Tree.fromJson(null); Meet.fromJson(null)
        if (n == 2) {
            for (c in listOf("red", "yellow", "blue", "purple", "green", "gold")) Tree.ess[c] = 40.0 + c.length * 7
            Tree.lv.putAll(mapOf("r1" to 6, "r2" to 3, "r3" to 1, "y1" to 4, "b1" to 3, "p1" to 3, "p2" to 1, "g1" to 2, "s1" to 3, "s2" to 1))
            Tree.goalN = 4; Tree.stat["enh"] = 3.0; Dice.fever = 72.0; Dice.buffK = "atk"; Dice.buffMul = 3.0
            Dice.evo["mor"] = hashMapOf("atk" to 9, "sk" to 6, "star" to 4, "crit" to 3); Dice.aw["mor"] = 2
            Dice.evo["bolt"] = hashMapOf("atk" to 5, "spd" to 4, "hp" to 3, "star" to 2); Dice.aw["bolt"] = 1
            Dice.evo["phoenix"] = hashMapOf("atk" to 3, "gold" to 4, "star" to 5)
            Dice.faces["mor"] = arrayOf("atk", "crit", "hp", "sk", "atk", "star"); Dice.rolls = 31
        } else Dice.evo["bolt"] = hashMapOf("atk" to 1, "hp" to 1)
        Dice.ver++
        stones = if (n == 1) 40.0 else 260.0; bless = 2; protect = 1; goldBuff = System.currentTimeMillis() + 9 * 60_000L
        deals.clear(); invVer++; heroVer++; shopVer++; save()
    }

    // ---------- 장비 줍기 ----------
    /** 떨어진 장비: 더 좋으면 바로 끼고, 아니면 가방에 (가방이 차면 제일 약한 걸 판다). 돌려주는 값: 판 골드 */
    /** 떨어진 장비: 더 좋으면 바로 끼고, 아니면 가방에 (가방이 차면 제일 약한 걸 분해해 강화석으로). 돌려주는 값: 얻은 강화석 */
    fun pickUp(it: Item): Double {
        val si = Data.slots.indexOfFirst { s -> s.first == it.def.slot }
        var got = 0.0
        if (it.def.g > maxG) maxG = it.def.g
        // 출전 영웅 중 그 칸이 비었거나 가장 약한 영웅에게, 더 좋을 때만 자동 장착
        val who = party.minByOrNull { id -> eq(id)[si]?.score() ?: -1.0 }
        val cur = who?.let { eq(it)[si] }
        if (who != null && (cur == null || it.score() > cur.score())) { eq(who)[si] = it; if (cur != null) bag.add(cur) } else bag.add(it)
        while (bag.size > 20) { val w = bag.minByOrNull { b -> b.score() }!!; got += w.stoneValue(); bag.remove(w) }
        stones += got; invVer++
        return got
    }
    fun isEquipped(it: Item) = equipOf.values.any { arr -> arr.any { e -> e === it } }
    fun wearer(it: Item) = equipOf.entries.firstOrNull { (_, arr) -> arr.any { e -> e === it } }?.key

    // ---------- 강화 ----------
    fun stoneNeed(it: Item) = 1 + it.enh / 2 + it.def.g / 2
    fun enhRate(it: Item) = min(1.0, Data.enh[it.enh] + (if (Data.enh[it.enh] < 1.0) (if (useBless && bless > 0) .2 else 0.0) + Tree.f("g4") else 0.0))
    /** 0 성공, 1 실패(떨어짐), 2 실패(보호), -1 못 함 */
    fun enhance(it: Item): Int {
        val c = it.enhCost(); val sn = stoneNeed(it)
        if (gold < c || stones < sn || it.enh >= 10) return -1
        gold -= c; stones -= sn; Daily.add(1)
        val usedBless = useBless && bless > 0 && Data.enh[it.enh] < 1.0
        val ok = Random.nextDouble() < enhRate(it)
        if (usedBless) bless--
        val r = if (ok) { it.enh++; Tree.add("enh"); 0 } else if (it.enh > 0 && useProtect && protect > 0) { protect--; 2 } else { if (it.enh > 0) it.enh--; 1 }
        invVer++; save(); return r
    }
    fun rerollCost(it: Item) = 40.0 * (it.def.g + 1)
    fun reroll(it: Item): Item? {
        if (it.def.ro == 0 || crystals < rerollCost(it)) return null
        crystals -= rerollCost(it)
        val n = Item.roll(it.def, it.ilvl).let { r -> Item(it.key, it.ilvl, it.mr, it.sr, r.opts, it.enh) }
        val si = Data.slots.indexOfFirst { s -> s.first == it.def.slot }
        val w = wearer(it)
        if (w != null) eq(w)[si] = n else { val bi = bag.indexOf(it); if (bi >= 0) bag[bi] = n }
        invVer++; save(); return n
    }

    // ---------- 상점 ----------
    fun boxCost() = if (easy) 300 * 1.16.pow(zone * 1.0) * (1 + zone * .2) else 200.0 + zone * 100
    /** 장비 등급 확률(%) D C B A S SS SSS. 구역과 상관없이 고정이고, 구역이 오르면 장비 레벨만 올라요.
     *  (예전엔 구역마다 좋은 등급이 훨씬 잘 나와서 1구역 고급 뽑기에서 S 이상이 35%였어요) */
    val ODDS = doubleArrayOf(45.0, 30.0, 16.0, 7.0, 1.6, .35, .05)
    val ODDS_PLUS = doubleArrayOf(0.0, 0.0, 70.0, 24.0, 5.0, .9, .1)
    /** 장비 상자. premium 이면 B 이상. 10번 뽑기는 B 이상 1개 보장 */
    fun openBox(n: Int, premium: Boolean): List<Item> {
        val out = ArrayList<Item>()
        for (i in 0 until n) {
            val plus = premium || (n >= 10 && i == n - 1 && out.none { x -> x.def.g >= 2 })
            out.add(rollDrop(if (plus) ODDS_PLUS else ODDS))
        }
        return out
    }
    fun refreshDeals() {
        deals.clear()
        deals.add(Deal("stones", null, boxCost() * 2.5, 0, 25 + zone * 3))
        deals.add(Deal("bless", null, boxCost() * 4, 0, 2)); deals.add(Deal("protect", null, boxCost() * 5, 0, 2))
        dealsUntil = System.currentTimeMillis() + 4 * 3600_000L
        shopVer++; save()
    }
    fun ensureDeals() { if (deals.isEmpty() || deals.any { it.kind == "gear" } || System.currentTimeMillis() > dealsUntil) refreshDeals() }
    fun rollDrop(wts: DoubleArray = ODDS): Item {
        var r = Random.nextDouble() * wts.sum(); var gi = wts.indexOfFirst { it > 0 }
        for (i in wts.indices) { r -= wts[i]; if (wts[i] > 0 && r <= 0) { gi = i; break } }
        val defs = Data.items.filter { it.g == gi }
        return Item.roll(defs[Random.nextInt(defs.size)], zone + 1)
    }
}

/** assets/a 안의 그림을 필요할 때 읽어 둔다. */
object Sprites {
    private val cache = HashMap<String, Bitmap?>()
    private var ctx: Context? = null
    var font: Typeface = Typeface.DEFAULT_BOLD
    var title: Typeface = Typeface.DEFAULT_BOLD

    fun init(c: Context) {
        ctx = c
        try { font = Typeface.createFromAsset(c.assets, "body.ttf") } catch (e: Exception) { }
        try { title = Typeface.createFromAsset(c.assets, "title.ttf") } catch (e: Exception) { title = font }
    }

    operator fun get(name: String): Bitmap? {
        // 몬스터 동료는 몬스터 그림을 그대로 써요: 서기·걷기 = 걷기 그림, 공격 = 공격, 맞기 = 맞기, 쓰러짐 = 죽는 그림 (스킨·초상화는 없어요)
        if (name.startsWith("h/m_")) {
            val r = name.substring(4); val i = r.lastIndexOf('_'); if (i < 0) return null
            val k = r.substring(0, i); val a = r.substring(i + 1)
            if (a == "pt" || Regex(".*_s[0-9]$").matches(k)) return null
            return get("m/" + k + "_" + (when (a) { "hit" -> "hit"; "death", "down" -> "death"; "attack" -> "attack"; else -> "walk" }))
        }
        synchronized(cache) { if (cache.containsKey(name)) return cache[name] }
        val t0 = System.nanoTime()
        val b = try {
            ctx!!.assets.open("a/$name.png").use { BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inScaled = false }) }
        } catch (e: Exception) { null }
        if (Sweep.on) Sweep.decoded(name, System.nanoTime() - t0, b == null)
        synchronized(cache) { if (cache.containsKey(name)) return cache[name]; cache[name] = b }
        return b
    }
    /** 불러오는 화면이 떠 있는 동안 뒤에서 미리 읽어 둬요: 전투 중에 그림을 처음 읽느라 뚝 끊기는 걸 줄여요 */
    fun warm(names: List<String>) { Thread { for (n in names) try { get(n) } catch (e: Throwable) { } }.apply { priority = Thread.MIN_PRIORITY; isDaemon = true }.start() }

    fun text(name: String): String? = try { ctx!!.assets.open(name).bufferedReader().use { it.readText() } } catch (e: Exception) { null }

    /** 몬스터 그림 칸 둘레 여유 (a/m/pad.json, tools/monall.py): 칸 = 원래 칸 + 여유 x2 (양옆 여유, 위 여유 x2, 아래 0).
     *  꼬리·날개·뿔이 칸에 잘리지 않게 넓힌 칸이에요. 게임 속 크기·사거리는 원래 칸(cell0)으로 셈해요 (2027-01-03) */
    private val pads: Map<String, Int> by lazy {
        val o = HashMap<String, Int>()
        try { val j = org.json.JSONObject(text("a/m/pad.json") ?: "{}"); for (k in j.keys()) o[k] = j.getInt(k) } catch (e: Exception) { }
        o
    }
    fun mpad(k: String) = pads[k] ?: 0
    /** 몬스터 몸 크기 (걷기 그림 왼쪽 보기 줄에서 잰 값, px): foot = 칸 바닥~가장 낮은 발, top = 칸 바닥~머리 꼭대기, front = 칸 가운데~앞(왼쪽) 끝 */
    class Body(val cell: Int, val cell0: Int, val foot: Int, val top: Int, val front: Int, val back: Int)
    private val bodies = HashMap<String, Body?>()
    fun body(k: String): Body? {
        synchronized(bodies) { if (bodies.containsKey(k)) return bodies[k] }
        val b = get("m/" + k + "_walk")
        val r = if (b == null) null else {
            val cell = b.height / 4; val n = maxOf(1, b.width / cell); val px = IntArray(cell * cell)
            var foot = cell; var top = 0; var l = cell; var rr = -1
            for (f in 0 until n) {
                b.getPixels(px, 0, cell, f * cell, cell, cell, cell)
                for (y in 0 until cell) for (x in 0 until cell) if ((px[y * cell + x] ushr 24) > 40) {
                    foot = minOf(foot, cell - 1 - y); if (f == 0) { top = maxOf(top, cell - y); if (x < l) l = x; if (x > rr) rr = x }
                }
            }
            if (rr < 0) null else Body(cell, cell - 2 * mpad(k), foot, top, cell / 2 - l, rr - cell / 2)
        }
        synchronized(bodies) { bodies[k] = r }
        return r
    }

    /** 지금 지역 몬스터와 파티 영웅 그림만 남기고 놓아 준다 (메모리 절약). */
    fun keepOnly(mons: Set<String>, heroes: Set<String>, zone: String) {
        val drop = synchronized(cache) { cache.keys.toList() }.filter {
            (it.startsWith("bg/") && !it.startsWith("bg/" + zone + "_")) ||
            (it.startsWith("m/") && mons.none { p -> it.startsWith("m/" + p + "_") }) ||
            (it.startsWith("sk/") && heroes.none { p -> it.startsWith("sk/" + p + "_") }) ||
            (it.startsWith("h/") && !it.startsWith("h/pengpet") && heroes.none { p -> it.startsWith("h/" + p + "_") || it.startsWith("h/" + p + "2_") })
        }
        synchronized(cache) { drop.forEach { cache.remove(it) } }
    }
}
