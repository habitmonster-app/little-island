package com.dicemarch.game

import android.graphics.*
import kotlin.math.*
import kotlin.random.Random

/**
 * 걷고 싸우는 장면. 좌표는 "기준 폭 390" 단위로 계산하고, 그릴 때 화면 크기에 맞춰 키운다.
 * 앱 화면과 배경화면이 이 하나를 같이 쓰므로 두 곳에서 동시에 두 번 돌지 않는다.
 */
object World {
    /** bt: 몬스터 동료 보너스 종류 (0 이동 1 공격 속도 2 골드 3 체력 4 피해 5 경험치) */
    class Zone(val z: String, val nm: String, val n: List<Pair<String, String>>, val e: Pair<String, String>, val b: Pair<String, String>, val c: Int, val bt: Int)
    val ZONES = listOf(
        Zone("grass", "번개초원", listOf("slime" to "슬라임", "blue_slime" to "파란슬라임", "goblin" to "고블린", "goblin_spear" to "고블린창잡이", "wolf" to "늑대", "goblin_shaman" to "고블린주술사"), "goblin_king" to "고블린왕", "thunder_king" to "뇌신", 4, 0),
        Zone("moss", "독안개숲", listOf("mushroom" to "버섯", "poison_mushroom" to "독버섯", "spider" to "거미", "toxic_frog" to "독개구리", "moth" to "독나방", "maneater_flower" to "식인꽃"), "spider_queen" to "거미여왕", "elder_treant" to "고대나무정령", 1, 1),
        Zone("sand", "사막모래", listOf("scorpion" to "전갈", "jackal" to "자칼", "mummy" to "미라", "snake" to "뱀", "soldier_ant" to "병정개미", "rat" to "쥐"), "minotaur_lord" to "미노타우로스대장", "sand_worm" to "모래지렁이", 4, 2),
        Zone("snow", "서리벌판", listOf("snow_rabbit" to "눈토끼", "snowman" to "눈사람", "frost_wolf" to "서리늑대", "ice_golem" to "얼음골렘", "penguin" to "펭귄", "yeti" to "예티"), "frost_giant" to "서리거인", "frost_empress" to "서리여제", 3, 3),
        Zone("lava", "용암바위", listOf("fire_slime" to "불슬라임", "lava_crab" to "용암게", "magma_blob" to "용암덩어리", "salamander" to "불도롱뇽", "imp" to "임프", "hellhound" to "지옥견"), "magma_titan" to "용암거인", "inferno_dragon" to "홍염룡", 0, 4),
        Zone("grave", "묘지흙", listOf("skeleton" to "해골", "zombie" to "좀비", "ghost" to "유령", "ghoul" to "구울", "wraith" to "원혼", "tombstone" to "묘비귀신"), "lich_king" to "리치왕", "archlich" to "대리치", 2, 5),
        // 2026-12-27 7~12구역: 묘지를 지나 탑으로 가는 길. 멀리 보이던 탑이 구역마다 가까워져요 (tools/bgzone2.py, monpix2.py). 12구역 다음에도 길은 끝없이 이어져요 (LOOP)
        Zone("crystal", "수정협곡", listOf("crystal_slime" to "수정슬라임", "cave_bat" to "동굴박쥐", "kobold" to "코볼트광부", "gem_spider" to "보석거미", "crystal_ant" to "수정개미", "crystal_golem" to "수정골렘"), "kobold_chief" to "코볼트족장", "cyclops" to "외눈거인", 2, 4),
        Zone("coast", "폭풍해안", listOf("sea_slime" to "바다슬라임", "sea_crab" to "파도게", "jellyfish" to "해파리", "fishman" to "어인", "sea_snake" to "바다뱀", "pirate_skeleton" to "해골해적"), "fishman_king" to "어인왕", "dragon_king" to "용왕", 3, 3),
        Zone("cloud", "구름다리", listOf("cloud_slime" to "구름슬라임", "harpy" to "하피", "wind_spirit" to "바람정령", "storm_moth" to "번개나방", "sky_wolf" to "하늘늑대", "storm_imp" to "번개도깨비"), "harpy_queen" to "하피여왕", "titan" to "하늘거인", 4, 0),
        Zone("swamp", "역병늪", listOf("bog_slime" to "늪슬라임", "leech" to "거머리", "bog_frog" to "늪두꺼비", "plague_rat" to "역병쥐", "swamp_ghoul" to "늪구울", "will_wisp" to "도깨비불"), "venom_wyrm" to "독룡지렁이", "plague_lord" to "역병군주", 1, 1),
        Zone("shadow", "그림자성", listOf("shadow_goblin" to "그림자고블린", "shadow_wolf" to "그림자늑대", "dark_knight" to "암흑기사", "gargoyle" to "가고일", "shade" to "그림자망령", "vampire_bat" to "흡혈박쥐"), "demon_overlord" to "마왕군주", "dark_emperor" to "암흑황제", 0, 5),
        Zone("spire", "탑의 문턱", listOf("stone_guard" to "석상병사", "living_armor" to "살아있는갑옷", "tower_mage" to "탑의마법사", "gold_slime" to "황금슬라임", "star_wisp" to "별빛정령", "rune_bat" to "룬박쥐"), "bone_dragon" to "뼈용", "tower_keeper" to "탑의 문지기", 4, 2),
        // 2026-12-28 탑 안 세 곳이었던 장소 (tools/bgtower.py, monpix4.py). 2027-01-03부터 탑에 들어가지 않고 길에서 만나는 13~15구역이에요.
        // 그 뒤로는 LOOP 순서로 모든 장소가 더 센 몬스터와 함께 끝없이 돌아와요
        Zone("ruin", "무너진 회랑", listOf("dust_slime" to "먼지슬라임", "ruin_rat" to "폐허쥐", "stone_bat" to "돌박쥐", "skel_guard" to "해골경비병", "rubble_golem" to "돌무더기골렘", "chain_ghost" to "사슬유령"), "ruin_knight" to "폐허기사", "colossus" to "무너진 거상", 3, 4),
        Zone("library", "잠든 서고", listOf("ink_slime" to "잉크슬라임", "page_moth" to "책장나방", "scroll_snake" to "두루마리뱀", "lib_ghost" to "사서유령", "candle_imp" to "촛불도깨비", "rune_spider" to "룬거미"), "grand_librarian" to "대사서", "forbidden_sage" to "금서의 현자", 1, 5),
        Zone("clock", "태엽 시계탑", listOf("oil_slime" to "기름슬라임", "brass_crab" to "놋쇠게", "clock_spider" to "태엽거미", "steam_hound" to "증기사냥개", "tin_soldier" to "양철병정", "spark_wisp" to "불꽃정령"), "clock_knight" to "태엽기사", "clock_king" to "시계탑의 왕", 2, 1))
    /** 첫 길 (1~12구역): 영웅 만나기·수련이 구역 번호에 묶여 있어서 이 순서는 그대로 둬요 */
    const val ROAD = 12
    /** 2027-01-03 끝없는 원정길: 탑 안으로 들어가지 않고, 멀리 빛나는 탑을 향해 길이 끝없이 이어져요.
     *  12구역 다음부터는 이 순서대로 장소가 돌아와요 (ZONES 칸 번호). 새 장소(산길·바닷길 …)는 ZONES 끝에 더하고
     *  이 목록 아무 곳에나 끼워 넣으면 돼요. 몬스터 세기·골드·힘은 구역 번호로만 정해져서 순서를 바꿔도 예전 저장이 약해지지 않아요. */
    val LOOP = intArrayOf(12, 13, 14, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
    /** 휘청임: 보스는 체력 15%, 정예는 30% 피해가 쌓이면. 휘청이는 동안 받는 피해 1.25배 */
    const val STG_B = .15; const val STG_E = .30; const val STG_MUL = 1.25
    /** 구역 번호 → ZONES 칸: 1~12구역은 그대로, 그 뒤는 LOOP 순서로 끝없이 되풀이 */
    fun zi(z: Int = Game.zone) = if (z < ROAD) z else LOOP[(z - ROAD) % LOOP.size]
    /** 몇 바퀴째 원정길인지: 번개초원(ZONES 0)으로 돌아올 때마다 한 바퀴 (1~15구역 = 1바퀴, 16구역부터 2바퀴 …) */
    private fun lp(z: Int) = z - ROAD - LOOP.indexOf(0)
    fun round(z: Int = Game.zone) = if (lp(z) < 0) 1 else 2 + lp(z) / LOOP.size
    /** 바퀴가 새로 시작되는 구역인지 */
    fun roundStart(z: Int = Game.zone) = lp(z) >= 0 && lp(z) % LOOP.size == 0
    /** 실내 그림이라 글씨 뒤를 어둡게 까는 곳 (무너진 회랑·잠든 서고·태엽 시계탑을 밖 풍경으로 다시 그리기 전까지) */
    fun dimBg(z: Int = Game.zone) = zi(z) >= ROAD && ZONES[zi(z)].z in DIM
    private val DIM = emptySet<String>()   // 2027-01-03: 회랑·서고·시계 마을도 하늘 아래 바깥 그림이라 글씨 뒤 어두운 띠가 필요 없어요 (예전 ruin, library, clock)
    /** 도감·목록에 쓰는 이름 */
    fun zLabel(i: Int) = ZONES[i].nm
    /** 화면 위 한 줄: "185구역 · 용암바위 · 13바퀴" */
    fun zTitle(z: Int = Game.zone) = (z + 1).toString() + "구역 · " + ZONES[zi(z)].nm + (if (round(z) > 1) " · " + round(z) + "바퀴" else "")

    class Mon(val k: String, val nm: String, val kind: Char, var hp: Double, val max: Double, val atk: Double, val gold: Double, val xp: Double, var wx: Float, val sc: Float) {
        var ht = 0f; var dead = false; var dt = 0f; var cd = 1.2f + Random.nextFloat() * .4f; var lunge = 0f; var t = Random.nextFloat() * 3
        val oy = Random.nextFloat() * 4 - 2; var psnT = 0f; var psnD = 0.0; var frz = 0f; var mark = 0f; var skT = 6f; var warn = 0f; var bounty = false
        /** 보통 몬스터 기술 (2026-12-27): sw 기술 직전 힘 모으기, esT 다음 기술까지 */
        var sw = 0f; var esT = 1.2f + Random.nextFloat() * 1.6f
        /** 휘청임 (2027-01-02, 칼데리온 참고): poise 쌓인 피해, stg 휘청이는 남은 초, stgCool 다시 쌓이기까지, wf 맞은 순간 흰 번쩍 */
        var poise = 0.0; var stg = 0f; var stgCool = 0f; var wf = 0f
    }
    class Fx(val n: String, val cell: Int, val fr: Int, val fps: Float, val row: Int, val x: Float, val y: Float, val sc: Float, val add: Boolean) { var t = 0f }
    class Coin(var x: Float, var y: Float, var vx: Float, var vy: Float, var t: Float, val v: Double, val kind: Int) // 0 골드 1 경험치 2 결정
    class Num(val x: Float, val y: Float, val txt: String, val col: Int, val big: Boolean) { var t = 0f }
    /** 원본 다이스 서바이버 영웅 스킬 이펙트 (assets/a/sk, sk.json) */
    class SkM(val w: Int, val h: Int, val n: Int, val cols: Int, val fps: Float, val cx: Float, val cy: Float, val ang: Float, val s: Float)
    class SFx(val key: String, val m: SkM, var x: Float, var y: Float, val rot: Float, val follow: Int, val sc: Float) { var t = 0f; var al = 255 }
    private val skMeta: Map<String, Map<String, SkM>> by lazy {
        val out = HashMap<String, Map<String, SkM>>()
        try {
            val o = org.json.JSONObject(Sprites.text("a/sk/sk.json") ?: "{}")
            for (h in o.keys()) { val ho = o.getJSONObject(h); val mm = HashMap<String, SkM>()
                for (k in ho.keys()) { val d = ho.getJSONObject(k); mm[k] = SkM(d.getInt("w"), d.getInt("h"), d.getInt("n"), d.getInt("cols"), d.getDouble("fps").toFloat(), d.getDouble("cx").toFloat(), d.getDouble("cy").toFloat(), d.getDouble("ang").toFloat(), d.getDouble("s").toFloat()) }
                out[h] = mm }
        } catch (e: Exception) { }
        out
    }
    private fun skm(id: String, k: String) = skMeta[id]?.get(k)?.takeIf { it.w >= 8 && it.h >= 8 }
    private val sfx = ArrayList<SFx>()
    private const val SKK = .48f   // 원본 PNG 1칸 → 세상 단위
    private fun playSk(id: String, k: String, x: Float, y: Float, rot: Float = 0f, follow: Int = -1, sc: Float = 1f): Boolean {
        val m = skm(id, k) ?: return false
        if (sfx.size > 40) return true
        sfx.add(SFx("sk/" + id + "_" + k, m, x, y, rot, follow, sc)); return true
    }
    private val skP = Paint().apply { isFilterBitmap = true; isAntiAlias = true }
    private fun drawSk(c: Canvas, b: Bitmap?, m: SkM, f: Int, x: Float, y: Float, rot: Float, sc: Float) {
        if (b == null) return
        val u = SKK / m.s * sc
        sR.set((f % m.cols) * m.w, (f / m.cols) * m.h, (f % m.cols) * m.w + m.w, (f / m.cols) * m.h + m.h)
        if (rot != 0f) { c.save(); c.rotate(rot, x, y) }
        dR.set(x - m.cx * u, y - m.cy * u, x + (m.w - m.cx) * u, y + (m.h - m.cy) * u); c.drawBitmap(b, sR, dR, skP)
        if (rot != 0f) c.restore()
    }
    /** 몬스터 몸 가운데 높이 (맞는 자리): 그림마다 잰 발~머리 가운데. 예전엔 칸 크기로 어림해서 보스는 무릎, 박쥐는 빈 곳을 맞았어요 */
    private fun monMid(m: Mon): Float { val b = Sprites.body(m.k) ?: return laneAt(m.wx - cam) - 30f; return monY(m) - (b.foot + b.top) * .5f * m.sc + b.foot * m.sc }
    /** 그림을 그리는 바닥 줄: 발이 땅(lane)에 닿게 그림마다 발 높이를 빼요. 날아다니는 몬스터(발이 높이 뜬 그림)는 그대로 떠 있어요 */
    private fun monY(m: Mon): Float { val b = Sprites.body(m.k); val f = b?.foot ?: 1; return laneAt(m.wx - cam) + m.oy + (if (f in 2..4) (f - 1) * m.sc else 0f) }
    private fun monTop(m: Mon): Float { val b = Sprites.body(m.k) ?: return laneAt(m.wx - cam) - 60f; return monY(m) - b.top * m.sc }

    class Shot(var x: Float, var y: Float, val m: Mon, val h: Data.Hero) { val tr = ArrayList<FloatArray>(); var mk: Data.MateAtk? = null; var slot = 0; var back = false; var d0 = 0f; var hop = 0f }
    class Actor { var st = "walk"; var t = 0f; var cd = .5f; var hitDone = false; var skT = 2f; var fps = 22f }
    class Toast(val icon: String?, val txt: String, val col: Int) { var t = 0f }
    class Loot(val item: Item, val wx: Float) { var t = 0f; var fly = -1f; var x = 0f; var y = 0f }
    private val loots = ArrayList<Loot>()
    /** 바닥에 떨어진 주사위: 배경화면에서 톡 누르면 굴러서 보상 (안 누르면 1분 반 뒤 사라짐) */
    class Pick(var wx: Float, val col: String, val eye: Int) { var t = 0f; var got = -1f; var gx = 0f; var gy = 0f }
    private val picks = ArrayList<Pick>()
    private var pickT = 18f
    private val PICK_COLS = listOf("yellow" to 35, "red" to 20, "blue" to 15, "purple" to 12, "green" to 12, "gold" to 6)
    private fun spawnPick() {
        var r = Random.nextInt(100); var col = "yellow"
        for ((k, w) in PICK_COLS) { if (r < w) { col = k; break }; r -= w }
        picks.add(Pick(cam + ww * (.6f + Random.nextFloat() * .3f), col, 1 + Random.nextInt(6)))
    }
    /** 시험용: 주사위 2개를 바로 떨어뜨리고, auto 면 4초 뒤 하나를 대신 눌러요 */
    fun debugPick(auto: Boolean) {
        picks.add(Pick(cam + ww * .62f, "yellow", 5)); picks.add(Pick(cam + ww * .8f, "gold", 6))
        if (auto) { later(4f) { picks.firstOrNull { it.got < 0 }?.got = 0f }; later(7f) { picks.firstOrNull { it.got < 0 }?.got = 0f } }
    }
    private fun pickDie(p: Pick) = Sprites[if (p.col == "gold") "d/gold" else "d/" + p.col + "_" + p.eye]
    private fun collectPick(p: Pick) {
        val gx = p.gx; val gy = p.gy
        val e = if (p.col == "gold") 6 else p.eye
        val g = if (wpCapped()) 0.0 else max(gpsNow, Game.gps) * (20 + e * 10) + 10
        fun rain(v: Double, kind: Int, n: Int) { for (k in 0 until n) coins.add(Coin(gx, gy, (Random.nextFloat() - .5f) * 260, -260f - Random.nextFloat() * 160, -k * .03f, v / n, kind)) }
        when (p.col) {
            "yellow" -> { rain(g, 0, 8); num(gx / Z, gy / Z - 20, "+" + Game.fmt(g) + " 골드", 0xFFFFD23F.toInt(), true) }
            "red" -> { val n = 1 + e / 2; Game.stones += n; num(gx / Z, gy / Z - 20, "강화석 +" + n, 0xFF8FC4FF.toInt(), true) }
            "blue" -> { heroHp = Game.maxHp(); rain(g * .5, 0, 5); num(gx / Z, gy / Z - 20, "체력 가득!", 0xFF6FD3FF.toInt(), true) }
            "purple" -> { val n = max(1.0, e / 2.0); rain(n, 2, 3); num(gx / Z, gy / Z - 20, "결정 +" + n.toInt(), 0xFFC9A2FF.toInt(), true) }
            "green" -> { addFever(8.0 + e * 4); num(gx / Z, gy / Z - 20, "피버 +" + (8 + e * 4), 0xFFFFB36B.toInt(), true) }
            else -> { rain(g * 3, 0, 12); rain(3.0, 2, 3); addFever(30.0); banner("★ 황금 주사위! 골드·결정·피버", 0xFFFFD76A.toInt()) }
        }
        addFx("hit_spark", 48, 5, 25f, 4, gx / Z, gy / Z, 1.6f, true)
        Game.vib(25)
        Game.save()
    }

    // 화면 설정 (그리는 쪽이 매 프레임 알려 줌)
    var vw = 390f; var vh = 700f; var fieldH = 500f; var top = 0f; var wallpaper = false
    /** 멀리서 보는 배율: 세상(전투)은 Z 만큼 작게 그려요. UI 는 그대로. */
    /** 도트 1칸이 화면 정수 픽셀이 되도록 고르되, 목표 크기에서 25% 넘게 벗어나면 목표 그대로 (작은 미리보기 화면에서 2배로 커지던 문제) */
    fun pickZ(target: Float, s: Float): Float { val k = Math.round(target * 2 * s); val z = k / (2 * s); return if (k >= 1 && abs(z - target) / target < .25f) z else target }
    var Z = .5f
    val ww get() = vw / Z
    val wh get() = fieldH / Z
    var goldX = 160f; private set
    var goldY = 60f; private set

    var cam = 0f
    val mons = ArrayList<Mon>(); private val fx = ArrayList<Fx>(); private val coins = ArrayList<Coin>()
    private val nums = ArrayList<Num>(); private val shots = ArrayList<Shot>(); private val toasts = ArrayList<Toast>()
    private val motes = List(16) { floatArrayOf(Random.nextFloat(), Random.nextFloat(), .2f + Random.nextFloat() * .6f, Random.nextFloat() * 6) }
    private var shake = 0f; private var fade = 0f; private var spawnT = .5f; var tod = 0f
    private val acts = arrayOf(Actor(), Actor().apply { skT = 3.6f }, Actor().apply { skT = 5.2f }, Actor().apply { skT = 6.8f }, Actor().apply { skT = 8.4f })  // 변신 기술이 한꺼번에 안 터지게
    var heroHp = 0.0; var dead = false; private var deadT = 0f
    private var bannerTxt = ""; private var bannerCol = Color.WHITE; private var bannerT = 9f
    private val timers = ArrayList<Pair<Float, () -> Unit>>()
    private val earn = ArrayDeque<Pair<Float, Double>>()
    var goldShown = 0.0
    private var lastMs = 0L
    private var started = false
    var gpsNow = 0.0
    // 고유 특성 상태
    private var noHitT = 0f; private var lowT = 0f; private var shield = false; private var standT = 0f; private var boltCharge = 0f
    private var orinT = 20f; private var gronT = 30f; private var phoenixCd = 0f; private var soulT = 0f; private var overT = 0f
    private var yetiT = 0f; private var acidT = 0f; private var echoT = 1f; private var pengT = 2f; private var burnT = 1f
    private var runT = 0f; private var boneUsed = false; private var rumiKills = 0; private var gemCount = 0; private var critRow = 0
    private val flowers = ArrayList<FloatArray>()  // [남은 횟수, 다음까지]
    private var checkT = 1f; private var groupLeft = 0

    fun zone() = ZONES[zi()]
    private fun hx() = ww * .3f
    private fun lane() = wh * (if (wallpaper) .56f else .7f)   // 2026-12-22 사용자: 홈 화면에서 땅이 세로로 너무 길다 → 전투 줄을 조금 내리고 아래는 일찍 어둡게
    private fun has(id: String) = Game.party.contains(id)
    private fun H(id: String) = Data.heroById[id]!!
    private fun slotX(i: Int) = hx() - i * (if (Game.party.size > 3) 40f else 54f)
    private fun slotY(i: Int) = laneAt(slotX(i)) + bob() + when (i) { 1 -> -3f; 2 -> 3f; 3 -> -2f; 4 -> 4f; else -> 0f }

    private fun start() {
        if (started) return; started = true
        heroHp = Game.maxHp(); goldShown = Game.gold
        keepArt()
        later(6f) { Meet.check() }
    }
    fun keepArt() { val z = zone(); Sprites.keepOnly((z.n.map { it.first } + z.e.first + z.b.first + Game.party.filter { Data.isMate(it) }.map { it.substring(2) }).toSet(), Game.party.toSet(), z.z)
        // 기술 그림·보스·쓰러짐 그림을 뒤에서 미리 읽어 둬요: 처음 쓰는 순간 읽으면 그때 화면이 멈칫했어요 (2026-12-25 시험에서 60~90ms)
        try { Sprites.warm(warmList()) } catch (e: Throwable) { } }

    fun banner(t: String, col: Int) { bannerTxt = t; bannerCol = col; bannerT = 0f }
    fun toast(icon: String?, t: String, col: Int) { toasts.add(Toast(icon, t, col)); while (toasts.size > 3) toasts.removeAt(0) }
    private fun later(sec: Float, f: () -> Unit) { timers.add(Pair(tod + sec, f)) }
    private fun num(x: Float, y: Float, s: String, col: Int, big: Boolean) { if (!Game.optNum && !big) return; nums.add(Num((x * Z).coerceIn(48f, vw - 48f), max(y * Z, top + (if (wallpaper) 60f else 132f)), s, col, big)) }
    private fun addFx(n: String, cell: Int, fr: Int, fps: Float, row: Int, x: Float, y: Float, sc: Float, add: Boolean) { fx.add(Fx(n, cell, fr, fps, row, x, y, sc, add)) }
    private fun boom(row: Int, x: Float, y: Float, sc: Float) = addFx("explosion", 128, 8, 21f, row, x, y, sc * .7f, true)
    private fun say(i: Int, s: String, col: Int) = num(slotX(i) + 10, slotY(i) - 140, s, col, false)
    // ---------- 강화 느낌 (2027-01-02 "강화의 맛") ----------
    private var upT = 0f; private var msT = 0f; private var bigT = 0f
    private val upAuraP = Paint().apply { isFilterBitmap = false; alpha = 235 }
    /** 대성공: 가운데 큰 도장 + 동전 터짐 + 작은 종소리 */
    fun bigFx() {
        if (dead) return
        bigT = 1.7f; shake = max(shake, .12f); Sfx.lvup()   // 힐링 게임이라 흔들림은 살짝만
        addFx("coin_burst", 192, 12, 14f, 0, hx() + 10, lane() - 60, 1.1f, false)
        for (i in 0 until Game.party.size) later(i * .06f) { addFx("hit_spark", 48, 5, 18f, 4, slotX(i), slotY(i) - 50, 2.4f, true) }
    }
    /** 훈련을 샀을 때: 영웅 위 "UP!" + 몇 초 동안 피해 숫자 금색. ms = 고비를 넘었으면 큰 글씨(예: "한 방 14 → 16") */
    fun upFx(what: String, ms: String?) {
        if (dead) return
        upT = 2.5f
        if (bigT <= 0) num(hx() + 4, lane() - 150, what + " UP!", 0xFFFFE08A.toInt(), true)   // 대성공 도장이 뜰 땐 겹치지 않게 빼요
        if (ms != null) { msT = 2.2f; shake = max(shake, .25f); Sfx.lvup()
            later(.35f) { num(hx() + 4, lane() - 185, ms, 0xFFFFD23F.toInt(), true) }
            for (i in 0 until Game.party.size) later(i * .08f) { addFx("hit_spark", 48, 5, 18f, 4, slotX(i), slotY(i) - 50, 2.4f, true) } }
    }

    /** 지금 파티·지역에서 곧 쓸 그림 이름들 (앱을 켤 때 미리 읽기용) */
    fun warmList(): List<String> {
        val l = ArrayList<String>(); val z = zone()
        for (id in Game.party) { val sn = Game.skinOn[id] ?: 0
            if (Data.isMate(id)) { for (a in listOf("walk", "attack", "hit", "death")) l.add("m/" + id.substring(2) + "_" + a); continue }
            for (k in listOf("h/$id", "h/${id}2")) for (a in listOf("idle", "walk", "attack", "hit", "death", "down")) { l.add(k + "_" + a); if (sn > 0) l.add(k + "_s" + sn + "_" + a) }
            for (a in listOf("atk", "proj", "hit", "sk")) l.add("sk/" + id + "_" + a) }
        for (m in z.n + listOf(z.e, z.b)) for (a in listOf("walk", "attack", "hit", "death")) l.add("m/" + m.first + "_" + a)
        for (n in listOf("sky", "cloud", "tower", "mist", "far", "mid", "trees", "ground", "blades", "ridge", "trees_em", "ground_em")) l.add("bg/" + z.z + "_" + n)
        if (z.z in SEA_Z && sea() != "summer") for (n in listOf("trees", "mid", "gtop")) l.add("bg/" + z.z + "_" + n + "_" + sea())
        for (n in listOf("dsky", "esky", "usky", "dcloud", "dridge", "dfar", "dmid", "dtower")) l.add("bg/" + z.z + "_" + n)
        if (terr() == "boat") l.add("bg/boat")
        l.addAll(listOf("c/m_needle", "c/m_rock", "c/m_orb", "c/m_fire", "c/ember", "c/flame"))
        l.addAll(listOf("e/coin_spin", "e/explosion", "e/hit_spark", "e/glow_spark", "e/xp_gem", "e/coin_burst", "u/aura", "u/slash", "u/big_ok", "u/steps", "u/coin", "u/gem", "d/gold", "d/xp", "d/hold"))
        for (c in listOf("red", "yellow", "blue", "purple", "green")) { for (i in 1..6) l.add("d/" + c + "_" + i); l.add("d/glow_$c") }
        return l
    }
    /** 시험용: 정예·보스 체력 배수 (휘청임 사진 찍을 때 싸움을 길게) */
    var dbgHp = 1.0
    private var gateSaid = false
    private fun spawn() {
        val z = zone(); val st = Game.step; val ml = Game.zone * 10 + st
        val gate = st == 9 && Game.dayGate()   // 오늘은 여기까지: 보스 대신 보통 몬스터
        if (gate && !gateSaid) { gateSaid = true; banner("오늘의 원정은 여기까지! 내일 " + (Game.zone + 1) + "구역 보스가 나타나요", 0xFFBFE6FF.toInt()) }
        val kind = if (st == 9 && !gate) 'b' else if (st == 4) 'e' else 'n'
        val n = if (kind != 'n') 1 else listOf(1, 1, 1, 1, 2, 2, 2, 3, 3, 3)[Random.nextInt(10)].coerceAtMost(1 + Game.zone / 2 + st / 4)
        for (i in 0 until n) {
            val m = when (kind) { 'b' -> z.b; 'e' -> z.e; else -> z.n[Random.nextInt(z.n.size)] }
            val mul = when (kind) { 'b' -> doubleArrayOf(9.0, 1.7, if (Game.easy) 25.0 else 8.0); 'e' -> doubleArrayOf(4.0, 1.4, if (Game.easy) 6.0 else 4.0); else -> doubleArrayOf(1.0 / (1 + (n - 1) * .35), 1.0 / (1 + (n - 1) * .3), 1.0 / n * 1.3) }
            val first = kind == 'b' && Game.zone == 0 && !Game.easy   // 1구역 첫 보스: 처음 잡을 때까지만 약하게
            val wall = kind == 'b' && Game.zone == Game.WALL_Z && Game.hardOn && !Game.easy   // 7구역 보스 = 첫 고비 (3일째, 장비로 넘기)
            val hp = Game.mHp(ml) * Game.partyHpK() * mul[0] * (if (kind == 'b') 1 - Tree.f("b4") else 1.0) * (if (first) Game.FIRST_BOSS_HP else 1.0) * (if (wall) Game.WALL_HP else 1.0) * (if (kind != 'n') dbgHp else 1.0)
            val sc = 2f   // 모든 그림이 같은 도트 크기 (정예·보스는 그림 자체가 커요)
            mons.add(Mon(m.first, m.second, kind, hp, hp, Game.mAtk(ml) * Game.partyAtkK() * mul[1] * (if (first) Game.FIRST_BOSS_ATK else 1.0) * (if (wall) Game.WALL_ATK else 1.0), Game.mGold(ml) * mul[2], if (kind == 'b') 25.0 else if (kind == 'e') 8.0 else 2.0, cam + ww * 1.02f + i * 48, sc).apply { if (kind == 'b') skT = (Data.bosses[k]?.every ?: 6.0).toFloat() + 2 })
        }
        groupLeft = n
        if (kind == 'b') { banner("보스 등장 · " + z.b.second, 0xFFFF7A6E.toInt()); shake = .5f; bump("bossmeet", 1.0) }
        else if (kind == 'e') banner("정예 · " + z.e.second, 0xFFFFD76A.toInt())
    }

    private fun cellOf(m: Mon) = (Sprites.body(m.k)?.cell0 ?: 48).toFloat()
    /** 무기 휘두르는 동작만 시작해요 (기술·방전용, 때리는 값은 따로). 번개가 내려오는 때에 맞춰 조금 천천히 */
    private fun castSwing(i: Int) {
        val a = acts.getOrNull(i) ?: return
        if (a.st != "atk") { a.st = "atk"; a.t = 0f; a.hitDone = true }
        if (a.t == 0f) a.fps = 12f
    }
    private fun range(m: Mon) = 46 + m.sc * cellOf(m) * .42f
    fun target(): Mon? = mons.filter { !it.dead }.minByOrNull { it.wx }

    private fun partyMul(m: Mon): Double {
        var k = 1.0
        if (soulT > 0) k *= 1.25
        if (m.kind != 'n' && has("nyang")) k *= 1.2
        if (m.kind != 'n') k *= 1 + Game.zf(0)   // 구역 수련: 보스 사냥
        return k
    }

    /** 영웅 h 의 공격이 m 에 맞음. 범위형이면 둘레 적도 같이. */
    private fun heroStrike(h: Data.Hero, m: Mon, mul: Double, ranged: Boolean) {
        val crit = Random.nextFloat() < .12f + Game.zf(1).toFloat() + Game.pts(h.id, 2) * .0003f + Dice.crit(h.id).toFloat() + Tree.f("g1").toFloat() + Dice.buffCrit().toFloat()
        if (crit) { critRow++; if (critRow >= 3) { critRow = 0; bump("triple", 1.0) } } else critRow = 0
        val d = Game.heroHit(h) * mul * (if (crit) (2.0 + Game.pts(h.id, 3) * .006) * (1 + Tree.f("r2")) else 1.0) * (.9 + Random.nextDouble() * .2) * (if (slotOf(h.id) > 0) 1 + Tree.f("p2") else 1.0)
        if (Random.nextDouble() < Tree.f("y3")) later(.12f) { mons.filter { !it.dead && it.wx - cam < ww }.randomOrNull()?.let { t -> addFx("hit_spark", 48, 5, 25f, 4, t.wx - cam, laneAt(t.wx - cam) - 60, 2f, true); hit(t, d * .6, 4, false) } }
        val targets = if (h.aoe) mons.filter { !it.dead && abs(it.wx - m.wx) < 70 * Game.area(h) } else listOf(m)
        if (h.aoe && ranged) boom(h.ess, m.wx - cam, laneAt(m.wx - cam) - 18, .7f * Game.area(h).toFloat())
        if (h.id == "bolt") Cast.spark(h.id, slotX(max(0, slotOf(h.id))), slotY(max(0, slotOf(h.id))) - 36, m.wx - cam, laneAt(m.wx - cam))   // 볼트는 칼이 맞을 때마다 작은 번개
        if (!m.dead) playSk(h.id, "hit", m.wx - cam, monMid(m), 0f, -1, if (crit) 1.3f else 1f)
        for (t in targets) {
            hit(t, d * (if (t === m) 1.0 else .6), h.ess, crit && t === m)
            if (h.id == "veno" && !t.dead) { t.psnT = 4f; t.psnD = Game.heroHit(h) * .3 }
        }
    }

    /** 몬스터 동료의 고유 공격이 맞음: 여러 번 치기, 독·화상, 얼리기, 옆의 적까지 */
    private fun mateStrike(h: Data.Hero, m: Mon, ma: Data.MateAtk) {
        for (k in 0 until ma.hits) later(k * .12f) {
            if (!m.dead) {
                heroStrike(h, m, ma.mul, true)
                if (ma.psn > 0 && !m.dead) { m.psnT = 3f; m.psnD = max(m.psnD, Game.heroHit(h) * ma.psn) }
                if (ma.frz > 0 && !m.dead) m.frz = max(m.frz, ma.frz * (if (m.kind == 'b') .5f else 1f))
                if (ma.splash > 0) { boom(h.ess, m.wx - cam, laneAt(m.wx - cam) - 18, .55f); mons.filter { it !== m && !it.dead && abs(it.wx - m.wx) < 70 }.forEach { hit(it, Game.heroHit(h) * ma.mul * ma.splash, h.ess, false) } }
            }
        }
    }

    /** heavy = 기술이 "맞는 순간" (소리를 준비할 때가 아니라 터질 때 내요) */
    fun hit(m: Mon, d0: Double, col: Int, crit: Boolean, heavy: Boolean = false) {
        if (m.dead) return
        val big = m.kind != 'n'
        val d = d0 * partyMul(m) * (if (m.kind == 'b') 1 + Tree.f("r4") else 1.0) * (if (m.stg > 0) STG_MUL else 1.0)
        m.hp -= d; m.ht = .1f; Pace.hit(d)
        val sx = m.wx - cam; val y = laneAt(sx) - 30
        addFx("hit_spark", 48, 5, 25f, col, sx - 10 + Random.nextFloat() * 20, y - Random.nextFloat() * 20, if (big && heavy) 1.7f else 1.3f, true)
        num(sx, y - 30, Game.fmt(d), if (crit || (big && m.stg > 0)) 0xFFFFD23F.toInt() else if (upT > 0) 0xFFFFE08A.toInt() else Color.WHITE, crit)
        if (big && heavy) Sfx.impact(col) else Sfx.hit(crit)
        if (big) {
            m.wf = if (heavy || crit) .09f else .05f
            if (heavy || crit) { hitPause(if (heavy) .05f else .03f); shake = max(shake, if (m.kind == 'b') .2f else .14f) }
            else if (m.kind == 'b') shake = max(shake, .12f)
            if (m.stg <= 0 && m.stgCool <= 0 && m.hp > 0) { m.poise += d; if (m.poise >= m.max * (if (m.kind == 'b') STG_B else STG_E)) stagger(m) }
        }
        if (m.hp <= 0) kill(m)
    }

    /** 보스는 체력의 15%, 정예는 30% 만큼 맞으면 휘청여요: 준비하던 기술이 끊기고, 그동안 공격을 못 하고, 피해를 1.25배 받아요.
     *  칼데리온 수치(12%·28%, 2초·1.6초)에서 이 게임에 맞게 조금 줄였어요: 방치형이라 보스가 거의 계속 휘청이면 심심해서 */
    private fun stagger(m: Mon) {
        val boss = m.kind == 'b'
        m.stg = if (boss) 1.6f else 1.2f; m.poise = 0.0; m.stgCool = 1.5f; m.lunge = 0f; m.sw = 0f
        val sx = m.wx - cam
        if (m.warn > 0) { m.warn = 0f; m.skT = max(4.0, Data.bosses[m.k]?.every ?: 6.0).toFloat(); num(sx, laneAt(sx) - 150, "기술 끊김!", 0xFF8FE3FF.toInt(), true) }
        m.cd = max(m.cd, .5f)
        if (!boss || wallpaper) num(sx, laneAt(sx) - (if (boss) 124 else 96), "휘청!", 0xFFFFD23F.toInt(), true)   // 앱의 보스는 체력 줄 옆에 "휘청!" 이 떠요
        boom(4, sx, laneAt(sx) - 40, if (boss) 1.4f else 1f)
        Sfx.stagger(); hitPause(.09f); shake = max(shake, if (boss) .4f else .28f); Game.vib(20)
        android.util.Log.d("DMSTG", "stagger " + m.kind + " " + m.k + " t=" + m.t + " hp=" + (m.hp / m.max))
    }
    /** 짧은 멈칫: 세게 맞는 순간 세상이 아주 잠깐 거의 멈춰요 (앱에서만, 흔들림 설정을 따라요) */
    private var hitP = 0f
    private fun hitPause(s: Float) { if (!wallpaper && Game.optShake) hitP = max(hitP, s) }

    private fun kill(m: Mon) {
        m.dead = true; m.dt = 0f
        if (m.kind != 'n') android.util.Log.d("DMSTG", "kill " + m.kind + " " + m.k + " t=" + m.t)
        val sx = m.wx - cam; val y = laneAt(sx)
        var g = if (wpCapped()) 0.0 else m.gold * Game.gmul()
        if (m.kind != 'n' && has("gob")) g *= 1.3
        addFx("coin_burst", 192, 12, 11f, 0, sx, y - 20, .6f, false)
        if (m.kind != 'n') boom(zone().c, sx, y - 40, 1.3f)
        val n = if (g <= 0) 0 else when (m.kind) { 'b' -> 8; 'e' -> 4; else -> 1 }
        for (i in 0 until n) coins.add(Coin(sx * Z, (y - 30) * Z, (Random.nextFloat() - .5f) * 260, -180 - Random.nextFloat() * 200, -i * .03f, g / n, 0))
        val gn = if (m.kind == 'n') 1 else 4
        for (i in 0 until gn) coins.add(Coin(sx * Z, (y - 20) * Z, (Random.nextFloat() - .5f) * 160, -150 - Random.nextFloat() * 120, 0f, m.xp * Game.xpMul() / gn, 1))
        // 결정
        val cry = when (m.kind) { 'b' -> 30 * (1 + Game.zone * .3); 'e' -> 5 * (1 + Game.zone * .2); else -> if (Random.nextFloat() < .04f) 1.0 else 0.0 } + (if (m.kind != 'n' && has("gob")) 2.0 else 0.0)
        if (cry > 0) for (i in 0 until (if (m.kind == 'n') 1 else 3)) coins.add(Coin(sx * Z, (y - 25) * Z, (Random.nextFloat() - .5f) * 200, -200 - Random.nextFloat() * 100, .1f, cry / (if (m.kind == 'n') 1 else 3), 2))
        // 장비
        // 장비는 아주 드물게, 대신 강화석·주문서가 자주 나와요 (하루 종일 도는 게임이라서)
        val dropP = when (m.kind) { 'b' -> .04; 'e' -> .01 + (if (has("gob")) .01 else 0.0); else -> .001 }
        if (Random.nextDouble() < dropP) { dropX = m.wx; later(.4f) { drop() } }
        if (m.kind != 'n') {
            val boss = m.kind == 'b'
            if (boss || Random.nextFloat() < .6f) { val n = floor(((if (boss) 6.0 else 2.0) + Game.zone / (if (boss) 2.0 else 5.0)) * (1 + Game.zf(4))); Game.stones += n; Game.awayStone += n; toast("i/stone", "강화석 +" + n.toInt(), 0xFF8FC4FF.toInt()) }
            if (Random.nextFloat() < (if (boss) .3f else .04f)) { Game.bless++; toast("i/bless", "축복 주문서 +1", 0xFFFFD76A.toInt()) }
            if (Random.nextFloat() < (if (boss) .2f else .025f)) { Game.protect++; toast("i/protect", "보호 주문서 +1", 0xFF8FC4FF.toInt()) }
            Game.invVer++
        }
        // 특성
        bump("kills", 1.0); Game.bookKill(m.k); Game.awayK++; if (m.kind == 'n' && !m.bounty) Game.mateTry(m.k)?.let { nh -> banner("새로운 동료! " + nh.nm, 0xFFFFD76A.toInt()); keepArt() }; Daily.add(2); if (m.kind == 'b' && !m.bounty) Daily.add(0)
        if (m.kind == 'e') bump("elite", 1.0)
        if (!m.bounty) Meet.onKill(m.kind)
        if (m.psnT > 0) {
            bump("psnk", 1.0)
            if (has("veno")) mons.filter { !it.dead && it !== m }.sortedBy { abs(it.wx - m.wx) }.take(3).forEach { it.psnT = 4f; it.psnD = m.psnD }
        }
        if (has("hoya")) { Game.hoyaKills++; val t = min(9, (Game.hoyaKills / 300).toInt()); if (t > Game.tails) { Game.tails = t; say(slotOf("hoya"), "꼬리 " + t + "개!", 0xFFFFA64A.toInt()) } }
        if (has("rumi")) { rumiKills++; if (rumiKills % 30 == 0) later(.1f) { val h = H("rumi"); boom(0, sx, y - 30, 1.6f); shake = .3f; say(slotOf("rumi"), "불씨 폭발!", 0xFFFF9A6E.toInt()); mons.filter { !it.dead }.forEach { hit(it, Game.heroHit(h) * 3, 0, false, true) } } }
        if (has("mor") && Random.nextFloat() < .15f) { soulT = 10f; say(slotOf("mor"), "영혼 수확 +25%", 0xFFC9A2FF.toInt()) }
        if (has("pim") && Random.nextFloat() < .25f) acidT = 4f
        // 스킬 트리
        if (Tree.L("b3") > 0) heroHp = min(Game.maxHp(), heroHp + Game.maxHp() * Tree.f("b3"))
        if (Random.nextDouble() < Tree.f("r3")) later(.05f) { boom(0, sx, y - 30, 1.2f); mons.filter { !it.dead && abs(it.wx - m.wx) < 90 }.forEach { t -> hit(t, Game.heroHit(H(Game.party[0])) * 1.5, 0, false) } }
        // 피버 게이지 · 정수
        addFever(when (m.kind) { 'b' -> 8.0; 'e' -> 4.0; else -> .8 })
        if (m.kind != 'n') { val c = Tree.ZONE_C.getOrElse(zi()) { "purple" }; val a = if (m.kind == 'b') 3.0 else 1.0; Tree.gain(c, a); Tree.add("ess", a) }
        if (m.kind == 'e' && Random.nextDouble() < Tree.f("s2")) later(1f) { rollNow() }
        if (m.bounty) {
            bountyT = 0f; Daily.bountyWin()
            banner("현상금 획득! 결정 +" + Daily.B_CRY, 0xFFFFD76A.toInt())
            toast("i/bless", "축복 주문서 +" + Daily.B_BLESS + " · 보호 주문서 +" + Daily.B_PROTECT, 0xFFFFD76A.toInt()); toast("i/stone", "강화석 +" + Daily.B_STONE, 0xFF8FC4FF.toInt())
            for (i in 0 until 24) coins.add(Coin(sx * Z, (y - 30) * Z, (Random.nextFloat() - .5f) * 320, -200 - Random.nextFloat() * 240, -i * .02f, 0.0, 2))
            spawnT = 1.5f
        } else if (m.kind == 'b') {
            bump("boss", 1.0); Tree.add("boss"); Game.bossZ = -1
            Game.zone++; Game.step = 0; boneUsed = false
            later(3.6f) { Meet.check() }
            banner("보스 처치!", 0xFFFFD76A.toInt())
            // 2027-01-03 끝없는 원정길: 12구역 문지기를 넘어도 탑에는 닿지 않아요. 탑은 또 자라나고 길은 끝없이 이어져요 (방치형이라 결말이 없어요)
            if (Game.zone > ROAD) {   // 13구역부터 보스마다 큰 보상: 축복·보호 주문서를 꼭 하나씩
                Game.bless++; Game.protect++; Game.invVer++
                later(.3f) { toast("i/bless", "구역 돌파 보상 · 축복 주문서 +1 · 보호 주문서 +1", 0xFFFFD76A.toInt()) }
            }
            later(.9f) { fade = 1f; keepArt(); banner(when {
                Game.zone == ROAD -> "탑은 또 한 뼘 자라났어요 · 원정길은 계속돼요"
                roundStart() -> round().toString() + "바퀴째 원정길 · " + zone().nm + " · 몬스터가 더 강해져요"
                else -> (Game.zone + 1).toString() + "구역 " + zone().nm + " 도착" }, 0xFFBFE6FF.toInt()) }
            // 보스를 처음 잡으면 새 강화가 열려요 (구역 수련). 원정의 힘은 13구역에 들어설 때, 그 뒤 6구역마다
            val zk = Game.ZUPS.indexOfFirst { it.need == Game.zone }
            if (zk >= 0 && !Game.easy) later(2.4f) { banner("새 수련이 열렸어요 · " + Game.ZUPS[zk].nm + " (강화 메뉴)", 0xFFFFD76A.toInt()) }
            if (Game.lapUpAt(Game.zone) && !Game.easy) later(2.4f) { banner("원정의 힘 " + Game.laps() + "단계! 공격·체력·골드 +" + Game.laps() * 5 + "%", 0xFFFFD76A.toInt()) }
            later(3.2f) { rollNow() }
        } else {
            groupLeft--
            if (groupLeft <= 0) { Game.step++; if (Game.step > 9) Game.step = 5 }
        }
        Game.saveSoon()   // 잡을 때마다 저장하면 한꺼번에 여러 마리 잡을 때 화면이 멈칫해서, 10초에 한 번만 (2026-12-25)
    }

    /** 몬스터가 장비를 떨어뜨림: 땅에 빛기둥과 함께 놓이고, 파티가 지나가면 주워요 */
    private var dropX = 0f

    // ---------- 진화 주사위 굴림 연출 (다이스 서바이버 원작 굴림 방식) ----------
    private class Reel(val res: Int, val start: Int, val T: Float, val held: Boolean, val slow: Boolean) { val K = 18 + ((res - start + 6) % 6); var done = false; var pop = 0f; var flash = 0f }
    private var rollKey: String? = null; private var rollRes: Dice.Result? = null; private var rollT = 0f; private var rollEnd = 0f; private var shown = false
    private val reels = ArrayList<Reel>(); private val sparks = ArrayList<FloatArray>() // x y vx vy life col
    private var teaseT = 0f; private var redT = 0f
    private val rains = ArrayList<FloatArray>(); private var countT = 0f
    private var pendingFever = false
    fun addFever(v: Double) {
        if (Dice.feverOn()) return
        Dice.fever = min(100.0, Dice.fever + v * (1 + Game.zf(3)))
        if (Dice.fever >= 100) {
            Dice.fever = 0.0; Dice.feverUntil = System.currentTimeMillis() + 30_000
            banner("피버 타임! 공격 속도·골드 x2", 0xFFFFC94A.toInt()); shake = .4f
            later(1.5f) { Meet.onFever() }
            if (rollRes == null) later(.8f) { rollNow(true) } else pendingFever = true
        }
    }
    fun rollNow(fever: Boolean = false) {
        if (rollRes != null) { if (fever) pendingFever = true; return }
        val r = Dice.roll(fever, if (wpCapped()) 0.0 else max(gpsNow, Game.gps)) ?: return
        rains.clear(); countT = 0f
        rollKey = Dice.buffK.takeIf { it.isNotEmpty() }; rollRes = r; rollT = 0f; shown = false; reels.clear(); sparks.clear()
        val n = r.ids.size
        // 앞 두 칸이 같으면 마지막 칸은 두근두근 천천히
        val ks = r.ids.mapIndexed { i, id -> Dice.facesOf(id)[r.eyes[i] - 1] }
        val tease = n == 3 && (ks[0] == ks[1] || ks[0] == "star" || ks[1] == "star") && !r.held[2]
        var last = 0f
        for (i in 0 until n) {
            val T = if (r.held[i]) 0f else if (i == 2 && tease) 4.65f else 1.1f + i * .95f
            reels.add(Reel(r.eyes[i] - 1, Random.nextInt(6), T, r.held[i], i == 2 && tease)); last = max(last, T)
        }
        teaseT = if (tease) 2.05f else 99f
        rollEnd = last + (if (r.kind >= 3) 3.4f else 2.6f)
        if (r.kind >= 3 && !wallpaper) later(last) { Game.vib(if (r.kind == 4) 220 else 90) }
    }
    private fun reelIdx(R: Reel): Int {
        if (R.done || R.held) return R.res
        val p = min(1f, rollT / max(.01f, R.T)); val pos = R.K * (1 - (1 - p).pow(if (R.slow) 4.5f else 3f))
        return (R.start + floor(pos).toInt()) % 6
    }
    private fun updRoll(dt: Float) {
        val r = rollRes ?: return
        rollT += dt
        for (q in sparks) { q[4] -= dt; q[0] += q[2] * dt; q[1] += q[3] * dt; q[3] += 260 * dt; q[2] *= .97f }
        sparks.removeAll { it[4] <= 0 }
        for (R in reels) { R.pop = max(0f, R.pop - dt); R.flash = max(0f, R.flash - dt) }
        if (rollT > teaseT && reels.any { !it.done }) { redT -= dt; if (redT <= 0) { redT = .55f - .3f * min(1f, (rollT - teaseT) / 2.6f); shake = max(shake, .1f) } }
        for (R in reels) if (!R.done && !R.held && rollT >= R.T) { R.done = true; R.pop = .5f; R.flash = .3f; shake = max(shake, .18f) }
        if (!shown && reels.all { it.done || it.held }) {
            shown = true
            Meet.onRoll(r.kind, rollKey)
            val n = r.ids.size; val y0 = diceY()
            val cnt = when (r.kind) { 4, 3 -> 140; 2 -> 70; else -> 24 }
            val vmax = when (r.kind) { 4, 3 -> 500f; 2 -> 350f; else -> 200f }
            for (k in 0 until cnt) {
                val i = k % n; if (r.kind == 2 && !r.match[i]) continue
                val col = Dice.FACES[Dice.facesOf(r.ids[i])[r.eyes[i] - 1]]!!.col
                val a = Random.nextFloat() * 6.283f; val v = 80 + Random.nextFloat() * (vmax - 80)
                sparks.add(floatArrayOf(diceX(i, n), y0, cos(a) * v, sin(a) * v - 120, 1.1f * (.6f + Random.nextFloat() * .4f), col.toFloat()))
            }
            shake = when (r.kind) { 4, 3 -> .7f; 2 -> .35f; else -> .12f }
            val rn = when (r.kind) { 4 -> 160; 3 -> 90; 2 -> 35; else -> 0 }
            for (k in 0 until rn) rains.add(floatArrayOf(Random.nextFloat() * vw, -20 - Random.nextFloat() * 300, (Random.nextFloat() - .5f) * 40, 80 + Random.nextFloat() * 120, Random.nextFloat()))
            goldShown = Game.gold
            for ((i, id) in r.ids.withIndex()) {
                val f = Dice.FACES[Dice.facesOf(id)[r.eyes[i] - 1]]!!
                num(slotX(i) + 10, slotY(i) - 122, f.nm + " +" + r.gains[i], f.col, r.gains[i] > 1)
            }
            if (r.awoke.isNotEmpty()) later(rollEnd - rollT + .2f) {
                for (id in r.awoke.distinct()) { val i = slotOf(id); banner(H(id).nm + " " + Dice.awName(id) + "!", 0xFFFFE9A0.toInt()); boom(4, slotX(i), slotY(i) - 30, 2f); boom(2, slotX(i), slotY(i) - 30, 1.6f) }
                shake = .5f; Game.heroVer++
            }
        }
        if (shown) countT += dt
        for (q in rains) { q[1] += q[3] * dt; q[3] += 300 * dt; q[0] += q[2] * dt; q[4] += dt }
        rains.removeAll { it[1] > fieldH + 30 }
        if (rollT > rollEnd) {
            val tease = teaseT < 90
            rollRes = null
            if (r.kind == 0 && tease && !r.fever) { addFever(30.0); toast(null, "아깝다! 피버 게이지 +30", 0xFFFFB36B.toInt()) }
            if (pendingFever) { pendingFever = false; later(.6f) { rollNow(true) } }
        }
    }
    private val DS = 60f
    private fun diceY() = if (wallpaper) top + 300f else fieldH * .43f
    private fun diceX(i: Int, n: Int) = vw / 2 + (i - (n - 1) / 2f) * min(vw * .3f, DS * 1.55f)
    private val flashP = Paint().apply { isFilterBitmap = true }
    /** 원작 면 그림: 176칸, 앞면(88) 가운데 = (76, 94) */
    private fun drawDie(c: Canvas, x: Float, y: Float, S: Float, img: String, rotDeg: Float, flash: Float) {
        val b = Sprites[img] ?: return
        val k = S / 88f
        c.save(); c.rotate(rotDeg, x, y)
        dR.set(x - 76 * k, y - 94 * k, x + 100 * k, y + 82 * k); c.drawBitmap(b, null, dR, smooth)
        if (flash > 0 && Game.optFlash) { flashP.colorFilter = PorterDuffColorFilter((((flash / .3f) * 230).toInt() shl 24) or 0xFFFFFF, PorterDuff.Mode.SRC_ATOP); c.drawBitmap(b, null, dR, flashP) }
        c.restore()
    }
    private fun drawRoll(c: Canvas) {
        val r = rollRes ?: return
        val n = r.ids.size; val y0 = diceY()
        val a = min(1f, rollT / .25f) * (if (rollT > rollEnd - .4f) max(0f, (rollEnd - rollT) / .4f) else 1f)
        fill.color = ((a * 170).toInt() shl 24) or 0x06080D; c.drawRect(-20f, -20f, vw + 20, fieldH + 20, fill)
        if (Game.optRed && rollT > teaseT && reels.any { !it.done }) { fill.color = (((redT / .55f) * 70).toInt().coerceIn(0, 255) shl 24) or 0xFF2020; c.drawRect(-20f, -20f, vw + 20, fieldH + 20, fill) }
        c.saveLayerAlpha(-20f, -20f, vw + 20, fieldH + 20, (a * 255).toInt())
        for (i in 0 until n) {
            val R = reels[i]; val id = r.ids[i]; val x = diceX(i, n)
            val idx = reelIdx(R); val k = Dice.facesOf(id)[idx]
            val spinning = !R.done && !R.held
            val p = if (spinning) min(1f, rollT / max(.01f, R.T)) else 1f
            val dy = if (spinning) -abs(sin(rollT * 11)) * DS * .12f * (1 - p) else 0f
            val rot = if (spinning) sin(rollT * 14) * .3f * (1 - p) * 57.3f else 0f
            val sc = 1 + .25f * (R.pop / .5f)
            val S = DS * sc
            // 그림자
            fill.color = 0x73000000; dR.set(x - S * .375f, y0 + S * .5f - S * .07f, x + S * .375f, y0 + S * .5f + S * .07f); c.drawOval(dR, fill)
            // 빛 (굴리는 중 .6, 멈춤 .4, 맞은 칸 1.0)
            val ga = if (spinning) .6f else if (shown && r.match[i]) 1f else .4f
            Sprites[Dice.glow(k)]?.let { g -> val gs = 282f * S / 88f; addP.alpha = (ga * 255).toInt(); dR.set(x - gs / 2 + S * .06f, y0 + dy - gs / 2 - S * .06f, x + gs / 2 + S * .06f, y0 + dy + gs / 2 - S * .06f); c.drawBitmap(g, null, dR, addP); addP.alpha = 255 }
            drawDie(c, x, y0 + dy, S, Dice.img(k, idx), rot, R.flash)
            if (R.held) Sprites["d/hold"]?.let { h -> val hs = 112f * S / 88f; dR.set(x - hs / 2, y0 - hs / 2, x + hs / 2, y0 + hs / 2); c.drawBitmap(h, null, dR, smooth) }
            if (!spinning) {
                val f = Dice.FACES[k]!!
                outlined(c, f.nm + (if (shown) " +" + r.gains[i] else ""), x, y0 + S * .5f + 22, 14f, f.col, Paint.Align.CENTER, 3f)
                outlined(c, H(id).nm, x, y0 + S * .5f + 38, 11f, 0xFFDAD6E8.toInt(), Paint.Align.CENTER, 3f)
            }
        }
        for (q in sparks) { fill.color = ((min(1f, q[4] / .5f) * 255).toInt() shl 24) or (q[5].toInt() and 0xFFFFFF); c.drawRect(q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2, fill) }
        val cs = Sprites["e/coin_spin"]
        for (q in rains) cellAt(c, cs, 32, ((q[4] * 16).toInt() + (q[0].toInt() % 8)) % 8, 0, q[0], q[1], 22f, pix)
        if (shown) {
            val t = rollT - reels.maxOf { it.T }
            val s = if (t < .25f) 1.6f - .6f * (t / .25f) else 1f
            val ty = y0 - DS * .5f - 44
            val tc = if (r.kind == 4) Color.HSVToColor(floatArrayOf((tod * 360) % 360, .55f, 1f)) else r.comboCol
            val title = (if (r.kind == 4) "잭팟! " else "") + r.combo; val tsz = if (r.kind >= 3) 34f else 28f
            txt.typeface = Sprites.title; txt.textSize = tsz; val fit = min(1f, (vw - 28) / max(1f, txt.measureText(title) + 12))
            c.save(); c.scale(s * fit, s * fit, vw / 2, ty - 10)
            outlined(c, title, vw / 2, ty, tsz, tc, Paint.Align.CENTER, 6f, Sprites.title)
            c.restore()
            val sub = (if (r.streak >= 2) r.streak.toString() + "연속 트리플! · " else "") + (if (r.buffTxt.isNotEmpty()) "다음 보스까지 " + r.buffTxt else "진화 주사위") + " · 결정 +" + r.cry.toInt()
            outlined(c, sub, vw / 2, ty + 20, 13f, if (r.mul > 1) 0xFFFFE9A0.toInt() else 0xFFE8E2FF.toInt(), Paint.Align.CENTER, 3f)
            // 골드가 촤르르 올라가요
            if (r.gold > 0) { val k = min(1f, countT / 1.4f); val v = r.gold * (1 - (1 - k) * (1 - k) * (1 - k))
                outlined(c, "+" + Game.fmt(v) + " 골드", vw / 2, y0 + DS * .5f + 62, if (r.kind >= 3) 26f else 19f, 0xFFFFD23F.toInt(), Paint.Align.CENTER, 5f, Sprites.title) }
            if (r.essTxt.isNotEmpty()) outlined(c, "정수 " + r.essTxt, vw / 2, y0 + DS * .5f + 82, 12f, 0xFFC9E6FF.toInt(), Paint.Align.CENTER, 3f)
        } else outlined(c, if (r.fever) "피버 굴림! ★황금 고정" else "진화 주사위", vw / 2, y0 - DS * .5f - 44, 24f, if (r.fever) 0xFFFFC94A.toInt() else 0xFFE8E2FF.toInt(), Paint.Align.CENTER, 5f, Sprites.title)
        c.restore()
    }

    private fun drop() { loots.add(Loot(Game.rollDrop(), dropX + Random.nextFloat() * 30 - 15)) }
    private fun collect(l: Loot) {
        val it = l.item
        val got = Game.pickUp(it)
        bump("gear", 1.0)
        Game.awayAdd(it.key)
        val g = Data.grades[it.def.g]
        toast("g/" + it.def.ic, "[" + g.g + "] " + it.def.nm + (if (Game.isEquipped(it)) " 장착!" else " 가방에") + (if (got > 0) " · 분해 강화석 +" + got.toInt() else ""), g.color)
        if (it.def.g >= 4) { banner(g.g + " 등급 획득! " + it.def.nm, g.color); shake = .3f; boom(4, hx(), lane() - 40, 1.6f) }
    }
    /** 강화 결과 연출 (앱 화면에서 부름) */
    fun enhFx(r: Int, it: Item) {
        val g = Data.grades[it.def.g]
        when (r) {
            0 -> { banner("+" + it.enh + " 강화 성공! " + it.def.nm, if (it.enh >= 7) 0xFFFF7AD9.toInt() else 0xFF7EE08A.toInt()); boom(4, hx(), lane() - 40, 1.2f + it.enh * .08f); if (it.enh >= 7) { shake = .35f; boom(2, hx(), lane() - 40, 1.8f) } }
            1 -> { banner("강화 실패… +" + it.enh, 0xFFFF7A6E.toInt()); shake = .2f }
            2 -> { banner("보호 주문서가 지켜줬어요 (+" + it.enh + ")", 0xFF8FC4FF.toInt()) }
        }
        toast("g/" + it.def.ic, it.def.nm + " +" + it.enh + (if (r == 0) " 성공" else " 실패"), if (r == 0) g.color else 0xFFFF7A6E.toInt())
    }

    private fun slotOf(id: String) = max(0, Game.party.indexOf(id))

    /** 변신 조건 진행 올리기 (승급 5단계를 마친, 아직 변신 안 한 파티 영웅만) */
    private fun bump(key: String, v: Double) {
        for (id in Game.party) {
            val h = H(id)
            if (h.ck != key || Game.pr(id) < 5 || Game.tf.contains(id)) continue
            Game.cnt[id] = if (key == "nohit") max(Game.cnt[id] ?: 0.0, v) else (Game.cnt[id] ?: 0.0) + v * (1 + Tree.f("p3"))
        }
    }
    /** 승급 빛 (원본 그림 14장, 2.6초). big = 변신, 작은 것 = 승급 단계 올릴 때 */
    private val promos = ArrayList<FloatArray>()   // 자리, 시작 시각, 크기
    val tfHide = HashSet<String>()                 // 빛이 닿기 전까지는 예전 모습
    fun promoFx(id: String, big: Boolean) { val i = slotOf(id); if (i >= 0) promos.add(floatArrayOf(i.toFloat(), tod, if (big) 1f else .6f)) }
    fun debugPromo() { val id = Game.party[0]; Game.tf.remove(id); Game.promo[id] = 5; Game.cnt[id] = Game.need(H(id)) * 2; keepArt() }
    private fun drawPromos(c: Canvas) {
        val b = Sprites["e/promote_light"]; val it = promos.iterator()
        while (it.hasNext()) { val p = it.next(); val T = tod - p[1]
            if (T > 2.6f || T < 0 || b == null) { it.remove(); continue }
            val f = min(13, (T / 2.6f * 14).toInt()); val i = p[0].toInt(); val k = SKK * 1.7f * p[2]   // 여기는 이미 세상 단위로 그리는 곳
            val x = slotX(i); val fy = slotY(i)
            sR.set(f * 140, 0, f * 140 + 140, 360); dR.set(x - 70 * k, fy - 330 * k, x + 70 * k, fy + 30 * k)
            c.drawBitmap(b, sR, dR, addP); if (T < 1.2f) c.drawBitmap(b, sR, dR, addP) }   // 처음 1.2초는 두 번 겹쳐 더 밝게
    }
    private fun checkTf() {
        for (id in Game.party.toList()) {
            val h = H(id)
            if (Game.pr(id) < 5 || Game.tf.contains(id)) continue
            if (Game.progress(h) >= Game.need(h)) {
                // 승급(변신) 순간: 하늘에서 빛이 내려오고, 땅에 닿을 때 모습이 바뀌어요
                Game.tf.add(id); Game.heroVer++; Game.save()
                tfHide.add(id); promoFx(id, true)
                later(.32f) { tfHide.remove(id); keepArt(); val i = slotOf(id); if (i >= 0) { banner(h.nm + " 승급! " + h.tf, 0xFFFFD76A.toInt()); boom(h.ess, slotX(i), slotY(i) - 30, 1.8f); if (Game.optShake) shake = .4f } }
            }
        }
    }

    /** 시험용: 파티를 바로 쓰러뜨려 쓰러짐 모션 보기 */
    fun debugDie() { if (!dead) { boneUsed = true; heroHp = 0.0; heroDie() } }
    private fun heroDie() {
        if (has("bone") && !boneUsed) { boneUsed = true; heroHp = Game.maxHp() * .5; say(slotOf("bone"), "되살아나기!", 0xFFC9A2FF.toInt()); boom(2, hx(), lane() - 30, 1.2f); return }
        bump("revive", 1.0)
        if (bountyT > 0) { bountyT = 0f; Daily.bountyLost() }
        else mons.firstOrNull { it.kind == 'b' && !it.dead && !it.bounty }?.let { Game.bossLost(it.hp / it.max); Pace.lost() }   // 강화 화면 추천 "보스까지 약 N레벨" 계산용
        dead = true; deadT = 0f; sfx.clear(); Cast.list.clear()
        banner(if (Game.zone == Game.WALL_Z && Game.hardOn && Game.tabOpen(2)) "첫 고비! 장비를 끼우고 강화하면 이길 수 있어요" else "후퇴! 강화하고 다시 도전", 0xFFFF7A6E.toInt())
        later(3.1f) { mons.clear(); Game.step = 0; heroHp = Game.maxHp(); dead = false; spawnT = 1f; boneUsed = false; noHitT = 0f }
    }

    /** 적 몬스터가 쏜 기술 (동료일 때와 같은 기술: Data.mateAtk) */
    private class EShot(val src: Mon, val ma: Data.MateAtk, val x0: Float, val y0: Float, val tx: Float, val ty: Float, val dur: Float, val dmg: Double) { var x = x0; var y = y0; var t = 0f; val tr = ArrayList<FloatArray>() }
    private val eshots = ArrayList<EShot>()
    /** 보통 몬스터 기술: 부딪치기(d)는 달려들어 여러 번, 나머지는 날아가는 탄. 기술은 평소 한 번 공격보다 1.3배쯤 세요 */
    private fun enemySkill(m: Mon, ma: Data.MateAtk, sx: Float, ln: Float, hx: Float) {
        if (dead || m.dead) return
        val dmg = m.atk * ma.mul * max(1, ma.hits) * 1.3 * (1 + ma.splash * .3 + ma.psn)
        if (ma.st == 'd') {
            val n = max(1, ma.hits)
            for (i in 0 until n) later(i * .16f) { if (!m.dead && !dead) { m.lunge = .16f; hurt(m, dmg / n); addFx("hit_spark", 48, 5, 25f, 4, hx + 20, ln - 34, 1.1f, true) } }
            return
        }
        // 몸 앞쪽(입·손 쪽)에서 나가요: 예전엔 몸 한가운데에서 나와 몸을 뚫고 나오는 것처럼 보였어요
        val my = monMid(m); val fx = sx - (Sprites.body(m.k)?.front ?: 10) * m.sc * .7f
        val T = when (ma.st) { 'n' -> .32f; 't' -> .7f; 'f' -> .55f; else -> .48f } * ((fx - hx) / 260f).coerceIn(.6f, 1.6f)
        eshots.add(EShot(m, ma, fx, my, hx + 14, ln - 40, T, dmg))
    }
    private fun drawEShots(c: Canvas) {
        for (e in eshots) {
            val ma = e.ma; val ang = Math.toDegrees(atan2((e.ty - e.y0).toDouble(), (e.tx - e.x0).toDouble())).toFloat()
            shotArt(c, ma, e.x, e.y, ang, e.tr, ma.st == 'f')
        }
    }
    private val tintP = Paint().apply { isFilterBitmap = false }
    private val tintF = HashMap<Int, PorterDuffColorFilter>()
    private val tR = Rect(); private val tD = RectF()
    /** 몬스터 기술 탄 그림 (c/m_*): 윗줄은 몬스터 색을 곱하고, 아랫줄(흰 빛)은 그대로 얹어요. 그림 1칸 = 2단위 × k */
    private fun mShot(c: Canvas, name: String, cw: Int, ch: Int, f: Int, x: Float, y: Float, col: Int, ang: Float, k: Float = 1f, al: Int = 255) {
        val b = Sprites["c/" + name] ?: return
        c.save(); c.rotate(ang, x, y); tD.set(x - cw * k, y - ch * k, x + cw * k, y + ch * k)
        tR.set(f * cw, 0, (f + 1) * cw, ch); tintP.colorFilter = tintF.getOrPut(col) { PorterDuffColorFilter(col or 0xFF000000.toInt(), PorterDuff.Mode.MULTIPLY) }; tintP.alpha = al; c.drawBitmap(b, tR, tD, tintP)
        tR.set(f * cw, ch, (f + 1) * cw, ch * 2); tintP.colorFilter = null; c.drawBitmap(b, tR, tD, tintP); tintP.alpha = 255
        c.restore()
    }
    /** 바늘(n) · 던지기(t) · 구슬(o) · 불덩이(f): 동료와 적이 같은 그림을 써요. ang = 날아가는 방향(도) */
    private fun shotArt(c: Canvas, ma: Data.MateAtk, x: Float, y: Float, ang: Float, tr: List<FloatArray>, big: Boolean) {
        val fr = ((tod * 12).toInt()) % 4
        when (ma.st) {
            'n' -> mShot(c, "m_needle", 20, 8, 0, x, y, ma.col, ang)
            't' -> { mShot(c, "m_rock", 14, 14, fr, x, y, ma.col, 0f, .85f) }
            else -> {
                tr.forEachIndexed { i, p -> if (i > 0) mShot(c, "m_orb", 14, 14, (fr + i) % 4, p[0], p[1], ma.col, 0f, (if (big) .7f else .55f) - i * .09f, (170 - i * 32).coerceAtLeast(0)) }
                glow(c, x, y, if (big) 40f else 28f, ma.col, .7f)
                if (big) mShot(c, "m_fire", 22, 14, fr, x, y, ma.col, ang, .9f) else mShot(c, "m_orb", 14, 14, fr, x, y, ma.col, 0f, .8f)
            }
        }
    }
    /** 파티가 맞음 (보스 기술 포함). 특성: 연막, 얼음 방패, 눈덩이, 반격, 불사조 */
    private fun hurt(src: Mon?, d0: Double) {
        if (dead) return
        if (has("kai") && Random.nextFloat() < .25f) { say(slotOf("kai"), "연막!", 0xFF8FC4FF.toInt()); return }
        if (shield) { shield = false; say(slotOf("serin"), "얼음 방패", 0xFF8FE4FF.toInt()); return }
        var d = d0
        if (yetiT > 0) d *= .7
        d *= 1 - Tree.f("b2")
        heroHp -= d; noHitT = 0f; standT = 0f
        hitFlash = .15f
        bump("hits", 1.0)
        num(hx(), lane() - 80, "-" + Game.fmt(d), 0xFFFF6B5E.toInt(), false)
        if (has("yeti") && yetiT <= -3f) { yetiT = 5f; src?.let { it.frz = 1f }; say(slotOf("yeti"), "눈덩이!", 0xFFBFE6FF.toInt()) }
        if (has("frost") && src != null && !src.dead) { val h = H("frost"); hit(src, Game.heroHit(h), 3, false) }
        if (has("phoenix") && heroHp < Game.maxHp() * .3 && phoenixCd <= 0) {
            phoenixCd = 60f; heroHp += Game.maxHp() * .3; boom(0, hx(), lane() - 30, 1.6f); say(slotOf("phoenix"), "불사조!", 0xFFFF9A6E.toInt())
            mons.filter { !it.dead }.forEach { it.wx += 30 }
        }
        if (heroHp <= 0) { heroHp = 0.0; heroDie() }
    }
    private var hitFlash = 0f

    private var goldPop = 0.0; private var goldPopT = 0f   // 주운 골드를 모아서 머리 위에 작게 "+N"
    /** live = 지금 싸워서 번 골드 (초당 골드 계산에 넣어요). 쉬는 동안 골드·주사위 보상은 false: 넣으면 초당 골드가 부풀어서
     *  다음 쉬는 동안 골드가 또 커지는 눈덩이가 돼요 (2026-12-28 "며칠 두니 돈이 막 올라가"의 원인) */
    fun gainGold(v: Double, live: Boolean = true) { Game.gold += v; if (live) earn.addLast(Pair(tod, v)) }
    /** 배경화면은 앱을 연 뒤 8시간이 지나면 골드를 더 안 벌어요 (싸움은 계속 보여요) */
    fun wpCapped() = wallpaper && Game.idleFull()
    private var fullShown = false
    // ---------- 2027-01-03 창고 꽉 참 소동 ("케릭터가 손들고 무거우니 우리좀 해결해줘, 소리지르면서 좌우로 뛰어다니는", 영상 시안 "괜찮은데?") ----------
    // 꽉 차면 싸움을 멈추고, 영웅들이 손을 번쩍 들고 좌우로 허둥지둥 뛰며 말풍선을 하나씩 띄워요. 옆에는 금자루 더미.
    // 앱을 열면 더미를 톡! → 금화가 와르르 → 폴짝 → 다시 출발 → 그다음에 늘 보던 "자리를 비운 동안" 창.
    var fussApp = false                       // 앱: 꽉 찬 채로 열었어요 (톡 누르기 전까지 소동)
    var fussGold = 0.0                        // 앱을 톡 누르기 전에 닫으면 이 골드를 그냥 줘요 (잃지 않게)
    var fussDone: (() -> Unit)? = null        // 톡 → 다시 출발 뒤에 부를 일 (자리를 비운 동안 창)
    private var unloadT = -1f; private var fussT = 0f; private var wasFuss = false
    private val FUSS_LINES = arrayOf("무거워요!", "도와줘요!", "짐 좀 내려 줘!")
    fun unloadPending() = !fussApp && unloadT < 0
    /** 톡 누르기 전에 앱을 닫으면: 골드는 그냥 받고 소동도 끝 (잃지 않게) */
    fun fussSettle() { if (!fussApp) return; fussApp = false; fussDone = null; if (fussGold > 0) { gainGold(fussGold, false); Game.save() }; fussGold = 0.0 }
    fun fussing() = unloadT < 0 && ((wallpaper && Game.idleFull()) || (!wallpaper && fussApp))
    private fun fussStop() = fussing() || unloadT >= 0
    private fun pileX() = hx() + 150f
    private fun fussX(i: Int): Float { val per = floatArrayOf(9f, 7f, 8.2f, 7.6f, 8.8f)[i]; val ph = floatArrayOf(0f, .35f, .62f, .15f, .8f)[i]
        val u = fussT / per + ph; val f = u - floor(u); val tr = if (f < .5f) 2 * f else 2 - 2 * f; return hx() - 230f + 310f * tr }
    private fun fussDir(i: Int): Float { val per = floatArrayOf(9f, 7f, 8.2f, 7.6f, 8.8f)[i]; val ph = floatArrayOf(0f, .35f, .62f, .15f, .8f)[i]
        val u = fussT / per + ph; return if (u - floor(u) < .5f) 1f else -1f }
    /** 앱에서 짐 더미를 톡: 금화가 튀어 올라 골드 쪽으로 날아가요 (진짜 골드는 다음 창에서 받아요: 보이기만 하는 금화) */
    fun unload() {
        if (!fussApp || unloadT >= 0) return
        unloadT = 0f; fussApp = false; fussGold = 0.0
        val sx = pileX() * Z; val sy = (lane() - 20) * Z
        for (i in 0 until 26) coins.add(Coin(sx + (Random.nextFloat() - .5f) * 30, sy, (Random.nextFloat() - .6f) * 380, -260f - Random.nextFloat() * 260, -i * .015f, 0.0, 3))
        boom(4, pileX(), lane() - 14, 1f); shake = max(shake, .2f); Sfx.coin()
    }
    private fun gainXp(v: Double) {
        Game.xp += v; gemCount++; bump("gems", 1.0)
        if (has("lilia") && Random.nextFloat() < .08f) { flowers.add(floatArrayOf(3f, .5f)); bump("flowers", 1.0); say(slotOf("lilia"), "독꽃!", 0xFF7EE08A.toInt()) }
        if (has("volt") && gemCount % 100 == 0) { val h = H("volt"); say(slotOf("volt"), "자석 방전!", 0xFFFFE066.toInt()); mons.filter { !it.dead }.forEach { boom(4, it.wx - cam, laneAt(it.wx - cam) - 30, .9f); hit(it, Game.heroHit(h) * 4, 4, false) } }
        while (Game.xp >= Game.xpNeed()) {
            Game.xp -= Game.xpNeed(); Game.hl++
            num(hx(), lane() - 110, "레벨 업!", 0xFF6FD3FF.toInt(), true)
            boom(3, hx(), lane() - 10, 1f); heroHp = Game.maxHp()
            if (has("aria")) { overT = 5f; say(slotOf("aria"), "과충전!", 0xFFC9A2FF.toInt()) }
        }
    }

    var tapN = 0
    fun tap(x: Float, y: Float) {
        if (y > fieldH) return
        tapN++
        if (!wallpaper && fussApp) { unload(); return }   // 어디를 눌러도 짐 내리기 (아주 쉽게)
        if (fussStop()) return
        picks.filter { it.got < 0 && it.t > .3f }.minByOrNull { hypot(it.gx - x, it.gy - y) }?.let { p ->
            if (hypot(p.gx - x, p.gy - y) < 44) { p.got = 0f; bump("taps", 1.0); return }
        }
        val tg = target()
        if (tg != null && tg.wx - cam < ww && !dead) hit(tg, Game.dmg() * .3, 4, false)
        else coins.add(Coin(x, y, (Random.nextFloat() - .5f) * 120, -200f, 0f, max(1.0, Game.mGold(Game.zone * 10 + Game.step) * Game.gmul() * .25), 0))
        addFx("hit_spark", 48, 5, 25f, 4, x / Z, y / Z, 1f, true)
    }

    fun tick(nowMs: Long) {
        start()
        val dt = if (Pace.on) .05f else if (lastMs == 0L) .016f else min(.05f, (nowMs - lastMs) / 1000f)
        lastMs = nowMs
        Pace.frame(dt, ff)
        repeat(ff) { if (hitP > 0) { hitP -= dt; update(dt * .08f) } else update(dt) }
    }
    var ff = 1   // 시험용: 게임 시간 배속 (Pace)

    /** 오늘의 현상금 보스: 지금 싸우던 몬스터를 치우고, 보통 보스보다 센 보스가 와요. 60초 안에 잡아야 해요 */
    var bountyT = 0f
    fun startBounty(): Boolean {
        if (dead || bountyT > 0) return false
        val z = ZONES[Random.nextInt(ZONES.size)]; val ml = Game.zone * 10 + 9
        mons.clear()
        val hp = Game.mHp(ml) * 9.0 * 2.2
        mons.add(Mon(z.b.first, "현상금 " + z.b.second, 'b', hp, hp, Game.mAtk(ml) * 1.9, Game.mGold(ml) * 60.0, 60.0, cam + ww * 1.02f, 2f).apply { bounty = true; skT = (Data.bosses[k]?.every ?: 6.0).toFloat() + 2 })
        bountyT = Daily.B_SEC; spawnT = 0f
        banner("오늘의 현상금 · " + z.b.second + " · 60초!", 0xFFFFD76A.toInt()); shake = .5f
        return true
    }

    private fun update(dt: Float) {
        tod += dt
        Pace.tick(dt)
        Game.saveTick()
        if (bountyT > 0) { val b0 = bountyT; bountyT -= dt
            if (b0 > 30f && bountyT <= 30f) banner("현상금 30초 남음", 0xFFFFD76A.toInt())
            if (b0 > 10f && bountyT <= 10f) banner("현상금 10초 남음!", 0xFFFF7A6E.toInt())
            if (bountyT <= 0f) { bountyT = 0f; mons.removeAll { it.bounty && !it.dead }; Daily.bountyLost(); banner("현상금 보스가 달아났어요", 0xFFFF7A6E.toInt()); spawnT = 1f } }
        timers.filter { it.first <= tod }.also { timers.removeAll(it.toSet()) }.forEach { it.second() }
        val fz = fussStop()
        if (fz) { if (unloadT < 0) fussT += dt
            if (!wasFuss) { wasFuss = true; mons.clear(); shots.clear(); eshots.clear(); bountyT = 0f; spawnT = 1.5f } }
        else wasFuss = false
        if (unloadT >= 0) { unloadT += dt; if (unloadT >= 1.9f) { unloadT = -1f; fussT = 0f; banner("다시 출발!", 0xFFFFE6B0.toInt()); val f = fussDone; fussDone = null; if (f != null) android.os.Handler(android.os.Looper.getMainLooper()).post { f() } } }
        val ln = lane(); val hx = hx()
        val tg = if (fz) null else target()
        val maxHp = Game.maxHp()
        var walking = false
        if (dead) deadT += dt
        upT = max(0f, upT - dt); msT = max(0f, msT - dt); bigT = max(0f, bigT - dt)
        goldPopT += dt; if (goldPopT > .7f && goldPop >= 1) { num(hx() + 6, lane() - 122, "+" + Game.fmt(goldPop), 0xFFFFCF4A.toInt(), false); goldPop -= kotlin.math.floor(goldPop); goldPopT = 0f }
        else {
            // 회복: 장비 회복, 붕대, 텃밭
            var reg = (maxHp * (if (tg != null) .004 else .03) + maxHp * Game.gear("regen") / 100) * (1 + Game.zf(2))
            if (has("ramu") && noHitT > 5) reg += maxHp * .03
            heroHp = min(maxHp, heroHp + reg * dt)
            noHitT += dt; bump("nohit", noHitT.toDouble())
            if (heroHp < maxHp * .3) bump("low", dt.toDouble())
            val inR = tg != null && tg.wx - cam - hx < range(tg)
            walking = !fz && !inR && !(acts[0].st == "atk" && acts[0].t < 8 / acts[0].fps)   // 휘두르는 동안은 멈춰 서요 (미끄러지지 않게)
            if (tg != null) standT += dt else standT = 0f
            if (has("serin") && standT > 2 && !shield) { shield = true }
        }
        val speedK = (if (overT > 0) 2f else 1f)
        // 영웅들
        for (i in 0 until 5) {
            val a = acts[i]; a.t += dt; a.cd -= dt * speedK; a.skT -= dt
            val id = Game.party.getOrNull(i) ?: continue
            val h = H(id)
            if (dead) continue
            if (a.st == "atk") {
                if (i == 0 && !a.hitDone && a.t >= 3 / a.fps) { a.hitDone = true; if (tg != null && tg.wx - cam - hx < range(tg) + 6) { val ma = Data.mateAtk[id.removePrefix("m_")].takeIf { Data.isMate(id) }; if (ma != null) mateStrike(h, tg, ma) else heroStrike(h, tg, 1.0, false) } }
                if (a.t >= 8 / a.fps) { a.st = if (walking) "walk" else "idle"; a.t = 0f }
            } else {
                val want = if (walking) "walk" else "idle"; if (a.st != want) { a.st = want; a.t = 0f }
            }
            val canHit = if (i == 0) tg != null && tg.wx - cam - hx < range(tg) else tg != null && tg.wx - cam < ww * .98f
            if (canHit && a.cd <= 0 && a.st != "atk") {
                a.st = "atk"; a.t = 0f; a.fps = 22f; a.hitDone = false; a.cd = Game.heroIntv(h).toFloat()
                val hasProj = skm(id, "proj") != null
                if (i > 0) { val sx = slotX(i) + 20; val sy = slotY(i) - 44; val m = tg!!; val ma = Data.mateAtk[id.removePrefix("m_")].takeIf { Data.isMate(id) }; later(.14f) { if (!m.dead && shots.none { it.mk != null && it.mk!!.st == 'd' && it.slot == i }) shots.add(Shot(sx, sy, m, h).apply { mk = ma; slot = i }) } }
                // 원본 기본 공격 모습: 탄이 없는 무기(결계·베기·번개 등)나 대장은 영웅 자리에서 한 번 재생
                if ((!hasProj || i == 0) && sfx.none { it.follow == i && it.key.endsWith("_atk") }) playSk(id, "atk", slotX(i), slotY(i) - 36, 0f, i)
            }
            // 고유 기술: 처음부터 모든 영웅이 써요 (번개·별똥별…). 변신하면 더 자주, 훨씬 세게
            val isTf = Game.tf.contains(id)
            // 휘두르는 중이면 끝날 때까지 기다렸다가, 새로 휘두를 때 기술도 함께 나와요
            if (tg != null && tg.wx - cam < ww * .95f && a.skT <= 0 && (a.st != "atk" || a.t == 0f)) {
                castSwing(i)
                a.skT = if (castEvery > 0) castEvery + i * .8f else h.scd.toFloat() * (if (isTf) 1f else 1.5f)
                val p = Game.heroHit(h) * h.sx * (if (isTf) 1.0 else .4) * (1 + .1 * Game.st(id)) * Dice.skMul(id) * (1 + Tree.f("p1")) * Dice.buffSk()
                if (isTf) num(slotX(i), slotY(i) - 120 - i * 40, h.tf, 0xFFFFD76A.toInt(), false)
                // 원본 기술은 영웅 둘레의 시전 오라로(반투명·작게), 본 연출은 옆모습용 Cast 로
                if (isTf && playSk(id, "sk", slotX(i), slotY(i) - 36, 0f, i, .8f)) sfx.last().al = 120
                val tgs = mons.filter { !it.dead && it.wx - cam < ww }.sortedBy { it.wx }.take(6)
                val one = if (Cast.DEF.containsKey(id)) { Cast.start(id, slotX(i), slotY(i) - 36, tgs.map { it.wx - cam - (if (it.wx - cam > hx + range(it)) 15f + (if (walking && i > 0) 27f else 0f) else 0f) }, ln); Cast.list.last() } else null
                for ((j, m) in tgs.withIndex()) {
                    val dl = if (one != null) Cast.hitTime(one, j) else 0f
                    later(dl) { if (!m.dead) { if (!playSk(id, "hit", m.wx - cam, monMid(m), 0f, -1, 1.3f)) boom(h.ess, m.wx - cam, ln - 36, 1.1f); hit(m, p, h.ess, false, true) } }
                }
            }
        }
        if (walking && !dead) {
            var sp = 78 * Game.walkMul().toFloat()
            if (has("jar")) { runT += dt; if (runT > 3) sp *= 1.2f } else runT = 0f
            cam += sp * dt
            if (has("bolt")) { boltCharge += sp * dt; if (boltCharge > 400) boltCharge = 400f }
            bump("dist", (sp * dt).toDouble())
        } else runT = 0f
        if (Game.party.isNotEmpty()) bump("time", dt.toDouble())
        // 시간 특성
        if (!dead && tg != null && tg.wx - cam < ww * .9f) {
            if (has("bolt") && boltCharge >= 400) { boltCharge = 0f; val h = H("bolt"); say(slotOf("bolt"), "정전기 방전!", 0xFFFFE066.toInt()); castSwing(slotOf("bolt"))
                val ts = mons.filter { !it.dead && it.wx - cam < vw }.sortedBy { it.wx }.take(6); val sl = slotOf("bolt")
                Cast.start("bolt", slotX(sl), slotY(sl) - 36, ts.map { it.wx - cam }, ln); val one = Cast.list.last()
                for ((j, m) in ts.withIndex()) later(Cast.hitTime(one, j)) { if (!m.dead) hit(m, Game.heroHit(h) * 3, 4, false, true) } }
            if (has("orin")) { orinT -= dt; if (orinT <= 0) { orinT = 45f; val h = H("orin"); mons.filter { !it.dead }.maxByOrNull { it.hp }?.let { s -> say(slotOf("orin"), "별똥별!", 0xFFFFB36B.toInt()); boom(0, s.wx - cam, ln - 40, 1.8f); shake = .3f; hit(s, Game.heroHit(h) * 8, 0, true, true) } } }
            if (has("echo")) { echoT -= dt; if (echoT <= 0) { echoT = 1.2f; hit(tg, Game.heroHit(H("echo")) * .5, 2, false) } }
            if (has("peng") && Game.hl >= 10) { pengT -= dt; if (pengT <= 0) { pengT = 2f; val n = min(5, Game.hl / 10); hit(tg, Game.heroHit(H("peng")) * .5 * n, 3, false); tg.frz = .6f } }
            burnT -= dt
            if (burnT <= 0) {
                burnT = 1f
                if (has("magma")) mons.filter { !it.dead && it.wx - cam - hx < range(it) + 10 }.forEach { hit(it, Game.heroHit(H("magma")) * .4, 0, false) }
                if (has("pori")) hit(tg, Game.heroHit(H("pori")) * .3, 1, false)
                if (acidT > 0) mons.filter { !it.dead }.forEach { hit(it, Game.heroHit(H("pim")) * .5, 1, false) }
            }
            val fi = flowers.iterator()
            while (fi.hasNext()) { val f = fi.next(); f[1] -= dt; if (f[1] <= 0) { f[1] = 1f; f[0] -= 1f; hit(tg, Game.heroHit(H("lilia")) * .8, 1, false); boom(1, tg.wx - cam, ln - 20, .6f) }; if (f[0] <= 0) fi.remove() }
        }
        if (has("gron")) { gronT -= dt; if (gronT <= 0 && !dead) { gronT = 30f; heroHp = min(maxHp, heroHp + maxHp * .12); say(slotOf("gron"), "회복 열매 +12%", 0xFF7EE08A.toInt()) } }
        soulT -= dt; overT -= dt; yetiT -= dt; acidT -= dt; phoenixCd -= dt; hitFlash -= dt
        checkT -= dt; if (checkT <= 0) { checkT = 1f; checkTf() }
        // 날아가는 공격
        val si = shots.iterator()
        while (si.hasNext()) {
            val s = si.next(); val ma = s.mk
            val tx = if (s.back) slotX(s.slot) + 20 else s.m.wx - cam; val ty = if (s.back) slotY(s.slot) - 44 else monMid(s.m)
            val dx = tx - s.x; val dy = ty - s.y; val d = hypot(dx, dy)
            val sp = (when (ma?.st) { 'd' -> 520f; 'n' -> 760f; 'o' -> 430f; 't' -> 400f; 'f' -> 460f; else -> 560f }) * dt
            if (s.d0 <= 0f) s.d0 = max(1f, d)
            s.hop = if (ma != null && (ma.st == 't' || ma.st == 'd') && !s.back) sin((1 - d / s.d0).coerceIn(0f, 1f) * PI.toFloat()) * (if (ma.st == 't') 46f else 14f) else 0f
            s.tr.add(0, floatArrayOf(s.x, s.y - s.hop)); while (s.tr.size > 6) s.tr.removeAt(s.tr.size - 1)
            if (s.back) { if (d < sp || s.slot >= Game.party.size) { si.remove(); continue } }
            else if (d < sp || s.m.dead) {
                if (!s.m.dead) { if (ma != null) mateStrike(s.h, s.m, ma) else { if (!s.h.aoe) boom(s.h.ess, tx, ty, .6f); heroStrike(s.h, s.m, 1.0, true) } }
                if (ma != null && ma.st == 'd') { s.back = true; s.d0 = 0f; continue }
                si.remove(); continue
            }
            s.x += dx / d * sp; s.y += dy / d * sp
        }
        // 몬스터
        spawnT -= dt
        val alive = mons.any { !it.dead }
        if (!alive && spawnT <= 0 && !dead && !fz) { spawn(); spawnT = .7f }
        if (alive) spawnT = max(spawnT, .7f)
        for (m in mons.toList()) {
            m.t += dt; m.ht -= dt; m.lunge = max(0f, m.lunge - dt); m.frz -= dt; m.wf -= dt
            if (m.stg > 0) m.stg -= dt else if (m.stgCool > 0) m.stgCool -= dt
            if (m.dead) { m.dt += dt; continue }
            if (m.psnT > 0) { m.psnT -= dt; m.hp -= m.psnD * dt; if (m.hp <= 0) kill(m); if (m.dead) continue }
            val sx = m.wx - cam
            val front = mons.filter { !it.dead && it.wx < m.wx }.maxByOrNull { it.wx }
            val stopAt = if (front != null) front.wx - cam + 40 else hx + range(m) - 4
            if (m.stg > 0) { if (m.stg > 1f) m.wx += 26 * dt }   // 휘청: 살짝 뒤로 밀려나요
            else if (sx > stopAt) m.wx -= (if (m.kind == 'b') 30 else 42) * dt
            else if (!dead && front == null && m.frz <= 0 && m.stg <= 0) {
                m.cd -= dt * (if (has("pori")) .8f else 1f)
                if (m.cd <= 0) { m.cd = if (m.kind == 'b') 1.6f else 1.4f; m.lunge = .16f; hurt(m, m.atk * (.85 + Random.nextDouble() * .3)); if (m.kind == 'b') shake = .25f }
            }
            if (m.kind == 'n' && !dead && sx < ww - 30 && m.frz <= 0) Data.mateAtk[m.k]?.let { ma ->
                if (m.sw > 0) { m.sw -= dt; if (m.sw <= 0) enemySkill(m, ma, sx, ln, hx) }
                else { m.esT -= dt; if (m.esT <= 0 && (ma.st != 'd' || front == null)) { m.sw = .55f; m.esT = 5.5f + Random.nextFloat() * 3f; num(sx, ln - 74, ma.nm + "!", 0xFFFFD9A0.toInt(), false) } }
            }
            if (m.kind != 'n' && !dead && sx < ww && m.stg <= 0) {
                val bs = Data.bosses[m.k]
                m.skT -= dt
                if (bs != null && m.skT <= 0 && m.warn <= 0) { m.warn = 1.2f; num(sx, ln - 150, bs.nm + "!", 0xFFFF7A6E.toInt(), true) }
                if (m.warn > 0) { m.warn -= dt; if (m.warn <= 0) { m.skT = max(4.0, bs?.every ?: 6.0).toFloat(); shake = .5f; boom(0, hx, ln - 20, 1.6f); hurt(m, m.atk * (bs?.mul ?: 1.0) * 2.2) } }
            }
        }
        val ei = eshots.iterator()
        while (ei.hasNext()) { val e = ei.next(); e.t += dt; val u = min(1f, e.t / e.dur); e.x = e.x0 + (e.tx - e.x0) * u; e.y = e.y0 + (e.ty - e.y0) * u - (if (e.ma.st == 't') sin(u * PI.toFloat()) * 70 else 0f)
            e.tr.add(0, floatArrayOf(e.x, e.y)); if (e.tr.size > 5) e.tr.removeAt(5)
            if (u >= 1f) { ei.remove(); if (!dead) { addFx("hit_spark", 48, 5, 25f, 4, e.x, e.y, 1.3f, true); hurt(e.src, e.dmg); if (e.ma.splash > 0) shake = max(shake, .15f) } } }
        mons.removeAll { (it.dead && it.dt > .6f) || it.wx - cam < -200 }
        fx.removeAll { it.t += dt; it.t * it.fps >= it.fr }
        sfx.removeAll { it.t += dt; it.t * it.m.fps >= it.m.n }
        Cast.S = if (wallpaper) .95f else .9f   // 사용자: 번개·날아가는 공격이 너무 커서 조금 줄임
        Cast.update(dt) { if (!wallpaper) shake = max(shake, .22f) }
        nums.removeAll { it.t += dt; it.t >= .9f }
        toasts.removeAll { it.t += dt; it.t >= 3.2f }
        val li = loots.iterator()
        while (li.hasNext()) {
            val l = li.next(); l.t += dt
            if (l.fly < 0) {
                if (l.wx - cam <= hx + 20 || l.t > 9) { l.fly = 0f; l.x = (l.wx - cam) * Z; l.y = (ln - 14) * Z }
            } else {
                l.fly += dt
                val tx = vw - 34; val ty = top + 60
                l.x += (tx - l.x) * min(1f, dt * 6); l.y += (ty - l.y) * min(1f, dt * 6) - (if (l.fly < .25f) 160 * dt else 0f)
                if (l.fly > .7f) { collect(l); li.remove() }
            }
        }
        if (!dead && !fz) { pickT -= dt; if (pickT <= 0 && picks.count { it.got < 0 } < 2) { spawnPick(); pickT = 40f + Random.nextFloat() * 35f } }
        val pi = picks.iterator()
        while (pi.hasNext()) {
            val p = pi.next(); p.t += dt
            if (p.got >= 0) { p.got += dt; if (p.got > .55f) { collectPick(p); pi.remove() }; continue }
            if (p.wx - cam < 18) p.wx = cam + 18   // 뒤로 지나가도 화면 왼쪽 끝에 남아 있어요
            if (p.t > 90) pi.remove()
        }
        // 주운 동전은 고리 밖에서 처리해요: 경험치를 먹다 볼테 자석 방전으로 적이 쓰러지면 동전이 새로 생겨서, 고리 안에서 처리하면 튕겼어요 (2026-12-25)
        val gotC = ArrayList<Coin>()
        val ci2 = coins.iterator()
        while (ci2.hasNext()) {
            val c = ci2.next(); c.t += dt
            if (c.t < 0) continue
            if (c.t < .45f) { c.vy += 620 * dt; c.x += c.vx * dt; c.y += c.vy * dt; continue }
            val tx = if (c.kind == 1) hx * Z else goldX; val ty = if (c.kind == 1) (ln - 30) * Z else goldY + (if (c.kind == 2) 34 else 0)
            val dx = tx - c.x; val dy = ty - c.y; val d = hypot(dx, dy); val sp = (300 + (c.t - .45f) * 1800) * dt
            if (d < sp + 6) { gotC.add(c); ci2.remove(); continue }
            c.x += dx / d * sp; c.y += dy / d * sp
        }
        for (c in gotC) when (c.kind) { 0 -> { gainGold(c.v); goldPop += c.v }; 1 -> gainXp(c.v); 3 -> {}; else -> Game.crystals += c.v * Game.relicMul(4) }
        for (m in motes) { m[0] -= (if (walking) .06f else .01f) * dt * m[2]; m[1] -= .015f * dt * m[2]; if (m[0] < 0) m[0] += 1f; if (m[1] < 0) m[1] += 1f }
        updRoll(dt)
        shake = max(0f, shake - dt); fade = max(0f, fade - dt * 1.2f); bannerT += dt
        goldShown += (Game.gold - goldShown) * min(1f, dt * 10); if (abs(Game.gold - goldShown) < 1) goldShown = Game.gold
        while (earn.isNotEmpty() && tod - earn.first().first > 30) earn.removeFirst()
        gpsNow = earn.sumOf { it.second } / max(10f, min(30f, tod))
        if (gpsNow > 0) Game.gps = gpsNow
        if (heroHp > maxHp) heroHp = maxHp
    }

    // ---------------- 그리기 ----------------
    private val pix = Paint().apply { isFilterBitmap = false; isAntiAlias = false }
    private val smooth = Paint().apply { isFilterBitmap = true }
    private val addP = Paint().apply { isFilterBitmap = true; xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) }
    private val fill = Paint().apply { isAntiAlias = true }
    /** 글씨 뒤 어두운 깔개 (fill 은 앞에서 쓴 색의 투명도가 남아 있어서 따로 써요) */
    private val scrimP = Paint().apply { color = Color.BLACK }
    private val txt = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER }
    private val stroke = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER; style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND; color = Color.BLACK }
    private val sR = Rect(); private val dR = RectF()
    private var shadeH = -1f; private var shade: LinearGradient? = null

    private fun hs(id: String, a: String): Bitmap? {
        val k = "h/" + id + (if (Game.tf.contains(id) && !tfHide.contains(id)) "2" else "")
        if (a != "hit") Game.skinOn[id]?.let { n -> (Sprites[k + "_s" + n + "_" + a] ?: Sprites["h/" + id + "_s" + n + "_" + a])?.let { return it } }
        return Sprites[k + "_" + a]
    }
    private fun frames(b: Bitmap?) = if (b == null) 1 else (b.width / (b.height / 4f)).roundToInt()

    /** 스킨 시트는 칸이 원래보다 클 수 있어요(전설 +40px: 빛·날개 포함). 원래 칸(bc)에 맞춰 사방으로 넘치게 그려요 */
    private fun sheetExt(c: Canvas, b: Bitmap?, f0: Int, cx: Float, fy: Float, sc: Float, bc: Int, p: Paint) {
        if (b == null) return
        val cell = b.height / 4; val n = max(1, b.width / cell); val f = f0 % n
        sR.set(f * cell, 2 * cell, (f + 1) * cell, 3 * cell)
        val ext = (cell - bc) / 2f
        dR.set(cx - cell * sc / 2, fy - (bc + ext) * sc, cx + cell * sc / 2, fy + ext * sc)
        c.drawBitmap(b, sR, dR, p)
    }
    private val auraP = Paint().apply { isFilterBitmap = false }
    /** 영웅 한 칸: (스킨이면) 후광 → 몸 → 반짝이 */
    private fun heroSheet(c: Canvas, id: String, a: String, f: Int, x: Float, y: Float, sc: Float, fx: Boolean = true) {
        val k = "h/" + id + (if (Game.tf.contains(id) && !tfHide.contains(id)) "2" else "")
        val base = Sprites[k + "_" + a]
        val sn = Game.skinOn[id] ?: 0
        // 변신 모습의 스킨 그림이 없으면(호야) 변신 전 스킨 그림으로: 산 스킨이 변신하면 사라지던 것 (2026-12-25)
        val skin = if (sn > 0) Sprites[k + "_s" + sn + "_" + a] ?: Sprites["h/" + id + "_s" + sn + "_" + a] else null
        val img = skin ?: base ?: return
        val bc = (base ?: img).height / 4
        // 전설: 발밑 마법진 (16장, 납작하게)
        if (skin != null && fx && sn == 3 && terr() != "boat" && terr() != "wade") Sprites["e/mc_" + id]?.let { m -> val mf = ((tod * 10).toInt()) % 16; sR.set(mf * 96, 0, mf * 96 + 96, 48); val mw = 96 * sc * .62f; dR.set(x - mw / 2, y - mw * .25f - 1 * sc, x + mw / 2, y + mw * .25f - 1 * sc); auraP.alpha = 230; c.drawBitmap(m, sR, dR, auraP) }
        sheetExt(c, img, f, x, y, sc, bc, pix)
        // 화려·전설: 작은 알갱이 3개가 몸 둘레에서 떠올라요
        if (skin != null && fx && sn >= 2) Skins.of(id, sn)?.part?.takeIf { it.isNotEmpty() }?.let { pn -> Sprites["e/sp_" + pn]?.let { sp ->
            for (q in 0 until 3) { val ph = (tod * .55f + q * .37f + (id.hashCode() and 7) * .1f) % 1f; val px = x + sin(q * 2.3f + ph * 5f) * bc * sc * .34f; val py = y - bc * sc * (.1f + .75f * ph); val z = bc * sc * .16f * sin(ph * PI.toFloat())
                auraP.alpha = (sin(ph * PI.toFloat()) * 235).toInt(); dR.set(px - z, py - z, px + z, py + z); c.drawBitmap(sp, null, dR, auraP) } } }
    }
    private fun sheet(c: Canvas, b: Bitmap?, f0: Int, row: Int, cx: Float, fy: Float, sc: Float, p: Paint = pix) {
        if (b == null) return
        val cell = b.height / 4; val n = b.width / cell; val f = min(n - 1, f0)
        sR.set(f * cell, row * cell, (f + 1) * cell, (row + 1) * cell)
        val d = cell * sc; dR.set(cx - d / 2, fy - d, cx + d / 2, fy)
        c.drawBitmap(b, sR, dR, p)
    }
    /** 전투 진행 10칸 (5번째 정예, 10번째 보스). 돌려주는 값 = 전체 너비 */
    private fun steps(c: Canvas, x0: Float, bottom: Float, k: Float): Float {
        val b = Sprites["u/steps"]; var x = x0
        fill.color = 0x99120E1A.toInt(); c.drawRect(x0 + 2 * k, bottom - 6.5f * k, x0 + 144 * k, bottom - 4.5f * k, fill)
        for (i in 0 until 10) {
            val ty = when (i) { 9 -> 2; 4 -> 1; else -> 0 }; val w = when (ty) { 2 -> 18; 1 -> 14; else -> 12 }
            val st = if (i < Game.step) 1 else if (i == Game.step) 2 else 0
            val f = ty * 3 + st; val xc = x + w * k / 2
            val up = if (st == 2) (.5f + .5f * sin(tod * 6f)) * 1.2f * k else 0f
            if (b != null) { sR.set(f * 20, 0, f * 20 + 20, 16); dR.set(xc - 10 * k, bottom - 16 * k - up, xc + 10 * k, bottom - up); c.drawBitmap(b, sR, dR, pix) }
            x += (w + 2) * k
        }
        return x - x0
    }
    private fun cellAt(c: Canvas, b: Bitmap?, cell: Int, f: Int, row: Int, x: Float, y: Float, size: Float, p: Paint) {
        if (b == null) return
        sR.set(f * cell, row * cell, (f + 1) * cell, (row + 1) * cell); dR.set(x - size / 2, y - size / 2, x + size / 2, y + size / 2)
        c.drawBitmap(b, sR, dR, p)
    }
    private fun outlined(c: Canvas, s: String, x: Float, y: Float, size: Float, col: Int, align: Paint.Align = Paint.Align.CENTER, sw: Float = 4f, tf: Typeface = Sprites.font) {
        txt.typeface = tf; stroke.typeface = tf
        txt.textSize = size; stroke.textSize = size; stroke.strokeWidth = sw * .7f; txt.textAlign = align; stroke.textAlign = align
        stroke.alpha = Color.alpha(col)
        c.drawText(s, x, y, stroke); txt.color = col; c.drawText(s, x, y, txt)
    }

    /** scale: 실제 픽셀 / 기준 단위 */
    fun render(c: Canvas, scale: Float) {
        val fh = fieldH; val ln = lane(); val hx = hx(); val z = zone()
        c.save(); c.scale(scale, scale)
        if (shake > 0 && !wallpaper && Game.optShake) c.translate((Random.nextFloat() - .5f) * 10 * shake, (Random.nextFloat() - .5f) * 10 * shake)
        c.drawColor(Color.BLACK)
        c.save(); c.scale(Z, Z)
        drawBg(c)
        val gs = Sprites["e/glow_spark"]
        addP.alpha = 255
        // 밤빛: 나무·땅·영웅·몬스터를 어둠 속에 그리고 등불 빛이 닿는 곳만 밝혀요
        nightBegin(c)
        drawBgFront(c)
        // 아기 펭귄 행렬
        val fzd = fussStop()   // 소동 중엔 자리 따라다니는 빛·아기 펭귄은 잠깐 숨겨요 (영웅이 자리를 떠나 뛰어다녀서)
        if (has("peng") && !dead && !fzd) for (i in 0 until min(5, Game.hl / 10)) {
            val pw = Sprites["h/pengpet_walk"]; sheet(c, pw, ((tod * 16).toInt() + i) % frames(pw), 2, hx - 150 - i * 34, ln + 1, 2f)
        }
        drawBoat(c)
        data class E(val y: Float, val f: () -> Unit)
        val ents = ArrayList<E>()
        if (fussStop() && !dead) { drawPile(c); for (i in 0 until min(5, Game.party.size)) { val id = Game.party[i]; val yy = slotY(i); ents.add(E(yy) { drawFuss(c, i, id, yy) }) } }
        else for (i in 0 until min(5, Game.party.size)) { val id = Game.party[i]; val yy = slotY(i); if (shots.any { it.mk != null && it.mk!!.st == 'd' && it.slot == i }) continue; ents.add(E(yy) { drawHero(c, i, id, slotX(i), yy) }) }
        for (m in mons) ents.add(E(monY(m)) { drawMon(c, m) })
        ents.sortBy { it.y }; ents.forEach { it.f() }
        drawBlades(c)
        nightEnd(c)
        if (!dead && !fzd) for (i in 0 until min(1, Game.party.size)) heroBar(c, i, Game.party[i], slotX(i), slotY(i))
        for (m in mons) monBar(c, m)
        if (fussing()) drawFussTalk(c)
        // 고비 보상: 영웅들 발밑이 잠깐 금빛으로
        if (msT > 0 && !dead) { addP.alpha = (min(1f, msT) * 200).toInt(); for (i in 0 until Game.party.size) cellAt(c, gs, 32, 0, 0, slotX(i), slotY(i) - 36, 150f, addP); addP.alpha = 255 }
        // 보스 기술 예고: 붉은 원
        mons.firstOrNull { it.warn > 0 }?.let { fill.color = (((.3f + .3f * sin(tod * 20)) * 255).toInt() shl 24) or 0xFF3030; dR.set(hx - 120, ln - 26, hx + 40, ln + 26); c.drawOval(dR, fill) }
        for (l in loots) {
            if (l.fly >= 0) continue
            val g = Data.grades[l.item.def.g]
            val x = if (l.fly < 0) l.wx - cam else l.x
            val y = if (l.fly < 0) ln - 10 - abs(sin(l.t * 4)) * 8 else l.y
            if (l.fly < 0) {
                val bh = 60f + l.item.def.g * 22
                fill.shader = LinearGradient(0f, ln - bh, 0f, ln, (g.color and 0x00FFFFFF), (g.color and 0x00FFFFFF) or 0xAA000000.toInt(), Shader.TileMode.CLAMP)
                c.drawRect(x - 9 - l.item.def.g, ln - bh, x + 9 + l.item.def.g, ln, fill); fill.shader = null
                addP.alpha = ((.5f + .3f * sin(tod * 6)) * 255).toInt(); cellAt(c, gs, 32, 0, 4, x, ln - 4, 40f + l.item.def.g * 6, addP); addP.alpha = 255
            }
            Sprites["g/" + l.item.def.ic]?.let { b -> dR.set(x - 15, y - 30, x + 15, y); c.drawBitmap(b, null, dR, smooth) }
        }
        for (p in picks) {
            val die = pickDie(p) ?: continue
            if (p.got >= 0) {   // 톡! 하고 위로 튀며 빙글 굴러요 (화면 좌표에서 계산)
                val k = p.got / .55f; val x = p.gx / Z; val y = p.gy / Z - 70 * sin(k * PI.toFloat()) * 1.2f
                val sz = 52f * (1 + k * .5f)
                c.save(); c.rotate(k * 720f, x, y); dR.set(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2); c.drawBitmap(Sprites["d/" + (if (p.col == "gold") "gold" else p.col + "_" + (1 + ((k * 12).toInt() % 6)))] ?: die, null, dR, smooth); c.restore()
                continue
            }
            val x = p.wx - cam; val bob = abs(sin(p.t * 3.2f)) * 7; val y = ln - 27 - bob
            val fade = if (p.t > 84) (90 - p.t) / 6 else min(1f, p.t * 2)
            Sprites["d/glow_" + (if (p.col == "xp") "yellow" else p.col)]?.let { gb -> addP.alpha = ((.55f + .3f * sin(tod * 5)) * 255 * fade).toInt(); val gsz = 120f; dR.set(x - gsz / 2, y - gsz / 2, x + gsz / 2, y + gsz / 2); c.drawBitmap(gb, null, dR, addP); addP.alpha = 255 }
            shadow(c, x, ln, 20f - bob * .6f)
            val sz = 52f; smooth.alpha = (fade * 255).toInt(); dR.set(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2); c.drawBitmap(die, null, dR, smooth); smooth.alpha = 255
            // 눌러 달라는 작은 화살표
            if ((p.t * 2).toInt() % 3 != 2) { val ay = y - 52 - abs(sin(p.t * 6)) * 6; fill.color = 0xFFFFFFFF.toInt()
                fill.color = 0xFF000000.toInt(); c.drawRect(x - 11, ay - 2, x + 11, ay + 6, fill); c.drawRect(x - 7, ay + 6, x + 7, ay + 11, fill); c.drawRect(x - 4, ay + 11, x + 4, ay + 16, fill); fill.color = 0xFFFFFFFF.toInt(); c.drawRect(x - 9, ay, x + 9, ay + 4, fill); c.drawRect(x - 6, ay + 4, x + 6, ay + 9, fill); c.drawRect(x - 2.5f, ay + 9, x + 2.5f, ay + 14, fill) }
            p.gx = x * Z; p.gy = y * Z
        }
        // 장비 강화 합계 오라 (+12 파랑, +24 보라, +40 금빛)
        val es = Game.eq(Game.party.firstOrNull() ?: "bolt").sumOf { it?.enh ?: 0 }
        if (es >= 12 && !dead && !fzd) { val row = if (es >= 40) 4 else if (es >= 24) 2 else 3; addP.alpha = ((.45f + .2f * sin(tod * 3)) * 255).toInt(); cellAt(c, gs, 32, 0, row, hx, ln - 8, 120f, addP); addP.alpha = 255 }
        if (!dead && !fzd) for (i in 0 until min(5, Game.party.size)) { val w = Dice.awOf(Game.party[i]); if (w > 0) { addP.alpha = ((.55f + .25f * sin(tod * 4 + i)) * 255).toInt(); cellAt(c, gs, 32, 0, Dice.AW_ROWS[(w - 1) % 5], slotX(i), slotY(i) - 6, 70f + min(w, 5) * 10f, addP); addP.alpha = 255 } }
        if (shield && !fzd) { addP.alpha = 120; cellAt(c, gs, 32, 0, 3, hx, ln - 40, 110f, addP); addP.alpha = 255 }
        for (s in shots) {
            val ma = s.mk
            if (ma != null) {   // 몬스터 동료 고유 공격 (도트 모양으로 직접 그려요)
                val yy = s.y - s.hop; val u = 2f
                when (ma.st) {
                    'd' -> { val w = Sprites["m/" + s.h.id.removePrefix("m_") + "_walk"]
                        s.tr.forEachIndexed { i, p -> if (i % 2 == 1) { fill.color = 0xFFFFFFFF.toInt(); fill.alpha = 70 - i * 10; c.drawRect(p[0] - 26, p[1] + 14, p[0] - 14, p[1] + 26, fill) } }; fill.alpha = 255
                        sheet(c, w, (tod * 14).toInt() % frames(w), if (s.back) 1 else 2, s.x - 20, s.y + 44 - s.hop, 2f) }
                    else -> { val ang = Math.toDegrees(atan2((monMid(s.m) - s.y).toDouble(), (s.m.wx - cam - s.x).toDouble())).toFloat()
                        shotArt(c, ma, s.x, yy, ang, s.tr, ma.st == 'f') }
                }
                continue
            }
            GLOW[s.h.id]?.let { glow(c, s.x, s.y, 90f, it, .6f) }
            val pm = skm(s.h.id, "proj")
            if (pm != null) {
                val ang = Math.toDegrees(atan2((monMid(s.m) - s.y).toDouble(), (s.m.wx - cam - s.x).toDouble())).toFloat()
                drawSk(c, Sprites["sk/" + s.h.id + "_proj"], pm, ((tod * pm.fps).toInt()) % pm.n, s.x, s.y, ang - pm.ang, 1f); continue
            }
            s.tr.forEachIndexed { i, p -> addP.alpha = ((.5f - i * .08f).coerceAtLeast(0f) * 255).toInt(); cellAt(c, gs, 32, 0, s.h.ess, p[0], p[1], 22f - i * 3, addP) }
            addP.alpha = 255; cellAt(c, gs, 32, 0, s.h.ess, s.x, s.y, 30f, addP)
        }
        for (e in sfx) {
            if (e.follow >= 0) { e.x = slotX(e.follow); e.y = slotY(e.follow) - 36 }
            val flat = e.key.endsWith("_sk")
            if (flat) { c.save(); c.scale(1f, .62f, e.x, laneAt(e.x) - 8) }
            // 끝 네 칸은 천천히 흐려지며 사라져요: 마지막 칸이 진한 효과가 뚝 없어지던 것 (2027-01-03)
            val left = e.m.n - e.t * e.m.fps; skP.alpha = (e.al * (left / 4f).coerceIn(0f, 1f)).toInt()
            drawSk(c, Sprites[e.key], e.m, min(e.m.n - 1, (e.t * e.m.fps).toInt()), e.x, e.y, e.rot, e.sc)
            if (flat) c.restore()
            skP.alpha = 255
        }
        drawEShots(c)
        drawPromos(c)
        if (Game.optSkill) Cast.draw(c) { gx, gy, sz, col, al ->
            fill.shader = RadialGradient(gx, gy, max(1f, sz / 2), (col and 0x00FFFFFF) or (((al * .55f).coerceIn(0f, 1f) * 255).toInt() shl 24), col and 0x00FFFFFF, Shader.TileMode.CLAMP)
            c.drawCircle(gx, gy, sz / 2, fill); fill.shader = null
        }
        for (f in fx) {
            val b = Sprites["e/" + f.n] ?: continue
            cellAt(c, b, f.cell, min(f.fr - 1, (f.t * f.fps).toInt()), f.row, f.x, f.y, f.cell * f.sc, if (f.add) addP else pix)
        }
        drawFlies(c)
        drawWeather(c)
        c.restore()
        // ---- 여기부터 UI (원래 크기) ----
        if (!wallpaper) { fill.shader = LinearGradient(0f, 0f, 0f, 140f, 0x8C000000.toInt(), 0x00000000, Shader.TileMode.CLAMP); c.drawRect(0f, 0f, vw, 140f, fill); fill.shader = null }
        for (l in loots) if (l.fly >= 0) Sprites["g/" + l.item.def.ic]?.let { b -> dR.set(l.x - 13, l.y - 26, l.x + 13, l.y); c.drawBitmap(b, null, dR, smooth) }
        val cs = Sprites["e/coin_spin"]; val gm = Sprites["e/xp_gem"]
        for (co in coins) {
            if (co.t < 0) continue
            when (co.kind) {
                1 -> cellAt(c, gm, 32, 1, 3, co.x, co.y, 18f, pix)
                2 -> cellAt(c, gm, 32, 1, 2, co.x, co.y, 22f, pix)
                else -> cellAt(c, cs, 32, ((tod * 16 + co.x).toInt() % 8 + 8) % 8, 0, co.x, co.y, 20f, pix)
            }
        }
        if (bigT > 0 && !wallpaper) Sprites["u/big_ok"]?.let { b ->   // 대성공 도장: 툭 커졌다 제자리, 마지막에 사라져요
            val t = 1.7f - bigT; val k = max(1f, floor(vw * scale * .56f / b.width)) / scale * (if (t < .12f) .6f + t / .12f * .55f else if (t < .22f) 1.15f - (t - .12f) / .1f * .15f else 1f)
            val cx = vw / 2; val cy = (lane() - 190) * Z
            pix.alpha = (min(1f, bigT / .3f) * 255).toInt()
            dR.set(cx - b.width * k / 2, cy - b.height * k / 2, cx + b.width * k / 2, cy + b.height * k / 2); c.drawBitmap(b, null, dR, pix); pix.alpha = 255 }
        for (n in nums) {
            val p = n.t / .9f; val sz = (if (n.big) 18f else 13f) * (if (n.t < .08f) 1.3f else 1f) * (if (wallpaper) .6f else 1f)
            val a = if (p > .7f) (1 - p) / .3f else 1f
            outlined(c, n.txt, n.x, n.y - p * 34, sz, (n.col and 0x00FFFFFF) or ((a * 255).toInt() shl 24))
        }
        if (Cast.flash > 0 && !wallpaper && Game.optFlash) { fill.color = ((Cast.flash / .12f * 70).toInt().coerceIn(0, 255) shl 24) or 0xFFFFFF; c.drawRect(0f, 0f, vw, fh, fill) }
        if (hitFlash > 0 && Game.optRed) { fill.color = ((hitFlash / .15f * 60).toInt() shl 24) or 0xFF2020; c.drawRect(0f, 0f, vw, fh, fill) }
        if (Dice.feverOn()) {
            val a = ((.35f + .15f * sin(tod * 6)) * 255).toInt()
            fill.shader = LinearGradient(0f, 0f, 0f, 70f, (a shl 24) or 0xFFC94A, 0x00FFC94A, Shader.TileMode.CLAMP); c.drawRect(0f, 0f, vw, 70f, fill)
            fill.shader = LinearGradient(0f, fh - 70, 0f, fh, 0x00FFC94A, (a shl 24) or 0xFFC94A, Shader.TileMode.CLAMP); c.drawRect(0f, fh - 70, vw, fh, fill); fill.shader = null
        }
        drawHud(c)
        if (!wallpaper) mons.firstOrNull { it.kind == 'b' && !it.dead }?.let { b ->
            val bw = vw * (if (wallpaper) .8f else .74f); val bx = vw * (if (wallpaper) .1f else .16f); val by = if (wallpaper) lane() * Z - 150 else top + 192
            fill.color = 0xAA000000.toInt(); c.drawRect(bx - 3, by - 3, bx + bw + 3, by + 13, fill)
            fill.color = 0xFF4A0F12.toInt(); c.drawRect(bx, by, bx + bw, by + 10, fill)
            fill.color = 0xFFFF5A4E.toInt(); c.drawRect(bx, by, bx + bw * max(0.0, b.hp / b.max).toFloat(), by + 10, fill)
            // 휘청 게이지: 얼마나 더 때리면 휘청이는지 (가는 노란 줄). 휘청이는 동안은 가득 차서 깜빡여요
            val pu = if (b.stg > 0) 1f else if (b.stgCool > 0) 0f else (b.poise / (b.max * STG_B)).toFloat().coerceIn(0f, 1f)
            fill.color = 0xAA000000.toInt(); c.drawRect(bx - 3, by + 13, bx + bw + 3, by + 19, fill)
            fill.color = if (b.stg > 0) (if (sin(tod * 18) > 0) 0xFFFFF2A0.toInt() else 0xFFFFC94A.toInt()) else 0xFFFFC94A.toInt()
            c.drawRect(bx, by + 14, bx + bw * pu, by + 18, fill)
            if (b.stg > 0) outlined(c, "휘청!", bx + bw, by - 6, 13f, 0xFFFFD23F.toInt(), Paint.Align.RIGHT, 3f)
            outlined(c, b.nm + (Data.bosses[b.k]?.let { " · " + it.nm } ?: ""), bx, by - 6, 14f, Color.WHITE, Paint.Align.LEFT, 3f)
        }
        if (bannerT < 2.2f) {
            val p = bannerT / 2.2f
            val a = if (p < .12f) p / .12f else if (p > .8f) (1 - p) / .2f else 1f
            val s = if (p < .12f) 1.6f - .6f * (p / .12f) else 1f
            val by = if (wallpaper) lane() * Z - 180 else top + 154f
            if (!wallpaper) { fill.color = ((a * 200).toInt() shl 24); c.drawRect(0f, by - 26, vw, by + 16, fill) }
            c.save(); c.scale(s, s, vw / 2, by - 5)
            txt.typeface = Sprites.font; txt.textSize = if (wallpaper) 15f else 24f
            val bsz = txt.textSize * min(1f, (vw - 20) / max(1f, txt.measureText(bannerTxt)))   // 긴 글은 줄여서 화면 안에
            outlined(c, bannerTxt, vw / 2, by + 4, bsz, (bannerCol and 0x00FFFFFF) or ((a * 255).toInt() shl 24))
            c.restore()
        }
        if (fade > 0) { fill.color = (min(1f, fade) * 255).toInt() shl 24; c.drawRect(-20f, -20f, vw + 20, vh + 20, fill) }
        drawRoll(c)
        c.restore()
    }

    // ---------- 옆모습 도트 배경 (도트 1칸 = 세상 2단위, 흐림 없이) ----------
    private val bgP = Paint().apply { isFilterBitmap = false; isAntiAlias = false }
    private val sR2 = Rect()
    private fun bg(n: String): Bitmap? {
        val z = zone().z
        if (z in SEA_Z && (n == "trees" || n == "mid")) { val s = sea(); if (s != "summer") Sprites["bg/" + z + "_" + n + "_" + s]?.let { return it } }
        return Sprites["bg/" + z + "_" + n]
    }
    // ---------- 사계절: 폰 날짜대로 (3~5월 봄, 6~8월 여름, 9~11월 가을, 12~2월 겨울). 풀·나무가 있는 곳만 (tools/nightpix.py 가 그려요) ----------
    val SEA_Z = setOf("grass", "moss", "swamp")
    var forceSea: String? = null
    // ---------- 땅 모양 (2027-01-03 새 길: 산을 오르고, 내려가고, 모래언덕을 넘고, 배를 타고, 물을 건너요) ----------
    // 장소마다 땅 높이 곡선 하나. 카메라가 원정대 높이를 따라가서 원정대·등불·체력바는 늘 같은 줄에 있고,
    // 몬스터·동전·땅·나무 줄만 그 자리 높이만큼 올라가거나 내려가요 (시안: 공유 폴더 walkfight/roads/src/road.py)
    var forceTerr: String? = null
    /** 장소 → 땅 모양. 새 길을 ZONES 에 더할 때 여기에 한 줄 ("mount" 오르막, "down" 내리막, "hill" 언덕, "dune" 모래언덕, "boat" 배, "wade" 얕은 물) */
    private val TERR = mapOf<String, String>()
    fun terr(): String = forceTerr ?: TERR[zone().z] ?: ""
    /** 세상 좌표 x 의 땅 높이 (위로 +, 세상 단위). 비탈은 완만하게 (기울기 0.3 안쪽) */
    private fun hgt(x: Float): Float = when (terr()) {
        "hill" -> 22 * sin(x / 160f) + 8 * sin(x / 61f + 1)
        "mount" -> .16f * x + 16 * sin(x / 150f) + 4 * sin(x / 41f)
        "down" -> -.14f * x + 10 * sin(x / 120f) + 3 * sin(x / 37f)
        "dune" -> 30 * sin(x / 210f) + 10 * sin(x / 83f + 1)
        else -> 0f
    }
    private fun sloped() = when (terr()) { "hill", "mount", "down", "dune" -> true; else -> false }
    /** 화면 x 에서 땅이 원정대 자리보다 얼마나 높은지 */
    private fun gOff(sx: Float): Float = if (!sloped()) 0f else hgt(cam + sx) - hgt(cam + hx())
    /** 화면 x 자리의 땅 줄 (몬스터 발, 떨어지는 동전) */
    private fun laneAt(sx: Float) = lane() - gOff(sx)
    /** 배 위에서는 원정대가 물결 따라 오르내려요 */
    private fun bob() = if (terr() == "boat") sin(tod * 1.4f) * 3f else 0f
    fun sea(): String = forceSea ?: when (java.util.Calendar.getInstance().get(java.util.Calendar.MONTH) + 1) { 3, 4, 5 -> "spring"; 6, 7, 8 -> "summer"; 9, 10, 11 -> "autumn"; else -> "winter" }
    /** 계절에 날리는 것: 적게, 천천히 (사용자 2027-01-03 "고급스러워야") */
    private fun drawSeason(c: Canvas) {
        val z = zone().z; if (z !in SEA_Z) return
        val s = sea(); if (s == "summer") return
        val gt = gTop(); val n = when (s) { "spring" -> 22; "autumn" -> 18; else -> 60 }; val H = gt + 20
        for (i in 0 until n) {
            val sp = if (s == "winter") 36f + hsh(i, 71) * 32 else 18f + hsh(i, 71) * 18
            val y = ((hsh(i, 72) * H + tod * sp) % H)
            if (s != "winter" && y < gt - 800) continue
            val x = (((hsh(i, 73) * ww - tod * (if (s == "winter") 16 else 34) + sin(tod * 1.3f + i) * 26 - cam * .5f) % ww) + ww) % ww
            val near = max(0f, 1 - abs(x - lampX()) / 340f) * max(0f, 1 - abs(y - lampY()) / 400f)
            val a = ((.45f + .55f * near) * 255).toInt().coerceIn(0, 255) shl 24
            val px = px2(x); val py = px2(y)
            when (s) {
                "spring" -> { fill.color = a or 0xFFB8D4; c.drawRect(px, py, px + 4, py + 4, fill) }
                "autumn" -> { fill.color = a or (if (i % 3 == 0) 0xF06A1E else if (i % 3 == 1) 0xE69E26 else 0xC0341A); if ((tod * 6 + i).toInt() % 2 == 0) c.drawRect(px, py, px + 6, py + 2, fill) else c.drawRect(px, py, px + 4, py + 4, fill) }
                else -> { fill.color = a or 0xEAF2FF; val d = if (i % 3 == 0) 2f else 4f; c.drawRect(px, py, px + d, py + d, fill) }
            }
        }
    }
    // 2026-12-27 촘촘한 배경 (dice-march/tools/bghd.py, bgzone.py): 하늘 → 구름 → 먼 산 → 탑 → 뒷줄 → 안개 → 앞줄 → 안개 → 땅
    // 모든 층이 도트 1칸 = 세상 2단위 (캐릭터와 같은 도트 크기)
    /** 땅 윗선. 풀밭이 깊어서 영웅이 풀밭 안쪽에 서요 */
    private fun gTop() = lane() - 20
    // 둥근 빛: 색마다 그라데이션 하나를 만들어 두고 옮겨 가며 써요
    /** 안개 한 덩이: 가장자리가 부드럽게 사라지는 납작한 타원 */
    private val fogP = Paint().apply { shader = RadialGradient(0f, 0f, 1f, intArrayOf(0xFFD8D8F0.toInt(), 0x88D8D8F0.toInt(), 0x00D8D8F0), floatArrayOf(0f, .5f, 1f), Shader.TileMode.CLAMP) }
    private fun fogPuff(c: Canvas, x: Float, y: Float, rx: Float, ry: Float, a: Int) {
        fogP.alpha = a ushr 24; c.save(); c.translate(x, y); c.scale(rx, ry); c.drawRect(-1f, -1f, 1f, 1f, fogP); c.restore()
    }
    private val glows = HashMap<Int, RadialGradient>(); private val glowM = Matrix()
    private val glowP = Paint().apply { isAntiAlias = true; xfermode = PorterDuffXfermode(PorterDuff.Mode.SCREEN) }
    private fun glow(c: Canvas, x: Float, y: Float, r: Float, col: Int, a: Float) {
        val g = glows.getOrPut(col) { val k = col and 0xFFFFFF; RadialGradient(0f, 0f, 1f, intArrayOf(0xFF000000.toInt() or k, 0x77000000 or k, 0x26000000 or k, k), floatArrayOf(0f, .28f, .6f, 1f), Shader.TileMode.CLAMP) }
        glowM.setScale(r, r); glowM.postTranslate(x, y); g.setLocalMatrix(glowM)
        glowP.shader = g; glowP.alpha = (a * 255).toInt().coerceIn(0, 255); c.drawCircle(x, y, r, glowP)
    }
    private val GLOW = mapOf("rumi" to 0xFF963C, "serin" to 0x78C8FF, "orin" to 0xFFE070, "aria" to 0xF0A0F0, "lilia" to 0xFF8AC8, "gob" to 0x78DCFF, "echo" to 0xB88AFF, "jar" to 0xF0D088)
    /** 가로로 이어 그리기. 도트가 떨리지 않게 도트 칸에 맞춰요 */
    private fun tileBg(c: Canvas, b: Bitmap, par: Float, top: Float, drift: Float = 0f, p: Paint = bgP) {
        val w = b.width * 2f; val h = b.height * 2f; var x = -(((cam * par + drift) % w + w) % w)
        while (x < ww) { val q = px2(x); dR.set(q, top, q + w, top + h); c.drawBitmap(b, null, dR, p); x += w }
    }
    // ---------- 하루: 폰 시각대로 새벽(5~7시)·낮(7~17시)·노을(17~19시)·밤. 바뀔 때는 한 시간 동안 천천히 섞여요 ----------
    var forceTod: Float? = null   // 시험용: 시각 (예 12 = 낮)
    private fun hourNow(): Float = forceTod ?: java.util.Calendar.getInstance().let { it.get(java.util.Calendar.HOUR_OF_DAY) + it.get(java.util.Calendar.MINUTE) / 60f }
    /** (지금 모습, 다음 모습, 섞는 비율). 0 밤, 1 새벽, 2 낮, 3 노을. 낮 그림이 없는 곳은 늘 밤 (13~15구역도 이제 하늘 아래 바깥이에요) */
    private fun todState(): Triple<Int, Int, Float> {
        if (Sprites["bg/" + zone().z + "_dsky"] == null) return Triple(0, 0, 0f)
        val h = hourNow()
        return when {
            h < 4.5f || h >= 19.5f -> Triple(0, 0, 0f); h < 5.5f -> Triple(0, 1, h - 4.5f); h < 6.5f -> Triple(1, 1, 0f); h < 7.5f -> Triple(1, 2, h - 6.5f)
            h < 16.5f -> Triple(2, 2, 0f); h < 17.5f -> Triple(2, 3, h - 16.5f); h < 18.5f -> Triple(3, 3, 0f); else -> Triple(3, 0, h - 18.5f)
        }
    }
    private val TOD_AMB = intArrayOf(0, 0xC8A8BC, 0xFFFFFF, 0xDC9A7A); private val TOD_LAMP = floatArrayOf(1f, .35f, 0f, .75f)
    private val todTintP = arrayOf(bgP, Paint(bgP).apply { colorFilter = PorterDuffColorFilter(0xFFE8C8D4.toInt(), PorterDuff.Mode.MULTIPLY) }, bgP, Paint(bgP).apply { colorFilter = PorterDuffColorFilter(0xFFF4B894.toInt(), PorterDuff.Mode.MULTIPLY) })
    private val skyR = RectF()
    /** 비탈: 그림을 좁은 세로 줄로 잘라 그 자리 땅 높이만큼 올리거나 내려 그려요 (줄 135개쯤, 평평한 곳은 tileBg 그대로) */
    private fun tileSlope(c: Canvas, b: Bitmap, par: Float, top: Float) {
        if (!sloped()) { tileBg(c, b, par, top); return }
        val w = b.width * 2f; val h = b.height * 2f; val st = 8f
        var sx = -(((cam * par) % 2f + 2f) % 2f)
        while (sx < ww) {
            val u = floor(((((cam * par + sx) % w) + w) % w) / 2f) * 2f
            val seg = min(st, w - u)
            val oy = px2(-gOff(sx + seg / 2))
            sR.set((u / 2).toInt(), 0, ((u + seg) / 2).toInt(), b.height); dR.set(sx, top + oy, sx + seg, top + oy + h)
            c.drawBitmap(b, sR, dR, bgP); sx += seg
        }
    }
    private fun drawBg(c: Canvas) {
        val (a, b, f) = todState()
        drawBgState(c, a)
        if (a != b && f > 0f) { skyR.set(0f, 0f, ww, px2(gTop()) + 2); c.saveLayerAlpha(skyR, (f * 255).toInt()); drawBgState(c, b); c.restore() }
    }
    /** 한 모습의 뒤 배경: 하늘 → 별 → 구름 → 먼 능선 → 먼 풍경 → 탑 → 뒷줄 → 안개 */
    private fun drawBgState(c: Canvas, st: Int) {
        val d = st != 0; val pre = if (d) "d" else ""; val p = todTintP[st]
        val gt = px2(gTop()); val sky = bg(when (st) { 1 -> "esky"; 2 -> "dsky"; 3 -> "usky"; else -> "sky" }) ?: bg("sky") ?: return
        val sw = sky.width * 2f; val sh = sky.height * 2f; val sy = gt - sh
        if (sy > 0) { fill.color = sky.getPixel(2, 0) or 0xFF000000.toInt(); c.drawRect(0f, 0f, ww, sy + 1, fill) }
        dR.set(0f, sy, sw, gt); c.drawBitmap(sky, null, dR, bgP)
        if (ww > sw) { c.save(); c.scale(-1f, 1f, sw, 0f); c.drawBitmap(sky, null, dR, bgP); c.restore() }   // 넓은 화면은 거울처럼 이어서
        if (st == 0) drawStars(c, sy, gt)
        fun at(n: String, par: Float, dy: Float, drift: Float = 0f, pp: Paint = p) { bg(n)?.let { tileBg(c, it, par, dy, drift, pp) } }
        fun hOf(n: String) = (bg(n)?.height ?: 0) * 2f
        if (d) at("dcloud", .05f, gt - 1100, tod * 6) else at("cloud", .06f, gt - hOf("cloud"), tod * 5)
        at(pre + "ridge", .035f, gt - hOf(pre + "ridge"))
        at(pre + "far", .08f, gt - hOf(pre + "far"))
        bg(pre + "tower")?.let { t -> val tx = px2(ww * .72f); val th = t.height * 2f; dR.set(tx, gt - th, tx + t.width * 2f, gt); c.drawBitmap(t, null, dR, p); glow(c, tx + t.width, gt - th + 10, 56f + 6 * sin(tod * 3), 0xFFBE5A, if (st == 2) .22f else .42f) }
        at(pre + "mid", .28f, gt - hOf(pre + "mid") + 4)
        if (!d) at("mist", .4f, gt - 112, tod * 14)
    }
    /** 어둠 속에 칠해질 앞쪽 배경: 나무 줄, 안개, 땅 (World.nightLight 안에서 그려요) */
    private fun drawBgFront(c: Canvas) {
        val gt = px2(gTop())
        fun at(n: String, par: Float, dy: Float, drift: Float = 0f) { bg(n)?.let { tileBg(c, it, par, dy, drift) } }
        fun hOf(n: String) = (bg(n)?.height ?: 0) * 2f
        bg("trees")?.let { tileSlope(c, it, .55f, gt - hOf("trees") + 8) }
        at("mist", .7f, gt - 96, 600 - tod * 9)
        drawGround(c)
    }
    private fun drawGround(c: Canvas) {
        val gt = px2(gTop())
        fun at(n: String, par: Float, dy: Float, drift: Float = 0f) { bg(n)?.let { tileBg(c, it, par, dy, drift) } }
        fun hOf(n: String) = (bg(n)?.height ?: 0) * 2f
        if (terr() == "boat" || terr() == "wade") { drawWater(c, gt); return }
        bg("ground")?.let { tileSlope(c, it, 1f, gt) }
        if (zone().z in SEA_Z && sea() != "summer") bg("gtop_" + sea())?.let { tileSlope(c, it, 1f, gt) }
        val gb = gt + hOf("ground"); if (gb < wh) { fill.color = Color.BLACK; c.drawRect(0f, gb - 1, ww, wh + 10, fill) }
        // 아래로 갈수록 어둡게: 전투 줄만 또렷하게
        fill.shader = LinearGradient(0f, gt + 180, 0f, gt + 180 + (if (wallpaper) 840 else 420), 0x00000000, 0xE6000000.toInt(), Shader.TileMode.CLAMP); c.drawRect(0f, gt + 180, ww, wh + 10, fill); fill.shader = null
    }
    // ---------- 밤길 빛 (2027-01-03 사용자 영상 참고: 어두운 밤, 등불 빛이 닿는 곳만 제 색) ----------
    /** 구역마다 달빛(어둠) 색. tools/nightpix.py 가 알려 주는 AMB 값 */
    private val NIGHT = mapOf("grass" to 0x252946, "moss" to 0x1F332F, "sand" to 0x332C40, "snow" to 0x333C53, "lava" to 0x391F1C, "grave" to 0x252539,
        "crystal" to 0x332549, "coast" to 0x1F2C39, "cloud" to 0x373E59, "swamp" to 0x202C15, "shadow" to 0x2C181F, "spire" to 0x2C3253,
        "ruin" to 0x282B43, "library" to 0x2C253F, "clock" to 0x2C2932)
    private val mulP = Paint().apply { xfermode = PorterDuffXfermode(PorterDuff.Mode.MULTIPLY) }
    private val nightM = Matrix(); private val nightS = HashMap<String, RadialGradient>(); private val nightR = RectF()
    /** 등불 빛 둥근 띠: 도트처럼 12칸으로 끊어진 빛. k = 땅속에서 줄어드는 빛 */
    /** 지금 달빛(어둠) 색과 등불 세기: 하루 모습 둘을 섞어요 */
    private fun nightNow(): Pair<Int, Float> {
        val (a, b, f) = todState(); val z = zone().z
        fun amb(st: Int) = if (st == 0) (NIGHT[z] ?: 0x303040) else TOD_AMB[st]
        val fa = (f * 16).toInt() / 16f   // 16칸으로 끊어서 (그라데이션을 다시 만들지 않게)
        val x = amb(a); val y = amb(b)
        fun mix(sh: Int) = (((x shr sh) and 255) * (1 - fa) + ((y shr sh) and 255) * fa).toInt()
        return Pair((mix(16) shl 16) or (mix(8) shl 8) or mix(0), TOD_LAMP[a] * (1 - fa) + TOD_LAMP[b] * fa)
    }
    private fun nightShader(a: Int, lampK: Float, k: Float): RadialGradient = nightS.getOrPut(a.toString() + "_" + lampK + "_" + k) {
        val ar = (a shr 16 and 255) / 255f; val ag = (a shr 8 and 255) / 255f; val ab = (a and 255) / 255f
        val n = 12; val cols = IntArray(n * 2); val pos = FloatArray(n * 2)
        for (i in 0 until n) {
            val l = (1 - i / n.toFloat()).pow(1.9f) * k * lampK
            fun ch(am: Float, w: Float) = (min(1f, am + l * w * 2.1f) * 255).toInt()
            val col = 0xFF000000.toInt() or (ch(ar, 1f) shl 16) or (ch(ag, .76f) shl 8) or ch(ab, .48f)
            cols[i * 2] = col; cols[i * 2 + 1] = col; pos[i * 2] = i / n.toFloat(); pos[i * 2 + 1] = (i + 1) / n.toFloat()
        }
        if (nightS.size > 120) nightS.clear()
        RadialGradient(0f, 0f, 1f, cols, pos, Shader.TileMode.CLAMP)
    }
    private fun lampX() = px2(hx() + 44 + sin(tod * 1.3f) * 4)
    private fun lampY() = px2(lane() - 88 + sin(tod * 2.1f) * 6)
    /** 어둠 칠하기 칸은 나무 줄과 전투 줄만 (하늘 틈이 있는 곳). 그 아래 땅은 꽉 차 있어서 칸 없이 바로 곱해요 (배터리·끊김) */
    private var nightOn = true; private var nAmb = 0; private var nLamp = 1f
    private var nightExt = 0f
    private fun nightBegin(c: Canvas) {
        val (a, k) = nightNow(); nAmb = a; nLamp = k
        nightOn = !(a == 0xFFFFFF && k <= 0f)   // 한낮에는 어둠 칠하기를 건너뛰어요 (배터리)
        nightExt = if (sloped()) { var e = 0f; var sx = 0f; while (sx <= ww) { e = max(e, -gOff(sx)); sx += 40f }; e.coerceIn(0f, 240f) } else 0f   // 비탈: 아래로 내려간 땅까지 등불 빛이 끊기지 않게
        nightR.set(0f, gTop() - 560, ww, px2(gTop()) + 40 + nightExt); if (nightOn) c.saveLayer(nightR, null)
    }
    private fun nightEnd(c: Canvas) {
        val lx = lampX(); val ly = lampY(); val gt = px2(gTop()) + 12 + nightExt
        if (!nightOn) { dR.set(lx - 10, ly - 12, lx + 10, ly + 12); c.drawBitmap(lampBmp, null, dR, lampOffP); return }
        val R = 340f
        nightM.setScale(R / .8f, R / 1.1f); nightM.postTranslate(lx, ly)
        val sh1 = nightShader(nAmb, nLamp, 1f); sh1.setLocalMatrix(nightM); mulP.shader = sh1; c.drawRect(0f, nightR.top, ww, min(nightR.bottom, gt + 24), mulP)
        if (nightR.bottom > gt + 24) { val sh2 = nightShader(nAmb, nLamp, if (terr().isEmpty()) .55f else 1f); sh2.setLocalMatrix(nightM); mulP.shader = sh2; c.drawRect(0f, gt + 24, ww, nightR.bottom, mulP) }
        mulP.shader = null; c.restore()
        // 그 아래 땅: 칸 밖에서 다시 그리고 바로 곱해요 (땅은 빈틈이 없어요)
        c.save(); c.clipRect(0f, nightR.bottom, ww, wh + 10); drawGround(c)
        val sh3 = nightShader(nAmb, nLamp, if (terr().isEmpty()) .15f else 1f)   // 새 길(비탈·물)은 등불 빛이 가로로 끊기지 않게 같은 세기로; sh3.setLocalMatrix(nightM); mulP.shader = sh3; c.drawRect(0f, nightR.bottom, ww, wh + 10, mulP); mulP.shader = null; c.restore()
        // 스스로 빛나는 것(용암, 수정, 촛불, 창문)은 어둠 위에 다시
        val gtt = px2(gTop())
        if (nAmb != 0xFFFFFF) {
            bg("trees_em")?.let { tileSlope(c, it, .55f, gtt - (bg("trees")?.height ?: 0) * 2f + 8) }
            if (terr() != "boat" && terr() != "wade") bg("ground_em")?.let { tileSlope(c, it, 1f, gtt) }
        }
        // 금빛 주사위 등불 (탑 꼭대기의 빛과 같은 빛). 낮에는 꺼져 있어요
        if (nLamp > 0f) glow(c, lx, ly, 80f + 3 * sin(tod * 7), 0xFFB050, .5f * nLamp)
        dR.set(lx - 10, ly - 12, lx + 10, ly + 12); c.drawBitmap(lampBmp, null, dR, if (nLamp > .3f) bgP else lampOffP)
    }
    private val lampOffP = Paint(bgP).apply { colorFilter = PorterDuffColorFilter(0xFFB09070.toInt(), PorterDuff.Mode.MULTIPLY) }
    private val lampBmp: Bitmap by lazy {
        val pat = listOf("..........", "..........", ".########.", "#gggggggg#", "#gwggggwg#", "#gggggggg#", "#ggggwggg#", "#gggggggg#", "#gwggggwg#", "#gggggggg#", ".########.", "..........")
        Bitmap.createBitmap(10, 12, Bitmap.Config.ARGB_8888).apply { pat.forEachIndexed { y, r -> r.forEachIndexed { x, ch -> when (ch) { '#' -> setPixel(x, y, 0xFF6A3A12.toInt()); 'g' -> setPixel(x, y, 0xFFFFC34A.toInt()); 'w' -> setPixel(x, y, 0xFFFFF6D0.toInt()) } } } }
    }
    /** 반짝이는 별 + 가끔 별똥별 (하늘 그림에는 흐린 별만 있어요) */
    private fun drawStars(c: Canvas, sy: Float, gt: Float) {
        val top = max(0f, sy); val h = gt - 260 - top; if (h < 100) return
        for (i in 0 until 70) {
            val x = px2(hsh(i, 61) * ww); val y = px2(top + hsh(i, 62).pow(1.3f) * h)
            val tw = (.55f + .45f * sin(tod * (1 + hsh(i, 63) * 2.5f) + hsh(i, 64) * 6.28f)).pow(2) * (.35f + .65f * hsh(i, 65))
            if (tw < .08f) continue
            fill.color = ((tw * 255).toInt() shl 24) or (if (i % 4 == 0) 0xCFE0FF else if (i % 4 == 1) 0xFFE8C8 else 0xFFFFFF)
            c.drawRect(x, y, x + 2, y + 2, fill)
            if (i % 9 == 0) { fill.alpha = (tw * 130).toInt(); c.drawRect(x - 2, y, x, y + 2, fill); c.drawRect(x + 2, y, x + 4, y + 2, fill); c.drawRect(x, y - 2, x + 2, y, fill); c.drawRect(x, y + 2, x + 2, y + 4, fill) }
        }
        val per = 9f; val k = floor(tod / per); val a = (tod - k * per) / .9f
        if (a in 0f..1f) {
            val x0 = ww * (.5f + hsh(k.toInt(), 66) * .5f); val y0 = top + h * hsh(k.toInt(), 67) * .35f
            val hx0 = x0 - a * 420; val hy0 = y0 + a * 240; val f0 = sin(a * PI.toFloat())
            for (s in 0 until 34) { val f = (1 - s / 34f).pow(1.5f) * f0; fill.color = ((f * 255).toInt() shl 24) or 0xFFF4E0; c.drawRect(px2(hx0 + s * 3.5f), px2(hy0 - s * 2f), px2(hx0 + s * 3.5f) + 2, px2(hy0 - s * 2f) + 2, fill) }
        }
    }
    /** 반딧불이: 풀밭 위를 천천히 떠다녀요 */
    private fun drawFireflies(c: Canvas) {
        val gt = gTop()
        for (i in 0 until 16) {
            val x = (((hsh(i, 51) * ww - cam * .8f + sin(tod * 1.1f + i) * 28) % ww) + ww) % ww; val y = gt - 16 - hsh(i, 52) * 144 + sin(tod * 1.5f + i * 2) * 16
            val q = .5f + .5f * sin(tod * 2.4f + i * 3); if (q < .25f) continue
            glow(c, x, y, 16f, 0xD2FF78, q * .7f); fill.color = ((q * 255).toInt() shl 24) or 0xF0FFAA; c.drawRect(px2(x), px2(y), px2(x) + 2, px2(y) + 2, fill)
        }
    }
    // ---------- 날씨: 지역마다 3분씩 바뀌어요 (도트 입자, 상태 없이 시간으로 계산) ----------
    var forceWx: String? = null
    var castEvery = 0f   // 시험용: 변신 기술을 n초마다
    private val WX = mapOf(
        "grass" to listOf("clear", "wind", "rain", "storm"), "moss" to listOf("spore", "rain", "fog"),
        "sand" to listOf("clear", "sand", "wind"), "snow" to listOf("snow", "blizzard", "snow"),
        "lava" to listOf("ash", "ash", "ember"), "grave" to listOf("fog", "rain", "storm"),
        "crystal" to listOf("clear", "fog", "snow"), "coast" to listOf("rain", "storm", "wind"), "cloud" to listOf("clear", "wind", "snow"),
        "swamp" to listOf("fog", "spore", "rain"), "shadow" to listOf("fog", "ash", "storm"), "spire" to listOf("clear", "wind", "ember"),
        "ruin" to listOf("clear", "fog", "wind"), "library" to listOf("clear", "rain", "fog"), "clock" to listOf("clear", "rain", "fog"))   // 13~15구역도 이제 바깥이에요
    private val WXNM = mapOf("clear" to "맑음", "wind" to "바람", "rain" to "비", "storm" to "폭풍우", "spore" to "독포자", "fog" to "안개", "sand" to "모래바람", "snow" to "눈", "blizzard" to "눈보라", "ash" to "화산재", "ember" to "불티")
    private fun wxNow(): Pair<String, Float> {
        forceWx?.let { return Pair(it, 1f) }
        val now = System.currentTimeMillis(); val per = 180000L; val k = now / per
        val l = WX[zone().z] ?: return Pair("clear", 0f)
        val w = l[((k * 7 + Game.zone * 3) % l.size).toInt()]
        val f = (now % per) / per.toFloat()
        return Pair(w, min(1f, min(f * 18f, (1 - f) * 18f)))
    }
    fun wxName(): String { val w = wxNow().first; return if (w == "clear") "" else " · " + WXNM[w] }
    private fun hsh(i: Int, k: Int): Float { var h = i * 374761393 + k * 668265263; h = (h xor (h ushr 13)) * 1274126177; return ((h xor (h ushr 16)) and 0xFFFF) / 65535f }
    private fun px2(v: Float) = floor(v / 2f) * 2f
    private fun drawWeather(c: Canvas) {
        if (!Game.optWx) return
        val (w, a) = wxNow(); if (w == "clear" || a <= 0f) return
        val gT = lane() + 4; val t = tod; val W = ww + 40; val dn = (ww * gT / 260000f).coerceIn(1f, 3f)
        fun md(v: Float, m: Float) = ((v % m) + m) % m
        fun dot(x: Float, y: Float, dw: Float, dh: Float, col: Int) { fill.color = col; c.drawRect(px2(x), px2(y), px2(x) + dw, px2(y) + dh, fill) }
        val al = { base: Int -> ((base * a).toInt().coerceIn(0, 255) shl 24) }
        when (w) {
            "rain", "storm" -> {
                val n = ((if (w == "storm") 150 else 100) * dn).toInt(); val vx = if (w == "storm") -90f else -30f
                fill.color = al(if (w == "storm") 70 else 40) or 0x101828; c.drawRect(0f, 0f, ww, gT, fill)
                for (i in 0 until n) {
                    val sp = 520f + hsh(i, 1) * 260
                    val y = md(hsh(i, 2) * gT + t * sp, gT + 20) - 20; val x = md(hsh(i, 3) * W + t * vx - cam * .9f + y * (vx / sp), W) - 20
                    dot(x, y, 2f, 12f, al(190) or 0xB8D8FF); dot(x - 2, y + 12, 2f, 8f, al(150) or 0xB8D8FF)
                    if (y > gT - 30) dot(x - 4, gT - 4, 6f, 2f, al(120) or 0xD0E4FF)
                }
                if (w == "storm" && Game.optFlash) { val ph = md(t, 6.3f); if (ph < .09f || (ph > .16f && ph < .22f)) { fill.color = al(130) or 0xE8F0FF; c.drawRect(0f, 0f, ww, wh, fill) } }
            }
            "snow", "blizzard" -> {
                val n = ((if (w == "blizzard") 170 else 90) * dn).toInt(); val vx = if (w == "blizzard") -160f else -12f
                if (w == "blizzard") { fill.color = al(60) or 0xE8F2FF; c.drawRect(0f, 0f, ww, wh, fill) }
                for (i in 0 until n) {
                    val sp = (if (w == "blizzard") 120f else 40f) + hsh(i, 1) * 40; val sz = if (hsh(i, 4) > .6f) 6f else 4f
                    val y = md(hsh(i, 2) * gT + t * sp, gT + 10) - 10
                    val x = md(hsh(i, 3) * W + t * vx + sin(t * 1.3f + i) * 10 - cam * .9f, W) - 20
                    dot(x, y, sz, sz, al(235) or 0xFFFFFF); if (sz > 4f) dot(x + 2, y + 2, 2f, 2f, al(235) or 0xC8DCF0)
                }
            }
            "wind" -> {
                for (i in 0 until (40 * dn).toInt()) {
                    val sp = 160f + hsh(i, 1) * 120
                    val x = W - md(hsh(i, 3) * W + t * sp + cam * .9f, W) - 20; val y = gT * (.35f + hsh(i, 2) * .62f) + sin(t * 3 + i) * 16
                    val col = if (i % 3 == 0) 0x9ACD5A else if (i % 3 == 1) 0x6FA83E else 0xE8D870
                    if (sin(t * 8 + i) > 0) dot(x, y, 6f, 4f, al(240) or col) else dot(x, y, 4f, 6f, al(240) or col)
                }
                for (i in 0 until (12 * dn).toInt()) { val x = W - md(hsh(i, 5) * W + t * 380, W) - 20; dot(x, gT * (.3f + hsh(i, 6) * .6f), 40f, 2f, al(110) or 0xFFFFFF) }
            }
            "sand" -> {
                fill.color = al(75) or 0xD8A860; c.drawRect(0f, 0f, ww, wh, fill)
                for (i in 0 until (110 * dn).toInt()) {
                    val sp = 260f + hsh(i, 1) * 200
                    val x = W - md(hsh(i, 3) * W + t * sp + cam * .9f, W) - 20; val y = gT * (.25f + hsh(i, 2) * .78f) + sin(t * 2 + i) * 6
                    dot(x, y, if (i % 3 == 0) 22f else 6f, if (i % 3 == 0) 2f else 4f, al(200) or (if (i % 2 == 0) 0xF0D498 else 0xC89A58))
                }
            }
            "ash", "ember" -> {
                fill.color = al(70) or 0x401810; c.drawRect(0f, 0f, ww, gT, fill)
                for (i in 0 until (100 * dn).toInt()) {
                    val sp = 26f + hsh(i, 1) * 30; val y = md(hsh(i, 2) * gT + t * sp, gT + 10) - 10
                    val x = md(hsh(i, 3) * W - t * 14 + sin(t * .9f + i * 1.7f) * 14 - cam * .9f, W) - 20
                    dot(x, y, 4f, 4f, al(225) or (if (i % 3 == 0) 0xA8A29C else 0x4A4440)); if (i % 3 == 0) dot(x + 4, y + 2, 2f, 2f, al(200) or 0x6A6460)
                }
                val ne = ((if (w == "ember") 50 else 24) * dn).toInt()
                for (i in 0 until ne) {
                    val sp = 40f + hsh(i, 7) * 50; val y = gT - md(hsh(i, 8) * gT + t * sp, gT * .9f)
                    val x = md(hsh(i, 9) * W + sin(t * 2 + i) * 12 - cam * .9f, W) - 20
                    val fl = (sin(t * 12 + i * 3) + 1) / 2
                    dot(x, y, 4f, 4f, al((140 + 115 * fl).toInt()) or (if (fl > .5f) 0xFFC04A else 0xFF6A2A))
                }
            }
            "spore" -> {
                fill.color = al(35) or 0x60208A; c.drawRect(0f, 0f, ww, wh, fill)
                for (i in 0 until (60 * dn).toInt()) {
                    val sp = 12f + hsh(i, 1) * 18; val y = gT - md(hsh(i, 2) * gT + t * sp, gT)
                    val x = md(hsh(i, 3) * W + sin(t * .8f + i) * 20 - cam * .9f, W) - 20
                    val pul = (sin(t * 3 + i) + 1) / 2
                    dot(x - 4, y - 4, 12f, 12f, al((70 * pul).toInt()) or (if (i % 2 == 0) 0xB57BE0 else 0x9EF07A))
                    dot(x, y, 4f, 4f, al(230) or (if (i % 2 == 0) 0xD8A8FF else 0xC8FFA8))
                }
            }
            "fog" -> {
                for (b in 0 until 4) {
                    val bh = 22f + b * 6; val y = gT - 30 - b * 26f
                    val bw = 260f; val off = md(t * (10f + b * 6) - cam * (.6f + b * .1f), bw * 2)
                    var x = -off
                    while (x < ww + bw) { fogPuff(c, x + bw / 2, y + bh / 2, bw * .75f, bh * 1.3f, al(80 - b * 10)); x += bw * 2 }
                }
            }
        }
    }
    private fun drawBlades(c: Canvas) { if (terr() == "boat" || terr() == "wade") { drawWaterFront(c); return }; bg("blades")?.let { tileSlope(c, it, 1f, px2(gTop()) - it.height * 2f + 20) } }
    // ---------- 물 (배 타기, 얕은 물 건너기) ----------
    /** 물결 조각: 한 줄에 몇 개씩, 멀수록 작고 느리게. 달빛 길은 가운데 위쪽 */
    private fun drawWater(c: Canvas, gt: Float) {
        val top = gt + 14
        fill.shader = LinearGradient(0f, top, 0f, top + 700, 0xFF14244A.toInt(), 0xFF040818.toInt(), Shader.TileMode.CLAMP); c.drawRect(0f, top, ww, wh + 10, fill); fill.shader = null
        fill.color = 0xFF6A7AC0.toInt(); c.drawRect(0f, top, ww, top + 2, fill)
        var y = top + 6f; var r = 0
        while (y < top + 520) {
            val d = (y - top) / 520f; val sp = 10f + d * 40f; val len = 6f + d * 26f
            for (k in 0 until 7) {
                val x = ((hsh(r, k) * (ww + 80) - cam * (.3f + d) - tod * sp * (if (r % 2 == 0) 1 else -1)) % (ww + 80) + ww + 80) % (ww + 80) - 40
                fill.color = (if (hsh(r, k + 9) > .7f) 0x556A84D0 else 0x332A4A90).toInt(); c.drawRect(px2(x), px2(y), px2(x + len), px2(y) + 2, fill)
            }
            // 달빛 길 (흔들리는 빛 조각)
            val mx = ww * .72f + sin(y * .05f + tod * 2) * 6; val mw = 6 + d * 60
            if (hsh(r, 30) > .35f) { fill.color = 0x66FFF2C8; c.drawRect(px2(mx - mw / 2), px2(y), px2(mx + mw / 2), px2(y) + 2, fill) }
            y += 6f + d * 10f; r++
        }
    }
    /** 앞 물결: 배 아래쪽과 몬스터 발을 덮어 물 위에 떠 있는 느낌 */
    private fun drawWaterFront(c: Canvas) {
        val wl = lane() + (if (terr() == "wade") -8f else 9f + bob())   // 배 아랫부분과 건너는 다리가 물에 잠겨 보여요
        fill.color = (if (terr() == "wade") 0xB0142650 else 0x9A142650).toInt(); var x = 0f
        while (x < ww) { val h = sin((x + cam * 1.3f) / 23f + tod * 1.4f) * 4 + sin(x / 9f - tod * 2) * 1.5f; c.drawRect(x, px2(wl + h), x + 4, wh + 10, fill); x += 4 }
        fill.color = 0x996A80C8.toInt(); x = 0f
        while (x < ww) { val h = sin((x + cam * 1.3f) / 23f + tod * 1.4f) * 4 + sin(x / 9f - tod * 2) * 1.5f; c.drawRect(x, px2(wl + h), x + 4, px2(wl + h) + 2, fill); x += 4 }
        if (terr() == "wade") for (i in 0 until min(5, Game.party.size)) {   // 걸을 때 발 둘레 물결
            val r = ((tod * 20 + i * 7) % 14) + 6; fill.color = 0x66C8DCFF; dR.set(slotX(i) - r, px2(wl) - 2, slotX(i) + r, px2(wl) + 3); c.drawOval(dR, fill)
        }
    }
    /** 배: 원정대 밑에 나무배와 돛 (a/bg/boat.png, tools/boatpix.py). 물결 따라 오르내리고 살짝 기울어요 */
    private fun drawBoat(c: Canvas) {
        if (terr() != "boat") return
        val b = Sprites["bg/boat"] ?: return
        val w = b.width * 2f; val h = b.height * 2f; val x = px2(hx() - w * .62f); val y = px2(lane() + bob() - (b.height - 15) * 2f)   // 갑판 줄 = 전투 줄
        c.save(); c.rotate(sin(tod * 1.4f + .8f) * 2f, x + w / 2, y + h); dR.set(x, y, x + w, y + h); c.drawBitmap(b, null, dR, bgP); c.restore()
    }
    private fun drawFlies(c: Canvas) { if ((zone().z == "grass" || zone().z == "moss" || zone().z == "swamp") && sea() == "summer" && nLamp > 0f) drawFireflies(c); drawSeason(c) }

    private fun shadow(c: Canvas, x: Float, y: Float, w: Float) { fill.color = 0x59000000; dR.set(x - w, y - 2 - w * .32f, x + w, y - 2 + w * .32f); c.drawOval(dR, fill) }

    /** 쓰러짐: 맞은 모습 → 뒤로 넘어가며 엎어짐 → 땅에서 한 번 튐 + 흙먼지 → 깜빡이며 사라짐 */
    private val downFoot: Map<String, Float> by lazy {
        val m = HashMap<String, Float>()
        try { val o = org.json.JSONObject(Sprites.text("a/h/down.json") ?: "{}"); for (k in o.keys()) m[k] = o.getDouble(k).toFloat() } catch (e: Exception) { }
        m
    }
    private fun drawFallen(c: Canvas, i: Int, id: String, x: Float, y: Float, sc: Float) {
        val t = deadT - i * .14f
        if (t < .12f) { heroSheet(c, id, "idle", 0, x, y, sc, false); return }
        val ft = t - .12f
        val k = min(1f, ft / .38f)
        val fade = if (t > 2.3f) max(0f, 1 - (t - 2.3f) / .5f) else 1f
        if (fade <= 0f) return
        if (t > 2.3f && ((t * 14).toInt() % 2 == 0)) return
        val key = id + (if (Game.tf.contains(id)) "2" else "")
        val dn = if (Game.skinOn[id]?.let { Sprites["h/" + key + "_s" + it + "_idle"] ?: Sprites["h/" + id + "_s" + it + "_idle"] } != null) null else Sprites["h/" + key + "_down"]
        if (dn != null) {
            // 원본 다이스 서바이버 쓰러짐 그림 (20fps, 마지막 누운 칸에서 멈춤)
            val cs = dn.height; val n = dn.width / cs; val f = min(n - 1, (ft * 20).toInt())
            val d = cs * sc; val fr = downFoot[key] ?: .62f
            sR.set(f * cs, 0, (f + 1) * cs, cs); dR.set(x - d / 2, y - fr * d, x + d / 2, y + (1 - fr) * d)
            pix.alpha = (fade * 255).toInt(); c.drawBitmap(dn, sR, dR, pix); pix.alpha = 255
        } else {
            var ang = -88f * k * k
            var lift = 0f
            if (ft > .38f && ft < .62f) { val bb = (ft - .38f) / .24f; ang += 10f * sin(bb * PI.toFloat()); lift = 4f * sin(bb * PI.toFloat()) }
            c.save(); c.translate(0f, -13f * k * sc / 2); c.rotate(ang, x, y - lift)
            pix.alpha = (fade * 255).toInt()
            heroSheet(c, id, "idle", 0, x, y - lift, sc, false)
            pix.alpha = 255
            c.restore()
        }
        // 흙먼지 (닿는 순간 양옆으로)
        if (ft > .36f && ft < 1.1f) {
            val d = (ft - .36f) / .74f
            for (j in 0 until 6) {
                val dir = if (j % 2 == 0) -1f else 1f
                val px = x - 30 + dir * (6 + d * (16 + j * 5)); val py = y - 3 - d * (4 + j % 3 * 3)
                val r = (2.5f + j % 3) * (1 - d * .5f)
                fill.color = (((1 - d) * 170).toInt() shl 24) or 0xB8A58A
                c.drawRect(px - r, py - r, px + r, py + r, fill)
            }
        }
        // 머리 위 빙글 별
        if (ft > .5f && t < 2.3f) for (j in 0 until 3) {
            val a = tod * 5 + j * 2.1f
            fill.color = 0xFFFFE066.toInt(); val sx = x - 34 + cos(a) * 9; val sy = y - 18 + sin(a) * 3
            c.drawRect(sx - 1.5f, sy - 1.5f, sx + 1.5f, sy + 1.5f, fill)
        }
    }

    private val sackP = Paint().apply { isFilterBitmap = false; isAntiAlias = false }
    /** 금자루 더미 (톡 누르면 사라져요) + 흘러내리는 금화 */
    private fun drawPile(c: Canvas) {
        if (unloadT >= 0) return
        val b = Sprites["e/fuss_sack"] ?: return; val px = pileX(); val ln = lane(); val sw = b.width * 2f; val sh = b.height * 2f
        for ((dx, dy) in listOf(-18f to 0f, 12f to 0f, 40f to 0f, -3f to -20f, 27f to -19f, 12f to -38f)) { dR.set(px + dx - sw / 2, ln + 2 + dy - sh, px + dx + sw / 2, ln + 2 + dy); c.drawBitmap(b, null, dR, sackP) }
        for (k in 0 until 3) { val u = ((tod * .8f + k * .33f) % 1f); coinDot(c, px - 34 - u * 26 - k * 6, ln - 30 + u * u * 28) }
        if (!wallpaper && fussApp) {   // 앱: 누르라는 고리와 "톡!"
            val r = 46f + 14f * ((tod * 1.6f) % 1f); stroke.strokeWidth = 3f / Z * 1.2f; val sc0 = stroke.color
            stroke.color = ((((1 - (tod * 1.6f) % 1f) * 230).toInt()) shl 24) or 0xFFF0C8; stroke.style = Paint.Style.STROKE; c.drawCircle(px + 10, ln - 20, r, stroke); stroke.color = sc0
            outlined(c, "톡!", px + 10, ln - 74 - abs(sin(tod * 5)) * 8, 13f / Z, 0xFFFFE6B0.toInt(), Paint.Align.CENTER, 3f / Z)
        }
    }
    private fun coinDot(c: Canvas, x: Float, y: Float) {
        val q = px2(x); val w = px2(y); fill.color = 0xFF28160A.toInt(); c.drawRect(q - 6, w - 4, q + 6, w + 4, fill); c.drawRect(q - 4, w - 6, q + 4, w + 6, fill)
        fill.color = 0xFFFFD246.toInt(); c.drawRect(q - 4, w - 2, q + 4, w + 2, fill); c.drawRect(q - 2, w - 4, q + 2, w + 4, fill); fill.color = 0xFFFFF6BE.toInt(); c.drawRect(q - 2, w - 2, q, w, fill)
    }
    /** 소동: 손 번쩍 들고 좌우로 허둥지둥 (몬스터 동료는 걷는 그림으로 폴짝). 짐을 내린 뒤엔 폴짝 뛰며 기뻐해요 */
    private fun drawFuss(c: Canvas, i: Int, id: String, y: Float) {
        val sc = 2f; val un = unloadT >= 0
        val k = if (un) min(1f, unloadT / 1.2f).let { it * it * (3 - 2 * it) } else 0f
        val x = fussX(i) + (slotX(i) - fussX(i)) * k; val d = if (un) 1f else fussDir(i)
        val hop = if (un) max(0f, sin((unloadT - i * .08f) * 9f)) * 16f * (if (unloadT < 1.3f) 1f else 0f) else abs(sin(fussT * 9 + i)) * 4f
        shadow(c, x, y, 24f - hop * .4f)
        c.save(); if (d < 0) c.scale(-1f, 1f, x, 0f)
        val key = id + (if (Game.tf.contains(id) && !tfHide.contains(id)) "2" else ""); val sn = Game.skinOn[id] ?: 0
        val pb = if (Data.isMate(id) || un) null else (if (sn > 0) Sprites["h/" + key + "_s" + sn + "_panic"] ?: Sprites["h/" + id + "_s" + sn + "_panic"] else null) ?: Sprites["h/" + key + "_panic"]
        if (pb != null) { val cs = pb.height; val n = max(1, pb.width / cs); val f = ((fussT * 14).toInt() + i * 2) % n
            sR.set(f * cs, 0, (f + 1) * cs, cs); dR.set(x - cs * sc / 2, y - hop - cs * sc, x + cs * sc / 2, y - hop); c.drawBitmap(pb, sR, dR, pix) }
        else if (un) heroSheet(c, id, "idle", 0, x, y - hop, sc)
        else { val w = hs(id, "walk"); heroSheet(c, id, "walk", ((fussT * 20).toInt() + i * 3) % frames(w), x, y - hop, sc) }
        c.restore()
        if (!un && ((fussT * 6).toInt() + i) % 3 == 0) { val sx = px2(x - 18 * d); val sy = px2(y - 84 - hop); fill.color = 0xFF28160A.toInt(); c.drawRect(sx - 4, sy - 2, sx + 4, sy + 8, fill); fill.color = 0xFF8CD2FF.toInt(); c.drawRect(sx - 2, sy, sx + 2, sy + 6, fill) }   // 땀
    }
    private val talkP = Paint().apply { isAntiAlias = true }
    /** 말풍선은 한 번에 하나만, 짧게 (2026-12-22/2027-01-02 사용자: 전투 화면 글씨는 적게) */
    private fun drawFussTalk(c: Canvas) {
        val n = min(5, Game.party.size); if (n == 0) return
        val k = (fussT / 1.6f).toInt(); val u = fussT % 1.6f; val u1 = 1f / Z
        if (u > 1.25f) { for (i in 0 until n) if (((fussT * 5).toInt() + i) % 2 == 1) outlined(c, "!", fussX(i) + 22 * fussDir(i), slotY(i) - 96, 14f * u1, 0xFFFF6A50.toInt(), Paint.Align.CENTER, 3f * u1); return }
        val i = k % n; val s = FUSS_LINES[k % FUSS_LINES.size]; val x = fussX(i); val y = slotY(i) - 118
        txt.typeface = Sprites.font; txt.textAlign = Paint.Align.CENTER; txt.textSize = 10f * u1; val tw = txt.measureText(s); val pw = tw / 2 + 7 * u1; val ph = 9f * u1
        talkP.color = 0xFF28160A.toInt(); c.drawRect(x - pw - 2 * u1, y - ph - 2 * u1, x + pw + 2 * u1, y + ph + 2 * u1, talkP)
        c.drawRect(x - 4 * u1, y + ph, x + 4 * u1, y + ph + 6 * u1, talkP)
        talkP.color = 0xFFFAF6E8.toInt(); c.drawRect(x - pw, y - ph, x + pw, y + ph, talkP); c.drawRect(x - 2 * u1, y + ph, x + 2 * u1, y + ph + 4 * u1, talkP)
        txt.color = 0xFF3C1E14.toInt(); c.drawText(s, x, y + txt.textSize * .36f, txt)
    }

    private val GX = floatArrayOf(22f, 22f, 40f, 52f, 52f, 40f); private val GY = floatArrayOf(98f, 102f, 88f, 88f, 88f, 84f)
    private fun drawHero(c: Canvas, i: Int, id: String, x: Float, y: Float) {
        val s = acts[i]; val sc = 2f; if (!dead) shadow(c, x, y, 24f)
        if (dead) { drawFallen(c, i, id, x, y, sc); return }
        if (hitFlash > 0 && i == 0 && Game.optRed) { if ((Game.skinOn[id] ?: 0) > 0) heroSheet(c, id, "idle", 0, x, y, sc) else sheet(c, hs(id, "hit"), 0, 2, x, y, sc); return }
        val a = when (s.st) { "atk" -> "attack"; "walk" -> "walk"; else -> "idle" }
        val fps = when (a) { "attack" -> s.fps; "walk" -> 16f; else -> 6f }
        val img = hs(id, a)
        val wt = if (i == 0) Game.wTier() else 0; val au = Sprites["u/aura"]; val fr = (tod * 10).toInt() % 6
        if (wt >= 2 && au != null) {   // 푸른·금빛 불꽃이 리더 몸 뒤에서 일렁여요
            glow(c, x, y - 40, 70f, if (wt == 3) 0xFFD23F else 0x78C8FF, .3f + .06f * sin(tod * 5))
            cellAt(c, au, 24, fr, wt - 1, px2(x - 16), px2(y - 40), 48f, upAuraP); cellAt(c, au, 24, (fr + 3) % 6, wt - 1, px2(x + 14), px2(y - 36), 48f, upAuraP)
            if (wt == 3) { cellAt(c, au, 24, (fr + 1) % 6, 2, px2(x - 2), px2(y - 64), 48f, upAuraP); cellAt(c, au, 24, (fr + 4) % 6, 2, px2(x + 26), px2(y - 58), 48f, upAuraP) } }
        heroSheet(c, id, a, if (a == "attack") min(frames(img) - 1, (s.t * fps).toInt()) else (s.t * fps).toInt() % frames(img), x, y, sc)
        if (wt >= 1 && au != null) cellAt(c, au, 24, fr, 0, px2(x + 4), px2(y - 70), 48f, pix)   // 하얀 반짝이 (Lv 10부터)
        if (wt >= 2 && a == "attack") Sprites["u/slash"]?.let { sl -> val f = (s.t * fps).toInt() - 1
            if (f in 0..3) cellAt(c, sl, 48, f, wt - 2, px2(x + 44), px2(y - 50), 96f, pix) }
        // 지팡이 끝 빛 (새 그림 영웅): 공격할 때는 지팡이를 따라가며 밝아져요
        GLOW[id]?.takeIf { (Game.skinOn[id] ?: 0) == 0 }?.let { gc ->
            val f = (s.t * fps).toInt(); if (a == "attack" && f in 1..6) glow(c, x + GX[f - 1], y - GY[f - 1], 60f, gc, .5f) else glow(c, x + 26, y - 84, 42f + 3 * sin(tod * 7 + i), gc, .34f) }
    }
    /** 머리 위 표시: 맨 앞 영웅만 레벨·이름 + 파티 체력바 (체력은 파티가 함께 써요. 모두 쓰면 글자가 겹쳤어요). 밤빛 밖에서 그려 또렷하게 */
    private fun heroBar(c: Canvas, i: Int, id: String, x: Float, y: Float) {
        if (i > 0 || dead) return
        val h = H(id)
        val w = Dice.awOf(id)
        val awCol = intArrayOf(0xFF8FC4FF.toInt(), 0xFF7EE08A.toInt(), 0xFFC9A2FF.toInt(), 0xFFFF9A6E.toInt(), 0xFFFFE9A0.toInt())
        val u = 1f / Z; val top = y - (if (Data.isMate(id)) 78 else 98)
        val hp = max(0.0, heroHp / Game.maxHp()).toFloat(); val bw = 22 * u
        fill.color = 0xCC000000.toInt(); c.drawRect(x - bw / 2 - u, top - u, x + bw / 2 + u, top + 3 * u, fill)
        fill.color = if (hp > .35f) 0xFF5FE07A.toInt() else 0xFFFF5A4E.toInt(); c.drawRect(x - bw / 2, top, x - bw / 2 + bw * hp, top + 2 * u, fill)
        val col = if (w > 0) awCol[(w - 1) % 5] else if (Game.tf.contains(id)) 0xFFFFD76A.toInt() else 0xFFFFE6B0.toInt()
        outlined(c, "Lv" + Game.hl + " " + (if (w > 0) "◆" + w + " " else "") + (if (Game.tf.contains(id)) h.tf else h.nm), x, top - 3 * u, 8.5f * u, col, Paint.Align.CENTER, 2.5f * u)
    }

    private val whiteP = Paint().apply { isFilterBitmap = false; colorFilter = PorterDuffColorFilter(0xB4FFFFFF.toInt(), PorterDuff.Mode.SRC_ATOP) }
    /** 휘청이는 머리 위를 도는 굵은 도트 별 3개 (검은 테두리) */
    private fun dazeStars(c: Canvas, x: Float, y: Float, rx: Float, u: Float) {
        for (i in 0 until 3) {
            val a = tod * 5f + i * 2.094f; val sx = x + cos(a) * rx; val sy = y + sin(a) * rx * .32f
            val q = { v: Float -> floor(v / u) * u }
            val cx = q(sx); val cy = q(sy); val front = sin(a) > 0
            fill.color = 0xFF1A1020.toInt()
            c.drawRect(cx - 2 * u, cy - u, cx + 3 * u, cy + 2 * u, fill); c.drawRect(cx - u, cy - 2 * u, cx + 2 * u, cy + 3 * u, fill)
            fill.color = if (front) 0xFFFFE066.toInt() else 0xFFC9A23A.toInt()
            c.drawRect(cx - u, cy, cx + 2 * u, cy + u, fill); c.drawRect(cx, cy - u, cx + u, cy + 2 * u, fill)
            if (front) { fill.color = Color.WHITE; c.drawRect(cx, cy, cx + u, cy + u, fill) }
        }
    }
    private fun drawMon(c: Canvas, m: Mon) {
        val x = m.wx - cam - (if (m.lunge > 0) 16 * sin(m.lunge / .16f * PI.toFloat()) else 0f) + (if (m.stg > 0) sin(m.stg * 26) * 3 * min(1f, m.stg) else 0f)
        val y = monY(m)   // 발이 땅에 닿게 (예전엔 보스만 +6 으로 맞추고 정예는 2도트 떠 있었어요)
        val w = Sprites["m/" + m.k + "_walk"] ?: return
        val bd = Sprites.body(m.k); val d = (bd?.cell0 ?: w.height / 4) * m.sc; val topY = monTop(m)
        if (m.dead) { sheet(c, Sprites["m/" + m.k + "_death"], (m.dt * 10).toInt(), 1, x, y, m.sc); return }
        // 그림자는 땅(lane)에: 떠 있는 몬스터도 그림자는 바닥에, 폭은 몸 너비에 맞춰요
        shadow(c, x + ((bd?.back ?: 0) - (bd?.front ?: 0)) * .5f * m.sc, laneAt(m.wx - cam) + m.oy, if (bd != null) ((bd.front + bd.back) * .42f * m.sc).coerceIn(10f, d * .34f) else d * .3f)
        if (m.kind == 'b') { addP.alpha = ((.25f + .1f * sin(tod * 4)) * 255).toInt(); cellAt(c, Sprites["e/glow_spark"], 32, 0, 0, x, (y + topY) / 2, d * 1.1f, addP); addP.alpha = 255 }
        if (m.stg > 0) {   // 휘청: 맞은 자세로 좌우로 기우뚱
            c.save(); c.rotate(sin(tod * 9) * 7, x, y); sheet(c, Sprites["m/" + m.k + "_hit"], 0, 1, x, y, m.sc)
            if (m.wf > 0 && Game.optFlash) sheet(c, Sprites["m/" + m.k + "_hit"], 0, 1, x, y, m.sc, whiteP)
            c.restore()
        }
        else if (m.ht > 0) { sheet(c, Sprites["m/" + m.k + "_hit"], if (m.ht > .05f) 0 else 1, 1, x, y, m.sc); /* 번쩍(흰) → 붉게 한 번: 하얀 그림만 남던 것 */ if (m.wf > 0 && Game.optFlash) sheet(c, Sprites["m/" + m.k + "_hit"], 0, 1, x, y, m.sc, whiteP) }
        else {
            // 새 그림 몬스터는 공격 동작이 따로 있어요: 치기 직전에 힘을 모으고(0~2칸) 달려들며 내리쳐요(3~7칸)
            val at = if (m.frz > 0) null else Sprites["m/" + m.k + "_attack"]
            if (at != null && m.lunge > 0) sheet(c, at, 3 + ((.16f - m.lunge) / .16f * 5).toInt(), 1, x, y, m.sc)
            else if (at != null && m.sw > 0) sheet(c, at, ((.55f - m.sw) / .18f).toInt().coerceIn(0, 2), 1, x, y, m.sc)
            else if (at != null && m.cd < .3f) sheet(c, at, ((.3f - m.cd) / .1f).toInt().coerceIn(0, 2), 1, x, y, m.sc)
            else sheet(c, w, if (m.frz > 0) 0 else (m.t * (if (frames(w) >= 8) 14 else 7)).toInt() % frames(w), 1, x, y, m.sc)
        }
        if (m.sw > 0) Data.mateAtk[m.k]?.let { glow(c, x, (y + topY) / 2, d * .7f, it.col.takeIf { k -> k != 0xFFFFFFFF.toInt() } ?: 0xFFFFD9A0.toInt(), .35f + .3f * sin(tod * 24)) }
        if (m.frz > 0) { addP.alpha = 110; cellAt(c, Sprites["e/glow_spark"], 32, 0, 3, x, (y + topY) / 2, d * .8f, addP); addP.alpha = 255 }
        if (m.psnT > 0) { addP.alpha = 90; cellAt(c, Sprites["e/glow_spark"], 32, 0, 1, x, (y + topY) / 2, d * .6f, addP); addP.alpha = 255 }
    }
    /** 몬스터 체력바·이름·휘청 별: 밤빛 밖에서 그려 또렷하게 */
    private fun monBar(c: Canvas, m: Mon) {
        if (m.dead) return
        val x = m.wx - cam - (if (m.lunge > 0) 16 * sin(m.lunge / .16f * PI.toFloat()) else 0f) + (if (m.stg > 0) sin(m.stg * 26) * 3 * min(1f, m.stg) else 0f)
        val w = Sprites["m/" + m.k + "_walk"] ?: return
        val bd = Sprites.body(m.k); val d = (bd?.cell0 ?: w.height / 4) * m.sc; val topY = monTop(m)
        if ((m.kind != 'b' || wallpaper) && m.hp < m.max) {
            val u = 1f / Z; val bw = (if (m.kind == 'b') 36 else 18) * u; val ty = topY - 7 * u   // 머리 바로 위 (예전엔 칸 크기로 정해 작은 몬스터는 붕 떠 있었어요)
            fill.color = 0xCC000000.toInt(); c.drawRect(x - bw / 2 - u, ty - u, x + bw / 2 + u, ty + 3 * u, fill)
            fill.color = if (m.kind == 'e') 0xFFFFB340.toInt() else 0xFFFF5A4E.toInt(); c.drawRect(x - bw / 2, ty, x - bw / 2 + bw * (m.hp / m.max).toFloat(), ty + 2 * u, fill)
        }
        if (m.kind == 'e') outlined(c, m.nm, x, topY - 7 / Z - 4 / Z, 8.5f / Z, 0xFFFFB36B.toInt(), Paint.Align.CENTER, 2.5f / Z)
        if (m.stg > 0) dazeStars(c, x, topY + 4 / Z - (if (m.kind == 'e') 18 / Z else if (m.kind == 'b' && !wallpaper) 0f else 8 / Z), d * .24f, 3f / Z)
    }

    private fun mmss(ms: Long): String { val s = ms / 1000; return (s / 60).toString() + ":" + String.format("%02d", s % 60) }
    private var wpStep = -1; private var wpStepAt = -99f
    private fun drawHudWp(c: Canvas) {
        // 홈 화면: 나무 줄 위에 작은 한 줄만 (지역 · 전투 n/10). 골드·피버는 앱에서
        val gy = (gTop() - 240) * Z; val z = zone()
        // 실내 그림(회랑·서고·시계탑)은 뒤가 촘촘해서 한 줄 글씨 뒤에 어두운 띠를 깔아요 (2026-12-28 시계탑 글씨가 톱니와 겹쳤어요)
        if (dimBg()) { scrimP.shader = LinearGradient(0f, 0f, vw * .85f, 0f, intArrayOf(0xD9000000.toInt(), 0xB3000000.toInt(), 0x00000000), floatArrayOf(0f, .6f, 1f), Shader.TileMode.CLAMP); c.drawRect(0f, gy - 17, vw * .85f, gy + 7, scrimP) }
        outlined(c, zTitle() + wxName() + " · 전투 " + (Game.step + 1) + "/10", 12f, gy, 10.5f, 0xFFEDE3CC.toInt(), Paint.Align.LEFT, 3f)
        // 8시간 가득: 짧은 표시 한 줄 + 처음 한 번 알림 띠
        if (Game.idleFull()) { outlined(c, "골드 가득 · 앱을 열어 짐을 내려 주세요", 12f, gy + 14f, 9.5f, 0xFFFFCF4A.toInt(), Paint.Align.LEFT, 3f)
            if (!fullShown) { fullShown = true; banner("골드가 꽉 찼어요! 앱을 열어 받아 가세요", 0xFFFFCF4A.toInt()) } } else fullShown = false
        // 참고 영상처럼 글자는 이 한 줄뿐 (2026-12-22: 진행 칸 10개와 피버 막대는 홈 화면에서 뺌, 앱에는 그대로)
        // 새 전투: "전투 n" 이 잠깐 떠올라요
        if (wpStep != Game.step) { if (wpStep >= 0) wpStepAt = tod; wpStep = Game.step }
        val wpStepT = tod - wpStepAt
        if (wpStepT < 1.6f) {
            val a = if (wpStepT > 1.1f) (1.6f - wpStepT) / .5f else 1f
            val st = if (Game.step == 9) "보스 전투!" else if (Game.step == 4) "정예 전투!" else "전투 " + (Game.step + 1)
            outlined(c, st, vw / 2, gy - 34 - wpStepT * 10, 14f, ((a * 255).toInt() shl 24) or (if (Game.step == 9) 0xFF7A6E else 0xFFF3DC), Paint.Align.CENTER, 3f)
        }
    }
    private fun drawHud(c: Canvas) {
        if (wallpaper) { drawHudWp(c); return }
        val t0 = top
        val z = zone()
        // 2026-12-28 실내 그림(큰 시계, 톱니, 책장)은 위쪽이 밝아서 글씨 뒤를 위에서 아래로 어둡게 깔아요
        if (dimBg()) { scrimP.shader = LinearGradient(0f, t0 + 40, 0f, t0 + 190, intArrayOf(0xE6000000.toInt(), 0x99000000.toInt(), 0x00000000), floatArrayOf(0f, .45f, 1f), Shader.TileMode.CLAMP); c.drawRect(0f, t0 - 40, vw, t0 + 190, scrimP) }
        outlined(c, zTitle() + wxName(), 14f, t0 + 26, 15f, 0xFFE8DCC0.toInt(), Paint.Align.LEFT, 3f, Sprites.title)
        outlined(c, "영웅 레벨 " + Game.hl, vw - 14, t0 + 24, 13f, 0xFFC4CAD6.toInt(), Paint.Align.RIGHT, 3f)
        fill.color = 0x88000000.toInt(); c.drawRect(vw - 106, t0 + 30, vw - 14, t0 + 35, fill)
        fill.color = 0xFFC9A85E.toInt(); c.drawRect(vw - 106, t0 + 30, vw - 106 + 92 * min(1.0, Game.xp / Game.xpNeed()).toFloat(), t0 + 35, fill)
        val now = System.currentTimeMillis(); val bf = ArrayList<String>()
        if (Game.goldBuff > now) bf.add("골드x" + (if (Game.goldBuffMul % 1.0 == 0.0) Game.goldBuffMul.toInt().toString() else Game.goldBuffMul.toString()) + " " + mmss(Game.goldBuff - now))
        if (Game.atkBuff > now) bf.add("힘x2 " + mmss(Game.atkBuff - now))
        if (Dice.buffMul > 1) bf.add(Dice.buffName())
        // 피버 게이지
        val fon = Dice.feverOn(); val nb = Game.newbie() && !fon   // 막 시작한 사람에겐 피버·결정을 아직 안 보여 줘요
        if (!nb) {
        fill.color = 0x88000000.toInt(); c.drawRect(14f, t0 + 33, 112f, t0 + 39, fill)
        fill.color = if (fon) Color.HSVToColor(floatArrayOf(40 + 15 * sin(tod * 8), .8f, 1f)) else 0xFFB86A3A.toInt()
        c.drawRect(14f, t0 + 33, 14f + 98 * (if (fon) (Dice.feverUntil - now) / 30000f else (Dice.fever / 100).toFloat()), t0 + 39, fill)
        outlined(c, if (fon) "피버! " + mmss(Dice.feverUntil - now) else "피버 " + Dice.fever.toInt() + "%", 14f, t0 + 52, 11f, if (fon) 0xFFFFC94A.toInt() else 0xFFC9946A.toInt(), Paint.Align.LEFT, 3f)
        }
        if (bf.isNotEmpty()) outlined(c, bf.joinToString("  "), vw - 14, t0 + 52, 12f, 0xFFFFB36B.toInt(), Paint.Align.RIGHT, 3f)
        val g = Game.fmt(goldShown)
        txt.typeface = Sprites.title; txt.textSize = 25f
        val tw = txt.measureText(g); val cx = vw / 2 + 12
        outlined(c, g, cx, t0 + 79, 25f, 0xFFF1E2B8.toInt(), Paint.Align.CENTER, 4f, Sprites.title)
        goldX = cx - tw / 2 - 15; goldY = t0 + 69
        // 동전: 3초에 한 번 빙글 돌아요
        val ct = tod % 3f
        cellAt(c, Sprites["u/coin"], 40, if (ct < .5f) (ct * 16).toInt() % 8 else 0, 0, goldX, goldY, 22f, pix)
        // 초당 골드 | 결정 (그림이 글씨를 가리지 않게 따로 놓아요)
        val s1 = "초당 " + Game.fmt(gpsNow) + " 골드"; val s2 = Game.fmt(Game.crystals)
        txt.typeface = Sprites.font; txt.textSize = 13f
        val showCry = Game.crystals > 0 || !Game.newbie()
        val w1 = txt.measureText(s1); val w2 = txt.measureText(s2); val lx = vw / 2 - (if (showCry) w1 + 18 + 15 + w2 else w1) / 2
        outlined(c, s1, lx, t0 + 104, 13f, 0xFF9AA3B2.toInt(), Paint.Align.LEFT, 3f)
        if (showCry) {
            Sprites["u/gem"]?.let { b -> dR.set(lx + w1 + 18, t0 + 91, lx + w1 + 18 + 12.7f, t0 + 106); c.drawBitmap(b, null, dR, pix) }
            outlined(c, s2, lx + w1 + 18 + 15, t0 + 104, 13f, 0xFFB9A6D8.toInt(), Paint.Align.LEFT, 3f)
        }
        steps(c, vw / 2 - 131.4f, t0 + 137, 1.8f)
        // 장비 획득 알림
        var ty = (if (wallpaper) fieldH * .8f else fieldH - 44f) - (toasts.size - 1) * 34f
        for (t in toasts) {
            val a = if (t.t > 2.7f) (3.2f - t.t) / .5f else 1f
            // 긴 글은 " · " 에서 줄을 바꿔요 (화면 밖으로 안 넘치게)
            txt.typeface = Sprites.font; txt.textSize = 13f; val room = vw - 62
            val ls = ArrayList<String>()
            if (txt.measureText(t.txt) <= room) ls.add(t.txt) else { var cur = ""
                for (w in t.txt.split(" ")) { val nx = if (cur.isEmpty()) w else cur + " " + w
                    if (txt.measureText(nx) > room && cur.isNotEmpty()) { ls.add(cur); cur = w } else cur = nx }
                if (cur.isNotEmpty()) ls.add(cur) }
            val bh = 30f + (ls.size - 1) * 17f
            fill.color = ((a * 170).toInt() shl 24); dR.set(10f, ty, vw - 10, ty + bh); c.drawRoundRect(dR, 10f, 10f, fill)
            t.icon?.let { ic -> smooth.alpha = (a * 255).toInt(); Sprites[ic]?.let { b -> dR.set(14f, ty + 2, 40f, ty + 28); c.drawBitmap(b, null, dR, smooth) }; smooth.alpha = 255 }
            for ((i, l) in ls.withIndex()) outlined(c, l, 48f, ty + 21 + i * 17f, 13f, (t.col and 0x00FFFFFF) or ((a * 255).toInt() shl 24), Paint.Align.LEFT, 3f)
            ty += bh + 4
        }
    }
}
