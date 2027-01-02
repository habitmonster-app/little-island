package com.dicemarch.game

import android.app.Activity
import android.app.WallpaperManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.drawable.BitmapDrawable
import android.graphics.drawable.ColorDrawable
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.text.TextUtils
import android.util.TypedValue
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.widget.*
import kotlin.math.min
import kotlin.math.max
import android.graphics.Paint
import kotlin.random.Random

/** 앱 화면: 위에는 싸우는 장면, 아래에는 강화 / 영웅 / 장비 탭. */
class MainActivity : Activity() {
    private val ui = Handler(Looper.getMainLooper())
    private var mul = 1
    private var tab = 0
    private lateinit var list: LinearLayout
    private lateinit var scroll: ScrollView
    private var moreHint: View? = null
    private var moreT = 0
    /** 아래로 더 내릴 게 있으면 ▼ 표시 (통통 튐) */
    private fun updMore() {
        val m = moreHint ?: return
        val more = scroll.canScrollVertically(1)
        m.visibility = if (more) View.VISIBLE else View.GONE
        if (more) m.getChildAt0()?.translationY = if (moreT % 4 < 2) 0f else dp(3f)
    }
    private fun View.getChildAt0(): View? = (this as? android.view.ViewGroup)?.getChildAt(0)
    private val rows = ArrayList<() -> Unit>()
    private val mulBtns = ArrayList<Button>()
    private val tabBtns = ArrayList<Pair<LinearLayout, TextView>>(); private val tabDots = HashMap<Int, View>()
    private var builtZk = -1
    /** 구역 수련이 새로 열리거나 원정의 힘이 오르면 강화 목록을 다시 만들어요 */
    private fun zKey() = Game.zNext() * 1000 + Game.laps()
    private var builtInv = -1; private var builtHero = -1; private var builtShop = -1
    private val tick = object : Runnable { override fun run() {
        if ((tab == 2 && builtInv != Game.invVer) || (tab == 1 && builtHero != Game.heroVer) || (tab == 3 && builtShop != Game.shopVer) || (tab == 4 && builtDice != Dice.ver) || (tab == 0 && builtZk != zKey())) buildList()   // 패시브 판은 스스로 다시 그려서 새로 만들 필요가 없어요 (새로 만들면 보던 자리가 맨 위로 튕김)
        refresh(); updDots(); guideTick(); bannerV?.let { val v = if (Game.adsOff()) View.GONE else View.VISIBLE; if (it.visibility != v) it.visibility = v }; moreT++; updMore(); ui.postDelayed(this, 250)
    } }

    private fun dp(v: Float) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, resources.displayMetrics)
    private fun dpi(v: Float) = dp(v).toInt()
    private fun round(col: Int, r: Float, stroke: Int = 0) = GradientDrawable().apply { setColor(col); cornerRadius = dp(r); if (stroke != 0) setStroke(dpi(2f), stroke) }

    private lateinit var burst: Burst
    private var gameView: View? = null
    /** 강화·구매할 때 동전(또는 결정)이 튀어 올랐다가 위의 금화 숫자로 빨려 들어가는 연출 + "+1" 글자 */
    /** 강화 동전 (2027-01-03 사용자 "동전 효과 퀄리티 올려야, 냅다 때려 넣은 것 같아"):
     *  누를 때마다 작은 동전 몇 개만 단추 둘레에서 곡선을 그리며 등불 속으로 빨려 들어가요 (단추 글씨는 안 가려요).
     *  화면에 있는 동전은 10개까지. "+1" 은 쌓지 않고 단추 위 한 자리에서 +5, +12 처럼 숫자가 올라가요 */
    inner class Burst(c: Context) : View(c) {
        private inner class P(val v: View, val sx: Float, val sy: Float, val side: Float, var t: Float, val f: Int, val gem: Boolean)
        private inner class Cnt(var n: Int, var t: Float, var pop: Float, val gem: Boolean)
        private val ps = ArrayList<P>()
        private val cnt = java.util.WeakHashMap<View, Cnt>()
        private val pt = android.graphics.Paint().apply { isFilterBitmap = false }
        private val tp = android.graphics.Paint().apply { isAntiAlias = true; textAlign = android.graphics.Paint.Align.RIGHT; typeface = Sprites.title }
        private val sp = android.graphics.Paint().apply { isAntiAlias = true; textAlign = android.graphics.Paint.Align.RIGHT; typeface = Sprites.title; style = android.graphics.Paint.Style.STROKE; color = 0xFF140B05.toInt(); strokeJoin = android.graphics.Paint.Join.ROUND }
        private val sR = android.graphics.Rect(); private val dR = android.graphics.RectF()
        private var lastMs = 0L
        private val FLY = .42f
        init { isClickable = false; isFocusable = false }
        private fun at(v: View): FloatArray { val a = IntArray(2); val me = IntArray(2); v.getLocationInWindow(a); getLocationInWindow(me); return floatArrayOf((a[0] - me[0]).toFloat(), (a[1] - me[1]).toFloat()) }
        fun pop(v: View, gemKind: Boolean, n: Int = 1) {
            val room = 10 - ps.size; val k = min(if (n > 1) 4 else 3, room)
            for (i in 0 until k) {   // 단추 왼쪽 위 둘레에서 출발 (조금씩 다른 자리·때)
                val ang = Math.toRadians((200 + Random.nextInt(70)).toDouble())
                val r = dp(46f + Random.nextInt(18))
                ps.add(P(v, (kotlin.math.cos(ang) * r).toFloat(), (kotlin.math.sin(ang) * r).toFloat(), if (Random.nextBoolean()) 1f else -1f, -i * .06f, Random.nextInt(8), gemKind))
            }
            val c = cnt[v]
            if (c != null && c.t < .9f) { c.n += n; c.t = 0f; c.pop = 0f } else cnt[v] = Cnt(n, 0f, 0f, gemKind)
            if (k <= 0) lamps[v]?.flare()   // 동전이 꽉 찼으면 바로 환하게
            lastMs = 0L; invalidate()
        }
        override fun onDraw(c: Canvas) {
            if (ps.isEmpty() && cnt.isEmpty()) { lastMs = 0L; return }
            val now = SystemClock.uptimeMillis(); val dt = if (lastMs == 0L) .016f else min(.05f, (now - lastMs) / 1000f); lastMs = now
            val coin = Sprites["e/coin_spin"]; val gemB = Sprites["e/xp_gem"]
            val it = ps.iterator()
            while (it.hasNext()) {
                val p = it.next(); p.t += dt
                if (p.t < 0) continue
                if (!p.v.isAttachedToWindow) { it.remove(); continue }
                val o = at(p.v); val cx = o[0] + p.v.width / 2f; val cy = o[1] + p.v.height / 2f
                val u = p.t / FLY; val e = u * u * (3 - 2 * u)   // 천천히 출발해 빨려 들어가요
                val bend = kotlin.math.sin(u * Math.PI).toFloat() * dp(16f) * p.side   // 곡선
                val dx = p.sx * (1 - e); val dy = p.sy * (1 - e)
                val len = max(1f, kotlin.math.hypot(p.sx, p.sy))
                val x = cx + dx - p.sy / len * bend; val y = cy + dy + p.sx / len * bend
                // 단추 안으로 들어가면 작아지며 사라져요 (가격 글씨를 덮지 않게)
                val inside = x > o[0] + dp(4f) && x < o[0] + p.v.width - dp(4f) && y > o[1] + dp(2f) && y < o[1] + p.v.height - dp(2f)
                if ((inside && u > .5f) || p.t + dt >= FLY) { lamps[p.v]?.flare(); it.remove(); continue }   // 동전이 등불에 닿는 순간 환해져요
                val sz = dp(15f) * (if (u < .15f) u / .15f else 1f - max(0f, u - .6f) * 1.2f)
                pt.alpha = (if (u < .12f) u / .12f * 255 else 255f).toInt()
                if (p.gem && gemB != null) sR.set(32, 64, 64, 96) else if (coin != null) { val f = ((p.t * 14).toInt() + p.f) % 8; sR.set(f * 32, 0, f * 32 + 32, 32) }
                dR.set(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2)
                (if (p.gem) gemB else coin)?.let { b -> c.drawBitmap(b, sR, dR, pt) }
            }
            pt.alpha = 255
            val ci = cnt.entries.iterator()
            while (ci.hasNext()) {
                val (v, q) = ci.next(); q.t += dt; q.pop += dt
                if (q.t > 1.1f || !v.isAttachedToWindow) { ci.remove(); continue }
                val a = if (q.t > .75f) ((1.1f - q.t) / .35f).coerceIn(0f, 1f) else 1f
                val o = at(v)
                val size = dp(15f) * (if (q.pop < .1f) 1.18f - q.pop / .1f * .18f else 1f)
                tp.textSize = size; sp.textSize = size; sp.strokeWidth = size * .22f
                tp.color = if (q.gem) 0xFFC9A2FF.toInt() else 0xFFF3DCA6.toInt(); tp.alpha = (a * 255).toInt(); sp.alpha = (a * 220).toInt()
                val x = o[0] + v.width - dp(6f); val y = o[1] - dp(3f) - min(1f, q.t / .2f) * dp(3f)
                c.drawText("+" + q.n, x, y, sp); c.drawText("+" + q.n, x, y, tp)
            }
            postInvalidateOnAnimation()
        }
    }

    inner class GameView(c: Context, private val wp: Boolean = false) : View(c) {
        override fun onDraw(c: Canvas) {
            val s = min(width, height) / 390f
            World.vw = width / s; World.vh = height / s; World.fieldH = height / s; World.top = if (wp) 34f else 0f; World.wallpaper = wp
            World.Z = World.pickZ(.38f, s)  // 사용자 2026-12-26: "캐릭이 좀 더 작았으면, 좀 더 멀리서 본다는 느낌" → .6 에서 줄임 (앱만, 배경화면은 .6 그대로). 도트가 고르게 보이려면 1080 폭에서 .54 아니면 .36 뿐이라 .36 쪽
            Sweep.frame { World.tick(SystemClock.uptimeMillis()); if (!Pace.on || Pace.frames % 30 == 0L) World.render(c, s) }   // 시험(Pace): 그림은 가끔만 그려 빨리 돌려요
            postInvalidateOnAnimation()
        }
        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (e.actionMasked == MotionEvent.ACTION_DOWN) { val s = min(width, height) / 390f; World.tap(e.x / s, e.y / s) }
            return true
        }
    }

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        Game.init(this)
        Notif.opened(this); Journal.begin()
        if (android.os.Build.VERSION.SDK_INT >= 33) onBackInvokedDispatcher.registerOnBackInvokedCallback(android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT) { onBack() }
        window.statusBarColor = Color.BLACK
        if (!BuildConfig.DEBUG) intent?.replaceExtras(null as Bundle?)  // 출시 빌드: 시험용 장치(demo, tab, roll…) 끔
        // 시험용으로 연 화면(demo, tab, dlg…)에선 안내가 끼어들지 않게 전부 열어 둬요
        if (intent?.extras?.isEmpty == false && intent?.getStringExtra("guide") == null && intent?.getStringExtra("ff") == null) Game.tabAll = true
        intent?.getStringExtra("ff")?.toIntOrNull()?.let { n -> World.ff = n; Pace.on = true; intent?.getStringExtra("pday")?.toDoubleOrNull()?.let { Pace.DAY = it }; if (intent?.getStringExtra("nocard") == null) Pace.onGate = { ui.postDelayed({ tomorrowCard(false) }, 400) }; Pace.out = getExternalFilesDir("pace"); Game.guide = 99; Game.introSeen = true; Game.noInterUntil = System.currentTimeMillis() + 30 * Game.ADS_OFF_MS }   // 시험용: 새 게임 빠르게 돌려 보기 (광고가 가리지 않게)
        // guide=<단계>: 0 환영, 1 훈련, 2 화면 누르기, 3 주사위, 4 배경화면, 5 영웅, 6 상점, 7 장비, 8 패시브
        intent?.getStringExtra("guide")?.toIntOrNull()?.let { n -> val z = intArrayOf(0, 0, 0, 1, 1, 2, 3, 4, 5).getOrElse(n) { 5 }
            Game.tabAll = false; Game.tabFree = false; Game.guide = n; Game.guideRw = 0; Game.zone = z; Game.step = 3; Game.tabsSeen = z; if (n <= 1) { for (i in 0..3) Game.lv[i] = 0; Game.gold = 120.0; World.goldShown = 120.0; Game.crystals = 0.0 } }
        intent?.getStringExtra("demo")?.toIntOrNull()?.let { Game.demo(it); if (intent?.getStringExtra("hard") == "1") { Game.easy = false; Game.gold = 1234.0 }; World.heroHp = Game.maxHp(); World.goldShown = Game.gold; World.keepArt() }
        intent?.getStringExtra("die")?.toLongOrNull()?.let { ui.postDelayed({ World.debugDie() }, it * 1000) }
        intent?.getStringExtra("promo")?.toLongOrNull()?.let { ui.postDelayed({ World.debugPromo() }, it * 1000) }
        intent?.getStringExtra("burst")?.let { for (k in 0 until 6) ui.postDelayed({ (list.getChildAt(2) as? LinearLayout)?.let { r -> burst.pop(r.getChildAt(r.childCount - 1), k == 5) } }, 2500L + k * 350) }
        intent?.getStringExtra("attend")?.let { ui.postDelayed({ Attend.show(this) }, 1500) }
        intent?.getStringExtra("notif")?.toIntOrNull()?.let { k -> ui.postDelayed({ Notif.test(this, k) }, 1500) }   // 시험: 알림 모양 보기
        intent?.getStringExtra("profile")?.let { ui.postDelayed({ profile() }, 1500) }
        intent?.getStringExtra("settings")?.let { ui.postDelayed({ settings() }, 1500) }
        intent?.getStringExtra("dlg")?.let { k -> ui.postDelayed({ when (k) { "tmr" -> tomorrowCard(false); "tmrx" -> tomorrowCard(true); "journal" -> journal(); "stat" -> statDetail(); "box" -> openBox(10, false); "face" -> faceMenu(Game.party[0], 0); "skin" -> skins(); "help" -> help("dice"); "party" -> formation(1); "party3" -> formation(3); "mate" -> { Game.mateTry("goblin_shaman", true) }; "away" -> { Game.awayK = 1382; Game.awayStone = 46.0; Data.items.filter { it.g <= 3 }.shuffled().take(5).forEach { Game.awayAdd(it.key) }; Game.mateTry("goblin_shaman", true); Game.newMate = ""; awaySummary(43940.0, 4320) { } }; "book" -> { World.ZONES.forEachIndexed { zi, z -> if (zi <= Game.zone % World.ZONES.size) { z.n.forEachIndexed { i, m -> Game.book[m.first] = if (zi == Game.zone % World.ZONES.size && i > 3) 0 else 12 + i * 37 * (zi + 1) }; Game.book[z.e.first] = 4 + zi; if (zi < Game.zone % World.ZONES.size) Game.book[z.b.first] = 2 } }; bookDlg() }; "newhero" -> Data.heroById[Game.party[0]]?.let { newHero(it) }; "hud" -> help("hud"); "daily" -> daily(); "node" -> nodeInfo("r2"); "item" -> Game.equip.indexOfFirst { it != null }.let { i -> if (i >= 0) itemInfo(Game.equip[i]!!, i) }; "bagitem" -> Game.bag.maxByOrNull { it.score() }?.let { itemInfo(it, -1) }; "bounty" -> World.startBounty(); else -> Data.heroById[Game.party[0]]?.let { detail(it) } } }, 1500) }
        intent?.getStringExtra("pick")?.let { pv -> ui.postDelayed({ World.debugPick(pv == "2") }, 1500) }
        intent?.getStringExtra("offmul")?.toDoubleOrNull()?.let { OfflineDice.force = it }
        if (intent?.getStringExtra("adbuff") == "1") ui.postDelayed({ OfflineDice.buff(this) }, 1500)
        intent?.getStringExtra("offline")?.toLongOrNull()?.let { m -> ui.postDelayed({ OfflineDice.show(this, Game.gps * m * 60 * .5 + 1234, m, intent.getStringExtra("offroll") == "1") }, 1500) }
        intent?.getStringExtra("cast")?.toFloatOrNull()?.let { World.castEvery = it }
        intent?.getStringExtra("bhp")?.toDoubleOrNull()?.let { World.dbgHp = it }
        intent?.getStringExtra("zone")?.toIntOrNull()?.let { Game.zone = it; Game.step = 1; World.keepArt() }
        intent?.getStringExtra("lv0")?.toIntOrNull()?.let { Game.lv[0] = it }   // 시험용: 공격력 훈련 레벨
        if (intent?.getStringExtra("calm") == "1") World.noSpawn = true   // 시험용: 몬스터 없이 걷기만
        intent?.getStringExtra("star")?.toFloatOrNull()?.let { World.starTest(it) }   // 시험용: n초마다 별똥별 (파티가 올려다봐요)
        intent?.getStringExtra("emo")?.toIntOrNull()?.let { k -> ui.postDelayed({ World.emo(k, 30f) }, 3500) }   // 시험용: 감정 몸짓 30초 (1 올려다보기 2 환호 3 어깨 처짐)
        if (intent?.getStringExtra("big") == "1") Game.bigForce = true   // 시험용: 다음 강화 한 번은 대성공
        intent?.getStringExtra("bl")?.toDoubleOrNull()?.let { Game.bossLost(it / 100) }
        intent?.getStringExtra("gold")?.toDoubleOrNull()?.let { Game.gold = it; World.goldShown = it }   // 시험용
        intent?.getStringExtra("idle")?.toLongOrNull()?.let { h -> val n = System.currentTimeMillis(); Game.appSeen = n - h * 3_600_000L; Game.last = n - h * 3_600_000L; Game.gps = 3.0 }   // 시험용: h 시간 전에 앱을 닫은 것처럼   // 시험용: 보스에게 체력 bl% 남기고 진 기록
        intent?.getStringExtra("step")?.toIntOrNull()?.let { Game.step = it }   // 시험용: 4 정예, 9 보스
        if (intent?.getStringExtra("mates") == "1") { Data.mates.forEach { Game.owned.add(it.id); Game.book[it.id.substring(2)] = 130 } }   // 시험용: 몬스터 동료를 모두 얻은 상태
        intent?.getStringExtra("gh")?.let { Game.owned.add(it); Game.gearHero = it }
        // 시험용: 가진 영웅을 이 목록으로 (영웅 만나기 화면 확인), 주사위 부름 칸 (atk:3,hp:4), 부탁 진행
        intent?.getStringExtra("own")?.let { ov -> Game.owned.removeAll { !Data.isMate(it) }; Game.owned.addAll(ov.split(",")); Game.party.removeAll { !Game.owned.contains(it) }; if (Game.party.isEmpty()) Game.party.add("bolt"); World.keepArt() }
        intent?.getStringExtra("calls")?.let { cv -> cv.split(",").forEach { p -> val kv = p.split(":"); if (kv.size == 2) Meet.call[kv[0]] = kv[1].toInt() } }
        intent?.getStringExtra("mprog")?.let { Meet.check(); Meet.prog = it.toInt() }
        intent?.getStringExtra("mjoin")?.let { ui.postDelayed({ Meet.join(it, "부탁을 들어줬어요!") }, 2500) }
        intent?.getStringExtra("party")?.let { pv -> val ids = pv.split(","); Game.party.clear(); Game.party.addAll(ids); Game.owned.addAll(ids); ids.forEach { Game.promo[it] = 5; if (intent?.getStringExtra("tf") == "1") Game.tf.add(it) else Game.tf.remove(it) }; Game.step = 1; World.heroHp = Game.maxHp(); World.keepArt() }
        intent?.getStringExtra("skin")?.let { sv -> val n = (sv.toIntOrNull() ?: 1).coerceIn(1, 3); for (id in Game.party) { Game.skinOwned.add(id + ":" + n); Game.skinOn[id] = n } }
        intent?.getStringExtra("roll")?.let { rv -> if (rv == "3") { Dice.lock.clear(); Dice.forceKind = "atk" }; if (rv == "4") { Dice.lock.clear(); Dice.forceKind = "star" }; ui.postDelayed({ World.rollNow() }, 2500) }
        intent?.getStringExtra("wx")?.let { World.forceWx = it }
        if (intent?.getStringExtra("fever") == "1") ui.postDelayed({ World.addFever(100.0) }, 2500)
        // 시험용: 캐릭터 전부 차례로 돌려 보기 (Sweep.kt)
        intent?.getStringExtra("sweep")?.let { sv -> intent?.getStringExtra("seg")?.toFloatOrNull()?.let { Sweep.segSec = it }
            Sweep.onTab = { t -> if (intent?.getStringExtra("wp") != "1") ui.post { tab = intArrayOf(0, 4, 1, 3, 2, 5)[t]; paintTabs(); buildList(); scroll.scrollTo(0, 0) } }
            Sweep.onShot = { f -> ui.post { try { val v = window.decorView; val bm = Bitmap.createBitmap(v.width, v.height, Bitmap.Config.ARGB_8888); v.draw(Canvas(bm)); f.outputStream().use { o -> bm.compress(Bitmap.CompressFormat.PNG, 90, o) }; bm.recycle() } catch (e: Throwable) { Sweep.err(e) } } }
            ui.postDelayed({ Sweep.start(getExternalFilesDir("sweep"), sv) }, 2500) }
        if (intent?.getStringExtra("wp") == "1") { if (intent?.getStringExtra("land") == "1") requestedOrientation = android.content.pm.ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE; setContentView(GameView(this, true)); return }
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(0xFF0B0B12.toInt()) }
        val gf = FrameLayout(this)
        gf.addView(GameView(this).also { gameView = it }, FrameLayout.LayoutParams(-1, -1))
        // 설정 톱니 (전투 화면 왼쪽, 피버 표시 아래)
        gf.addView(Button(this).apply { text = "⚙"; textSize = 17f; setTextColor(Color.WHITE); setPadding(0, 0, 0, 0); minWidth = 0; minimumWidth = 0; minHeight = 0; minimumHeight = 0; stateListAnimator = null
            background = pill(0xFF2A313D.toInt()); setOnClickListener { settings() } }, FrameLayout.LayoutParams(dpi(36f), dpi(36f), Gravity.TOP or Gravity.START).apply { leftMargin = dpi(16f); topMargin = dpi(122f) })
        gf.addView(Button(this).apply { text = "?"; textSize = 17f; typeface = Sprites.title; setTextColor(Color.WHITE); setPadding(0, 0, 0, 0); minWidth = 0; minimumWidth = 0; minHeight = 0; minimumHeight = 0; stateListAnimator = null
            background = pill(0xFF2E5578.toInt()); setOnClickListener { help("hud") } }, FrameLayout.LayoutParams(dpi(36f), dpi(36f), Gravity.TOP or Gravity.START).apply { leftMargin = dpi(16f); topMargin = dpi(164f) })
        gf.addView(FrameLayout(this).also { pfBox = it; it.setOnClickListener { profile() } }, FrameLayout.LayoutParams(dpi(84f), dpi(84f), Gravity.TOP or Gravity.START).apply { leftMargin = -dpi(8f); topMargin = dpi(48f) })
        updPf()
        root.addView(gf, LinearLayout.LayoutParams(-1, 0, 60f))
        val pan = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; background = android.graphics.drawable.LayerDrawable(arrayOf(tile(R.drawable.pix_wood), nine(R.drawable.pix_stone))); setPadding(dpi(7f), dpi(2f), dpi(7f), dpi(7f)) }
        root.addView(View(this).apply { background = rule() }, LinearLayout.LayoutParams(-1, dpi(4f)))
        root.addView(pan, LinearLayout.LayoutParams(-1, 0, 40f))
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(4f), dpi(6f), dpi(4f), dpi(6f)); background = tabBarBg() }
        // 탭 아이콘도 전부 주사위 (색 = 그 탭의 성격)
        val tabIcons = (0..5).associateWith { k -> Sprites["u/tab_$k"]?.let { BitmapDrawable(resources, it) } }   // 2026-12-26 밤의 탑: 주사위 대신 가는 선 아이콘
        for ((i, label) in listOf(0 to "강화", 4 to "주사위", 1 to "영웅", 3 to "상점", 2 to "장비", 5 to "패시브")) {
            val t = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER; setPadding(0, dpi(3f), 0, dpi(2f)) }
            t.addView(ImageView(this).apply { setImageDrawable(tabIcons[i]?.constantState?.newDrawable(resources)?.mutate()); scaleType = ImageView.ScaleType.FIT_CENTER }, LinearLayout.LayoutParams(dpi(24f), dpi(24f)))
            val lt = tv(11.5f, Color.WHITE); lt.gravity = Gravity.CENTER; lt.text = label
            t.addView(lt, LinearLayout.LayoutParams(-2, -2))
            t.tag = i
            t.setOnClickListener { if (!Game.tabOpen(i)) { toast(Game.tabWait(Game.tabNeed(i))); return@setOnClickListener }; val ch = tab != i; tab = i; paintTabs(); buildList(); scroll.scrollTo(0, 0); if (ch) Ads.maybeInter(this) }
            val fr = FrameLayout(this); fr.addView(t, FrameLayout.LayoutParams(-1, -1))
            val dot = ImageView(this).apply { setImageDrawable(round(0xFFC0503A.toInt(), 8f, 0xFF1A0C0C.toInt())); visibility = View.GONE }
            fr.addView(dot, FrameLayout.LayoutParams(dpi(9f), dpi(9f), Gravity.TOP or Gravity.END).apply { topMargin = dpi(3f); rightMargin = dpi(4f) })
            tabDots[i] = dot
            tabBtns.add(Pair(t, lt)); bar.addView(fr, LinearLayout.LayoutParams(0, dpi(52f), 1f).apply { rightMargin = dpi(3f) })
        }
        hintLine = tv(12.5f, 0xFFFFE9A0.toInt()).apply { maxLines = 2; ellipsize = null; gravity = Gravity.CENTER; setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()); setPadding(dpi(10f), dpi(4f), dpi(10f), dpi(5f)); background = nine(R.drawable.pix_slot); visibility = View.GONE }
        pan.addView(hintLine, LinearLayout.LayoutParams(-1, -2).apply { setMargins(dpi(10f), dpi(9f), dpi(10f), 0) })   // 안내 줄: 금테 선 안쪽 칸에 (선 위로 글자가 안 튀어나오게)
        pan.addView(bar)
        list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(10f), 0, dpi(10f), dpi(12f)) }
        scroll = ScrollView(this).apply {
            addView(list)
            // 스크롤 막대: 항상 보이게 (금빛 도트 막대)
            isVerticalScrollBarEnabled = true; isScrollbarFadingEnabled = false; scrollBarSize = dpi(5f)
            scrollBarStyle = View.SCROLLBARS_INSIDE_OVERLAY
            if (android.os.Build.VERSION.SDK_INT >= 29) {
                verticalScrollbarThumbDrawable = GradientDrawable().apply { setColor(0xFFC9A85E.toInt()); setStroke(dpi(1f), 0xFF3A2400.toInt()) }
                verticalScrollbarTrackDrawable = GradientDrawable().apply { setColor(0x55000000) }
            }
            setOnScrollChangeListener { _, _, _, _, _ -> updMore() }
        }
        val sf = FrameLayout(this)
        sf.addView(scroll, FrameLayout.LayoutParams(-1, -1))
        // 아래에 더 있으면: 아래쪽 그늘 + 통통 튀는 ▼ "더 보기"
        moreHint = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL or Gravity.BOTTOM
            background = GradientDrawable(GradientDrawable.Orientation.BOTTOM_TOP, intArrayOf(0xEE1A0F08.toInt(), 0x001A0F08))
            isClickable = false
            addView(tv(11f, 0xFFFFE6B0.toInt()).apply { text = "▼ 아래로 더 있어요"; gravity = Gravity.CENTER; setShadowLayer(4f, 0f, 1f, Color.BLACK) }, LinearLayout.LayoutParams(-2, -2).apply { bottomMargin = dpi(3f) })
        }
        sf.addView(moreHint, FrameLayout.LayoutParams(-1, dpi(34f), Gravity.BOTTOM))
        pan.addView(sf, LinearLayout.LayoutParams(-1, 0, 1f))
        // 광고: 앱 화면 맨 아래 배너 (배경화면엔 없음)
        // 광고 끄기 띠 + 배너. 애드몹 안내(광고와 누르는 것 사이엔 누를 수 없는 여백): 띠와 배너 사이 16dp 빈 칸 + 가는 선,
        // 배너 자리는 미리 높이를 잡아 둬서 광고가 늦게 떠도 띠가 배너 쪽으로 밀리지 않아요. 띠는 배너를 가리키지 않아요.
        Ads.banner(this)?.let { ad ->
            val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(0xFF120B07.toInt()) }
            val strip = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(10f), dpi(4f), dpi(8f), dpi(4f)) }
            strip.addView(tv(11.5f, 0xFFCFC6B4.toInt()).apply { text = "보상 광고 1편 = 24시간 배너·전면 광고 없음" }, LinearLayout.LayoutParams(0, -2, 1f))
            strip.addView(tv(11.5f, Color.WHITE).apply { text = "24시간 광고 끄기"; gravity = Gravity.CENTER; background = pill(0xFF2E5578.toInt()); setPadding(dpi(9f), dpi(4f), dpi(9f), dpi(4f)); setShadowLayer(1f, 1f, 1f, 0xFF0A1420.toInt())
                setOnClickListener { adsOffDay() } }, LinearLayout.LayoutParams(-2, -2))
            box.addView(strip, LinearLayout.LayoutParams(-1, -2))
            box.addView(View(this).apply { setBackgroundColor(0xFF120B07.toInt()) }, LinearLayout.LayoutParams(-1, dpi(15f)))
            box.addView(View(this).apply { setBackgroundColor(0xFF3A2C1E.toInt()) }, LinearLayout.LayoutParams(-1, dpi(1f)))
            val adH = try { (ad as com.google.android.gms.ads.AdView).adSize?.getHeightInPixels(this) ?: dpi(50f) } catch (e: Throwable) { dpi(50f) }
            box.addView(FrameLayout(this).apply { addView(ad, FrameLayout.LayoutParams(-2, -2, Gravity.CENTER_HORIZONTAL)) }, LinearLayout.LayoutParams(-1, adH))
            bannerV = box; box.visibility = if (Game.adsOff()) View.GONE else View.VISIBLE; root.addView(box, LinearLayout.LayoutParams(-1, -2)) }
        // Android 15+는 화면 끝까지 그려요: 상태바·내비게이션 바만큼 안쪽으로
        @Suppress("DEPRECATION")
        root.setOnApplyWindowInsetsListener { v, ins -> v.setPadding(ins.systemWindowInsetLeft, ins.systemWindowInsetTop, ins.systemWindowInsetRight, ins.systemWindowInsetBottom); ins }
        // 사면 동전이 버튼에서 촤르르 튀어 금화 숫자로 날아가요 (맨 위 겹침 층)
        val frame = FrameLayout(this); rootF = frame
        frame.addView(root, FrameLayout.LayoutParams(-1, -1))
        burst = Burst(this); frame.addView(burst, FrameLayout.LayoutParams(-1, -1))
        guideView = GuideView(this); frame.addView(guideView, FrameLayout.LayoutParams(-1, -1))
        // 켤 때 2.4초 시작 화면: 그동안 뒤에서 게임이 그림을 불러와요 (시험용 화면에선 splash=1 일 때만)
        try { Sprites.warm(World.warmList()) } catch (e: Throwable) { }
        if (intent?.extras?.isEmpty != false || intent?.getStringExtra("splash") != null) { splashOn = true; frame.addView(Splash(this, false, !Game.introSeen || intent?.getStringExtra("intro") != null), FrameLayout.LayoutParams(-1, -1)) }
        setContentView(frame)
        Ads.init(this)
        intent?.getStringExtra("tab")?.let { tab = it.toIntOrNull() ?: 0 }
        paintTabs(); buildList()
        intent?.getStringExtra("sy")?.toFloatOrNull()?.let { y -> ui.postDelayed({ scroll.scrollTo(0, dpi(y)) }, 1200) }   // 시험용: 메뉴 목록을 y dp 만큼 내린 화면
    }

    private fun btn(t: String, bg: Int, fg: Int, size: Float) = Button(this).apply {
        text = t; isAllCaps = false; setTextColor(fg); textSize = size; typeface = Sprites.font
        background = round(bg, 10f); setPadding(dpi(6f), 0, dpi(6f), 0); minWidth = 0; minimumWidth = 0; minHeight = 0; minimumHeight = 0
        stateListAnimator = null; setLineSpacing(0f, .92f)
    }
    // ---------- 처음 안내: 손가락 + 말풍선, 메뉴 차례로 열기 ----------
    private var hintLine: TextView? = null
    private var guideView: GuideView? = null
    private var trainBtn: View? = null
    private var guideTarget: View? = null
    private var guideScrolled = false   // 안내 1단계: 공격력 훈련 단추가 보이게 목록을 한 번 내려 줘요
    private var guideText = ""
    private fun tabView(i: Int): View? = tabBtns.firstOrNull { it.first.tag == i }?.first
    private var guideMode = 0   // 0 메뉴(위에서 손가락 + 말풍선), 1 목록 단추(옆에서 손가락), 2 전투 화면 한 곳
    private var guideDlg: android.app.Dialog? = null
    private var tapBase = -1
    private var zone1At = 0L
    private var fieldTip = ""   // 전투 화면 위 말풍선 (처음 안내)
    private val GOLD = 0xFFE6CF9A.toInt()
    /** 안내 한 단계 끝: 다음 단계로 + 보상(한 번만) */
    private fun guideDone(bit: Int, next: Int) {
        Game.guide = next
        if (Game.guideRw and (1 shl bit) == 0) {
            Game.guideRw = Game.guideRw or (1 shl bit)
            val r = if (next == 99) Game.GUIDE_END else Game.GUIDE_STEP
            Game.crystals += r
            World.banner(if (next == 99) "안내 끝! 보상 결정 " + r.toInt() else "잘했어요! 보상 결정 " + r.toInt(), GOLD)
        } else if (next == 99) World.banner("이제 혼자서도 잘할 수 있어요!", GOLD)
        Game.save()
    }
    private fun welcome() {
        var skip = false
        guideDlg = pixDialog("다이스 원정대", "시작하기") { b, d ->
            val parts = listOf(
                die("red", 1) to "영웅이 알아서 싸워요",
                die("yellow", 2) to "골드로 훈련해 강해져요",
                die("gold", 0) to "보스를 잡으면 주사위가 굴러요")
            parts.forEachIndexed { i, (ic, t) ->
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
                ic?.let { r.addView(ImageView(this).apply { setImageDrawable(it) }, LinearLayout.LayoutParams(dpi(34f), dpi(34f)).apply { rightMargin = dpi(10f) }) }
                r.addView(dText(t, 16.5f), LinearLayout.LayoutParams(0, -2, 1f))
                b.gap(dCard(r), if (i == 0) 0f else 5f)
            }
            b.gap(dText("손가락만 따라 누르면 보상을 드려요", 13.5f, 0xFFFFE9A0.toInt()).apply { gravity = Gravity.CENTER }, 8f)
            b.gap(dOpt("안내 없이 할게요", 0xFF5A5560.toInt()) { skip = true; d.dismiss() }, 8f)
        }.apply { setOnDismissListener { Game.guide = if (skip) 99 else 1; Game.save() } }
    }
    /** 지금 홈 화면 배경화면이 다이스 원정대인지 (움직이는 배경화면 정보로 알아봐요) */
    private fun wallOn(): Boolean = try { WallpaperManager.getInstance(this).wallpaperInfo?.packageName == packageName } catch (e: Exception) { false }
    private fun wallGuide() {
        guideDlg = pixDialog("홈 화면에서도 싸워요", "나중에 할게요") { b, d ->
            b.gap(dCard(dText("배경화면으로 깔면\n홈 화면에서도 영웅들이 싸워요", 16.5f).apply { gravity = Gravity.CENTER }), 0f)
            b.gap(dOpt("배경화면으로 설정", 0xFF574878.toInt()) { d.dismiss(); setWallpaper() }, 8f)
            b.gap(dText("설정(톱니)에서 언제든 할 수 있어요", 12f, 0xFFAAB0BC.toInt()).apply { gravity = Gravity.CENTER }, 6f)
        }.apply { setOnDismissListener { guideDone(4, 5) } }
    }
    private var lockKey = -1
    private fun guideTick() {
        // 구역을 깨면 메뉴가 하나 열려요
        val open = Game.tabReach()   // 구역을 깨고, 그 메뉴가 열리는 날이 되어야 열려요
        val lk = Game.zone * 10 + Journal.dayNow(); if (lk != lockKey) { lockKey = lk; paintTabs() }   // 잠긴 단추 글씨 ("2구역" → "내일") 새로
        if (open > Game.tabsSeen) {
            Game.tabsSeen = open
            if (!Game.tabFree && !Game.tabAll) World.banner("새 메뉴가 열렸어요 · " + Game.TAB_NAME[Game.TAB_ORDER[open]], GOLD)
            paintTabs(); buildList(); Game.save()
        }
        var target: View? = null; var txt = ""; var hint = ""; var mode = 0; var tip = ""
        val busy = guideDlg?.isShowing == true || splashOn
        if (!Game.tabAll && !busy) {
            /** n번째 메뉴 단계: 열렸으면 손가락으로 가리키고, 들어가면 설명 창 + 다음 단계 */
            fun tabStep(st: Int, t: Int, next: Int, say: String, wait: String, helpKey: String) {
                if (!Game.tabOpen(t)) { hint = "안내 " + st + "/8 · " + Game.tabWait(Game.tabNeed(t)); return }
                if (tab == t) { guideDone(st, next); guideDlg = brief(helpKey); return }
                target = tabView(t); txt = say
            }
            when (Game.guide) {
                0 -> { Game.guide = 1; Game.save() }   // 환영 창 대신 전투 화면 위 말풍선 (누를 것 하나 줄이기)
                // 첫 보스를 잡을 때까지: 골드가 모일 때마다 손가락이 다시 훈련 단추를 가리켜요
                1 -> { val canBuy = Game.gold >= Game.cost(0, Game.lv[0])
                    if (Game.zone >= 1) { if (zone1At == 0L) zone1At = SystemClock.uptimeMillis()
                        if (SystemClock.uptimeMillis() - zone1At > 14000) { guideDone(1, 2); tapBase = World.tapN } }   // 주사위 굴림이 끝난 뒤 다음 안내
                    else if (!canBuy) hint = if (Game.lv.sum() == 0) "안내 1/8 · 영웅이 몬스터를 잡아 골드를 모으는 중이에요" else "안내 1/8 · 보스를 잡으면 주사위가 굴러요! 골드가 모이면 또 강화"
                    else if (tab == 0) { target = trainBtn; mode = 1; hint = "안내 1/8 · 반짝이는 초록 단추를 눌러 공격력을 올려요"
                        tip = if (Game.lv.sum() == 0) "영웅이 알아서 싸워요!\n초록 단추로 강하게 만들어요" else "골드가 모였어요!\n한 번 더 눌러 강해져요"
                        if (!guideScrolled) trainBtn?.let { tb -> guideScrolled = true; var y = 0; var v: View? = tb; while (v != null && v !== list) { y += v.top; v = v.parent as? View }; val to = max(0, y - dpi(70f)); scroll.post { scroll.smoothScrollTo(0, to) } } }
                    else { target = tabView(0); txt = "강화 메뉴로 가요" }
                    if (Game.lv.sum() == 0 && Game.zone == 0 && tip.isEmpty()) tip = "영웅이 알아서 싸워요!\n초록 단추로 강하게 만들어요" }
                2 -> { if (tapBase < 0) tapBase = World.tapN
                    if (World.tapN - tapBase >= 3) { guideDone(2, 3); if (Attend.canClaim() && !Game.tabFree) Attend.show(this) }
                    else { target = gameView; mode = 2; txt = "화면을 누르면 직접 때려요!\n" + (World.tapN - tapBase) + " / 3" } }
                3 -> tabStep(3, 4, 4, "주사위가 열렸어요!\n눌러 보세요", "칸 10개를 채워 보스를 잡으면 [주사위] 메뉴가 열려요", "dice")
                4 -> if (wallOn()) guideDone(4, 5) else wallGuide()   // 이미 우리 배경화면이 깔려 있으면 안 물어봐요
                5 -> tabStep(5, 1, 6, "영웅 메뉴가 열렸어요!\n눌러 보세요", "2구역 보스를 잡으면 [영웅] 메뉴가 열려요", "hero")
                6 -> tabStep(6, 3, 7, "상점이 열렸어요!\n눌러 보세요", "3구역 보스를 잡으면 [상점] 메뉴가 열려요", "shop")
                7 -> tabStep(7, 2, 8, "장비를 입힐 수\n있어요! 눌러 보세요", "4구역 보스를 잡으면 [장비] 메뉴가 열려요", "gear")
                8 -> tabStep(8, 5, 99, "마지막 메뉴예요!\n눌러 보세요", "5구역 보스를 잡으면 [패시브] 메뉴가 열려요", "tree")
                else -> if (Game.dayGate()) hint = "오늘의 원정 끝! 내일 " + (Game.zone + 1) + "구역 보스가 나타나요"
                    else if (!Game.tabFree && Game.tabsSeen < 5) { hint = Game.tabWait(Game.tabsSeen + 1) }
                    else if (!Game.tabFree && !Game.easy && Game.zNext() >= 0) { val u = Game.ZUPS[Game.zNext()]; hint = u.need.toString() + "구역 보스를 잡으면 [" + u.nm + "] 수련이 열려요" }
            }
        }
        guideTarget = target; guideText = txt; guideMode = mode; fieldTip = tip
        hintLine?.let { h -> if (hint.isEmpty()) h.visibility = View.GONE else { h.visibility = View.VISIBLE; if (h.text.toString() != hint) h.text = hint } }
        guideView?.invalidate()
    }
    /** 안내 층: 누를 곳을 가리키는 통통 튀는 손가락 + 말풍선. 손길은 그대로 아래로 지나가요 */
    inner class GuideView(c: Context) : View(c) {
        private val bp = android.graphics.Paint().apply { isFilterBitmap = false }
        private val fill = android.graphics.Paint().apply { isAntiAlias = true }
        private val tp = android.graphics.Paint().apply { isAntiAlias = true; textAlign = android.graphics.Paint.Align.CENTER; typeface = Sprites.font; color = 0xFFE8E2D4.toInt() }
        private val loc = IntArray(2); private val me = IntArray(2); private val r = android.graphics.RectF(); private val vis = android.graphics.Rect(); private val sc = IntArray(2)
        override fun onDraw(c: android.graphics.Canvas) {
            val gv = gameView
            if (fieldTip.isNotEmpty() && gv != null && gv.isShown) {   // 전투 화면 위쪽 가운데 말풍선
                gv.getLocationInWindow(loc); getLocationInWindow(me)
                val lines = fieldTip.split("\n"); tp.textSize = dp(16.5f)
                var w = 0f; for (ln in lines) w = max(w, tp.measureText(ln))
                val bw = w + dp(30f); val bh = lines.size * dp(22f) + dp(16f)
                val bx = (loc[0] - me[0]) + (gv.width - bw) / 2f; val by = (loc[1] - me[1]) + gv.height * .36f
                r.set(bx, by, bx + bw, by + bh)
                fill.color = 0xFF140B05.toInt(); c.drawRoundRect(r, dp(10f), dp(10f), fill)
                r.inset(dp(2.5f), dp(2.5f)); fill.color = 0xFFC9A85E.toInt(); c.drawRoundRect(r, dp(9f), dp(9f), fill)
                r.inset(dp(2.5f), dp(2.5f)); fill.color = 0xFF3A2414.toInt(); c.drawRoundRect(r, dp(7f), dp(7f), fill)
                lines.forEachIndexed { i, ln -> c.drawText(ln, bx + bw / 2, by + dp(25f) + i * dp(22f), tp) }
            }
            val t = guideTarget ?: return
            if (!t.isShown || t.width == 0) return
            t.getLocationInWindow(loc); getLocationInWindow(me)
            // 단추가 목록 밖으로 밀려나 있으면(스크롤) 그 자리를 가리키지 않아요. 광고나 다른 글 위에 손가락이 뜨면 안 돼요 (실제 폰 제보 2026-12-24)
            if (!t.getGlobalVisibleRect(vis) || vis.height() < t.height * .7f || vis.width() < t.width * .7f) {
                if (guideMode == 1) {
                    scroll.getLocationInWindow(sc)
                    val down = loc[1] > sc[1] + scroll.height / 2
                    val cx = sc[0] - me[0] + scroll.width / 2f; val cy = sc[1] - me[1] + scroll.height * .42f
                    val bob = kotlin.math.abs(kotlin.math.sin(android.os.SystemClock.uptimeMillis() / 220.0)).toFloat() * dp(6f) * (if (down) 1 else -1)
                    tp.textSize = dp(15f); val msg = if (down) "▼ 목록을 아래로 내려요" else "▲ 목록을 위로 올려요"; val w = tp.measureText(msg) + dp(26f)
                    fill.style = android.graphics.Paint.Style.FILL; fill.color = 0xE6241710.toInt(); r.set(cx - w / 2, cy - dp(19f) + bob, cx + w / 2, cy + dp(19f) + bob); c.drawRoundRect(r, dp(8f), dp(8f), fill)
                    fill.style = android.graphics.Paint.Style.STROKE; fill.strokeWidth = dp(2f); fill.color = 0xFFE6CF9A.toInt(); c.drawRoundRect(r, dp(8f), dp(8f), fill); fill.style = android.graphics.Paint.Style.FILL
                    c.drawText(msg, cx, cy + dp(5.5f) + bob, tp)
                    postInvalidateOnAnimation()
                }
                return
            }
            val l = (loc[0] - me[0]).toFloat(); val top0 = (loc[1] - me[1]).toFloat()
            val bounce = kotlin.math.abs(kotlin.math.sin(android.os.SystemClock.uptimeMillis() / 220.0)).toFloat() * dp(8f)
            val fw = dp(36f); val fh = fw * 22f / 18f
            val fb = Sprites["u/finger"]
            if (guideMode != 2) {   // 누를 곳에 금빛 테두리 (숨 쉬듯 깜빡)
                fill.style = android.graphics.Paint.Style.STROKE; fill.strokeWidth = dp(3f); fill.color = 0xFFE6CF9A.toInt()
                fill.alpha = 150 + (105 * kotlin.math.abs(kotlin.math.sin(android.os.SystemClock.uptimeMillis() / 300.0))).toInt()
                r.set(l - dp(3f), top0 - dp(3f), l + t.width + dp(3f), top0 + t.height + dp(3f)); c.drawRoundRect(r, dp(8f), dp(8f), fill)
                fill.alpha = 255; fill.style = android.graphics.Paint.Style.FILL
            }
            if (guideMode == 1) {   // 목록 단추: 왼쪽 옆에서 가리켜요 (위쪽 단추·글씨를 안 가려요)
                val py = top0 + t.height / 2f; val tipX = l - dp(5f) - bounce
                if (fb != null) { c.save(); c.rotate(-90f, tipX, py); r.set(tipX - fw / 2, py - fh, tipX + fw / 2, py); c.drawBitmap(fb, null, r, bp); c.restore() }
                postInvalidateOnAnimation(); return
            }
            val cx = if (guideMode == 2) l + t.width * .64f else l + t.width / 2f
            val top = if (guideMode == 2) top0 + t.height * .66f else top0
            val fy = top - fh - bounce
            if (fb != null) { r.set(cx - fw / 2, fy, cx + fw / 2, fy + fh); c.drawBitmap(fb, null, r, bp) }
            // 말풍선
            val lines = guideText.split("\n"); tp.textSize = dp(14.5f)
            var w = 0f; for (ln in lines) w = max(w, tp.measureText(ln))
            val bw = w + dp(22f); val bh = lines.size * dp(19f) + dp(12f)
            val bx = (cx - bw / 2).coerceIn(dp(6f), width - bw - dp(6f)); val by = top - fh - dp(8f) - bh - dp(4f)
            r.set(bx, by, bx + bw, by + bh)
            fill.color = 0xFF140B05.toInt(); c.drawRoundRect(r, dp(9f), dp(9f), fill)
            r.inset(dp(2f), dp(2f)); fill.color = 0xFFC9A85E.toInt(); c.drawRoundRect(r, dp(8f), dp(8f), fill)
            r.inset(dp(2f), dp(2f)); fill.color = 0xFF3A2414.toInt(); c.drawRoundRect(r, dp(6f), dp(6f), fill)
            lines.forEachIndexed { i, ln -> c.drawText(ln, bx + bw / 2, by + dp(22f) + i * dp(19f), tp) }
            postInvalidateOnAnimation()
        }
    }

    private var dotT = 0
    private fun updDots() {
        if (dotT++ % 4 != 0) return
        val g = Tree.goal()
        val d = mapOf(
            0 to (g.cur >= g.need || (0..3).any { !Game.maxed(it) && Game.gold >= Game.cost(it, Game.lv[it]) }),
            5 to Tree.NODES.any { Tree.open(it) && Tree.L(it.k) < it.max && Tree.has(it.c) >= Tree.cost(it) },
            1 to Data.heroes.any { h -> if (!Game.owned.contains(h.id)) false else if (Game.pr(h.id) < 5) Game.crystals >= Game.promoCost(h) else false },
            3 to (System.currentTimeMillis() >= Game.freeRefresh || Attend.canClaim()))
        for ((k, v) in tabDots) v.visibility = if (d[k] == true && k != tab && Game.tabOpen(k)) View.VISIBLE else View.GONE
    }
    private fun paintTabs() {
        tabBtns.forEach { (v, lt) -> val on = v.tag == tab
            // 고른 탭: 금 테두리 카드 + 금빛 아이콘, 나머지: 어두운 칸 + 회색 아이콘 (고른 탭 아이콘이 바탕에 묻히지 않게)
            v.background = if (on) tabOn() else tabOff()
            ((v as? LinearLayout)?.getChildAt(0) as? ImageView)?.setColorFilter(if (on) 0xFFF1E2B8.toInt() else 0xFF6E7598.toInt(), android.graphics.PorterDuff.Mode.SRC_IN)
            val i = v.tag as Int; val open = Game.tabOpen(i)
            lt.text = if (open) Game.TAB_NAME[i] else "🔒" + Game.tabLock(Game.tabNeed(i))
            lt.setTextColor(if (on) 0xFFF1E2B8.toInt() else 0xFF767DA0.toInt()); v.alpha = if (open) 1f else .6f }
    }
    private fun paintMul() { for (b in mulBtns) { val on = b.tag == mul; b.background = if (on) pill(0xFFC9A85E.toInt()) else pill(0xFF2A313D.toInt()); b.setTextColor(if (on) 0xFF2A1800.toInt() else 0xFFCFCBE0.toInt()) } }
    /** 입체 버튼: 아래쪽 진한 턱 + 위가 밝은 그라데이션 */
    private fun lighten(c: Int, k: Float) = Color.rgb(min(255, (Color.red(c) + (255 - Color.red(c)) * k).toInt()), min(255, (Color.green(c) + (255 - Color.green(c)) * k).toInt()), min(255, (Color.blue(c) + (255 - Color.blue(c)) * k).toInt()))
    private fun darken(c: Int, k: Float) = Color.rgb((Color.red(c) * k).toInt(), (Color.green(c) * k).toInt(), (Color.blue(c) * k).toInt())
    /** 도트 입체 버튼: 회색 9칸 그림에 색을 곱해요 (테두리·모서리 깎임·위 밝은 줄·아래 턱) */
    private fun pill(col: Int, r: Float = 0f): android.graphics.drawable.Drawable =
        nine(R.drawable.pix_btn).apply { colorFilter = android.graphics.PorterDuffColorFilter(lighten(col, .12f), android.graphics.PorterDuff.Mode.MULTIPLY) }
    /** 메뉴 도트 아이콘 (tools/menupix.py, assets/a/u/ico_*) */
    private fun uIcon(n: String) = Sprites["u/$n"]?.let { BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }
    private fun die(c: String, eye: Int) = Sprites[if (c == "gold" || c == "xp") "d/$c" else "d/${c}_$eye"]?.let { BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }
    private fun nine(id: Int) = resources.getDrawable(id, null).mutate().apply { isFilterBitmap = false }
    private fun tile(id: Int) = BitmapDrawable(resources, android.graphics.BitmapFactory.decodeResource(resources, id, android.graphics.BitmapFactory.Options().apply { inScaled = false })).apply { setTileModeXY(android.graphics.Shader.TileMode.REPEAT, android.graphics.Shader.TileMode.REPEAT); isFilterBitmap = false }
    /** 금빛 가는 선 (전투 화면과 메뉴판 사이, 창 제목 아래) */
    private fun rule(): android.graphics.drawable.Drawable = android.graphics.drawable.LayerDrawable(arrayOf(ColorDrawable(0xFF07090D.toInt()), ColorDrawable(0xFF7A6436.toInt()), ColorDrawable(0xFFC9A85E.toInt()))).apply { val h = dpi(4f); setLayerInset(1, 0, h / 4, 0, h / 4); setLayerInset(2, 0, h / 4, 0, h / 2) }
    /** 탭 줄 바탕: 어두운 남색 띠 + 위 금빛 실선 + 아래 그늘 (예전 나무 판 대신) */
    private fun tabBarBg(): android.graphics.drawable.Drawable = android.graphics.drawable.LayerDrawable(arrayOf(
        GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(0xFF1C222C.toInt(), 0xFF12161D.toInt())),
        ColorDrawable(0xFF4A3E26.toInt()), ColorDrawable(0xFF06080B.toInt()))).apply { setLayerHeight(1, dpi(1f)); setLayerGravity(1, Gravity.TOP); setLayerHeight(2, dpi(1f)); setLayerGravity(2, Gravity.BOTTOM) }
    // 고른 탭: 등불 빛 + 가는 금줄과 작은 마름모 (Lamp.kt). 나머지 탭은 바탕 그대로 (달빛 회청색 아이콘)
    private fun tabOn(): android.graphics.drawable.Drawable = TabOnD(dp(1f))
    private fun tabOff(): android.graphics.drawable.Drawable = ColorDrawable(0)
    private fun slotBg(edge: Int): android.graphics.drawable.Drawable = if (edge == 0) nine(R.drawable.pix_slot) else android.graphics.drawable.LayerDrawable(arrayOf(nine(R.drawable.pix_slot), GradientDrawable().apply { setColor(0); setStroke(dpi(2f), edge) }))

    private fun crop(name: String, cell: Int, f: Int, row: Int): BitmapDrawable? {
        val bm = Sprites[name] ?: return null
        val c = if (cell == 0) bm else Bitmap.createBitmap(bm, f * cell, row * cell, cell, cell)
        return BitmapDrawable(resources, c).apply { paint.isFilterBitmap = cell == 0 }
    }
    /** 도트 아이템 그림 (assets/a/i, 24칸을 4배로 그린 것) */
    private class CardD(r: android.content.res.Resources, b: Bitmap) : BitmapDrawable(r, b)
    private fun ico(n: String): BitmapDrawable? = Sprites["i/" + n]?.let { CardD(resources, it).apply { paint.isFilterBitmap = true } }
    /** 프로필 프레임 그림 (assets/a/f) 을 초상화 위에 씌워요 */
    /** 원본 프로필 테두리: 그림의 가운데 50%가 초상화 창이에요. 장식이 창 밖으로 퍼져요 */
    inner class FrameView(c: Context, val d: android.graphics.drawable.Drawable?, val fi: Int) : View(c) {
        private val slot = nine(R.drawable.pix_slot)
        private val fp = android.graphics.Paint().apply { isFilterBitmap = true; isAntiAlias = true }
        private val dst = android.graphics.RectF()
        override fun onDraw(c: Canvas) {
            val s = min(width, height).toFloat(); val x0 = (width - s) / 2; val y0 = (height - s) / 2
            val l = (x0 + s * .25f).toInt(); val t = (y0 + s * .25f).toInt(); val r = (x0 + s * .75f).toInt(); val b = (y0 + s * .75f).toInt()
            slot.setBounds(l, t, r, b); slot.draw(c)
            val pad = (s * .03f).toInt()
            d?.let { it.setBounds(l + pad, t + pad, r - pad, b - pad); it.draw(c) }
            Sprites["f/" + fi.coerceIn(0, Game.FRAMES.size - 1)]?.let { dst.set(x0, y0, x0 + s, y0 + s); c.drawBitmap(it, null, dst, fp) }
        }
    }
    private fun framed(d: android.graphics.drawable.Drawable?, fi: Int): View = FrameView(this, d?.constantState?.newDrawable(resources)?.mutate() ?: d, fi)
    /** 도트 판 창: 돌 테두리 + 나무 판 + 금색 제목 + 도트 버튼 (시스템 창 대신) */
    private var bannerV: View? = null
    private var splashOn = false
        set(v) { field = v; World.holdFever = v }   // 시작 화면·이야기가 덮고 있을 땐 모인 피버를 아껴 둬요
    private var backPending = false; private var rootF: FrameLayout? = null
    private val SPLASH_MS = 2400L
    /** 시작 화면: ① 2.4초 불러오는 화면(어두운 바탕, 대표 영웅, 금빛 막대) → ② 제목 화면(뒤에 전투가 비치고 "시작하기").
     *  떠 있는 동안 손길은 막고, 출석·다녀오셨어요 창과 안내는 "시작하기" 뒤에 나와요 */
    /** 앱을 켤 때: ① 불러오는 화면 2.4초 → ② (처음 한 번) 이야기 8장, 건너뛰기 가능 → ③ 제목 화면. storyOnly = 설정의 "이야기 다시 보기" */
    inner class Splash(c: Context, private val storyOnly: Boolean = false, private val story: Boolean = storyOnly) : View(c) {
        private val t0 = SystemClock.uptimeMillis(); private var closeAt = 0L
        private var phase = if (storyOnly) 1 else 0; private var pT = t0; private var si = 0; private var sT = t0
        private val px = android.graphics.Paint().apply { isFilterBitmap = false }
        private val fill = android.graphics.Paint().apply { isAntiAlias = false }   // 도트 그림체: 가장자리 번짐 없이
        private val tp = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { textAlign = android.graphics.Paint.Align.CENTER }
        private val src = android.graphics.Rect(); private val dst = android.graphics.RectF(); private val btnR = android.graphics.RectF(); private val setR = android.graphics.RectF(); private val skipR = android.graphics.RectF()
        private var sky: android.graphics.Shader? = null; private var skyH = 0f
        private val black = android.graphics.PorterDuffColorFilter(0xFF07060C.toInt(), android.graphics.PorterDuff.Mode.SRC_IN)
        // 이야기 (내가 쓴 글): 다이스 원정대가 탑 꼭대기의 황금 주사위를 되찾으러 가는 이야기
        private val LINES = arrayOf("", "아주 먼 옛날, 하늘에서 여섯 별이 떨어져\n하나의 황금 주사위가 되었다.", "사람들은 하늘에 닿는 탑을 쌓고\n그 꼭대기에 주사위를 모셨다.",
            "주사위가 구를 때마다 단비가 내리고\n들판마다 금빛 곡식이 익었다.", "그러나 어느 밤, 탑 아래 그림자가 깨어나\n황금 주사위를 깨뜨렸다.", "조각이 떨어진 곳마다\n몬스터가 눈을 떴다.",
            "몬스터들은 조각을 품고 탑을 올랐고\n탑은 끝없이 자라났다.", "모두 잠든 밤, 마지막 작은 주사위가\n한 영웅 앞에 떨어졌다.", "\u201C주사위를 굴려라. 같은 빛이 모이면\n원정대는 더욱 강해지리라.\u201D",
            "그렇게 다이스 원정대의 여정이 시작되었다.\n이 이야기는 아직 끝나지 않았다.")
        private val SLIDE_MS = 4800L
        private val skipD = nine(R.drawable.pix_card)
        init { isClickable = true }
        /** 시트 한 칸 그리기 (row 1 = 왼쪽 보기, 2 = 오른쪽 보기) */
        private fun cell(c: Canvas, b: android.graphics.Bitmap?, row: Int, cx: Float, bottom: Float, sz: Float, t: Float, al: Int, dark: Boolean = false) {
            if (b == null) return; val cs = b.height / 4; val n = maxOf(1, b.width / cs); val f = (t / 90f).toInt() % n
            src.set(f * cs, row * cs, f * cs + cs, row * cs + cs); dst.set(cx - sz / 2, bottom - sz, cx + sz / 2, bottom); px.alpha = al; px.colorFilter = if (dark) black else null; c.drawBitmap(b, src, dst, px); px.colorFilter = null
        }
        private fun hero(c: Canvas, id: String, cx: Float, bottom: Float, sz: Float, t: Float, al: Int, dark: Boolean = false) = cell(c, Sprites["h/" + id + "_walk"] ?: Sprites["h/bolt_walk"], 2, cx, bottom, sz, t, al, dark)
        private fun die(c: Canvas, key: String, x: Float, y: Float, sz: Float, rot: Float, al: Int) {
            Sprites[key]?.let { b -> px.alpha = al; c.save(); if (key.contains("glow")) c.rotate(rot, x, y)   // 도트 주사위는 안 기울여요 (돌리면 점이 뭉개져요)
               ; dst.set(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2); c.drawBitmap(b, null, dst, px); c.restore() }
        }
        private fun text(c: Canvas, s: String, x: Float, y: Float, size: Float, col: Int, al: Int, tf: android.graphics.Typeface, sh: Int = 0x140B05) {
            tp.typeface = tf; tp.textSize = size; tp.color = (al shl 24) or (col and 0xFFFFFF); tp.setShadowLayer(1f, size * .07f, size * .07f, (al shl 24) or sh); c.drawText(s, x, y, tp)
        }
        private fun nextPage(now: Long) { prevSi = si; turnT = now; si++; sT = now }
        private fun toTitle() { val now = SystemClock.uptimeMillis(); if (story && !Game.introSeen) { Game.introSeen = true; Game.save() }; if (storyOnly || story) closeAt = now else { phase = 2; pT = now } }   // 처음 켤 때는 이야기 다음 바로 게임으로 (제목 화면은 두 번째부터)
        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (e.actionMasked != MotionEvent.ACTION_UP || closeAt != 0L) return true
            val now = SystemClock.uptimeMillis()
            when (phase) {
                1 -> if (skipR.contains(e.x, e.y) || si >= LINES.size - 1) toTitle() else if (now - sT > 350) nextPage(now)
                2 -> if (now - pT > 300) { if (btnR.contains(e.x, e.y)) { closeAt = now; Game.vib(15) } else if (setR.contains(e.x, e.y)) settings() }
            }
            return true
        }
        override fun onDraw(c: Canvas) {
            val now = SystemClock.uptimeMillis(); val t = (now - t0).toFloat()
            val w = width.toFloat(); val h = height.toFloat()
            if (closeAt > 0 && now - closeAt > 350) { splashOn = false; (parent as? android.view.ViewGroup)?.let { p -> post { p.removeView(this); if (backPending) { backPending = false; welcomeBack() } } }; return }
            val out = if (closeAt > 0) 1 - (now - closeAt) / 350f else 1f          // 닫힐 때 스르륵
            if (phase == 0 && now - t0 > SPLASH_MS + 250) { if (story) { phase = 1; sT = now } else phase = 2; pT = now }
            if (phase == 1 && now - sT > dur(si)) { if (si >= LINES.size - 1) toTitle() else nextPage(now) }
            fill.color = ((out * 255).toInt() shl 24) or 0x0B0B12; c.drawRect(0f, 0f, w, h, fill)
            val party = Game.party.ifEmpty { listOf("bolt") }
            when (phase) {
                0 -> {   // ① 불러오는 화면
                    val k = (t / SPLASH_MS).coerceIn(0f, 1f); val al = 255; val cy = h * .42f
                    sky(c, w, cy + dp(6f), (out * 255).toInt(), intArrayOf(0x0B0B18, 0x1B1436, 0x3A2044), floatArrayOf(0f, .6f, 1f)); stars(c, w, cy * .8f, t, (out * 255).toInt(), 30)   // 도트 밤하늘 + 땅
                    rect(c, 0f, cy, w, cy + dp(4f), 0x3A2A3E, (out * 255).toInt())
                    hero(c, party[0], w / 2, cy, dp(132f), t, al)
                    text(c, "다이스 원정대", w / 2, cy + dp(48f), dp(36f), 0xFFD76A, al, Sprites.title)
                    text(c, if (k < 1f) "원정 준비 중" + ".".repeat(1 + (t / 350f).toInt() % 3) else "준비 끝!", w / 2, cy + dp(80f), dp(15.5f), 0xD8D2EC, al, Sprites.font)
                    val bw = dp(216f); val bx = w / 2 - bw / 2; val by = cy + dp(98f); val cw = bw / 12   // 금빛 칸 12개가 차례로 켜져요
                    for (i in 0 until 12) { fill.color = (al shl 24) or (if (i < (k * 12 + .001f).toInt()) 0xFFCF4A else 0x2A2438); c.drawRect(bx + i * cw + dp(1.5f), by, bx + (i + 1) * cw - dp(1.5f), by + dp(13f), fill) }
                }
                1 -> slide(c, w, h, (now - sT).toFloat(), out)
                else -> title(c, w, h, t, ((now - pT) / 400f).coerceIn(0f, 1f), out, party)
            }
            postInvalidateOnAnimation()
        }
        private fun snap(v: Float) = (v / dp(3f)).toInt() * dp(3f)    // 도트 칸에 맞추기
        private fun rect(c: Canvas, l: Float, t: Float, r: Float, b: Float, col: Int, al: Int) { fill.color = (al shl 24) or (col and 0xFFFFFF); c.drawRect(snap(l), snap(t), snap(r), snap(b), fill) }
        /** 하늘: 매끈한 그라데이션 대신 전투 배경처럼 계단 띠 (도트 그림체) */
        private fun sky(c: Canvas, w: Float, bot: Float, al: Int, k: IntArray, stops: FloatArray = floatArrayOf(0f, .55f, 1f)) {
            val n = 14; val bh = bot / n
            for (i in 0 until n) { val t = (i + .5f) / n; var j = 0; while (j < k.size - 2 && t > stops[j + 1]) j++
                val f = ((t - stops[j]) / (stops[j + 1] - stops[j])).coerceIn(0f, 1f); val a = k[j]; val b = k[j + 1]
                val col = Color.rgb((Color.red(a) + (Color.red(b) - Color.red(a)) * f).toInt(), (Color.green(a) + (Color.green(b) - Color.green(a)) * f).toInt(), (Color.blue(a) + (Color.blue(b) - Color.blue(a)) * f).toInt())
                fill.color = (al shl 24) or (col and 0xFFFFFF); c.drawRect(0f, snap(i * bh), w, if (i == n - 1) bot else snap((i + 1) * bh), fill) }
        }
        private fun stars(c: Canvas, w: Float, h: Float, lt: Float, al: Int, n: Int = 40) {
            val u = dp(2f)
            for (i in 0 until n) { val sx = ((i * 7919 + 13) % 1000) / 1000f * w; val sy = ((i * 104729 + 71) % 1000) / 1000f * h; val tw = .35f + .65f * kotlin.math.abs(kotlin.math.sin(lt / 600f + i * 1.7f))
                fill.color = ((al * tw).toInt() shl 24) or (if (i % 7 == 0) 0xFFD76A else 0xE8E2FF); val z = if (i % 5 == 0) u * 1.5f else u; c.drawRect(sx, sy, sx + z, sy + z, fill) }
        }
        // ================= 처음 이야기: "다이스 원정대 전설" 신화책 (2027-01-01) =================
        //   가죽 바탕 위에 양피지 한 쪽. 위에는 금테 속 도트 그림(assets/a/story/pN, tools/mythpix.py), 아래에는 신화 말투 글.
        //   그림판 1칸 = 영웅·몬스터 그림 1칸 (u px). 움직이는 것은 모두 같은 칸 크기로 여기서 그려요.
        private val PG_W = 270f; private val PL_W = 240f; private val PL_H = 270f
        private var u = 4f; private var bx0 = 0f; private var plX = 0f; private var plY = 0f; private var pgT = 0f; private var pgB = 0f
        private var prevSi = -1; private var turnT = 0L
        private fun dur(i: Int) = if (i == 0) 3200L else SLIDE_MS
        private fun q(v: Float) = Math.round(v / u) * u                         // 그림 칸에 맞추기
        private fun X(x: Float) = plX + q(x * u); private fun Y(y: Float) = plY + q(y * u)
        private fun box(c: Canvas, x0: Float, y0: Float, x1: Float, y1: Float, col: Int, al: Int) { fill.color = (al.coerceIn(0, 255) shl 24) or (col and 0xFFFFFF); c.drawRect(x0, y0, x1, y1, fill) }
        /** 그림판 좌표(칸)로 점 하나 (s칸 크기) */
        private fun dot(c: Canvas, x: Float, y: Float, s: Float, col: Int, al: Int) { val l = X(x); val t = Y(y); box(c, l, t, l + s * u, t + s * u, col, al) }
        /** 그림판 좌표로 시트 한 칸: 칸 1개 = u px (전투 화면과 같은 굵기) */
        private fun spr(c: Canvas, b: android.graphics.Bitmap?, row: Int, cx: Float, bottom: Float, t: Float, al: Int, dark: Boolean = false, k: Float = 1f, fps: Float = 90f) {
            if (b == null) return; val cs = b.height / 4; val n = maxOf(1, b.width / cs); val f = (t / fps).toInt() % n; val sz = cs * u * k
            src.set(f * cs, row * cs, f * cs + cs, row * cs + cs); val l = q(plX + cx * u - sz / 2); val bt = q(plY + bottom * u); dst.set(l, bt - sz, l + sz, bt)
            px.alpha = al.coerceIn(0, 255); px.colorFilter = if (dark) black else null; c.drawBitmap(b, src, dst, px); px.colorFilter = null
        }
        /** 그림판 좌표로 그림 한 장 (칸 크기 그대로): 가운데 x, 가운데 y */
        private fun img(c: Canvas, key: String, cx: Float, cy: Float, al: Int, k: Float = 1f) {
            val b = Sprites[key] ?: return; val sc = if (key.startsWith("d/")) .25f else 1f   // 주사위 그림은 1칸 = 4px 로 그려져 있어요
            val ww = b.width * sc * u * k; val hh = b.height * sc * u * k; val l = q(plX + cx * u - ww / 2); val t = q(plY + cy * u - hh / 2)
            dst.set(l, t, l + ww, t + hh); px.alpha = al.coerceIn(0, 255); c.drawBitmap(b, null, dst, px)
        }
        /** 빛: 도트 계단 원 4겹 (그림판 좌표, 반지름 r칸) */
        private fun halo(c: Canvas, x: Float, y: Float, r: Float, col: Int, al: Int) {
            for (l in 0 until 4) { val rr = r * (1f - l * .22f); val a = (al * (.15f + l * .07f)).toInt().coerceIn(0, 255); var dy = -rr
                while (dy < rr) { val hw = kotlin.math.sqrt(maxOf(0f, rr * rr - (dy + .5f) * (dy + .5f))); if (hw > .5f) box(c, X(x - hw), Y(y + dy), X(x + hw), Y(y + dy) + u, col, a); dy += 1f } }
        }
        /** 빛나는 조각: 도트 마름모 */
        private fun gem(c: Canvas, x: Float, y: Float, s: Int, al: Int) {
            for (j in -s..s) { val hw = s - kotlin.math.abs(j); box(c, X(x - hw), Y(y + j), X(x + hw + 1), Y(y + j) + u, if (j < 0) 0xFFE890 else 0xE0A838, al) }
            box(c, X(x), Y(y - s), X(x + 1), Y(y - s + 1), 0xFFFCE8, al)
        }
        private val CH = arrayOf("", "첫째 장 · 여섯 별", "둘째 장 · 하늘에 닿는 탑", "셋째 장 · 금빛 들판", "넷째 장 · 깨어난 그림자", "다섯째 장 · 흩어진 조각",
            "여섯째 장 · 끝없는 탑", "일곱째 장 · 마지막 주사위", "여덟째 장 · 탑의 비문", "아홉째 장 · 원정의 시작")
        private fun fitText(c: Canvas, s: String, x: Float, y: Float, size: Float, maxW: Float, col: Int, al: Int, tf: android.graphics.Typeface) {
            tp.typeface = tf; tp.textSize = size; val mw = tp.measureText(s); if (mw > maxW) tp.textSize = size * maxW / mw
            tp.clearShadowLayer(); tp.color = (al.coerceIn(0, 255) shl 24) or (col and 0xFFFFFF); c.drawText(s, x, y, tp)
        }
        private fun slide(c: Canvas, w: Float, h: Float, lt: Float, out: Float) {
            val oa = (out * 255).toInt()
            u = minOf(w / PG_W, (h - dp(40f)) / 500f); bx0 = (w - PG_W * u) / 2
            pgT = dp(30f); pgB = h - dp(16f)
            plX = bx0 + 15 * u; plY = pgT + 30 * u
            px.alpha = 255   // 앞 그림에서 남은 흐림을 지워요 (안 지우면 양피지가 비쳐 어두워져요)
            // 가죽 바탕 (화면 전체)
            Sprites["story/leather"]?.let { b -> var y = 0f; val bh = b.height * u; while (y < h) { dst.set(bx0 - PG_W * u, y, bx0, y + bh); c.drawBitmap(b, null, dst, px); dst.set(bx0, y, bx0 + PG_W * u, y + bh); c.drawBitmap(b, null, dst, px); dst.set(bx0 + PG_W * u, y, bx0 + 2 * PG_W * u, y + bh); c.drawBitmap(b, null, dst, px); y += bh } }
            if (si == 0) { cover(c, w, h, lt, oa); return }
            page(c, si, lt, oa)
            // 책장 넘기기: 앞 장이 왼쪽 책등 쪽으로 접히며 넘어가요
            val tk = ((SystemClock.uptimeMillis() - turnT) / 520f)
            if (prevSi >= 0 && tk < 1f) { val e = tk * tk; c.save(); c.scale(1f - e, 1f, bx0 + 4 * u, 0f)
                if (prevSi == 0) cover(c, w, h, dur(0).toFloat(), oa) else page(c, prevSi, SLIDE_MS.toFloat(), oa)
                box(c, bx0, 0f, bx0 + PG_W * u, h, 0x000000, (e * 170).toInt()); c.restore()
                box(c, bx0 + 4 * u + (PG_W - 8) * u * (1 - e), pgT, bx0 + 4 * u + (PG_W - 8) * u * (1 - e) + 3 * u, pgB, 0x1A0E08, ((1 - e) * 120).toInt()) }
            // 건너뛰기 (오른쪽 위, 가죽 위)
            val sw = dp(104f); skipR.set(w - sw - dp(14f), pgT + dp(6f), w - dp(14f), pgT + dp(44f))
            skipD.setBounds(skipR.left.toInt(), skipR.top.toInt(), skipR.right.toInt(), skipR.bottom.toInt()); skipD.alpha = oa; skipD.draw(c)
            text(c, "건너뛰기 ▶", skipR.centerX(), skipR.centerY() + dp(5f), dp(14f), 0xE8E2FF, oa, Sprites.font)
        }
        /** 표지: 가죽 위 금테, 가운데 황금 별 주사위, 제목 */
        private fun cover(c: Canvas, w: Float, h: Float, lt: Float, oa: Int) {
            val al = (oa * (lt / 500f).coerceIn(0f, 1f)).toInt(); val l = bx0 + 10 * u; val r = bx0 + (PG_W - 10) * u; val t = pgT + 10 * u; val b = pgB - 10 * u
            for ((i, col) in intArrayOf(0x140A06, 0x8A6420, 0xF0C44A, 0x8A6420, 0x140A06).withIndex()) { val o = i * u; fill.style = android.graphics.Paint.Style.STROKE; fill.strokeWidth = u; fill.color = (al shl 24) or col; c.drawRect(l + o + u / 2, t + o + u / 2, r - o - u / 2, b - o - u / 2, fill) }
            fill.style = android.graphics.Paint.Style.FILL
            for ((cx, cy) in listOf(l to t, r to t, l to b, r to b)) { box(c, cx - 4 * u, cy - 4 * u, cx + 4 * u, cy + 4 * u, 0x140A06, al); box(c, cx - 3 * u, cy - 3 * u, cx + 3 * u, cy + 3 * u, 0xF0C44A, al); box(c, cx - u, cy - u, cx + u, cy + u, 0x8A6420, al) }
            val cy = (t + b) / 2 - 20 * u; val ox = plX; val oy = plY; plX = w / 2 - 120 * u; plY = cy - 100 * u
            val bob = kotlin.math.sin(lt / 500f) * 2f
            halo(c, 120f, 100f + bob, 40f, 0xFFD76A, al / 2); img(c, "d/gold", 120f, 100f + bob, al)
            for (i in 0 until 10) { val a = lt / 900f + i * .628f; val rr = 30f + (i % 3) * 4f; dot(c, 120f + kotlin.math.cos(a) * rr, 100f + kotlin.math.sin(a) * rr * .8f, 1f, if (i % 2 == 0) 0xFFE890 else 0xFFF6D8, (al * (.5f + .5f * kotlin.math.sin(lt / 300f + i))).toInt()) }
            plX = ox; plY = oy
            fitText(c, "다이스 원정대", w / 2, cy + 50 * u, 24 * u, (PG_W - 50) * u, 0xF0C44A, al, Sprites.title)
            fitText(c, "전  설", w / 2, cy + 72 * u, 13 * u, (PG_W - 50) * u, 0xD8B070, al, Sprites.title)
            box(c, w / 2 - 50 * u, cy + 80 * u, w / 2 + 50 * u, cy + 81 * u, 0x8A6420, al)
            fitText(c, "탑과 황금 주사위 이야기", w / 2, cy + 95 * u, 8 * u, (PG_W - 60) * u, 0xC8A878, al, Sprites.font)
        }
        /** 한 쪽: 양피지, 장 제목, 금테 그림, 글 */
        private fun page(c: Canvas, i: Int, lt: Float, oa: Int) {
            val l = bx0 + 4 * u; val r = bx0 + (PG_W - 4) * u
            px.alpha = oa; Sprites["story/page"]?.let { b -> val bh = pgB - pgT; val cut = minOf(b.height, (bh / u).toInt()); val top = cut - 30
                src.set(0, 0, b.width, top); dst.set(l, pgT, r, pgT + top * u); c.drawBitmap(b, src, dst, px)
                src.set(0, b.height - 30, b.width, b.height); dst.set(l, pgB - 30 * u, r, pgB); c.drawBitmap(b, src, dst, px)
                if (pgT + top * u < pgB - 30 * u) { src.set(0, top - 60, b.width, top); dst.set(l, pgT + top * u, r, pgB - 30 * u); c.drawBitmap(b, src, dst, px) } }
            val cx = (l + r) / 2
            // 장 제목: 붉은 먹
            fitText(c, CH[i], cx, pgT + 20 * u, 9 * u, (PG_W - 40) * u, 0x7A2A16, oa, Sprites.title)
            // 그림 + 금테
            val pr = plX + PL_W * u; val pbm = plY + PL_H * u
            for ((k, col) in intArrayOf(0x2A1608, 0xC8962E, 0xF0C44A, 0x2A1608).withIndex()) { val o = (4 - k) * u; box(c, plX - o, plY - o, pr + o, pbm + o, col, oa) }
            c.save(); c.clipRect(plX, plY, pr, pbm)
            scene(c, i, lt, oa)
            c.restore()
            for ((x, y) in listOf(plX to plY, pr to plY, plX to pbm, pr to pbm)) { box(c, x - 6 * u, y - 6 * u, x + 6 * u, y + 6 * u, 0x2A1608, oa); box(c, x - 5 * u, y - 5 * u, x + 5 * u, y + 5 * u, 0xF0C44A, oa); box(c, x - 2 * u, y - 2 * u, x + 2 * u, y + 2 * u, 0xA8701E, oa) }
            // 글: 한 글자씩 먹으로 써져요
            val full = LINES[i]; val shown = full.take(((lt - 300f) / 45f).toInt().coerceIn(0, full.length)); val ls = shown.split("\n"); val last = i == LINES.size - 1
            val n = LINES.size - 1; val by = pgB - 26 * u
            val ty = pbm + maxOf(30 * u, (by - pbm - 56 * u) / 2 + 14 * u)      // 그림과 쪽 표시 사이 가운데에 글
            for ((j, s) in ls.withIndex()) fitText(c, s, cx, ty + j * 21 * u, 13f * u, (PG_W - 30) * u, if (last && j == 1) 0x7A2A16 else 0x2E1C0E, oa, Sprites.title)
            // 장식 줄: 가운데 작은 금빛 마름모
            val dy = ty + 36 * u; box(c, cx - 46 * u, dy, cx - 7 * u, dy + u, 0x8A6438, oa); box(c, cx + 7 * u, dy, cx + 46 * u, dy + u, 0x8A6438, oa)
            for (j in -3..3) { val hw = 3 - kotlin.math.abs(j); box(c, cx - hw * u - u / 2, dy + j * u, cx + hw * u + u / 2, dy + (j + 1) * u, if (j < 0) 0xE0A838 else 0xA8701E, oa) }
            for (k in 1..n) { val x = cx + (k - (n + 1) / 2f) * 8 * u; box(c, x - 2 * u, by, x + 2 * u, by + 4 * u, if (k == i) 0xA8501E else if (k < i) 0x8A6438 else 0xC8B088, oa) }
            fitText(c, "화면을 누르면 다음 장으로", cx, by + 16 * u, 7.5f * u, (PG_W - 40) * u, 0x6A5034, (oa * (.55f + .45f * kotlin.math.abs(kotlin.math.sin(lt / 500f)))).toInt(), Sprites.font)
        }
        /** 장면마다 그림판 + 움직이는 것 */
        private fun scene(c: Canvas, i: Int, lt: Float, al: Int) {
            val k = lt / SLIDE_MS
            val key = "story/p$i"; val b = Sprites[key]
            if (b != null) { val off = if (i == 6) { val e = (lt / (SLIDE_MS * .85f)).coerceIn(0f, 1f); (b.height - PL_H) * (1 - e * e * (3 - 2 * e)) } else 0f   // 6장: 아래에서 위로 올려다봐요
                val sy = q(plY - off * u); dst.set(plX, sy, plX + b.width * u, sy + b.height * u); px.alpha = al; c.drawBitmap(b, null, dst, px) }
            val lead = Game.party.firstOrNull { !it.startsWith("m_") } ?: "bolt"
            when (i) {
                1 -> {   // 여섯 별이 꼬리를 끌며 한곳으로 모여 황금 주사위가 돼요
                    val gx = 120f; val gy = 110f; val m = 2400f
                    for (s in 0 until 6) { val a = s * 1.047f + .5f; val sx = gx + kotlin.math.cos(a) * 150f; val sy = gy + kotlin.math.sin(a) * 120f - 40f; val p = ((lt - s * 120f) / (m - s * 120f)).coerceIn(0f, 1f); val e = p * p
                        if (p < 1f) for (tl in 0 until 7) { val pp = maxOf(0f, e - tl * .035f); val x = sx + (gx - sx) * pp; val y = sy + (gy - sy) * pp; dot(c, x, y, if (tl == 0) 2f else 1f, if (tl == 0) 0xFFF6D8 else 0xFFD76A, (al * (1f - tl / 7f)).toInt()) } }
                    if (lt > m) { val p = ((lt - m) / 500f).coerceIn(0f, 1f); val bob = kotlin.math.sin(lt / 450f) * 2f
                        if (p < 1f && Game.optFlash) box(c, plX, plY, plX + PL_W * u, plY + PL_H * u, 0xFFF3C0, ((1 - p) * al * .7f).toInt())
                        halo(c, gx, gy + bob, 44f * p, 0xFFD76A, al * 2 / 3); img(c, "d/gold", gx, gy + bob, (al * p).toInt()) }
                }
                2 -> {   // 탑 꼭대기에서 작은 황금 주사위가 빛나요, 탑 창문이 깜박
                    val bob = kotlin.math.sin(lt / 420f) * 1.5f; halo(c, 120f, 24f + bob, 26f, 0xFFD76A, al * 2 / 3); img(c, "story/die_s", 120f, 24f + bob, al)
                    for (s in 0 until 8) { val a = lt / 1400f + s * .785f; dot(c, 120f + kotlin.math.cos(a) * 16f, 24f + kotlin.math.sin(a) * 9f, 1f, 0xFFE890, (al * (.4f + .6f * kotlin.math.abs(kotlin.math.sin(lt / 250f + s)))).toInt()) }
                }
                3 -> {   // 먼 탑의 주사위에서 금빛 가루가 마을로 내려요
                    halo(c, 196f, 98f, 16f, 0xFFD76A, al / 2); img(c, "story/die_s", 196f, 98f + kotlin.math.sin(lt / 420f), al, .7f)
                    for (s in 0 until 30) { val sx = ((s * 337) % 240).toFloat(); val sy = ((lt / (30f + s % 5 * 6) + s * 23) % 230f); dot(c, sx + kotlin.math.sin(lt / 500f + s) * 3f, sy, 1f, if (s % 3 == 0) 0xFFF6D8 else 0xFFD76A, (al * (.35f + .65f * kotlin.math.abs(kotlin.math.sin(lt / 220f + s)))).toInt()) }
                }
                4 -> {   // 탑 아래에서 그림자가 솟아오르고, 주사위가 떨다가 깨져 조각이 흩어져요
                    val rise = (lt / 2000f).coerceIn(0f, 1f); spr(c, Sprites["m/dark_emperor_walk"], 1, 58f, 280f - rise * 60f, lt, (al * .8f * rise).toInt(), true, 1.6f, 140f)
                    val br = 2100f; val dyy = 24f
                    if (lt < br) { val sh = if (lt > 900) (lt - 900) / 1200f * 3f * kotlin.math.sin(lt / 16f) else 0f; halo(c, 120f, dyy, 24f, 0xFFD76A, al / 2); img(c, "story/die_s", 120f + sh, dyy, al) }
                    else { val e = ((lt - br) / 1800f).coerceIn(0f, 1f); val ee = 1 - (1 - e) * (1 - e); halo(c, 120f, dyy, 34f * (1 - e * .5f), 0xC02A3A, al / 2)
                        for (s in 0 until 12) { val a = s * .52f + .2f; val rr = ee * (60f + (s % 4) * 20f); gem(c, 120f + kotlin.math.cos(a) * rr, dyy + kotlin.math.sin(a) * rr * .7f + ee * ee * 90f, 2 - s % 2, (al * (1 - e * .2f)).toInt()) }
                        val fl = (1 - (lt - br) / 300f).coerceIn(0f, 1f); if (fl > 0 && Game.optFlash) box(c, plX, plY, plX + PL_W * u, plY + PL_H * u, 0xFFF3C0, (fl * al * .8f).toInt()) }
                }
                5 -> {   // 조각이 박힌 땅에서 몬스터들이 깨어나 걸어와요
                    for ((s, p) in listOf(30f to 234f, 96f to 246f, 170f to 238f, 214f to 252f).withIndex()) halo(c, p.first, p.second, 10f, 0xFFCF4A, (al * (.3f + .3f * kotlin.math.sin(lt / 260f + s))).toInt())
                    val ms = arrayOf("goblin", "skeleton", "slime", "wolf", "ghoul")
                    for ((s, m) in ms.withIndex()) { val wake = ((lt - s * 250f) / 500f).coerceIn(0f, 1f); spr(c, Sprites["m/" + m + "_walk"], 1, 250f - k * 110f - s * 38f + 30f, 250f + (s % 2) * 8f, lt + s * 140, (al * wake).toInt()) }
                }
                6 -> {   // 조각을 품은 그림자들이 탑을 빙빙 돌며 올라가요
                    val b6 = Sprites["story/p6"]; val off = if (b6 != null) { val e = (lt / (SLIDE_MS * .85f)).coerceIn(0f, 1f); (b6.height - PL_H) * (1 - e * e * (3 - 2 * e)) } else 0f
                    for (s in 0 until 10) { val y = ((540f - (lt / 18f + s * 56f) % 560f)) - off; val x = 120f + kotlin.math.sin(lt / 700f + s * 1.3f) * 24f
                        dot(c, x - 1, y - 2, 3f, 0x0A0408, al); gem(c, x, y - 5, 1, (al * .9f).toInt()) }
                }
                7 -> {   // 빛줄기를 타고 작은 주사위가 내려와 한 영웅을 골라요. 동료는 아직 그림자
                    val gy = 234f; val fall = (lt / 1600f).coerceIn(0f, 1f); val dyy = 10f + (gy - 82f - 10f) * (1 - (1 - fall) * (1 - fall))   // 영웅 머리 위에 멈춰요
                    var yy = 0f; while (yy < gy) { val a = (al * .28f * (yy / gy)).toInt(); box(c, X(104f), Y(yy), X(136f), Y(yy + 6f), 0xFFE08A, a); yy += 6f }
                    val seen = ((lt - 1600f) / 500f).coerceIn(0f, 1f)
                    spr(c, Sprites["h/" + lead + "_walk"] ?: Sprites["h/bolt_walk"], 2, 120f, gy + 3f, lt, (al * (.2f + .8f * seen)).toInt(), seen < .5f, 1.4f)
                    halo(c, 120f, dyy, 20f, 0xFFD76A, al * 2 / 3); img(c, "story/die_s", 120f, dyy, al)
                    if (lt > 2400) { val sa = (al * ((lt - 2400f) / 600f).coerceIn(0f, 1f)).toInt(); val ids = arrayOf("rumi", "aria")
                        for (s in 0..1) { val x = if (s == 0) 48f else 192f; spr(c, Sprites["h/" + ids[s] + "_walk"], 2, x, gy + 3f, lt + s * 130, sa, true, 1.1f); fitText(c, "?", X(x), Y(gy - 66f), 18 * u, 40 * u, 0xA8A0C8, sa, Sprites.title) } }
                }
                8 -> {   // 주사위 셋이 굴러 같은 빛(황금 셋)이 돼요
                    val cs = arrayOf("red", "blue", "green")
                    for (s in 0..2) { val x = 120f + (s - 1) * 62f; val stop = 900f + s * 450f; val cy = 120f
                        if (lt < stop) img(c, "d/" + cs[((lt / 70f).toInt() + s) % 3] + "_" + (1 + ((lt / 70f).toInt() + s * 2) % 6), x, cy + kotlin.math.sin(lt / 60f + s) * 4f, al)
                        else { val p = ((lt - stop) / 220f).coerceIn(0f, 1f); halo(c, x, cy, 36f * p, 0xFFD76A, (al * .8f).toInt()); img(c, "d/gold", x, cy, al, 1.3f - .3f * p) } }
                    if (lt > 2600) { val a = (al * ((lt - 2600f) / 300f).coerceIn(0f, 1f)).toInt(); for (s in 0 until 16) { val an = s * .39f + lt / 1500f; dot(c, 120f + kotlin.math.cos(an) * 100f, 120f + kotlin.math.sin(an) * 60f, 1f, 0xFFE890, a) } }
                }
                else -> {   // 노을 진 들판, 원정대가 멀리 빛나는 탑을 향해 걸어가요
                    halo(c, 186f, 104f, 16f, 0xFFD76A, al * 2 / 3)
                    val party = Game.party.ifEmpty { listOf("bolt") }; val gy = 232f
                    for ((s, id) in party.withIndex()) { val x = 30f + k * 50f + (party.size - 1 - s) * 26f
                        if (id.startsWith("m_")) spr(c, Sprites["m/" + id.removePrefix("m_") + "_walk"], 2, x, gy + 3f, lt + s * 130, al) else spr(c, Sprites["h/" + id + "_walk"], 2, x, gy + 3f, lt + s * 130, al) }
                }
            }
        }
        /** ③ 제목 화면 */
        private fun title(c: Canvas, w: Float, h: Float, t: Float, ti: Float, out: Float, party: List<String>) {
            val al = (ti * out * 255).toInt(); val drop = (1 - ti) * dp(-30f)
            // 제목 화면만의 밤하늘: 게임 화면이 비치면 글씨가 겹쳐 지저분해서 완전히 가려요
            sky(c, w, h * .66f, al, intArrayOf(0x0B0B18, 0x1B1436, 0x4A2338, 0x8A3A2A), floatArrayOf(0f, .45f, .85f, 1f))   // 계단 띠 밤하늘
            val u = dp(2f)
            for (i in 0 until 46) { val sx = ((i * 7919 + 13) % 1000) / 1000f * w; val sy = ((i * 104729 + 71) % 1000) / 1000f * h * .5f; val tw = .45f + .55f * kotlin.math.abs(kotlin.math.sin(t / 700f + i * 1.7f)); val z = if (i % 5 == 0) u * 1.5f else u
                fill.color = ((al * tw).toInt() shl 24) or (if (i % 7 == 0) 0xFFD76A else 0xE8E2FF); c.drawRect(sx, sy, sx + z, sy + z, fill) }
            val gy = h * .66f - dp(7f)   // 땅: 영웅들이 딛고 걷는 자리
            fill.color = (al shl 24) or 0x120E1A; c.drawRect(0f, gy, w, h, fill)
            fill.color = (al shl 24) or 0x3A2A3E; c.drawRect(0f, gy, w, gy + dp(4f), fill)
            fill.color = (al shl 24) or 0x241A2C; c.drawRect(0f, gy + dp(4f), w, gy + dp(8f), fill)
            for (i in 0 until 14) { val gx = (((i * 151) % 1000) / 1000f * w + w - (t / 22f) % w) % w; fill.color = (al shl 24) or 0x4A3850; c.drawRect(gx, gy + dp(12f) + (i % 4) * dp(9f), gx + dp(10f), gy + dp(14f) + (i % 4) * dp(9f), fill) }
            text(c, "다이스", w / 2, h * .17f + drop, dp(58f), 0xFFC94A, al, Sprites.title, 0xB03A1E)
            text(c, "원정대", w / 2, h * .17f + dp(62f) + drop, dp(58f), 0xFF8A3C, al, Sprites.title, 0x6A1E10)
            text(c, "주사위를 굴려 끝없이 진화하는 원정대", w / 2, h * .17f + dp(92f), dp(14f), 0xE8E2FF, al, Sprites.font)
            val cols = arrayOf("d/red_1", "d/gold", "d/blue_5")   // 주사위 3개가 둥실
            for (i in 0..2) die(c, cols[i], w / 2 + (i - 1) * dp(70f), h * .43f + kotlin.math.sin(t / 420f + i * 2f) * dp(7f) + (if (i == 1) dp(-14f) else 0f), dp(if (i == 1) 62f else 48f), kotlin.math.sin(t / 600f + i) * 8f, al)
            for ((i, id) in party.withIndex()) hero(c, id, w / 2 + (i - (party.size - 1) / 2f) * dp(60f), h * .66f, dp(72f), t + i * 130, al)   // 출전 영웅들이 걸어요 (조금 멀리서 보는 크기)   // 출전 영웅들이 걸어요
            // 시작하기 단추 (숨 쉬듯 살짝 커졌다 작아져요)
            val pulse = 1 + .03f * kotlin.math.sin(t / 260f); val bw = dp(230f) * pulse; val bh = dp(58f) * pulse; val by = h * .77f
            btnR.set(w / 2 - bw / 2, by - bh / 2, w / 2 + bw / 2, by + bh / 2)
            fill.color = (al shl 24) or 0x3A2400; dst.set(btnR); dst.inset(-dp(3f), -dp(3f)); c.drawRoundRect(dst, dp(10f), dp(10f), fill)
            fill.color = (al shl 24) or 0xB8801E; dst.set(btnR); dst.offset(0f, dp(4f)); c.drawRoundRect(dst, dp(8f), dp(8f), fill)
            fill.color = (al shl 24) or 0xF0B84A; c.drawRoundRect(btnR, dp(8f), dp(8f), fill)
            tp.clearShadowLayer(); tp.typeface = Sprites.title; tp.textSize = dp(24f); tp.color = (al shl 24) or 0x3A2400; c.drawText("▶ 시작하기", w / 2, by + dp(9f), tp)
            // 설정 단추
            val sy = by + dp(66f); setR.set(w / 2 - dp(78f), sy - dp(21f), w / 2 + dp(78f), sy + dp(21f))
            fill.color = (al shl 24) or 0x0A0810; dst.set(setR); dst.inset(-dp(3f), -dp(3f)); c.drawRoundRect(dst, dp(9f), dp(9f), fill)
            fill.color = (al shl 24) or 0x3A3350; c.drawRoundRect(setR, dp(7f), dp(7f), fill)
            tp.textSize = dp(17f); tp.color = (al shl 24) or 0xE8E2FF; c.drawText("설정", w / 2, sy + dp(6f), tp)
        }
    }
    /** 일반 광고(아래 배너 + 전면 광고) 하루 끄기. 끄는 조건을 바꾸려면 여기만 고치면 돼요: 지금은 보상 광고 1편 = 24시간 */
    private fun adsOffDay(after: () -> Unit = {}) = watchAd { Game.noInterUntil = maxOf(Game.noInterUntil, System.currentTimeMillis()) + Game.ADS_OFF_MS; Game.save(); toast("24시간 동안 아래 광고와 전면 광고가 안 나와요"); after() }
    private fun adsLeft(): String { val left = Game.noInterUntil - System.currentTimeMillis(); return "" + (left / 3_600_000L) + "시간 " + (left / 60_000L % 60) + "분" }
    private var lastRefill: (() -> Unit)? = null
    private var dlgSc: ScrollView? = null; private var restoreY = 0; private var skinBarX = 0
    private fun pixDialog(title: String, okText: String = "닫기", top: View? = null, fill: (LinearLayout, android.app.Dialog) -> Unit): android.app.Dialog {
        val d = android.app.Dialog(this, android.R.style.Theme_Translucent_NoTitleBar)
        val scrim = FrameLayout(this).apply { setBackgroundColor(0xB8000000.toInt()); setOnClickListener { d.dismiss() } }
        val pan = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; isClickable = true
            background = android.graphics.drawable.LayerDrawable(arrayOf(tile(R.drawable.pix_wood), nine(R.drawable.pix_stone))); setPadding(dpi(12f), dpi(10f), dpi(12f), dpi(12f)) }
        val head = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER; setPadding(0, dpi(2f), 0, dpi(6f)) }
        die("gold", 1)?.let { head.addView(ImageView(this).apply { setImageDrawable(it) }, LinearLayout.LayoutParams(dpi(22f), dpi(22f)).apply { rightMargin = dpi(7f) }) }
        head.addView(TextView(this).apply { text = title; typeface = Sprites.title; textSize = 19f; setTextColor(0xFFE6CF9A.toInt()); setShadowLayer(1f, 2f, 2f, 0xFF140B05.toInt()); gravity = Gravity.CENTER })
        pan.addView(head)
        pan.addView(View(this).apply { background = rule() }, LinearLayout.LayoutParams(-1, dpi(4f)))
        val body = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(2f), dpi(8f), dpi(9f), dpi(8f)) }   // 오른쪽 여백: 스크롤 막대가 버튼을 안 덮게
        if (top != null) pan.addView(top, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(8f) })
        val maxH = (resources.displayMetrics.heightPixels * (if (top != null) .44f else .6f)).toInt()
        val sc = object : ScrollView(this) {
            override fun onMeasure(w: Int, h: Int) { super.onMeasure(w, View.MeasureSpec.makeMeasureSpec(maxH, View.MeasureSpec.AT_MOST)) }
        }.apply { isScrollbarFadingEnabled = false; isVerticalScrollBarEnabled = true; addView(body) }
        pan.addView(sc, LinearLayout.LayoutParams(-1, -2))
        // 창을 다시 그릴 때(초상화·테두리·스킨 고르기) 보던 자리 그대로: 안 그러면 누를 때마다 맨 위로 튕겨요
        val ry = restoreY; restoreY = 0; dlgSc = sc
        if (ry > 0) sc.addOnLayoutChangeListener(object : View.OnLayoutChangeListener {
            override fun onLayoutChange(v: View, l: Int, t: Int, r: Int, b: Int, ol: Int, ot: Int, orr: Int, ob: Int) { sc.scrollTo(0, ry); if (sc.scrollY > 0 || body.height > 0) sc.removeOnLayoutChangeListener(this) } })
        fill(body, d)
        lastRefill = { body.removeAllViews(); fill(body, d) }   // 같은 창 안에서 내용만 다시 그려요 (창을 새로 띄우면 깜박여요)
        pan.addView(btn(okText, 0, 0xFF2A1800.toInt(), 16f).apply { background = pill(0xFFC9A85E.toInt()); setOnClickListener { d.dismiss() } }, LinearLayout.LayoutParams(-1, dpi(44f)).apply { topMargin = dpi(4f) })
        scrim.addView(pan, FrameLayout.LayoutParams(-1, -2, Gravity.CENTER).apply { setMargins(dpi(18f), dpi(24f), dpi(18f), dpi(24f)) })
        d.setContentView(scrim)
        d.show()
        return d
    }
    private fun dText(t: String, size: Float = 15f, col: Int = 0xFFE8E2D4.toInt()) = TextView(this).apply { text = t; setTextColor(col); textSize = size; typeface = Sprites.font; setLineSpacing(dp(3f), 1f); setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }
    /** 창 안의 카드 한 장 */
    private fun dCard(v: View, gold: Boolean = false) = FrameLayout(this).apply { background = nine(if (gold) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(11f), dpi(9f), dpi(11f), dpi(10f)); addView(v) }
    private fun dOpt(t: String, col: Int = 0xFF2A313D.toInt(), on: () -> Unit) = btn(t, 0, 0xFFE8E2D4.toInt(), 14.5f).apply { background = pill(col); setPadding(dpi(10f), dpi(9f), dpi(10f), dpi(11f)); setOnClickListener { on() } }
    private fun LinearLayout.gap(v: View, top: Float = 6f) = addView(v, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(top) })
    private fun iconView(d: android.graphics.drawable.Drawable?, edge: Int = 0): ImageView =
        if (d is CardD) ImageView(this).apply { setImageDrawable(d); scaleType = ImageView.ScaleType.FIT_CENTER; background = null } else Portrait(this, d, edge)
    /** 초상화 칸: 어두운 칸 + 테두리(출전이면 금색). 그림은 칸 안쪽에서 잘라서 절대 테두리 밖으로 안 삐져나와요.
     *  도트 그림은 정수 배로 키워 점이 고르게 보여요. badge = 왼쪽 위 작은 번호 (출전 순서) */
    inner class Portrait(c: Context, private val d0: android.graphics.drawable.Drawable?, var edge: Int) : ImageView(c) {
        var badge: String? = null
            set(v) { if (field != v) { field = v; invalidate() } }
        private val pf = Paint(Paint.ANTI_ALIAS_FLAG); private val o = android.graphics.RectF(); private val inner = android.graphics.RectF(); private val clip = android.graphics.Path()
        private var gTop = 0f; private var bg: android.graphics.Shader? = null; private var glow: android.graphics.Shader? = null
        override fun onDraw(c: Canvas) {
            val s = min(width, height).toFloat(); if (s <= 0f) return
            val x0 = (width - s) / 2; val y0 = (height - s) / 2; val r = dp(5f)
            o.set(x0, y0, x0 + s, y0 + s)
            pf.shader = null; pf.style = Paint.Style.FILL
            pf.color = 0xFF06080B.toInt(); c.drawRoundRect(o, r, r, pf)
            o.inset(dp(1f), dp(1f)); pf.color = if (edge != 0) edge else 0xFF333C4B.toInt(); c.drawRoundRect(o, r - dp(1f), r - dp(1f), pf)
            inner.set(o); inner.inset(dp(1.5f), dp(1.5f))
            if (bg == null || gTop != inner.top) { gTop = inner.top
                bg = android.graphics.LinearGradient(0f, inner.top, 0f, inner.bottom, 0xFF262E3C.toInt(), 0xFF0E1218.toInt(), android.graphics.Shader.TileMode.CLAMP)
                glow = android.graphics.RadialGradient(inner.centerX(), inner.bottom - inner.height() * .25f, inner.width() * .6f, 0x40E6C578, 0, android.graphics.Shader.TileMode.CLAMP) }
            val ri = r - dp(2.5f)
            pf.shader = bg; c.drawRoundRect(inner, ri, ri, pf)
            if (edge != 0) { pf.shader = glow; c.drawRoundRect(inner, ri, ri, pf) }
            pf.shader = null
            c.save(); clip.reset(); clip.addRoundRect(inner, ri, ri, android.graphics.Path.Direction.CW); c.clipPath(clip)
            d0?.let { d ->
                val iw = d.intrinsicWidth.toFloat(); val ih = d.intrinsicHeight.toFloat()
                if (iw > 0 && ih > 0) {
                    val room = inner.width() - dp(2f); var k = min(room / iw, room / ih)
                    if (d is BitmapDrawable && !d.paint.isFilterBitmap && k >= 1.5f) k = Math.round(k).toFloat()   // 도트: 정수 배
                    val w = iw * k; val h = ih * k; val l = inner.centerX() - w / 2; val t = inner.centerY() - h / 2
                    d.setBounds(l.toInt(), t.toInt(), (l + w).toInt(), (t + h).toInt()); d.draw(c)
                }
            }
            pf.color = 0x66000000; c.drawRect(inner.left, inner.top, inner.right, inner.top + dp(1.5f), pf)   // 위 그늘 (움푹한 칸)
            c.restore()
            badge?.let { b ->
                val br = dp(8.5f); val cx = o.left + br - dp(2f); val cy = o.top + br - dp(2f)
                pf.color = 0xFF06080B.toInt(); c.drawCircle(cx, cy, br + dp(1f), pf)
                pf.color = 0xFFE6C578.toInt(); c.drawCircle(cx, cy, br, pf)
                pf.color = 0xFF2A1800.toInt(); pf.textAlign = Paint.Align.CENTER; pf.typeface = Sprites.title; pf.textSize = dp(11f)
                c.drawText(b, cx, cy + dp(4f), pf)
            }
        }
    }
    private fun tv(size: Float, col: Int) = TextView(this).apply { setTextColor(col); textSize = size; typeface = Sprites.font; maxLines = 1; ellipsize = TextUtils.TruncateAt.END }

    /** 한 줄: 아이콘, 두 줄 글, 버튼 1~2개 */
    /** 강화 손맛 (사용자 2027-01-02 "강화 이런 손맛을 아주 잘 살려야"): 누르면 쏙 들어갔다 통 튀어나오고,
     *  짧은 진동 + 아주 작은 "탁". 꾹 누르고 있으면 점점 빠르게 계속 사요 (돈이 모자라면 멈춰요) */
    private val holdH = Handler(Looper.getMainLooper())
    private fun pressFeel(b: View, press: () -> Boolean) {
        var held = false; var n = 0
        val rep = object : Runnable { override fun run() {
            if (!held) return
            val ok = press(); if (!ok) { held = false; return }
            n++; b.scaleX = .9f; b.scaleY = .9f; b.animate().scaleX(.94f).scaleY(.94f).setDuration(50).start()
            Sfx.tap(); if (n % 3 == 0) Game.vib(8)
            holdH.postDelayed(this, max(45L, 240L - n * 18L))
        } }
        b.setOnTouchListener { _, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { b.animate().cancel(); b.animate().scaleX(.9f).scaleY(.9f).setDuration(60).start(); Game.vib(12); Sfx.tap()
                    held = true; n = 0; holdH.postDelayed(rep, 420) }
                MotionEvent.ACTION_UP -> { val quick = held && n == 0; held = false; holdH.removeCallbacks(rep)
                    b.animate().scaleX(1f).scaleY(1f).setDuration(220).setInterpolator(android.view.animation.OvershootInterpolator(3f)).start()
                    if (quick && b.isEnabled) { b.performClick(); press() } }
                MotionEvent.ACTION_CANCEL -> { held = false; holdH.removeCallbacks(rep); b.animate().scaleX(1f).scaleY(1f).setDuration(150).start() }
            }
            true }
    }

    /** 강화 탭 단추는 등불 단추 (Lamp.kt). 단추마다 하나씩, 새로 고칠 때도 같은 것을 써서 불빛이 이어져요 */
    private val lamps = java.util.WeakHashMap<View, LampD>()
    private fun upCard(gold: Boolean): android.graphics.drawable.Drawable = if (tab == 0) CardD2(dp(1f), gold) else nine(if (gold) R.drawable.pix_card_gold else R.drawable.pix_card)
    private fun row(ic: ImageView, two: Boolean, onText: (() -> Unit)?, onA: (() -> Unit)?, onB: () -> Unit, update: (TextView, TextView, Button?, Button) -> Unit) {
        val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(8f), dpi(7f), dpi(8f), dpi(7f))
            background = upCard(false) }
        r.setPadding(dpi(8f), dpi(7f), dpi(8f), dpi(7f))
        lastCard = r
        r.addView(ic, LinearLayout.LayoutParams(dpi(44f), dpi(44f)))
        val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(9f), 0, dpi(6f), 0) }
        val t1 = tv(15f, 0xFFE8E2D4.toInt()); val t2 = tv(12.5f, 0xFFAAB0BC.toInt())
        t1.setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt())
        // 글씨는 절대 안 잘리게: 길면 줄을 바꿔서 끝까지 보여 줘요
        t1.maxLines = 3; t1.ellipsize = null; t2.maxLines = 6; t2.ellipsize = null; t2.setLineSpacing(0f, .95f); t1.setLineSpacing(0f, .95f)
        tx.addView(t1); tx.addView(t2)
        if (onText != null) tx.setOnClickListener { onText() }
        r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
        var a: Button? = null
        if (two) { a = btn("", 0xFF263650.toInt(), Color.WHITE, 13f); a.setOnClickListener { onA?.invoke(); refresh() }; r.addView(a, LinearLayout.LayoutParams(dpi(56f), dpi(46f)).apply { rightMargin = dpi(5f) }) }
        val b = btn("", 0xFF3F6E58.toInt(), Color.WHITE, 14f)
        if (tab == 0) { lamps[b] = LampD(dp(1f)); b.typeface = Sprites.title }
        val press = { val g0 = Game.gold; val c0 = Game.crystals; val l0 = Game.lv.sum() + Game.zl.sum(); onB(); refresh()
            val paid = Game.gold < g0 - .5 || Game.crystals < c0 - .01
            val n = max(1, Game.lv.sum() + Game.zl.sum() - l0)
            if (Game.gold < g0 - .5) burst.pop(b, false, n) else if (Game.crystals < c0 - .01) burst.pop(b, true, n)
            paid }
        pressFeel(b, press)
        r.addView(b, LinearLayout.LayoutParams(dpi(92f), dpi(46f)))
        list.addView(r, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(5f) })
        rows.add { update(t1, t2, a, b) }
    }
    private var lastCard: LinearLayout? = null
    private fun header(t: String, btnLabel: String?, on: (() -> Unit)?) {
        val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(2f), dpi(10f), dpi(2f), dpi(4f)) }
        r.addView(View(this).apply { background = round(0xFFC9A85E.toInt(), 0f) }, LinearLayout.LayoutParams(dpi(2f), dpi(16f)).apply { rightMargin = dpi(7f) })
        val t1 = tv(14f, 0xFFE8DCC0.toInt()); t1.typeface = Sprites.title; t1.maxLines = 2; t1.ellipsize = null; t1.text = t; t1.setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt())
        r.addView(t1, LinearLayout.LayoutParams(0, -2, 1f))
        if (btnLabel != null) { val b = btn(btnLabel, 0xFF1A1F27.toInt(), 0xFFE0C483.toInt(), 12.5f); b.background = round(0xFF1A1F27.toInt(), 4f, 0xFF5A4C30.toInt()); b.setOnClickListener { on?.invoke(); refresh() }; r.addView(b, LinearLayout.LayoutParams(-2, dpi(34f))) }
        list.addView(r)
    }

    private fun setBtn(b: Button, label: String, enabled: Boolean, done: Boolean = false, col: Int = 0xFF3F6E58.toInt()) {
        b.text = label; b.isEnabled = enabled && !done
        val ld = lamps[b]
        if (ld != null && !done) {   // 등불 단추: 켜진 등 = 살 수 있어요, 꺼진 등 = 골드가 모자라요
            ld.on = enabled; if (b.background !== ld) b.background = ld
            b.setTextColor(if (enabled) 0xFFF3DCA6.toInt() else 0xFF5E6390.toInt())
            val nl = label.indexOf('\n')
            if (nl > 0) b.text = android.text.SpannableString(label).apply { setSpan(android.text.style.RelativeSizeSpan(.72f), nl, label.length, 0); setSpan(android.text.style.ForegroundColorSpan(if (enabled) 0xFFD8B880.toInt() else 0xFF4A4E76.toInt()), nl, label.length, 0) }
            if (enabled) b.setShadowLayer(3f, 0f, 1.5f, 0xAA140B05.toInt()) else b.setShadowLayer(0f, 0f, 0f, 0)
            return
        }
        b.background = if (done) nine(R.drawable.pix_slot) else if (enabled) pill(col) else pill(0xFF3A3F4A.toInt())
        b.setTextColor(if (done) 0xFFE6CF9A.toInt() else if (enabled) Color.WHITE else 0xFFB3A390.toInt())
        val nl = label.indexOf('\n')
        if (nl > 0) b.text = android.text.SpannableString(label).apply { setSpan(android.text.style.RelativeSizeSpan(.78f), nl, label.length, 0); setSpan(android.text.style.ForegroundColorSpan(if (enabled && !done) 0xD9FFFFFF.toInt() else 0xFF8D89A0.toInt()), nl, label.length, 0) }
        if (enabled && !done) b.setShadowLayer(2f, 0f, 1.5f, 0x88000000.toInt()) else b.setShadowLayer(0f, 0f, 0f, 0)
    }

    private fun buildList() {
        list.removeAllViews(); rows.clear(); trainBtn = null
        when (tab) { 0 -> buildUp(); 1 -> buildHeroes(); 2 -> buildGear(); 4 -> buildDice(); 5 -> buildTree(); else -> buildShop() }
        builtZk = zKey(); builtInv = Game.invVer; builtHero = Game.heroVer; builtShop = Game.shopVer; builtDice = Dice.ver; builtTree = Tree.ver
        refresh()
    }

    /** 제목 + x1/x10/최대 + 전체 강화 (훈련과 보물을 싼 것부터 한 번에) */
    private fun mulBar(title: String) {
        val seg = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(4f), dpi(8f), 0, dpi(1f)) }
        seg.addView(View(this).apply { background = round(0xFFC9A85E.toInt(), 0f) }, LinearLayout.LayoutParams(dpi(2f), dpi(16f)).apply { rightMargin = dpi(7f) })
        seg.addView(tv(14f, 0xFFE6CF9A.toInt()).apply { text = title }, LinearLayout.LayoutParams(0, -2, 1f))
        mulBtns.clear()
        for ((label, m) in listOf("x1" to 1, "x10" to 10, "최대" to 0)) {
            val bt = btn(label, 0xFF25253A.toInt(), Color.WHITE, 13f)
            bt.setOnClickListener { mul = m; paintMul(); refresh() }
            mulBtns.add(bt); bt.tag = m
            seg.addView(bt, LinearLayout.LayoutParams(dpi(46f), dpi(32f)).apply { leftMargin = dpi(4f) })
        }
        val all = btn("전체 강화", 0, 0xFFF3DCA6.toInt(), 13f); val allL = LampD(dp(1f)); all.background = allL; lamps[all] = allL; all.setShadowLayer(3f, 0f, 1.5f, 0xAA140B05.toInt())
        all.setOnClickListener {
            Ads.maybeInter(this)
            val l0 = Game.lv.copyOf()
            val n = Game.buyAll()
            val ms = (0..3).filter { Game.msHit(it, l0[it], Game.lv[it]) > 0 }
            if (n > 0) { val line = "전체 강화 +" + n + "번 · 한 방 " + Game.num1(Game.leadHit())
                if (ms.isNotEmpty()) World.upFx(line, "고비 보상 · " + ms.joinToString(" · ") { TR_NM[it] }, line) else World.upFx(line)
                World.goldShown = Game.gold; World.heroHp = Game.maxHp(); burst.pop(all, false, n) } else toast("골드가 모자라요")
            refresh()
        }
        seg.addView(all, LinearLayout.LayoutParams(dpi(78f), dpi(32f)).apply { leftMargin = dpi(6f) })
        list.addView(seg); paintMul()
    }
    /** 쉬운 안내 창 */
    /** 처음 들어갈 때 뜨는 짧은 설명 (긴 설명은 도움말 단추) */
    private val BRIEF = mapOf(
        "dice" to ("주사위" to listOf("보스를 잡으면 주사위가 굴러요", "나온 면만큼 그 영웅이 강해져요")),
        "hero" to ("영웅" to listOf("길에서 만나거나 주사위로 불러요", "골드로는 못 사요")),
        "shop" to ("상점" to listOf("주사위 보물: 골드로 능력 +1%", "장비 뽑기: 결정으로 뽑아요")),
        "gear" to ("장비" to listOf("영웅마다 장비 6칸을 입어요", "강화석으로 강화해요")),
        "tree" to ("패시브" to listOf("정수로 파티 전체를 강화해요", "정수는 주사위 색대로 모여요")))
    private fun brief(k: String): android.app.Dialog {
        val (title, parts) = BRIEF[k] ?: return help(k)
        return pixDialog(title, "알겠어요") { b, _ -> parts.forEachIndexed { i, t -> b.gap(dCard(dText(t, 16.5f).apply { gravity = Gravity.CENTER }), if (i == 0) 0f else 5f) } }
    }
    private fun help(k: String): android.app.Dialog {
        val (title, parts) = when (k) {
            "dice" -> "주사위 안내" to listOf(
                "영웅마다 자기 주사위가 1개씩 있어요.\n보스를 잡으면 출전한 영웅 3명이 주사위를 함께 굴려요.",
                "나온 면이 +1 올라가고, 그 면의 효과만큼 그 영웅만 강해져요.\n예) 불꽃 면 = 그 영웅 피해 증가",
                "같은 색이 2개 나오면 +2, 3개 나오면 모두 +3 이에요.\n★황금 면은 어느 색으로도 쳐 줘요.",
                "면을 누르면: 결정을 써서 다음 굴림에 그 면이 꼭 나오게 하거나, 다른 면으로 바꿀 수 있어요.\n안 눌러도 게임은 알아서 진행돼요.")
            "tree" -> "패시브 안내" to listOf(
                "패시브는 파티 전체(모든 영웅)에 항상 적용되는 강화예요.\n영웅 기술(번개·별똥별 등 25가지)은 따로예요. 기술은 출전한 영웅이 전투 중에 자동으로 써요.",
                "정수 = 패시브를 올리는 재료예요.\n주사위를 굴려서 나온 색, 정예·보스를 잡은 지역 색의 정수가 모여요.",
                "위의 색 칸을 눌러 갈래를 고르고, 정수가 모이면 '배우기'를 누르면 돼요.\n한 칸이 Lv3이 되면 다음 칸이 열려요.")
            "hud" -> "화면 보는 법" to listOf(
                "맨 위 큰 숫자 = 가진 골드예요. 그 아래 보라색 숫자는 결정이에요.",
                "칸 10개 = 이 구역의 전투 10번이에요.\n5번째는 정예, 10번째(빨간 칸)는 보스예요. 보스를 잡으면 다음 구역으로 가요.",
                "피버 = 몬스터를 잡으면 차오르는 힘이에요.\n100%가 되면 30초 동안 골드와 속도가 2배가 돼요.",
                "골드x4 8:56 같은 글씨 = 지금 골드가 4배로 들어오고 있고, 8분 56초 남았다는 뜻이에요. (광고 주사위나 물약으로 켜요)",
                "아래 메뉴는 구역을 깰 때마다 하나씩 열려요.\n강화 → 주사위 → 영웅 → 상점 → 장비 → 패시브")
            "hero" -> "영웅 안내" to listOf(
                "영웅은 골드로 사지 않아요.\n구역마다 생기는 부탁을 들어주거나,\n주사위에서 같은 색이 나오면 그 색 영웅이 찾아와요.",
                "맨 위 출전 칸을 누르면 싸울 영웅을 바꿀 수 있어요.\n영웅마다 기술과 특성이 달라요.",
                "결정(보라색 보석)으로 승급하면 더 강해져요.\n승급 5단계 뒤에 조건을 채우면 변신해요.")
            "shop" -> "상점 안내" to listOf(
                "주사위 보물: 골드로 올려요.\n한 번 올릴 때마다 골드·공격력 같은 능력이 1%씩 계속 늘어요.",
                "장비 상자: 결정(보라색 보석)으로 뽑아요.",
                "광고 주사위: 광고를 보면 주사위 3개가 굴러서 골드가 2배에서 4배까지 늘어요.")
            "gear" -> "장비 안내" to listOf(
                "장비는 영웅마다 6칸씩 따로 입어요.\n위에서 영웅을 고르면 그 영웅의 장비가 보여요. 가방은 모두 같이 써요.",
                "강화석으로 강화해요.\n필요 없는 장비를 분해하면 강화석이 나와요.",
                "축복 주문서 = 강화 성공 확률을 올려요.\n보호 주문서 = 실패해도 단계가 안 내려가요.")
            else -> "재화 안내" to listOf(
                "골드: 몬스터를 잡으면 나와요. 훈련과 주사위 보물을 올려요.",
                "결정 (보라색): 보스, 출석, 목표 보상으로 받아요. 장비 뽑기, 스킨, 주문서, 영웅 승급에 써요.",
                "정수: 패시브 탭에서만 쓰는 재료예요. 주사위 색대로 6가지가 따로 모여요.",
                "강화석: 장비 탭에서 장비를 강화할 때 써요. 필요 없는 장비를 분해하면 나와요.")
        }
        return pixDialog(title) { b, _ -> parts.forEachIndexed { i, s -> b.gap(dCard(dText(s, 14.5f)), if (i == 0) 0f else 5f) } }
    }

    /** 오늘 할 일 창: 임무 3개, 무료 뽑기, 무료 황금 주사위, 현상금 보스. 매일 자정에 새로 시작 */
    // ---------- 유지율: 게임 속 진짜 그림으로 만든 한 줄 (아이콘 칸 + 두 줄 글 + 오른쪽 보상 칸 또는 단추) ----------
    private fun gemIcon() = Sprites["u/gem"]?.let { BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }
    /** 지금 구역 보스의 앞모습 (현상금 보스 줄에 써요) */
    private fun bossIcon(): android.graphics.drawable.Drawable? {
        val name = "m/" + World.zone().b.first + "_walk"; val bm = Sprites[name] ?: return ico("pot_atk")
        return cropFull(bm, bm.height / 4)   // 몸만 잘라 크게 (몬스터 칸에 여유가 생겨 칸째로 쓰면 작아져요)
    }
    private fun chipLine(icon: android.graphics.drawable.Drawable?, t: String, sub: String, chip: String, gem: Boolean = false, gold: Boolean = false,
                         act: String? = null, actCol: Int = 0xFF3F6E58.toInt(), on: Boolean = true, dim: Boolean = false, onAct: (() -> Unit)? = null): View {
        val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        r.addView(iconView(icon), LinearLayout.LayoutParams(dpi(46f), dpi(46f)))
        val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(10f), 0, dpi(6f), 0) }
        tx.addView(dText(t, 15.5f, if (dim) 0xFF7A808C.toInt() else if (gold) 0xFFE8D8B0.toInt() else 0xFFE8E2D4.toInt()))
        tx.addView(dText(sub, 12.5f, if (gold) 0xFFE6CF9A.toInt() else 0xFFAAB0BC.toInt()))
        r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
        if (act != null) {
            r.addView(btn(act, 0, if (on) Color.WHITE else 0xFF8A909C.toInt(), 13.5f).apply { background = pill(if (on) actCol else 0xFF2E333C.toInt()); setOnClickListener { if (on) onAct?.invoke() } }, LinearLayout.LayoutParams(dpi(84f), dpi(42f)))
        } else {
            val ch = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER; background = nine(R.drawable.pix_slot); setPadding(dpi(6f), 0, dpi(6f), 0) }
            if (gem) gemIcon()?.let { ch.addView(ImageView(this).apply { setImageDrawable(it) }, LinearLayout.LayoutParams(dpi(15f), dpi(18f)).apply { rightMargin = dpi(5f) }) }
            ch.addView(TextView(this).apply { text = chip; typeface = Sprites.title; textSize = 17f; setTextColor(0xFFE6CF9A.toInt()); setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) })
            r.addView(ch, LinearLayout.LayoutParams(dpi(84f), dpi(42f)))
        }
        return dCard(r, gold)
    }

    /** "내일 또 와요" 카드: 오늘 할 일을 다 끝냈을 때, 또는 뒤로 가기로 나갈 때 하루 한 번 */
    private fun tomorrowCard(exit: Boolean) {
        Game.tmrDay = Daily.today(); Game.save()
        val nd = (if (Attend.canClaim()) Game.attDay + 1 else Game.attDay) % 7   // 내일 받을 출석 칸
        pixDialog("내일 또 와요!", if (exit) "조금 더 할게요" else "확인") { b, d ->
            b.addView(dText("내일 들어오면 이걸 받아요", 14.5f).apply { gravity = Gravity.CENTER })
            if (Game.dayGate()) b.gap(chipLine(bossIcon(), (Game.zone + 1).toString() + "구역 보스 등장", "오늘의 길은 여기까지, 내일 더 가요", "NEW"), 8f)
            if (Meet.waitingTomorrow()) Data.heroById[if (Meet.promiseWaiting()) Meet.PROMISE else (Meet.active()?.id ?: Meet.PROMISE)]?.let { ph -> b.gap(chipLine(lockIcon(ph), "새 영웅이 찾아와요", "누굴까요? 내일 들어오면 바로 합류", "???", gold = true), 8f) }
            Game.TAB_DAY.indices.firstOrNull { i -> !Game.tabFree && i > Game.tabsSeen && Game.TAB_DAY[i] == Journal.dayNow() + 1 }?.let { i -> b.gap(chipLine(uIcon("tab_" + Game.TAB_ORDER[i]), "새 메뉴 [" + Game.TAB_NAME[Game.TAB_ORDER[i]] + "]", "구역을 깨면 열려요", "NEW"), 8f) }
            b.gap(chipLine(die("purple", nd % 6 + 1), "출석 " + (nd + 1) + "일째", if (nd == 6) "결정 + ★황금 주사위 굴림" else "매일 조금씩 커져요", Attend.REWARD[nd].toString(), gem = true), 8f)
            b.gap(chipLine(die("gold", 6), "무료 황금 주사위", "★황금 면 고정 굴림", "공짜", gold = true))
            b.gap(chipLine(ico("box_plus"), "무료 장비 뽑기", "B 등급 이상 1개", "B+"))
            b.gap(chipLine(bossIcon(), "새 현상금 보스", "60초 안에 잡으면", Daily.B_CRY.toString(), gem = true))
            if (!Journal.finished() && Journal.dayNow() < 6) b.gap(chipLine(die("green", 6), "7일 원정 일지", (Journal.dayNow() + 2).toString() + "일째 과제가 열려요", "NEW"))
            if (!Notif.isOn(this)) {
                b.gap(dOpt("내일 낮에 알려 주세요", 0xFF574878.toInt()) { Notif.enable(this, true); toast("알림을 켰어요. 밤에는 보내지 않아요"); d.dismiss(); if (exit) moveTaskToBack(true) }, 10f)
                b.addView(dText("(폰 알림을 켠 경우에만, 밤 10시~아침 9시엔 안 보내요)", 12f, 0xFFAAB0BC.toInt()).apply { gravity = Gravity.CENTER; setPadding(0, dpi(4f), 0, 0) })
            }
            if (exit) b.gap(dOpt("나가기", 0xFF2A313D.toInt()) { d.dismiss(); moveTaskToBack(true) }, 8f)
        }
    }
    /** 뒤로 가기: 하루 한 번 "내일 또 와요" 카드, 아니면 홈으로 */
    private fun onBack() {
        if (splashOn || Pace.on) return   // 시험(Pace): 뒤로 가기는 창 닫기에만
        if (!Game.newbie() && Game.tmrDay != Daily.today()) tomorrowCard(true) else moveTaskToBack(true)
    }
    @Deprecated("Android 13 아래에서만 불려요")
    override fun onBackPressed() { onBack() }

    /** 7일 원정 일지 창 */
    private fun journal() {
        var re: (() -> Unit)? = null
        pixDialog("7일 원정 일지") { b, _ ->
            b.addView(dText("날마다 과제가 하나씩 열려요 · 오늘은 " + (Journal.dayNow() + 1).coerceAtMost(7) + "일째", 13f, 0xFFAAB0BC.toInt()))
            for (i in 0..6) {
                val tk = Journal.TASKS[i]; val open = Journal.open(i); val got = Journal.got(i); val can = Journal.can(i); val big = i == 6
                val icon = if (tk.icon.startsWith("i/")) ico(tk.icon.substring(2)) else if (tk.icon == "d/gold") die("gold", 6) else tk.icon.substring(2).split("_").let { die(it[0], it[1].toInt()) }
                val sub = "보상: " + tk.reward
                b.gap(chipLine(icon, (i + 1).toString() + "일째 · " + (if (open) tk.nm else "??? · " + (i - Journal.dayNow()) + "일 뒤"), sub, "", gold = big, dim = !open,
                    act = if (got) "받았어요" else if (can) "받기" else if (!open) "잠김" else "하는 중", actCol = if (big) 0xFFA8743A.toInt() else 0xFF574878.toInt(), on = can) {
                    val box = Journal.claim(i); refresh(); re?.invoke(); if (box > 0) openBox(box, true) }, if (i == 0) 6f else 5f)
            }
        }
        re = lastRefill
    }

    private fun daily() {
        Daily.check()
        var dlg: android.app.Dialog? = null
        var re: (() -> Unit)? = null
        fun again() { Daily.check(); refresh(); re?.invoke() }
        fun line(icon: android.graphics.drawable.Drawable?, t: String, sub: String, btnT: String, on: Boolean, gold: Boolean, col: Int, act: () -> Unit): View {
            val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            r.addView(iconView(icon), LinearLayout.LayoutParams(dpi(42f), dpi(42f)))
            val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(9f), 0, dpi(6f), 0) }
            tx.addView(dText(t, 15f, if (gold) 0xFFFFE9A0.toInt() else 0xFFE8E2D4.toInt())); tx.addView(dText(sub, 12.5f, 0xFFAAB0BC.toInt()))
            r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
            r.addView(btn(btnT, 0, if (on) Color.WHITE else 0xFFB8A890.toInt(), 13.5f).apply { background = pill(if (on) col else 0xFF2E333C.toInt()); setOnClickListener { if (on) act() } }, LinearLayout.LayoutParams(dpi(88f), dpi(44f)))
            return dCard(r, gold)
        }
        dlg = pixDialog("오늘 할 일") { box, _ ->
            box.addView(dText("매일 자정에 새로 시작해요. 보상은 파티 전체가 같이 써요.", 13f, 0xFFAAB0BC.toInt()))
            for (i in 0..2) { val m = Daily.MISSIONS[i]; val dn = Daily.done(i); val gt = Daily.got[i]
                box.gap(line(die("gold", i + 1), m.nm, "진행 " + Daily.prog[i] + "/" + m.need + " · 보상 결정 " + m.cry, if (gt) "받았어요" else if (dn) "받기" else "하는 중", dn && !gt, dn && !gt, 0xFF574878.toInt()) { Daily.claim(i); again() }) }
            val all = Daily.canAll()
            box.gap(line(die("gold", 0), "임무 3개 모두 끝내면", "결정 " + Daily.ALL_CRY + " · 축복 주문서 " + Daily.ALL_BLESS + " · 보호 주문서 " + Daily.ALL_PROTECT + " · 강화석 " + Daily.ALL_STONE, if (Daily.allGot) "받았어요" else if (all) "받기" else "아직", all, all, 0xFFA8743A.toInt()) { Daily.claimAll(); again(); if (Game.tmrDay != Daily.today()) ui.postDelayed({ tomorrowCard(false) }, 900) })
            box.gap(line(ico("box_plus"), "오늘의 무료 장비 뽑기", "B 등급 이상 장비 1개 · 하루 한 번 공짜", if (Daily.freeBox) "받았어요" else "공짜 뽑기", !Daily.freeBox, !Daily.freeBox, 0xFF3F6E58.toInt()) { Daily.freeBox = true; Game.save(); again(); openBox(1, true) }, 10f)
            box.gap(line(die("gold", 6), "오늘의 무료 황금 주사위", "★황금 면을 고정하고 한 번 굴려요 · 하루 한 번 공짜", if (Daily.freeRoll) "굴렸어요" else "공짜 굴림", !Daily.freeRoll, !Daily.freeRoll, 0xFF3F6E58.toInt()) { Daily.freeRoll = true; Journal.mark(2); Game.save(); World.rollNow(true); dlg?.dismiss(); refresh() })
            val bs = Daily.bounty; val fighting = World.bountyT > 0
            box.gap(line(ico("pot_atk"), "오늘의 현상금 보스", (if (bs == 1) "오늘은 잡았어요. 내일 새 현상금이 와요" else if (bs == 2) "놓쳤어요. 광고를 보면 다시 도전할 수 있어요" else "센 보스를 60초 안에 잡으면 큰 보상 · 하루 한 번") + "\n보상: 결정 " + Daily.B_CRY + " · 축복 " + Daily.B_BLESS + " · 보호 " + Daily.B_PROTECT + " · 강화석 " + Daily.B_STONE,
                if (fighting) "싸우는 중" else if (bs == 1) "잡았어요" else if (bs == 2) "광고 보고\n다시 도전" else "도전", !fighting && bs != 1, bs == 0 && !fighting, if (bs == 2) 0xFF2E5578.toInt() else 0xFFB8452B.toInt()) {
                if (bs == 2) watchAd { if (World.startBounty()) dlg?.dismiss() } else if (World.startBounty()) { Game.save(); dlg?.dismiss() } else toast("지금은 도전할 수 없어요. 잠시 뒤 다시 눌러 주세요") }, 10f)
        }
        re = lastRefill
    }

    private val TR_NM = arrayOf("공격력", "체력", "공격 속도", "골드")
    /** 훈련 k번 사기. 고비 레벨을 지나면 크게 알려 줘요 */
    /** 고비를 넘었을 때 크게 보여 줄 전후 (a = 사기 전 레벨) */
    private fun msText(i: Int, a: Int): String = when (i) {
        0 -> { val now = Game.leadHit(); val was = Game.withLv(0, a - Game.lv[0]) { Game.leadHit() }; "한 방 " + Game.num1(was) + " → " + Game.num1(now) }
        1 -> { val now = Game.maxHp(); val was = Game.withLv(1, a - Game.lv[1]) { Game.maxHp() }; "체력 " + Game.fmt(was) + " → " + Game.fmt(now) }
        2 -> "공격 속도 고비!"
        else -> "골드 고비!"
    }
    private fun buyTrain(i: Int, k: Int, c: Double): Boolean {
        if (Game.maxed(i) || k <= 0 || Game.gold < c) return false
        val a = Game.lv[i]
        val big = k == 1 && (Game.bigForce || (Game.BIG_ON && Random.nextDouble() < Game.BIG_P)); Game.bigForce = false
        val kk = if (big) k + 2 else k
        Game.gold -= c; World.goldShown = Game.gold; Game.lv[i] += kk; Daily.add(1, k); if (i == 1) World.heroHp = Game.maxHp(); Game.save()
        if (big) { World.bigFx(); Game.vib(20) }
        val g = Game.msHit(i, a, Game.lv[i])
        if (g > 0) Game.vib(30)
        val line = TR_NM[i] + " Lv " + Game.lv[i] + (if (i == 0) " · 한 방 " + Game.num1(Game.leadHit()) else "")
        if (g > 0) World.upFx(line, "고비 보상 · " + TR_NM[i] + " +" + Math.round(g) + "%", msText(i, a)) else World.upFx(line)
        return true
    }

    private fun buildUp() {
        // 맨 위 추천 한 줄: 다음에 올릴 훈련 하나 (보스에게 졌으면 "보스까지 약 N레벨")
        if (!Game.newbie() && !Game.easy) row(iconView(uIcon("ico_rec") ?: die("gold", 6)), false, null, null, {
            Game.recommend()?.let { r -> val (k, c) = Game.plan(r.i, mul); buyTrain(r.i, k, c) }
        }) { t1, t2, _, b ->
            val r = Game.recommend()
            if (r == null) { t1.text = "추천"; t2.text = "지금은 훈련을 모두 올렸어요"; setBtn(b, "최대", false, true); return@row }
            val nm = Game.UPS[r.i].nm
            t1.text = "지금은 " + nm + " 추천"
            val m = Game.msNext(r.i); val left = if (m > 0) m - Game.lv[r.i] else -1
            t2.text = when {
                r.toBoss > 0 -> "보스까지 훈련 약 " + r.toBoss + "레벨 · " + r.why
                r.toBoss == 0 -> "이제 보스를 잡을 만해요! 다시 도전해 봐요"
                r.toBoss == -1 -> r.why
                left in 1..3 -> "고비까지 " + left + "번 · 닿으면 한 번에 +" + Math.round(Game.msGain(r.i)) + "%"
                else -> "골드 대비 가장 많이 세져요" + (if (left > 0) " · 고비 Lv " + m + "까지 " + left + "번" else "")
            }
            t1.setTextColor(0xFFE6CF9A.toInt())
            val (k, c) = Game.plan(r.i, mul); setBtn(b, Game.fmt(c) + "\n+" + k + " 강화", Game.gold >= c, col = 0xFFA8743A.toInt())
        }
        lastCard?.background = upCard(true); lastCard?.setPadding(dpi(8f), dpi(7f), dpi(8f), dpi(7f))
        // 오늘 할 일 (매일 접속 보상)
        if (!Game.newbie()) row(iconView(uIcon("ico_daily") ?: die("gold", 6)), false, null, null, { daily() }) { t1, t2, _, b ->
            val n = Daily.waiting()
            t1.text = "오늘 할 일" + (if (n > 0) " · 받을 것 " + n + "개" else "")
            t2.text = "매일 받는 보상 · 임무 · 현상금 보스"
            t1.setTextColor(if (n > 0) 0xFFE6CF9A.toInt() else 0xFFF4EFE2.toInt())
            setBtn(b, if (n > 0) "열기!" else "보기", true, col = if (n > 0) 0xFFA8743A.toInt() else 0xFF2A313D.toInt())
        }
        // 몬스터 도감
        if (!Game.newbie()) row(iconView(uIcon("ico_book") ?: monIcon(World.ZONES[0].n[0].first, true)), false, null, null, { bookDlg() }) { t1, t2, _, b ->
            val n = Game.bookWaiting()
            t1.text = "몬스터 도감" + (if (n > 0) " · 받을 것 " + n + "개" else "")
            t2.text = "잡은 몬스터 기록 · 많이 잡으면 결정 보상"
            t1.setTextColor(if (n > 0) 0xFFE6CF9A.toInt() else 0xFFF4EFE2.toInt())
            setBtn(b, if (n > 0) "열기!" else "보기", true, col = if (n > 0) 0xFFA8743A.toInt() else 0xFF2A313D.toInt())
        }
        // 7일 원정 일지 (다 받으면 사라져요)
        if (!Game.newbie() && !Journal.finished()) row(iconView(die("green", 6)), false, null, null, { journal() }) { t1, t2, _, b ->
            val n = Journal.waiting()
            t1.text = "7일 원정 일지 · " + (Journal.dayNow() + 1).coerceAtMost(7) + "일째" + (if (n > 0) " · 받을 것 " + n + "개" else "")
            t2.text = "날마다 과제가 열려요 · 7일째 큰 상"
            t1.setTextColor(if (n > 0) 0xFFE6CF9A.toInt() else 0xFFF4EFE2.toInt())
            setBtn(b, if (n > 0) "열기!" else "보기", true, col = if (n > 0) 0xFFA8743A.toInt() else 0xFF2A313D.toInt())
        }
        // 목표 보상
        row(iconView(uIcon("ico_goal") ?: die("gold", 0)), false, null, null, { if (Tree.claim()) World.banner("목표 달성! 보상 받기", 0xFFE6CF9A.toInt()) }) { t1, t2, _, b ->
            val g = Tree.goal(); val done = g.cur >= g.need
            t1.text = "목표 " + (Tree.goalN + 1) + " · " + g.txt
            t2.text = "진행 " + Game.fmt(min(g.cur, g.need)) + "/" + Game.fmt(g.need) + " · 결정 " + g.cry.toInt() + " + " + Tree.BR.first { it.c == g.essC }.nm + " 정수 " + g.ess.toInt()
            t1.setTextColor(if (done) 0xFFE6CF9A.toInt() else 0xFFF4EFE2.toInt())
            setBtn(b, if (done) "받기!" else Math.round(100 * min(1.0, g.cur / g.need)).toString() + "%", done, col = 0xFFA8743A.toInt())
            lastGoal?.let { gv -> val want = if (done) 1 else 0; if (gv.tag != want) { gv.tag = want; gv.background = upCard(done); gv.setPadding(dpi(8f), dpi(7f), dpi(8f), dpi(7f)) } }
        }
        lastGoal = lastCard
        mulBar("훈련")
        // 훈련 = 주사위 색: 공격 불꽃, 체력 서리, 속도 번개, 골드 경험치
        val dice = listOf(die("red", 1), die("blue", 2), die("yellow", 3), die("xp", 0))
        for (i in 0..3) {
            row(iconView(uIcon("ico_t" + i) ?: dice[i]), false, null, null, {
                val (k, c) = Game.plan(i, mul)
                buyTrain(i, k, c)
            }) { t1, t2, _, b ->
                t1.text = Game.UPS[i].nm + "  Lv " + Game.lv[i]; t2.text = Game.eff(i); if (i == 0) trainBtn = b
                if (Game.maxed(i)) setBtn(b, "최대", false, true)
                else { val (k, c) = Game.plan(i, mul); setBtn(b, Game.fmt(c) + "\n+" + k + " 강화", Game.gold >= c) }
            }
        }
        // 구역 수련: 6~11구역 보스를 잡으면 하나씩 열려요. 다음 것 하나만 잠긴 채로 보여요
        if (!Game.newbie() && !Game.easy) {
            header("구역 수련 · 보스를 잡으면 하나씩 열려요", null, null)
            for (k in Game.ZUPS.indices) {
                val u = Game.ZUPS[k]
                if (Game.zOpen(k)) row(iconView(uIcon("ico_z" + k) ?: die("purple", k + 1)), false, null, null, {
                    val (n, c) = Game.zPlan(k, mul)
                    if (!Game.zMaxed(k) && Game.gold >= c) { Game.gold -= c; World.goldShown = Game.gold; Game.zl[k] += n; Daily.add(1, n); Game.save() }
                }) { t1, t2, _, b ->
                    t1.text = u.nm + "  Lv " + Game.zl[k]; t2.text = Game.zEff(k)
                    if (Game.zMaxed(k)) setBtn(b, "최대", false, true) else { val (n, c) = Game.zPlan(k, mul); setBtn(b, Game.fmt(c) + "\n+" + n + " 강화", Game.gold >= c) }
                }
                else if (k == Game.zNext()) row(iconView(uIcon("ico_z" + k) ?: die("purple", k + 1)).apply { alpha = .35f }, false, null, null, { }) { t1, t2, _, b ->
                    t1.text = u.nm; t2.text = u.need.toString() + "구역 보스를 잡으면 열려요 · " + u.what + " UP"
                    t1.setTextColor(0xFF8D8A99.toInt()); setBtn(b, "잠김", false)
                }
            }
            // 원정의 힘 (13구역에 들어설 때, 그 뒤 6구역마다)
            row(iconView(uIcon("ico_tower") ?: die("gold", 6)).apply { if (Game.laps() == 0) alpha = .35f }, false, null, null, { }) { t1, t2, _, b ->
                val n = Game.laps()
                if (n == 0) { t1.text = "원정의 힘"; t2.text = "12구역 문지기를 넘어 13구역에 들어서면 1단계 · 사라지지 않아요"; t1.setTextColor(0xFF8D8A99.toInt()); setBtn(b, "잠김", false) }
                else { t1.text = "원정의 힘 " + n + "단계"; t2.text = "공격·체력·골드 +" + n * 5 + "% · " + Game.nextLapZone() + "구역에 닿으면 +" + (n + 1) * 5 + "%"; t1.setTextColor(0xFFE6CF9A.toInt()); setBtn(b, "영원히", false, true) }
            }
        }
        row(iconView(crop("h/bolt_pt", 48, 0, 0)), false, null, null, { setWallpaper() }) { t1, t2, _, b ->
            t1.text = "배경화면으로 쓰기"; val on = wallOn(); t2.text = if (on) "지금 홈 화면에서 싸우는 중이에요" else "홈 화면에서 계속 걸어가며 싸워요"; setBtn(b, if (on) "쓰는 중" else "설정", true, col = 0xFF263650.toInt())
        }
    }

    /** 영웅 그림: 기본은 전신(서 있는 모습)을 잘라 칸 가운데에 둬요. 프로필 초상화만 face=true 로 얼굴 그림(_pt)을 써요.
     *  같은 그림을 여러 칸이 같이 쓰면 크기가 서로 덮여 그림이 잘리거나 사라져서(호야 안 보이던 버그), 칸마다 새 사본을 줘요 */
    private val heroIconCache = HashMap<String, BitmapDrawable?>()
    private fun fresh(d: BitmapDrawable?): BitmapDrawable? = (d?.constantState?.newDrawable(resources)?.mutate() as? BitmapDrawable)?.apply { paint.isFilterBitmap = false } ?: d
    private fun cropFull(bm: Bitmap, cell: Int, p: Paint? = null): BitmapDrawable? {
        val px = IntArray(cell * cell); bm.getPixels(px, 0, cell, 0, 0, cell, cell)
        var x0 = cell; var y0 = cell; var x1 = -1; var y1 = -1
        for (y in 0 until cell) for (x in 0 until cell) if ((px[y * cell + x] ushr 24) > 24) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y }
        if (x1 < 0) return null
        val w = x1 - x0 + 1; val hh = y1 - y0 + 1; val sz = maxOf(w, hh) + 2
        val out = Bitmap.createBitmap(sz, sz, Bitmap.Config.ARGB_8888)
        val top = (sz - hh) / 2 + (if (w > hh) (sz - hh) / 5 else 0)   // 가운데, 옆으로 긴 몬스터는 살짝 아래 (땅에 서 있게)
        Canvas(out).drawBitmap(bm, android.graphics.Rect(x0, y0, x1 + 1, y1 + 1), android.graphics.Rect((sz - w) / 2, top, (sz - w) / 2 + w, top + hh), p)
        return BitmapDrawable(resources, out).apply { paint.isFilterBitmap = false }
    }
    private fun heroIcon(h: Data.Hero, face: Boolean = false): BitmapDrawable? {
        val key = h.id + (if (Game.tf.contains(h.id)) "2" else "")
        val skin = Game.skinOn[h.id] ?: 0
        return fresh(heroIconCache.getOrPut(key + (if (skin > 0) "_s" + skin else "") + (if (face) "_face" else "")) {
            if (face) {
                if (skin > 0) Sprites["h/" + h.id + "_s" + skin + "_pt"]?.let { return@getOrPut BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }
                if (skin == 0) Sprites["h/" + key + "_pt"]?.let { return@getOrPut BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }
            }
            val bm = (if (skin > 0) Sprites["h/" + key + "_s" + skin + "_idle"] ?: Sprites["h/" + h.id + "_s" + skin + "_idle"] else null) ?: Sprites["h/" + key + "_idle"] ?: return@getOrPut null
            cropFull(bm, bm.height / 4)
        })
    }

    /** 아직 없는 영웅: 검은 그림자 + 물음표 */
    private fun lockIcon(h: Data.Hero): BitmapDrawable? = fresh(heroIconCache.getOrPut(h.id + "_lock") {
        val bm = Sprites["h/" + h.id + "_idle"] ?: return@getOrPut null
        val cell = bm.height / 4; val k = 4
        val out = Bitmap.createBitmap(cell * k, cell * k, Bitmap.Config.ARGB_8888); val cv = Canvas(out)
        val p = Paint().apply { isFilterBitmap = false; colorFilter = android.graphics.PorterDuffColorFilter(0xFF0B0910.toInt(), android.graphics.PorterDuff.Mode.SRC_IN) }
        cv.drawBitmap(bm, android.graphics.Rect(0, 0, cell, cell), android.graphics.Rect(0, 0, cell * k, cell * k), p)
        val t = Paint(Paint.ANTI_ALIAS_FLAG).apply { typeface = Sprites.title; textSize = cell * k * .42f; textAlign = Paint.Align.CENTER }
        t.style = Paint.Style.STROKE; t.strokeWidth = cell * k * .06f; t.color = 0xFF0B0910.toInt(); cv.drawText("?", cell * k / 2f, cell * k * .72f, t)
        t.style = Paint.Style.FILL; t.color = 0xFFD8D2EC.toInt(); cv.drawText("?", cell * k / 2f, cell * k * .72f, t)
        BitmapDrawable(resources, out).apply { paint.isFilterBitmap = false }
    })
    private fun hIcon(h: Data.Hero) = if (Game.owned.contains(h.id)) heroIcon(h) else lockIcon(h)

    /** 부대 5자리 (영웅 2 + 몬스터 3): 칸을 누르면 행진 대형이 열려요 */
    private fun partyBar() {
        header("부대 " + Game.party.size + "/5 · 영웅 2 + 몬스터 3", "행진 대형") { formation(0) }
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val hn = Game.typeN(false)
        for (i in 0 until 5) {
            val h = Game.party.getOrNull(i)?.let { Data.heroById[it] }
            val heroSeat = h == null && i - Game.party.size < Game.HERO_MAX - hn   // 빈 칸은 영웅 자리부터 보여요
            val cell = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL; background = nine(if (h != null) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(2f), dpi(5f), dpi(2f), dpi(6f)) }
            cell.addView(tv(10.5f, 0xFFE6CF9A.toInt()).apply { gravity = Gravity.CENTER; text = if (i == 0) "1 · 대표" else (i + 1).toString() }, LinearLayout.LayoutParams(-1, -2))
            cell.addView(ImageView(this).apply { setImageDrawable(if (h != null) heroIcon(h) else flatIcon("empty")); scaleType = ImageView.ScaleType.FIT_CENTER; if (h == null) alpha = .45f }, LinearLayout.LayoutParams(dpi(40f), dpi(40f)).apply { topMargin = dpi(2f) })
            cell.addView(tv(11f, if (h != null) Color.WHITE else 0xFF8E95A3.toInt()).apply { gravity = Gravity.CENTER; text = h?.nm ?: if (heroSeat) "영웅 자리" else "몬스터 자리"; setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }, LinearLayout.LayoutParams(-1, -2))
            cell.setOnClickListener { formation(i) }
            bar.addView(cell, LinearLayout.LayoutParams(0, -2, 1f).apply { if (i < 4) rightMargin = dpi(3f) })
        }
        list.addView(bar, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(2f) })
    }
    private var fmSel = 0
    /** 행진 대형: 한 창에서 걷는 순서를 위아래로 바꾸고, 예비 동료와 교대해요 (창은 그대로 두고 안만 다시 그려요) */
    private fun formation(slot: Int) {
        fmSel = slot
        var re: (() -> Unit)? = null
        fun done(heal: Boolean) { if (heal) World.heroHp = Game.maxHp(); World.keepArt(); Game.heroVer++; Game.save(); re?.invoke() }
        // 버튼: 도트 금테 + 위가 밝은 색판. 자리는 늘 같아서 줄마다 버튼이 안 들쭉날쭉해요 (못 누르는 건 흐리게)
        fun chip(t: String, col: Int, ok: Boolean = true, on: () -> Unit) = tv(if (t.length <= 1) 15f else 13f, if (ok) Color.WHITE else 0xFF6E7480.toInt()).apply { text = t; gravity = Gravity.CENTER; typeface = Sprites.title
            background = android.graphics.drawable.LayerDrawable(arrayOf(GradientDrawable().apply { setColor(0xFF07090D.toInt()); cornerRadius = dp(5f) },
                GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(lighten(col, .18f), darken(col, .82f))).apply { cornerRadius = dp(4f); setStroke(dpi(1.5f), if (ok) 0xFFC9A85E.toInt() else 0xFF3A3F4A.toInt()) })).apply { setLayerInset(1, dpi(1f), dpi(1f), dpi(1f), dpi(2.5f)) }
            setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()); alpha = if (ok) 1f else .45f; setPadding(0, 0, 0, dpi(2f)); if (ok) setOnClickListener { on() } }
        pixDialog("행진 대형") { b, _ ->
            val p = Game.party
            if (fmSel >= p.size) fmSel = 0
            b.addView(dCard(dText("부대는 영웅 2 + 몬스터 3, 모두 5자리예요. (지금 영웅 " + Game.typeN(false) + "/2 · 몬스터 " + Game.typeN(true) + "/3)\n앞에서부터 걷는 순서예요. 4번째부터는 적도 조금씩 강해져요.", 13f, 0xFFE8D8B0.toInt())))
            for (i in 0 until min(5, p.size + 1)) { val id = p.getOrNull(i); val h = id?.let { Data.heroById[it] }
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(if (h != null && i == fmSel) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(7f), dpi(6f), dpi(7f), dpi(7f)) }
                r.addView(TextView(this).apply { text = (i + 1).toString(); typeface = Sprites.title; textSize = 20f; gravity = Gravity.CENTER; setTextColor(if (h != null) 0xFFE6CF9A.toInt() else 0xFF8C7A62.toInt()); setShadowLayer(1f, 2f, 2f, 0xFF140B05.toInt()) }, LinearLayout.LayoutParams(dpi(24f), -2))
                r.addView(iconView(if (h != null) heroIcon(h) else flatIcon("empty"), if (h != null && i == fmSel) 0xFFE6C578.toInt() else 0).apply { if (h == null) alpha = .45f }, LinearLayout.LayoutParams(dpi(42f), dpi(42f)))
                val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(8f), 0, dpi(4f), 0) }
                tx.addView(tv(14.5f, if (h != null) 0xFFE8E2D4.toInt() else 0xFF8E95A3.toInt()).apply { text = if (h != null) (if (Game.tf.contains(h.id)) h.tf else h.nm) else "비어 있음" })
                tx.addView(tv(11.5f, 0xFFB4B9C4.toInt()).apply { text = if (h != null) (if (i == 0) "대표 · 맨 앞 · " else "") + (if (Data.isMate(h.id)) "몬스터 · " + h.wn else "영웅 · " + h.cls) else "아래 예비 동료에서 출전을 눌러요" })
                r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
                if (h != null) {
                    r.addView(chip("▲", 0xFF2E4060.toInt(), i > 0) { java.util.Collections.swap(p, i, i - 1); fmSel = i - 1; done(false) }, LinearLayout.LayoutParams(dpi(38f), dpi(38f)))
                    r.addView(chip("▼", 0xFF2E4060.toInt(), i < p.size - 1) { java.util.Collections.swap(p, i, i + 1); fmSel = i + 1; done(false) }, LinearLayout.LayoutParams(dpi(38f), dpi(38f)).apply { leftMargin = dpi(4f) })
                    r.addView(chip("쉬기", 0xFF6A3A34.toInt(), p.size > 1) { p.removeAt(i); fmSel = 0; done(true) }, LinearLayout.LayoutParams(dpi(58f), dpi(38f)).apply { leftMargin = dpi(4f) })
                    r.setOnClickListener { fmSel = i; re?.invoke() }
                } else r.setOnClickListener { fmSel = i; re?.invoke() }
                b.gap(r, 5f)
            }
            // 누른 자리가 영웅 자리면 예비 영웅만, 몬스터 자리면 예비 몬스터만 보여요 (빈 자리는 남은 종류)
            val selId = p.getOrNull(fmSel)
            val wantMate = if (selId != null) Data.isMate(selId) else Game.typeN(false) >= Game.HERO_MAX
            val rest = Game.owned.filter { !Game.inParty(it) && Data.isMate(it) == wantMate }.mapNotNull { Data.heroById[it] }
            b.gap(dText((if (wantMate) "예비 몬스터 " else "예비 영웅 ") + rest.size + "명 · " + (fmSel + 1) + "번 자리와 바꿀 수 있어요", 14f, 0xFFE6CF9A.toInt()), 10f)
            if (rest.isEmpty()) b.gap(dCard(dText(if (wantMate) "쉬고 있는 몬스터 동료가 없어요.\n몬스터 도감에서 동료 도전을 해 보세요." else "쉬고 있는 영웅이 없어요.\n영웅 목록에서 새 영웅을 영입해 보세요.", 13f)), 4f)
            for (h in rest) {
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(R.drawable.pix_card); setPadding(dpi(7f), dpi(6f), dpi(7f), dpi(7f)) }
                r.addView(iconView(heroIcon(h)), LinearLayout.LayoutParams(dpi(42f), dpi(42f)))
                val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(8f), 0, dpi(4f), 0) }
                tx.addView(tv(14.5f, 0xFFE8E2D4.toInt()).apply { text = if (Game.tf.contains(h.id)) h.tf else h.nm })
                tx.addView(tv(11.5f, 0xFFB4B9C4.toInt()).apply { text = (if (Data.isMate(h.id)) "몬스터 · " + h.wn else "영웅 · " + h.cls) + " · 쉬는 중" })
                r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
                val mt = Data.isMate(h.id); val join = Game.canJoin(h.id)
                val at = if (p.getOrNull(fmSel)?.let { Data.isMate(it) } == mt) fmSel else p.indexOfLast { Data.isMate(it) == mt }   // 같은 종류끼리만 교대
                r.addView(chip(if (join) "출전" else (at + 1).toString() + "번과 교대", 0xFF3F6E58.toInt()) { if (join) { p.add(h.id); fmSel = p.size - 1 } else if (at >= 0) { p[at] = h.id; fmSel = at }; done(true) }, LinearLayout.LayoutParams(dpi(142f), dpi(38f)))
                b.gap(r, 5f)
            }
        }
        re = lastRefill
    }

    /** 몬스터 얼굴 그림: 아직 못 잡은 몬스터는 검은 그림자 */
    private fun monIcon(k: String, known: Boolean): BitmapDrawable? = fresh(heroIconCache.getOrPut("mon_" + k + (if (known) "" else "_x")) {
        val bm = Sprites["m/" + k + "_walk"] ?: return@getOrPut null
        cropFull(bm, bm.height / 4, Paint().apply { isFilterBitmap = false; if (!known) colorFilter = android.graphics.PorterDuffColorFilter(0xFF0B0910.toInt(), android.graphics.PorterDuff.Mode.SRC_IN) })
    })

    /** 몬스터 도감: 가 본 구역의 몬스터와 잡은 수, 보상 받기 (못 잡은 몬스터와 못 가 본 구역은 숨겨요) */
    private fun bookDlg() {
        var re: (() -> Unit)? = null
        fun got(n: Int) { if (n > 0) { toast("결정 +" + n); Game.save(); refresh(); re?.invoke() } }
        pixDialog("몬스터 도감") { b, _ ->
            val all = Game.bookAll(); val seen = all.count { Game.bookN(it.first) > 0 }
            b.addView(dCard(dText("잡은 몬스터가 여기에 적혀요.\n많이 잡을수록 결정을 받아요. (찾은 몬스터 " + seen + " / " + all.size + "종)", 13f, 0xFFE8D8B0.toInt())))
            if (Game.bookWaiting() > 0) b.gap(dOpt("받을 수 있는 보상 모두 받기", 0xFFA8743A.toInt()) { got(all.sumOf { Game.bookClaim(it.first, it.third) }) }, 6f)
            var hidden = 0
            for ((zi, z) in World.ZONES.withIndex()) {
                val ms = z.n.map { Triple(it.first, it.second, 'n') } + Triple(z.e.first, z.e.second, 'e') + Triple(z.b.first, z.b.second, 'b')
                if (zi > Game.zone && ms.none { Game.bookN(it.first) > 0 }) { hidden++; continue }
                b.gap(dText(World.zLabel(zi), 14f, 0xFFE6CF9A.toInt()), 10f)
                for ((k, nm, kind) in ms) { val n = Game.bookN(k); val g = Game.bookGot[k] ?: 0; val can = Game.bookCan(k, kind)
                    val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(if (can) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(7f), dpi(6f), dpi(7f), dpi(7f)) }
                    r.addView(iconView(monIcon(k, n > 0), if (kind == 'b') 0xFFFF7A6E.toInt() else if (kind == 'e') 0xFFC9A2FF.toInt() else 0), LinearLayout.LayoutParams(dpi(42f), dpi(42f)))
                    val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(8f), 0, dpi(4f), 0) }
                    tx.addView(tv(14.5f, if (n > 0) 0xFFE8E2D4.toInt() else 0xFF8E95A3.toInt()).apply { text = (if (n > 0) nm else "???") + (if (kind == 'b') " · 보스" else if (kind == 'e') " · 정예" else "") })
                    tx.addView(tv(11.5f, 0xFFB4B9C4.toInt()).apply { text = if (g >= 3) "잡은 수 " + n + " · 보상을 모두 받았어요" else "잡은 수 " + n + " / " + Game.BOOK_NEED[kind]!![g] + " · 보상 결정 " + Game.BOOK_CRY[kind]!![g] })
                    if (kind == 'n' && n > 0) { val own = Game.owned.contains("m_" + k)
                        tx.addView(tv(11.5f, if (own) 0xFF7EE08A.toInt() else if (n >= Game.MATE_NEED) 0xFFE6CF9A.toInt() else 0xFF8E95A3.toInt()).apply { text = if (own) "동료가 됐어요" else if (n >= Game.MATE_NEED) "동료 도전 중 · 잡을 때마다 1%" else "동료 도전까지 " + (Game.MATE_NEED - n) + "마리" }) }
                    r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
                    r.addView(tv(13f, if (can) Color.WHITE else 0xFFB8A890.toInt()).apply { text = if (g >= 3) "완료" else if (can) "받기" else (g + 1).toString() + "단계"; gravity = Gravity.CENTER; background = pill(if (can) 0xFF574878.toInt() else 0xFF2E333C.toInt()); setPadding(dpi(11f), dpi(8f), dpi(11f), dpi(9f)); setOnClickListener { if (can) got(Game.bookClaim(k, kind)) } })
                    b.gap(r, 5f)
                }
            }
            if (hidden > 0) b.gap(dCard(dText("아직 못 가 본 곳이 " + hidden + "곳 더 있어요", 13f, 0xFF8E95A3.toInt())), 10f)
        }
        re = lastRefill
    }

    /** 새 동료를 영입하면 한 번 크게 보여 줘요 */
    private fun newHero(h: Data.Hero, after: (() -> Unit)? = null) {
        val dlg = pixDialog("새로운 동료!", "확인") { b, d ->
            val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL; background = nine(R.drawable.pix_card_gold); setPadding(dpi(10f), dpi(12f), dpi(10f), dpi(14f)) }
            // 그림 뒤에 둥근 금빛과 얇은 고리 (참고 화면처럼)
            val glow = android.graphics.drawable.GradientDrawable().apply { shape = android.graphics.drawable.GradientDrawable.OVAL; gradientType = android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT; gradientRadius = dp(78f); colors = intArrayOf(0x88FFC94A.toInt(), 0x22FFC94A, 0x00000000) }
            val ring = android.graphics.drawable.GradientDrawable().apply { shape = android.graphics.drawable.GradientDrawable.OVAL; setColor(0); setStroke(dpi(1f), 0x99FFD76A.toInt(), dp(3f), dp(4f)) }
            val fr = FrameLayout(this)
            fr.addView(View(this).apply { background = glow }, FrameLayout.LayoutParams(dpi(156f), dpi(156f), Gravity.CENTER))
            fr.addView(View(this).apply { background = ring }, FrameLayout.LayoutParams(dpi(140f), dpi(140f), Gravity.CENTER))
            fr.addView(ImageView(this).apply { setImageDrawable(heroIcon(h)); scaleType = ImageView.ScaleType.FIT_CENTER }, FrameLayout.LayoutParams(dpi(104f), dpi(104f), Gravity.CENTER))
            box.addView(fr, LinearLayout.LayoutParams(-1, dpi(160f)))
            box.addView(TextView(this).apply { text = h.nm; typeface = Sprites.title; textSize = 25f; gravity = Gravity.CENTER; setTextColor(0xFFE8E2D4.toInt()); setShadowLayer(1f, 2f, 2f, 0xFF140B05.toInt()) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(4f) })
            box.addView(tv(13f, 0xFFB4B9C4.toInt()).apply { text = h.cls; gravity = Gravity.CENTER; background = nine(R.drawable.pix_slot); setPadding(dpi(12f), dpi(5f), dpi(12f), dpi(6f)) }, LinearLayout.LayoutParams(-2, -2).apply { topMargin = dpi(7f) })
            box.addView(TextView(this).apply { text = h.bonus; typeface = Sprites.title; textSize = 17f; gravity = Gravity.CENTER; setTextColor(0xFFE6CF9A.toInt()); setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(9f) })
            if (Data.isMate(h.id)) box.addView(dText("공격 · " + h.ua + "\n" + h.uad, 12.5f, 0xFFE8E2D4.toInt()).apply { gravity = Gravity.CENTER; background = nine(R.drawable.pix_slot); setPadding(dpi(10f), dpi(6f), dpi(10f), dpi(7f)) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(7f) })
            val at = Game.party.indexOf(h.id)
            box.addView(dText(if (at >= 0) "부대에 합류했어요. " + (at + 1) + "번 자리로 바로 출전!" else "부대에 합류했어요. 지금은 예비 동료예요", 13f, if (at >= 0) 0xFF9EF07A.toInt() else 0xFFB4B9C4.toInt()).apply { gravity = Gravity.CENTER }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(6f) })
            b.addView(box)
            if (Data.isMate(h.id)) b.gap(dOpt("장비 끼워 주기", 0xFF263650.toInt()) { d.dismiss(); Game.gearHero = h.id; Game.invVer++; tab = 2; paintTabs(); buildList(); scroll.scrollTo(0, 0) }, 8f)
            if (at < 0 && after == null) b.gap(dOpt("행진 대형에서 출전시키기", 0xFF3F6E58.toInt()) { d.dismiss(); formation(0) }, 6f)
        }
        if (after != null) dlg.setOnDismissListener { after() }
    }

    private var upHero = ""
    /** 동료 강화: 출전 영웅을 고르고 네 능력에 점수를 찍어요 (− 로 공짜로 되돌림) */
    private fun heroUp() {
        if (Game.party.isEmpty()) return
        if (!Game.party.contains(upHero)) upHero = Game.party[0]
        header("동료 강화 · 영웅 레벨이 오를 때마다 영웅별 5점", null, null)
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for ((i, id) in Game.party.withIndex()) { val h = Data.heroById[id] ?: continue; val on = id == upHero
            val cell = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = if (on) nine(R.drawable.pix_card_gold) else nine(R.drawable.pix_card); setPadding(dpi(6f), dpi(5f), dpi(6f), dpi(5f)) }
            cell.addView(ImageView(this).apply { setImageDrawable(heroIcon(h)); scaleType = ImageView.ScaleType.FIT_CENTER }, LinearLayout.LayoutParams(dpi(if (Game.party.size <= 3) 36f else 28f), dpi(if (Game.party.size <= 3) 36f else 28f)))
            val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(if (Game.party.size <= 3) 5f else 2f), 0, 0, 0) }
            val wide = Game.party.size <= 3
            if (wide) tx.addView(tv(13f, 0xFFE8E2D4.toInt()).apply { text = h.nm })
            val left = tv(11f, 0xFF9EF07A.toInt()); tx.addView(left)
            rows.add { val l = Game.ptsLeft(id); left.text = if (l > 0) (if (wide) "남은 " else "") + l + "점" else if (wide) "다 찍음" else "0점"; left.setTextColor(if (l > 0) 0xFF9EF07A.toInt() else 0xFF8E95A3.toInt()) }
            cell.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
            cell.setOnClickListener { upHero = id; buildList() }
            bar.addView(cell, LinearLayout.LayoutParams(0, -2, 1f).apply { if (i > 0) leftMargin = dpi(4f) })
        }
        list.addView(bar)
        val id = upHero; val h = Data.heroById[id] ?: return
        row(iconView(heroIcon(h)), false, null, null, { Game.ptReset(id) }) { t1, t2, _, b ->
            t1.text = "LV. " + Game.hl + " · " + h.nm; t2.text = "남은 점수 " + Game.ptsLeft(id) + " / " + Game.ptsMax()
            setBtn(b, "모두\n되돌리기", Game.ptsLeft(id) < Game.ptsMax(), col = 0xFF4A2E32.toInt())
        }
        // 참고 화면 모양: 왼쪽 큰 −, 가운데 이름·"레벨 n"·지금 값 → 다음 값, 오른쪽 큰 +
        val cols = arrayOf("red", "yellow", "green", "purple")
        for (i in 0 until 4) {
            val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            val minus = btn("−", 0xFFB0703A.toInt(), Color.WHITE, 22f)
            val plus = btn("+", 0xFFA8743A.toInt(), Color.WHITE, 22f)
            val mid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; background = nine(R.drawable.pix_card); setPadding(dpi(10f), dpi(6f), dpi(8f), dpi(7f)) }
            val top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            top.addView(ImageView(this).apply { setImageDrawable(die(cols[i], i + 2)) }, LinearLayout.LayoutParams(dpi(16f), dpi(16f)).apply { rightMargin = dpi(5f) })
            top.addView(tv(13f, 0xFFE8E2D4.toInt()).apply { text = Game.PT_NAMES[i] }, LinearLayout.LayoutParams(0, -2, 1f))
            val lvT = tv(11.5f, 0xFFFFB36B.toInt()).apply { background = nine(R.drawable.pix_slot); setPadding(dpi(7f), dpi(2f), dpi(7f), dpi(3f)) }
            top.addView(lvT)
            val valT = TextView(this).apply { typeface = Sprites.title; textSize = 16f; maxLines = 1; setTextColor(0xFFE6CF9A.toInt()); setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }
            mid.addView(top); mid.addView(valT, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(2f) })
            r.addView(minus, LinearLayout.LayoutParams(dpi(46f), dpi(50f)))
            r.addView(mid, LinearLayout.LayoutParams(0, -2, 1f).apply { leftMargin = dpi(5f); rightMargin = dpi(5f) })
            r.addView(plus, LinearLayout.LayoutParams(dpi(46f), dpi(50f)))
            minus.setOnClickListener { Game.ptAdd(id, i, -1); refresh() }
            plus.setOnClickListener { if (!Game.ptAdd(id, i, 1)) toast("남은 점수가 없어요. 영웅 레벨이 오르면 생겨요"); refresh() }
            fun show(n: Int): String = when (i) {
                0 -> "+" + n + "%"
                1 -> String.format("%.3f", 1 + n * Game.PT_STEP[1] / 100)
                2 -> String.format("%.2f%%", 12 + (Dice.crit(id) + Tree.f("g1")) * 100 + n * Game.PT_STEP[2])
                else -> String.format("%.1f%%", 200 + n * Game.PT_STEP[3])
            }
            rows.add { val n = Game.pts(id, i)
                lvT.text = "레벨 " + n; valT.text = show(n) + "  →  " + show(n + 1)
                minus.alpha = if (n > 0) 1f else .6f; plus.alpha = if (Game.ptsLeft(id) > 0) 1f else .45f }
            list.addView(r, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(5f) })
        }
    }
    private fun buildHeroes() {
        partyBar()
        heroUp()
        addDoll()
        run {
            val ic = ImageView(this).apply { scaleType = ImageView.ScaleType.FIT_CENTER
                val hb = Data.heroById[Game.pfId()]?.let { heroIcon(it, true) }; val fb = Sprites["f/" + Game.pfFrame.coerceIn(0, Game.FRAMES.size - 1)]
                setImageDrawable(if (fb == null) hb else android.graphics.drawable.LayerDrawable(arrayOf(nine(R.drawable.pix_slot), hb ?: ColorDrawable(0), BitmapDrawable(resources, fb))).apply { val q = dpi(9f); setLayerInset(0, q, q, q, q); setLayerInset(1, q + dpi(1f), q + dpi(1f), q + dpi(1f), q + dpi(1f)); setLayerInset(2, -dpi(4f), -dpi(4f), -dpi(4f), -dpi(4f)) }) }
            row(ic, false, null, null, { profile() }) { t1, t2, _, b ->
                t1.text = "내 프로필"; t2.text = "초상화와 테두리를 골라요. 전투 화면 왼쪽 위에 보여요"
                setBtn(b, "꾸미기", true, col = 0xFF574878.toInt())
            }
            val sic = iconView(Sprites["h/" + Game.pfId() + "_s3_pt"]?.let { BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }, 0xFFC9A2FF.toInt())
            row(sic, false, null, null, { skins() }) { t1, t2, _, b ->
                t1.text = "스킨 옷장 · " + Game.skinOwned.size + "/" + Skins.COUNT + "벌"; t2.text = "결정으로 사요. 가진 만큼 공격력·골드 영구 증가 (지금 +" + Game.skinPct() + "%)"
                setBtn(b, "열기", true, col = 0xFF574878.toInt())
            }
        }
        header("영웅과 몬스터 동료 · 이름을 누르면 자세히", null, null)
        val order = (Data.heroes + Data.mates.filter { Game.owned.contains(it.id) }).sortedWith(compareBy({ if (Game.inParty(it.id)) Game.party.indexOf(it.id) else 99 }, { if (Game.owned.contains(it.id)) 0 else 1 }, { meetOrder(it.id) }))
        for (h in order) {
            val id = h.id
            val pic = iconView(hIcon(h), if (Game.inParty(id)) 0xFFE6C578.toInt() else 0)
            row(pic, true, { if (Game.owned.contains(id)) detail(h) else meetInfo(h) }, {
                if (!Game.owned.contains(id)) return@row
                if (Game.inParty(id)) { if (Game.party.size > 1) Game.party.remove(id) }
                else if (Game.canJoin(id)) Game.party.add(id) else { toast(if (Data.isMate(id)) "몬스터 자리 3개가 다 찼어요. 교대할 동료를 골라요" else "영웅 자리 2개가 다 찼어요. 교대할 동료를 골라요"); formation(0); return@row }
                World.heroHp = Game.maxHp(); World.keepArt(); Game.heroVer++; Game.save()
            }, {
                if (!Game.owned.contains(id)) { meetInfo(h)
                } else if (Game.pr(id) < 5) {
                    val c = Game.promoCost(h)
                    if (Game.crystals >= c) { Game.crystals -= c; Game.promo[id] = Game.pr(id) + 1; if (Game.inParty(id)) World.promoFx(id, false); World.banner(h.nm + " 승급 " + Game.pr(id) + "단계", 0xFFC9A2FF.toInt()); Game.heroVer++; Game.save() }
                } else if (Game.st(id) < 3) {
                    val c = Game.starCost(h)
                    if (Game.crystals >= c) { Game.crystals -= c; Game.stars[id] = Game.st(id) + 1; World.banner(h.nm + " ★" + Game.st(id), 0xFFE6CF9A.toInt()); Game.heroVer++; Game.save() }
                }
            }) { t1, t2, a, b ->
                val own = Game.owned.contains(id); val p = Game.pr(id); val st = Game.st(id)
                t1.text = if (!own) (if (Meet.road(id) != null) "??? · 길에서 만나요" else "??? · 주사위로 불러요") else (if (Game.tf.contains(id)) h.tf else h.nm) + " · " + h.cls + (if (st > 0) " " + "★".repeat(st) else "")
                val pv0 = pic as? Portrait; pv0?.let { pv -> pv.badge = if (Game.inParty(id)) (Game.party.indexOf(id) + 1).toString() else null; val e = if (Game.inParty(id)) 0xFFE6C578.toInt() else 0; if (pv.edge != e) { pv.edge = e; pv.invalidate() } }   // 출전 번호는 초상화 위 금빛 동그라미
                t1.setTextColor(if (Game.tf.contains(id)) 0xFFE6CF9A.toInt() else 0xFFF4EFE2.toInt())
                t2.text = when {
                    !own -> meetLine(id)
                    p < 5 -> "승급 " + p + "/5 · " + h.ua + " · " + h.bonus
                    Data.isMate(id) -> "몬스터 · " + h.wn + " · " + h.bonus
                    !Game.tf.contains(id) -> "변신: " + h.ct + " (" + Game.fmt(Game.progress(h)) + "/" + Game.fmt(Game.need(h)) + ")" + (if (!Game.inParty(id)) " · 출전해야 쌓여요" else "")
                    else -> h.tf + ": " + h.sk
                }
                if (a != null) { a.visibility = if (own) View.VISIBLE else View.INVISIBLE; setBtn(a, if (Game.inParty(id)) "빼기" else "출전", !(Game.inParty(id) && Game.party.size <= 1), col = if (Game.inParty(id)) 0xFF5A3A6B.toInt() else 0xFF263650.toInt()) }
                when {
                    !own -> { val r = Meet.road(id); val c = Meet.colorOf(id); setBtn(b, if (r != null) (if (Meet.active()?.id == id) "부탁\n들어주기" else (r.z + 1).toString() + "구역\n에서") else "부름\n" + (if (c != null && Meet.waiting(c) == id) (Meet.call[c] ?: 0) else 0) + "/" + Meet.CALL_NEED, false, true) }
                    p < 5 -> { val c = Game.promoCost(h); setBtn(b, "승급 " + (p + 1) + "\n결정 " + Game.fmt(c), Game.crystals >= c, col = 0xFF574878.toInt()) }
                    st < 3 -> { val c = Game.starCost(h); setBtn(b, "별 ★" + (st + 1) + "\n결정 " + Game.fmt(c), Game.crystals >= c, col = 0xFF8A6B1E.toInt()) }
                    else -> setBtn(b, "최고", false, true)
                }
            }
        }
    }

    /** 영웅 만나기 순서: 지금 부탁 중인 영웅 → 길 영웅(구역 순) → 주사위 영웅(다음 차례 먼저) */
    private fun meetOrder(id: String): Int {
        Meet.road(id)?.let { r -> return if (Meet.active()?.id == id) 0 else 1 + r.z }
        val c = Meet.colorOf(id) ?: return 99
        return 20 + (if (Meet.waiting(c) == id) 0 else 20) + Meet.CALL.keys.indexOf(c)
    }
    private fun meetLine(id: String): String {
        Meet.road(id)?.let { r -> return if (Meet.active()?.id == id) "지금 부탁: " + Meet.ask(r) + Meet.progTxt(r)
            else if (r.z <= Game.zone) "앞의 부탁을 들어주면 차례가 와요" else (r.z + 1).toString() + "구역 " + World.ZONES[r.z].nm + "에서 만나요" }
        val c = Meet.colorOf(id) ?: return ""
        val f = Dice.FACES[c]!!
        return if (Meet.waiting(c) == id) f.el + " 주사위 부름 " + (Meet.call[c] ?: 0) + "/" + Meet.CALL_NEED + " · 같은 색 페어 +1, 트리플 +3"
            else f.el + " 주사위로 불러요 · 앞 영웅 다음 차례"
    }
    private fun meetInfo(h: Data.Hero) {
        pixDialog("아직 못 만난 영웅", "확인") { b, _ ->
            val r = Meet.road(h.id)
            val t = if (r != null) "길에서 만나는 영웅이에요.\n" + (r.z + 1) + "구역 " + World.ZONES[r.z].nm + "에 들어서면\n부탁이 생겨요.\n부탁을 들어주면 합류해요.\n\n부탁: " + Meet.ask(r)
                else { val c = Meet.colorOf(h.id); val f = c?.let { Dice.FACES[it] }
                    "주사위로 부르는 영웅이에요.\n보스·피버 주사위에서 " + (f?.el ?: "") + " 색이 나오면\n부름 칸이 차요. (페어 +1, 트리플 +3,\n황금은 모든 색)\n" + Meet.CALL_NEED + "칸이 차면 찾아와요." }
            b.gap(dCard(dText(t, 15f).apply { gravity = Gravity.CENTER }), 0f)
        }
    }
    private fun detail(h: Data.Hero) {
        val msg = StringBuilder()
        msg.append("무기: ").append(h.wn).append(" (").append(h.wtk).append(if (h.aoe) ", 범위 공격" else ", 한 마리 공격").append(")\n")
        msg.append("보너스: ").append(h.bonus).append("\n\n")
        msg.append(if (Data.isMate(h.id)) "고유 공격 · " else "고유 특성 · ").append(h.ua).append("\n").append(h.uad).append("\n\n")
        if (Data.isMate(h.id)) msg.append("몬스터 동료는 변신이 없어요.\n대신 승급 값이 싸요.")
        else msg.append("변신 · ").append(h.tf).append("\n조건: 승급 5단계 뒤 ").append(h.ct).append("\n기술 (전투 중 자동 사용): ").append(h.sk)
        msg.append("\n\n승급 1~4단계: 단계마다 피해 +3%, 체력 +5%\n별 ★: " + (if (Data.isMate(h.id)) "기술 +10%" else "변신 기술 +10%, 변신 조건 10% 쉬워짐"))
        pixDialog(h.nm + " · " + h.cls) { b, _ ->
            val top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            top.addView(iconView(hIcon(h), 0xFFE6C578.toInt()), LinearLayout.LayoutParams(dpi(60f), dpi(60f)))
            top.addView(dText(if (h.line.isNotEmpty()) "\"" + h.line + "\"" else h.cls, 14f, 0xFFE8D8B0.toInt()).apply { setPadding(dpi(10f), 0, 0, 0) })
            b.addView(top)
            for (part in msg.toString().split("\n\n")) b.gap(dCard(dText(part, 14f)), 5f)
        }
    }

    // ---------- 정수 스킬 트리 ----------
    private var builtTree = -1; private var treeBr = 0; private var lastGoal: LinearLayout? = null
    private fun dieIcon(c: String, eye: Int) = Sprites[if (c == "gold" || c == "xp") "d/$c" else "d/${c}_$eye"]?.let { BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }
    private fun flatIcon(c: String) = Sprites["d/flat_" + c]?.let { BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }
    private fun buildTree() {
        header("패시브 · 파티 전체에 늘 적용 (영웅 기술과 별개)", "도움말") { help("tree") }
        list.addView(tv(12.5f, 0xFFE8D8B0.toInt()).apply { text = "정수 = 패시브를 올리는 재료예요. 주사위에서 나온 색대로 모여요\n위 숫자는 색깔마다 가진 개수예요. 칸을 눌러 보세요"; maxLines = 3; maxLines = 2; ellipsize = null; setPadding(dpi(2f), 0, 0, dpi(3f)) })
        list.addView(TreeBoard(this), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(2f) })
        // 고른 칸의 설명과 배우기 단추
        val ic = iconView(null); var shown = ""
        row(ic, false, null, null, { val n = Tree.byKey[treeSel] ?: return@row; val br = Tree.BR.first { it.c == n.c }
            if (Tree.buy(n)) World.banner(n.nm + " Lv " + Tree.L(n.k) + "!", br.col)
            else if (!Tree.open(n)) toast("잠긴 칸이에요. 바로 위 칸을 Lv3까지 올리면 열려요")
            else if (Tree.L(n.k) < n.max) toast(br.nm + " 정수가 모자라요. 주사위에서 " + br.nm + " 색이 나오면 모여요") }) { t1, t2, _, b ->
            val n = Tree.byKey[treeSel] ?: return@row; val br = Tree.BR.first { it.c == n.c }; val l = Tree.L(n.k); val open = Tree.open(n)
            if (shown != n.k) { shown = n.k; ic.setImageDrawable(dieIcon(br.c, n.tier + 1)) }
            t1.text = br.nm + " " + (n.tier + 1) + "단계 · " + n.nm + "  Lv " + l + "/" + n.max; t1.setTextColor(br.col)
            t2.text = if (!open) "잠김 · 바로 위 칸을 Lv3까지 올리면 열려요\n" + Tree.desc(n, 1) else if (l == 0) Tree.desc(n, 1) else if (l >= n.max) Tree.desc(n) else Tree.desc(n) + " → " + Tree.desc(n, l + 1).replace(Regex("^.*?([+-]?[0-9.]+%).*$"), "$1")
            when {
                l >= n.max -> setBtn(b, "최고", false, true)
                else -> { val c = Tree.cost(n); val ok = open && Tree.has(n.c) >= c
                    setBtn(b, (if (!open) "잠김" else if (!ok) "모자라요" else if (l == 0) "배우기" else "+1 올리기") + "\n정수 " + Game.fmt(c) + "개", true, col = if (ok) Color.rgb(Color.red(br.col) * 5 / 10, Color.green(br.col) * 5 / 10, Color.blue(br.col) * 5 / 10) else 0xFF3A3F4A.toInt()) }
            }
        }
    }
    private var treeSel = "r1"
    /** 패시브 칸 정보 창: 설명, 지금 → 다음 값, 배우기 */
    private fun nodeInfo(k: String) {
        val n = Tree.byKey[k] ?: return; val br = Tree.BR.first { it.c == n.c }
        var re: (() -> Unit)? = null
        pixDialog(br.nm + " " + (n.tier + 1) + "단계") { b, d ->
            val l = Tree.L(n.k); val open = Tree.open(n); val c = Tree.cost(n)
            val head = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            head.addView(iconView(dieIcon(br.c, n.tier + 1), if (l > 0) br.col else 0), LinearLayout.LayoutParams(dpi(56f), dpi(56f)))
            val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(10f), 0, 0, 0) }
            tx.addView(dText(n.nm + "  Lv " + l + "/" + n.max, 17f, br.col))
            tx.addView(dText("파티 전체에 항상 적용돼요", 12.5f, 0xFFAAB0BC.toInt()))
            head.addView(tx, LinearLayout.LayoutParams(0, -2, 1f)); b.addView(head)
            b.gap(dCard(dText(if (l == 0) "배우면: " + Tree.desc(n, 1) else if (l >= n.max) "지금: " + Tree.desc(n) + "\n끝까지 올렸어요!" else "지금: " + Tree.desc(n) + "\n다음: " + Tree.desc(n, l + 1), 14.5f)), 8f)
            if (!open) b.gap(dCard(dText("잠긴 칸이에요. 바로 위 칸을 Lv3까지 올리면 열려요", 13.5f, 0xFFFF9A8A.toInt())), 6f)
            else if (l < n.max) {
                val ok = Tree.has(n.c) >= c
                b.gap(dCard(dText("필요: " + br.nm + " 정수 " + Game.fmt(c) + "개 · 가진 것 " + Game.fmt(Tree.has(n.c)) + "개" + (if (ok) "" else "\n모자라요. 주사위에서 " + br.nm + " 색이 나오면 모여요"), 13.5f, if (ok) 0xFFAAB0BC.toInt() else 0xFFFF9A8A.toInt())), 6f)
                b.gap(dOpt(if (l == 0) "배우기" else "+1 올리기", if (ok) Color.rgb(Color.red(br.col) * 5 / 10, Color.green(br.col) * 5 / 10, Color.blue(br.col) * 5 / 10) else 0xFF3A3F4A.toInt()) {
                    if (Tree.buy(n)) { World.banner(n.nm + " Lv " + Tree.L(n.k) + "!", br.col); re?.invoke() } else toast(br.nm + " 정수가 모자라요") }, 6f)
            }
        }
        re = lastRefill
    }
    /** 패시브 판: 색 갈래 6줄 x 4단계가 선으로 이어져 있어요. 칸을 누르면 아래에 설명과 배우기 단추 */
    inner class TreeBoard(c: Context) : View(c) {
        private val p = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG); private val bp = android.graphics.Paint().apply { isFilterBitmap = true }
        private val tp = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { textAlign = android.graphics.Paint.Align.CENTER; typeface = Sprites.font }
        private val r = android.graphics.RectF()
        private val headH get() = dp(40f); private val cellH get() = dp(70f)
        override fun onMeasure(w: Int, h: Int) { setMeasuredDimension(MeasureSpec.getSize(w), (headH + cellH * 4 + dp(6f)).toInt()) }
        private fun cx(i: Int) = width / 6f * (i + .5f)
        private fun cy(t: Int) = headH + cellH * t + dp(28f)
        private var tx = 0f; private var ty = 0f
        init { setOnClickListener { val i = (tx / (width / 6f)).toInt().coerceIn(0, 5); val t = ((ty - headH) / cellH).toInt()
            if (ty >= headH && t in 0..3) { treeSel = Tree.NODES.first { it.c == Tree.BR[i].c && it.tier == t }.k; invalidate(); refresh(); nodeInfo(treeSel) } } }
        // 누른 자리만 기억하고 나머지는 기본 처리에 맡겨요: 판 위에서 밀어도 목록이 잘 내려가게
        override fun onTouchEvent(e: MotionEvent): Boolean { tx = e.x; ty = e.y; return super.onTouchEvent(e) }
        override fun onDraw(c: Canvas) {
            val s = dp(23f); val tt = SystemClock.uptimeMillis()
            for ((i, b) in Tree.BR.withIndex()) {
                // 맨 위: 그 색 정수를 몇 개 가졌는지
                tp.textSize = dp(11f); tp.color = b.col; tp.setShadowLayer(1f, 2f, 2f, 0xFF140B05.toInt()); c.drawText(b.nm, cx(i), dp(13f), tp)
                tp.textSize = dp(14f); tp.color = Color.WHITE; c.drawText(Game.fmt(Tree.has(b.c)) + "개", cx(i), dp(31f), tp)
                val ns = Tree.NODES.filter { it.c == b.c }.sortedBy { it.tier }
                for (n in ns) if (n.tier > 0) {   // 이어진 선: 열렸으면 색, 잠겼으면 어둡게
                    p.style = android.graphics.Paint.Style.FILL; p.color = 0xFF140B05.toInt(); c.drawRect(cx(i) - dp(4f), cy(n.tier - 1) + s, cx(i) + dp(4f), cy(n.tier) - s, p)
                    p.color = if (Tree.open(n)) b.col else 0xFF2E333C.toInt(); c.drawRect(cx(i) - dp(2f), cy(n.tier - 1) + s, cx(i) + dp(2f), cy(n.tier) - s, p) }
                for (n in ns) { val l = Tree.L(n.k); val open = Tree.open(n); val x = cx(i); val y = cy(n.tier); val can = open && l < n.max && Tree.has(n.c) >= Tree.cost(n)
                    r.set(x - s, y - s, x + s, y + s)
                    if (can) { p.style = android.graphics.Paint.Style.FILL; p.color = ((60 + 50 * kotlin.math.abs(kotlin.math.sin(tt / 420.0))).toInt() shl 24) or (b.col and 0xFFFFFF); c.drawRoundRect(x - s - dp(5f), y - s - dp(5f), x + s + dp(5f), y + s + dp(5f), dp(7f), dp(7f), p) }
                    p.style = android.graphics.Paint.Style.FILL; p.color = 0xFF140B05.toInt(); c.drawRoundRect(x - s - dp(2f), y - s - dp(2f), x + s + dp(2f), y + s + dp(2f), dp(5f), dp(5f), p)
                    p.color = if (l > 0) Color.rgb(Color.red(b.col) / 4 + 20, Color.green(b.col) / 4 + 16, Color.blue(b.col) / 4 + 14) else 0xFF2A1E14.toInt(); c.drawRoundRect(r, dp(4f), dp(4f), p)
                    p.style = android.graphics.Paint.Style.STROKE; p.strokeWidth = dp(if (n.k == treeSel) 3f else 2f); p.color = if (n.k == treeSel) Color.WHITE else if (l > 0) b.col else if (open) 0xFF8A6B4A.toInt() else 0xFF2E333C.toInt(); c.drawRoundRect(r, dp(4f), dp(4f), p)
                    Sprites[if (b.c == "gold") "d/gold" else "d/" + b.c + "_" + (n.tier + 1)]?.let { bm -> bp.alpha = if (!open) 70 else if (l > 0) 255 else 170; r.inset(dp(5f), dp(5f)); c.drawBitmap(bm, null, r, bp) }
                    tp.textSize = dp(10.5f); tp.color = if (!open) 0xFF77748A.toInt() else if (l >= n.max) 0xFFE6CF9A.toInt() else if (l > 0) Color.WHITE else 0xFFAAB0BC.toInt()
                    c.drawText(if (!open) "잠김" else if (l >= n.max) "최고" else "Lv " + l + "/" + n.max, x, y + s + dp(13f), tp) }
            }
            postInvalidateDelayed(120)
        }
    }

    // ---------- 진화 주사위 ----------
    private var builtDice = -1
    private fun buildDice() {
        header("주사위 · 영웅마다 하나씩", "도움말") { help("dice") }
        val info = tv(13f, 0xFF9AA2B0.toInt()); info.maxLines = 4; info.ellipsize = null; info.setLineSpacing(dp(3f), 1f)
        info.text = "보스를 잡으면 자동으로 굴립니다. 나온 면 +1, 그 영웅만 강해집니다."
        list.addView(dCard(info), LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dpi(4f) })
        val ids = Game.party + Game.owned.filter { !Game.inParty(it) }
        for (id in ids) {
            val h = Data.heroById[id] ?: continue
            // 2026-12-27 다듬기: 큰 초상화(금테·출전 번호) + 이름 + 진화 배지, 각성까지 6칸 막대, 면마다 이름/+숫자 두 줄 (글씨가 칸 밖으로 안 나가게)
            val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(9f), dpi(8f), dpi(9f), dpi(9f)); background = nine(if (Dice.awOf(id) > 0) R.drawable.pix_card_gold else R.drawable.pix_card) }
            val top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            val inP = Game.inParty(id)
            top.addView(iconView(heroIcon(h), if (inP) 0xFFE6C578.toInt() else 0).apply { (this as? Portrait)?.badge = if (inP) (Game.party.indexOf(id) + 1).toString() else null }, LinearLayout.LayoutParams(dpi(46f), dpi(46f)))
            val star = Dice.lvOf(id, "star").coerceIn(0, Dice.AWAKE_NEED)
            val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(9f), 0, 0, 0) }
            val nmRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            val t = tv(15f, 0xFFF4EFE2.toInt()); t.typeface = Sprites.title; t.setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt())
            t.text = (if (Dice.awOf(id) > 0) Dice.awName(id) + " · " else "") + h.nm
            nmRow.addView(t, LinearLayout.LayoutParams(0, -2, 1f))
            nmRow.addView(tv(11.5f, 0xFFE6CF9A.toInt()).apply { text = "진화 " + Dice.total(id); background = nine(R.drawable.pix_slot); setPadding(dpi(8f), dpi(2f), dpi(8f), dpi(3f)) }, LinearLayout.LayoutParams(-2, -2).apply { leftMargin = dpi(6f) })
            tx.addView(nmRow)
            val stRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(0, dpi(5f), 0, 0) }
            stRow.addView(SegBar(this, star, Dice.AWAKE_NEED), LinearLayout.LayoutParams(0, dpi(9f), 1f))
            val left = Dice.AWAKE_NEED - star
            stRow.addView(tv(11.5f, 0xFFFFE9A0.toInt()).apply { text = "★ " + star + "/" + Dice.AWAKE_NEED + (if (left > 0) " · 각성까지 " + left else "") }, LinearLayout.LayoutParams(-2, -2).apply { leftMargin = dpi(7f) })
            tx.addView(stRow)
            top.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
            box.addView(top)
            val fr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; setPadding(0, dpi(8f), 0, 0) }
            val fs = Dice.facesOf(id)
            for (i in 0 until 6) {
                val f = Dice.FACES[fs[i]]!!; val locked = false; val lv = Dice.lvOf(id, fs[i])
                val c = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL; setPadding(dpi(1f), dpi(4f), dpi(1f), dpi(4f)) }
                c.background = slotBg(if (locked) 0xFFFFC94A.toInt() else 0)
                val im = ImageView(this).apply { setImageDrawable(Sprites[Dice.img(fs[i], i)]?.let { BitmapDrawable(resources, it) }); scaleType = ImageView.ScaleType.FIT_CENTER }
                val df = FrameLayout(this); df.addView(im, FrameLayout.LayoutParams(-1, -1))
                if (locked) df.addView(tv(9f, 0xFF2A1800.toInt()).apply { text = "고정"; gravity = Gravity.CENTER; background = round(0xFFE6C578.toInt(), 3f); setPadding(dpi(3f), 0, dpi(3f), dpi(1f)) }, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.END))
                c.addView(df, LinearLayout.LayoutParams(dpi(36f), dpi(36f)))
                val nt = tv(10.5f, f.col); nt.gravity = Gravity.CENTER; nt.text = f.nm
                val pt = tv(14f, if (lv > 0) Color.WHITE else 0xFF7E8796.toInt()); pt.gravity = Gravity.CENTER; pt.typeface = Sprites.title; pt.text = "+" + lv; pt.setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt())
                c.addView(nt, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(2f) }); c.addView(pt, LinearLayout.LayoutParams(-1, -2))
                c.setOnClickListener { faceMenu(id, i) }
                fr.addView(c, LinearLayout.LayoutParams(0, -2, 1f).apply { if (i < 5) rightMargin = dpi(4f) })
            }
            box.addView(fr)
            list.addView(box, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(6f) })
        }
    }
    /** 각성까지 칸 막대: 찬 칸은 금빛, 빈 칸은 어두운 홈 */
    inner class SegBar(c: Context, private val n: Int, private val max: Int) : View(c) {
        private val p = Paint(Paint.ANTI_ALIAS_FLAG); private val r = android.graphics.RectF()
        override fun onDraw(c: Canvas) {
            val gap = dp(3f); val w = (width - gap * (max - 1)) / max; val h = height.toFloat()
            for (i in 0 until max) { val x = i * (w + gap); r.set(x, 0f, x + w, h)
                p.color = 0xFF06080B.toInt(); c.drawRoundRect(r, dp(2f), dp(2f), p)
                r.inset(dp(1f), dp(1f)); p.color = if (i < n) 0xFFC9A85E.toInt() else 0xFF252C38.toInt(); c.drawRoundRect(r, dp(1.5f), dp(1.5f), p)
                if (i < n) { p.color = 0xFFF1E2B8.toInt(); c.drawRect(r.left + dp(1f), r.top, r.right - dp(1f), r.top + dp(1.5f), p) } }
        }
    }
    private fun faceMenu(id: String, idx: Int) {
        val h = Data.heroById[id]!!; val f = Dice.FACES[Dice.facesOf(id)[idx]]!!
        val opts = ArrayList<Pair<String, () -> Unit>>()
        // 2027-01-01 사용자: 면 고정은 굴리는 재미를 없애서 뺐어요 ("주사위로 굴리는 거니까 이건 빼자")
        if (idx != 5) opts.add(("다른 면으로 바꾸기 · 결정 " + Game.fmt(Dice.changeCost(id))) to { changeMenu(id, idx) })
        pixDialog(h.nm + " · " + (idx + 1) + "번 면") { b, d ->
            b.addView(dCard(dText(h.nm + " 전용 면 · " + h.nm + "만 강해져요\n" + f.el + " · " + f.nm + " +" + Dice.lvOf(id, f.k) + "\n" + f.desc + (if (idx == 5) "\n(★황금면은 바꿀 수 없어요)" else ""))))
            for (o in opts) b.gap(dOpt(o.first, 0xFF574878.toInt()) { d.dismiss(); o.second(); buildList() })
        }
    }
    private fun changeMenu(id: String, idx: Int) {
        val ks = Dice.FACES.keys.filter { it != "star" && it != Dice.facesOf(id)[idx] }
        pixDialog((idx + 1).toString() + "번 면 바꾸기 · 결정 " + Game.fmt(Dice.changeCost(id)), "취소") { b, d ->
            for (k in ks) { val fc = Dice.FACES[k]!!
                b.gap(dOpt(fc.el + " · " + fc.nm + "\n" + fc.desc) {
                    d.dismiss()
                    if (!Dice.change(id, idx, k)) toast("결정이 모자라요") else World.banner(Data.heroById[id]!!.nm + " 주사위 면 변경!", 0xFFC9A2FF.toInt())
                    buildList()
                }, 4f) }
        }
    }
    /** 알림은 늘 하나만: 앞의 것을 지우고 바로 띄워요 (빨리 여러 번 누르면 줄 서서 늦게 뜨던 문제) */
    private var lastToast: android.widget.Toast? = null
    private fun toast(s: String) { lastToast?.cancel(); lastToast = android.widget.Toast.makeText(this, s, android.widget.Toast.LENGTH_SHORT).also { it.show() } }

    private fun gearIcon(it: Item?) = if (it == null) null else crop("g/" + it.def.ic, 0, 0, 0)

    /** 프로필 꾸미기: 초상화(가진 영웅은 무료, 없는 영웅은 결정 50) + 프레임(조건 달성) */
    private fun profile() {
        var dlg: android.app.Dialog? = null
        var re: (() -> Unit)? = null
        fun again() { Game.heroVer++; Game.save(); updPf(); re?.invoke() }
        fun label(t: String) = TextView(this).apply { text = t; typeface = Sprites.title; textSize = 14f; setTextColor(0xFFE6CF9A.toInt()); setPadding(dpi(2f), dpi(10f), 0, dpi(4f)); setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }
        dlg = pixDialog("내 프로필") { box, _ ->
            val cur = Game.FRAMES[Game.pfFrame.coerceIn(0, Game.FRAMES.size - 1)]
            val topRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            topRow.addView(framed(Data.heroById[Game.pfId()]?.let { heroIcon(it, true) }, Game.pfFrame), LinearLayout.LayoutParams(dpi(120f), dpi(120f)))
            topRow.addView(dText((Data.heroById[Game.pfId()]?.nm ?: "") + "\n" + cur.nm + " 테두리\n결정 " + Game.fmt(Game.crystals)).apply { setPadding(dpi(12f), 0, 0, 0) })
            box.addView(dCard(topRow, true))
            box.addView(label("초상화 · 영입한 영웅만 쓸 수 있어요"))
            var line: LinearLayout? = null
            Data.heroes.forEachIndexed { i, h ->
                if (i % 5 == 0) { line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; box.addView(line) }
                val have = Game.owned.contains(h.id) || Game.pfOwned.contains(h.id)
                val cell = FrameLayout(this)
                // 아직 영입 못 한 영웅은 검은 그림자 + 물음표: 초상화로 못 써요
                val iv = iconView(if (have) heroIcon(h, true) else lockIcon(h), if (Game.pfId() == h.id) 0xFFE6C578.toInt() else 0)
                cell.addView(iv, FrameLayout.LayoutParams(-1, -1))
                cell.setOnClickListener {
                    if (have) { Game.pfHero = h.id; again() }
                    else toast("영웅 메뉴에서 영입하면 초상화로 쓸 수 있어요")
                }
                line!!.addView(cell, LinearLayout.LayoutParams(0, dpi(56f), 1f).apply { setMargins(dpi(2f), dpi(2f), dpi(2f), dpi(2f)) })
            }
            box.addView(label("테두리 · 조건을 채우거나 결정으로 사요"))
            Game.FRAMES.forEachIndexed { i, f ->
                if (i % 3 == 0) { line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; box.addView(line) }
                val ok = f.ok(); if (ok && i == 5) Game.frameOwned.add(5)
                val cell = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL; background = nine(if (i == Game.pfFrame) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(4f), dpi(6f), dpi(4f), dpi(6f)) }
                val fr = framed(if (ok) Data.heroById[Game.pfId()]?.let { heroIcon(it, true) } else null, i)
                if (!ok) fr.alpha = .6f
                cell.addView(fr, LinearLayout.LayoutParams(dpi(78f), dpi(78f)))
                cell.addView(tv(12f, if (i == Game.pfFrame) 0xFFFFE08A.toInt() else if (ok) Color.WHITE else 0xFF8E95A3.toInt()).apply { maxLines = 3; ellipsize = null; gravity = Gravity.CENTER
                    text = if (i == Game.pfFrame) "✔ " + f.nm else if (ok) f.nm else f.how; setPadding(0, dpi(3f), 0, 0) })
                cell.setOnClickListener {
                    if (ok) { Game.pfFrame = i; again() }
                    else if (f.cost > 0 && Game.crystals >= f.cost) { Game.crystals -= f.cost; Game.frameOwned.add(i); Game.pfFrame = i; World.banner(f.nm + " 테두리!", 0xFFC9A2FF.toInt()); again() }
                    else toast(f.nm + " 테두리: " + f.how + (if (f.cost > 0) " (결정이 모자라요)" else "")) }
                line!!.addView(cell, LinearLayout.LayoutParams(0, -1, 1f).apply { setMargins(dpi(2f), dpi(2f), dpi(2f), dpi(2f)) })
            }
            (line as? LinearLayout)?.let { l -> while (l.childCount < 3) l.addView(View(this), LinearLayout.LayoutParams(0, dpi(10f), 1f).apply { setMargins(dpi(2f), dpi(2f), dpi(2f), dpi(2f)) }) }
        }
        re = lastRefill
    }
    private var skinSel: String? = null
    private var pfBox: FrameLayout? = null
    /** 전투 화면 왼쪽 위의 내 초상화 + 테두리 */
    private fun updPf() { val b = pfBox ?: return; b.removeAllViews(); b.addView(framed(Data.heroById[Game.pfId()]?.let { heroIcon(it, true) }, Game.pfFrame), FrameLayout.LayoutParams(-1, -1)) }
    /** 장비 화면 가운데: 머리부터 발끝까지 보이는 영웅·몬스터 동료가 숨 쉬며 서 있어요 (변신·스킨 모습 그대로) */
    inner class StandView(c: Context, private val hid: String) : View(c) {
        private val px = android.graphics.Paint().apply { isFilterBitmap = false; isAntiAlias = false }
        private val sh = android.graphics.Paint().apply { color = 0x66000000 }
        private val slot = nine(R.drawable.pix_slot)
        private val src = android.graphics.Rect(); private val dst = android.graphics.RectF(); private val box = android.graphics.Rect()
        private val bm: Bitmap? = run {
            val k = "h/" + hid + (if (Game.tf.contains(hid)) "2" else ""); val sn = Game.skinOn[hid] ?: 0
            (if (sn > 0) Sprites[k + "_s" + sn + "_idle"] ?: Sprites["h/" + hid + "_s" + sn + "_idle"] else null) ?: Sprites[k + "_idle"]
        }
        private val cell = max(1, (bm?.height ?: 4) / 4); private val n = max(1, (bm?.width ?: 1) / cell)
        init {   // 모든 장면을 합친 그림 범위: 숨 쉬는 동안 크기가 흔들리지 않게
            box.set(cell, cell, 0, 0)
            bm?.let { b -> val p = IntArray(cell * cell)
                for (f in 0 until n) { b.getPixels(p, 0, cell, f * cell, 2 * cell, cell, cell)
                    for (y in 0 until cell) for (x in 0 until cell) if ((p[y * cell + x] ushr 24) > 24) { box.left = min(box.left, x); box.top = min(box.top, y); box.right = max(box.right, x + 1); box.bottom = max(box.bottom, y + 1) } } }
        }
        override fun onDraw(c: Canvas) {
            slot.setBounds(0, 0, width, height); slot.draw(c)
            val b = bm ?: return; if (box.width() <= 0) return
            val u = max(1f, kotlin.math.floor(min((width - dp(10f)) / box.width(), (height - dp(16f)) / box.height())))   // 도트가 고르게 정수 배로
            val f = (SystemClock.uptimeMillis() / 170 % n).toInt(); val w = box.width() * u; val h = box.height() * u
            val x = (width - w) / 2; val y = height - dp(9f) - h
            dst.set(width / 2 - w * .4f, y + h - dp(3f), width / 2 + w * .4f, y + h + dp(3f)); c.drawOval(dst, sh)
            src.set(f * cell + box.left, 2 * cell + box.top, f * cell + box.right, 2 * cell + box.bottom); dst.set(x, y, x + w, y + h); c.drawBitmap(b, src, dst, px)
            postInvalidateDelayed(85)
        }
    }
    /** 옷장 위의 큰 미리보기: 고른 스킨이 걷고 공격해요 (기본 모습 / 승급 변신 모습) */
    inner class SkinPrev(c: Context) : View(c) {
        var hid = "bolt"; var sn = 1
        private val px = android.graphics.Paint().apply { isFilterBitmap = false; isAntiAlias = false }
        private val tp = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { typeface = Sprites.font; textAlign = android.graphics.Paint.Align.CENTER }
        private val bg = nine(R.drawable.pix_card_gold); private val slot = nine(R.drawable.pix_slot)
        private val src = android.graphics.Rect(); private val dst = android.graphics.RectF()
        private val ap = android.graphics.Paint().apply { isFilterBitmap = false }
        override fun onMeasure(w: Int, h: Int) { setMeasuredDimension(View.MeasureSpec.getSize(w), dpi(142f)) }
        override fun onDraw(c: Canvas) {
            val w = width.toFloat(); val h = height.toFloat()
            bg.setBounds(0, 0, width, height); bg.draw(c)
            val id = hid; val hero = Data.heroById[id]; val t = SystemClock.uptimeMillis() / 1000f
            tp.textSize = dp(14f); tp.color = 0xFFFFE08A.toInt(); tp.setShadowLayer(1f, dp(1f), dp(1f), 0xFF140B05.toInt())
            c.drawText((Skins.of(id, sn)?.nm ?: "") + " · " + (hero?.nm ?: "") + (if (Game.skinOwned.contains(id + ":" + sn)) "  (보유)" else ""), w / 2, dp(21f), tp)
            val names = arrayOf("걷기", "공격", "변신 걷기", "변신 공격")
            val cw = (w - dp(16f)) / 4; val box = min(cw - dp(6f), dp(84f))
            for (k in 0 until 4) {
                val a = if (k % 2 == 0) "walk" else "attack"; val base = "h/" + id + (if (k >= 2) "2" else "")
                val bm = Sprites[base + "_s" + sn + "_" + a] ?: Sprites["h/" + id + "_s" + sn + "_" + a] ?: Sprites[base + "_" + a]
                val cx = dp(8f) + cw * (k + .5f); val top = dp(29f)
                slot.setBounds((cx - box / 2).toInt(), top.toInt(), (cx + box / 2).toInt(), (top + box).toInt()); slot.draw(c)
                if (bm != null) {
                    val cell = bm.height / 4; val n = maxOf(1, bm.width / cell)
                    val f = ((t * (if (a == "walk") 16f else 22f)).toInt()) % n
                    val u = (box - dp(6f)) / (if (cell > 80) 86f else if (cell > 56) 66f else 52f); val cy = top + box / 2
                    c.save(); c.clipRect(cx - box / 2 + dp(3f), top + dp(3f), cx + box / 2 - dp(3f), top + box - dp(3f))
                    fun put(b2: Bitmap, fr: Int, row: Int, cl: Int, p2: android.graphics.Paint) { src.set(fr * cl, row * cl, fr * cl + cl, row * cl + cl); dst.set(cx - cl * u / 2, cy - cl * u / 2, cx + cl * u / 2, cy + cl * u / 2); c.drawBitmap(b2, src, dst, p2) }
                    if (sn == 3) Sprites["e/mc_" + id]?.let { m -> val mf = ((t * 10).toInt()) % 16; src.set(mf * 96, 0, mf * 96 + 96, 48); val mw = 96 * u * .62f; val fy2 = cy + (cell - 40) * u / 2; dst.set(cx - mw / 2, fy2 - mw * .25f, cx + mw / 2, fy2 + mw * .25f); c.drawBitmap(m, src, dst, ap) }
                    put(bm, f, 2, cell, px); c.restore()
                }
                tp.textSize = dp(11.5f); tp.color = 0xFF9AA2B0.toInt()
                while (tp.measureText(names[k]) > cw - dp(4f) && tp.textSize > dp(8f)) tp.textSize -= dp(.5f)   // 칸 밖으로 안 넘치게
                c.drawText(names[k], cx, top + box + dp(15f), tp)
            }
            postInvalidateOnAnimation()
        }
    }
    /** 스킨 옷장: 영웅을 고르면 그 영웅의 3벌(보통·화려·전설)이 나와요. 결정으로 사고 입기/벗기 */
    private fun skins() {
        var dlg: android.app.Dialog? = null
        var hid = skinSel?.takeIf { Skins.LIST.containsKey(it) && Game.owned.contains(it) } ?: Game.party.firstOrNull { Skins.LIST.containsKey(it) } ?: Game.owned.firstOrNull { Skins.LIST.containsKey(it) } ?: "bolt"
        var re: (() -> Unit)? = null
        var hbar: HorizontalScrollView? = null
        val prev = SkinPrev(this); prev.hid = hid; prev.sn = Game.skinOn[hid] ?: 1
        // 창을 새로 띄우지 않고 안에서만 다시 그려요 (깜박임 없음)
        fun again(id: String = hid) { skinSel = id; hid = id; prev.hid = id; prev.sn = Game.skinOn[id] ?: 1; skinBarX = hbar?.scrollX ?: 0; Game.heroVer++; Game.invVer++; Game.save(); heroIconCache.clear(); updPf(); buildList(); re?.invoke() }
        dlg = pixDialog("스킨 옷장", top = prev) { box, _ ->
            // 1) 누구 옷인지 고르기 (가진 영웅이 앞)
            val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for (id in Skins.LIST.keys.sortedBy { if (Game.inParty(it)) 0 else if (Game.owned.contains(it)) 1 else 2 }) { val hh = Data.heroById[id] ?: continue
                val on = id == hid; val got = (1..3).count { Game.skinOwned.contains(id + ":" + it) }
                val cell = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL; background = if (on) pill(0xFFC9A85E.toInt()) else slotBg(0); setPadding(dpi(4f), dpi(5f), dpi(4f), dpi(4f)) }
                cell.addView(ImageView(this).apply { setImageDrawable(hIcon(hh)); scaleType = ImageView.ScaleType.FIT_CENTER }, LinearLayout.LayoutParams(dpi(38f), dpi(38f)))
                cell.addView(tv(11f, if (on) 0xFF2A1800.toInt() else Color.WHITE).apply { gravity = Gravity.CENTER; text = if (Game.owned.contains(id)) hh.nm else "???" }, LinearLayout.LayoutParams(-1, -2))
                cell.addView(tv(10.5f, if (on) 0xFF5A3A00.toInt() else if (got > 0) 0xFF9EF07A.toInt() else 0xFF8E95A3.toInt()).apply { gravity = Gravity.CENTER; text = "" + got + "/3벌" }, LinearLayout.LayoutParams(-1, -2))
                cell.setOnClickListener { if (Game.owned.contains(id)) again(id) else toast("아직 만나지 못한 영웅이에요. 영입하면 옷장이 열려요") }
                bar.addView(cell, LinearLayout.LayoutParams(dpi(58f), -2).apply { rightMargin = dpi(4f) })
            }
            box.addView(HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false; addView(bar); hbar = this; val bx = skinBarX; if (bx > 0) post { scrollTo(bx, 0) } })
            // 2) 그 영웅의 3벌
            val line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; box.gap(line, 6f)
            val hero = Game.owned.contains(hid)
            for (sk in Skins.LIST[hid] ?: emptyList()) {
                val key = hid + ":" + sk.n; val tier = sk.n - 1; val cost = Game.skinCost(tier)
                val own = Game.skinOwned.contains(key); val on = Game.skinOn[hid] == sk.n
                val cell = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL; background = nine(if (on) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(5f), dpi(7f), dpi(5f), dpi(7f)) }
                val pt = iconView(Sprites["h/" + hid + "_s" + sk.n + "_pt"]?.let { BitmapDrawable(resources, it).apply { paint.isFilterBitmap = false } }, if (on) 0xFFE6C578.toInt() else 0)
                if (!own) pt.alpha = .8f
                cell.addView(pt, LinearLayout.LayoutParams(dpi(64f), dpi(64f)))
                cell.setOnClickListener { prev.sn = sk.n; prev.invalidate() }
                cell.addView(tv(12.5f, if (own) 0xFFFFE08A.toInt() else Color.WHITE).apply { maxLines = 2; ellipsize = null; gravity = Gravity.CENTER; text = sk.nm; setPadding(0, dpi(4f), 0, 0); minLines = 2 })
                cell.addView(tv(11f, intArrayOf(0xFFAAB0BC.toInt(), 0xFFD9B8FF.toInt(), 0xFFE6CF9A.toInt())[tier]).apply { gravity = Gravity.CENTER; text = Game.SKIN_TIER_NM[tier] + " +" + (tier + 1) + "%" })
                val bt = btn(if (on) "벗기" else if (own) "입기" else if (hero) "결정 " + Game.fmt(cost) else "영웅 없음", 0, Color.WHITE, 12.5f)
                bt.background = pill(if (on) 0xFF2A313D.toInt() else if (own) 0xFF3F6E58.toInt() else if (hero && Game.crystals >= cost) 0xFF574878.toInt() else 0xFF5A5560.toInt())
                bt.setOnClickListener {
                    if (on) { Game.skinOn.remove(hid); again() }
                    else if (own) { Game.skinOn[hid] = sk.n; again() }
                    else if (!hero) toast("영웅을 먼저 영입해 주세요")
                    else if (Game.crystals >= cost) { Game.crystals -= cost; Game.skinOwned.add(key); Game.skinOn[hid] = sk.n; World.banner((Data.heroById[hid]?.nm ?: "") + " · " + sk.nm + " 스킨!", 0xFFC9A2FF.toInt())
                        val rw = Game.skinReward(); if (rw > 0) toast("스킨 " + Game.skinOwned.size + "벌 수집! 결정 +" + rw.toInt())
                        again() }
                    else toast("결정이 모자라요 (" + Game.fmt(cost) + ")")
                }
                cell.addView(bt, LinearLayout.LayoutParams(-1, dpi(34f)).apply { topMargin = dpi(4f) })
                line.addView(cell, LinearLayout.LayoutParams(0, -1, 1f).apply { setMargins(dpi(2f), 0, dpi(2f), 0) })
            }
            val nx = Game.SKIN_TIERS.getOrNull(Game.skinRw)
            box.gap(dCard(dText("스킨은 그 영웅만 입어요. 그림을 누르면 위에서 미리 봐요.\n가진 스킨만큼 파티 전체 공격력·골드 영구 증가 (보통 +1% · 화려 +2% · 전설 +3%)\n모은 스킨 " + Game.skinOwned.size + "/" + Skins.COUNT + "벌 · 지금 +" + Game.skinPct() + "% · 결정 " + Game.fmt(Game.crystals) +
                (if (nx != null) "\n다음 수집 보상: " + nx.first + "벌 → 결정 " + nx.second.toInt() + (if (nx.first == 10) " + 수집왕 테두리" else "") else "\n수집 보상을 모두 받았어요!"), 13f), true), 6f)
        }
        re = lastRefill
    }
    private fun settings() {
        pixDialog("설정") { b, d ->
            b.addView(dText("여기서 바꾸면 앱과 배경화면에 똑같이 적용돼요", 12.5f, 0xFFAAB0BC.toInt()).apply { setPadding(dpi(2f), 0, 0, dpi(6f)) })
            val names = arrayOf("화면 흔들림" to "큰 공격 때 화면이 흔들려요", "진동" to "잭팟·아이템 줍기 때 짧게 울려요", "날씨 효과" to "비·눈·안개·화산재", "피해 숫자" to "몬스터 위에 뜨는 숫자",
                "화면 번쩍임" to "폭풍우 번개·기술 때 화면이 하얗게 번쩍", "빨간 화면" to "맞았을 때 화면·영웅이 빨개져요", "기술 효과" to "번개·별똥별 같은 기술 그림")
            names.forEachIndexed { i, nm ->
                fun cur() = when (i) { 0 -> Game.optShake; 1 -> Game.optVib; 2 -> Game.optWx; 3 -> Game.optNum; 4 -> Game.optFlash; 5 -> Game.optRed; else -> Game.optSkill }
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
                die(arrayOf("red", "yellow", "blue", "green", "purple", "red", "yellow")[i], i % 6 + 1)?.let { r.addView(ImageView(this).apply { setImageDrawable(it) }, LinearLayout.LayoutParams(dpi(30f), dpi(30f)).apply { rightMargin = dpi(9f) }) }
                r.addView(dText(nm.first + "\n", 15f).apply { text = android.text.SpannableString(nm.first + "\n" + nm.second).apply {
                    setSpan(android.text.style.ForegroundColorSpan(0xFFAAB0BC.toInt()), nm.first.length, length, 0); setSpan(android.text.style.RelativeSizeSpan(.82f), nm.first.length, length, 0) } }, LinearLayout.LayoutParams(0, -2, 1f))
                val tg = btn("", 0, Color.WHITE, 14f)
                fun paint() { val on = cur(); tg.text = if (on) "켜짐" else "꺼짐"; tg.background = pill(if (on) 0xFF3F6E58.toInt() else 0xFF5A5560.toInt()); tg.setTextColor(if (on) Color.WHITE else 0xFFCFCBE0.toInt()) }
                paint()
                tg.setOnClickListener { val v = !cur(); when (i) { 0 -> Game.optShake = v; 1 -> Game.optVib = v; 2 -> Game.optWx = v; 3 -> Game.optNum = v; 4 -> Game.optFlash = v; 5 -> Game.optRed = v; else -> Game.optSkill = v }; Game.save(); paint() }
                r.addView(tg, LinearLayout.LayoutParams(dpi(66f), dpi(38f)))
                val card = FrameLayout(this).apply { background = nine(R.drawable.pix_card); setPadding(dpi(10f), dpi(7f), dpi(9f), dpi(8f)); addView(r, FrameLayout.LayoutParams(-1, -2)) }
                b.gap(card, if (i == 0) 0f else 5f)
            }
            run { // 폰 알림 (2026-12-28 골드 가득 + 유지율 날짜 알림): 켠 사람에게만, 밤엔 안 보내요
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
                die("gold", 6)?.let { r.addView(ImageView(this).apply { setImageDrawable(it) }, LinearLayout.LayoutParams(dpi(30f), dpi(30f)).apply { rightMargin = dpi(9f) }) }
                r.addView(dText("", 15f).apply { text = android.text.SpannableString("폰 알림\n골드가 꽉 찰 때, 2·3·7일째에 한 번씩 (밤 10시~아침 9시는 안 보내요)").apply {
                    setSpan(android.text.style.ForegroundColorSpan(0xFFAAB0BC.toInt()), 4, length, 0); setSpan(android.text.style.RelativeSizeSpan(.82f), 4, length, 0) } }, LinearLayout.LayoutParams(0, -2, 1f))
                val tg = btn("", 0, Color.WHITE, 14f)
                fun paint() { val on = Notif.isOn(this); tg.text = if (on) "켜짐" else "꺼짐"; tg.background = pill(if (on) 0xFF3F6E58.toInt() else 0xFF5A5560.toInt()); tg.setTextColor(if (on) Color.WHITE else 0xFFCFCBE0.toInt()) }
                paint()
                tg.setOnClickListener { Notif.enable(this, !Notif.isOn(this)); paint() }
                r.addView(tg, LinearLayout.LayoutParams(dpi(66f), dpi(38f)))
                b.gap(FrameLayout(this).apply { background = nine(R.drawable.pix_card); setPadding(dpi(10f), dpi(7f), dpi(9f), dpi(8f)); addView(r, FrameLayout.LayoutParams(-1, -2)) }, 5f)
            }
            run { // 배경음악 (앱 안에서만)
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
                die("blue", 3)?.let { r.addView(ImageView(this).apply { setImageDrawable(it) }, LinearLayout.LayoutParams(dpi(30f), dpi(30f)).apply { rightMargin = dpi(9f) }) }
                r.addView(dText("", 15f).apply { text = android.text.SpannableString("배경음악\n앱을 켜 두면 흘러나와요 (배경화면에선 조용해요)").apply {
                    setSpan(android.text.style.ForegroundColorSpan(0xFFAAB0BC.toInt()), 4, length, 0); setSpan(android.text.style.RelativeSizeSpan(.82f), 4, length, 0) } }, LinearLayout.LayoutParams(0, -2, 1f))
                val tg = btn("", 0, Color.WHITE, 14f)
                fun paint() { val on = Game.optBgm; tg.text = if (on) "켜짐" else "꺼짐"; tg.background = pill(if (on) 0xFF3F6E58.toInt() else 0xFF5A5560.toInt()); tg.setTextColor(if (on) Color.WHITE else 0xFFCFCBE0.toInt()) }
                paint()
                tg.setOnClickListener { Bgm.set(this, !Game.optBgm); Game.save(); paint() }
                r.addView(tg, LinearLayout.LayoutParams(dpi(66f), dpi(38f)))
                b.gap(FrameLayout(this).apply { background = nine(R.drawable.pix_card); setPadding(dpi(10f), dpi(7f), dpi(9f), dpi(8f)); addView(r, FrameLayout.LayoutParams(-1, -2)) }, 5f)
            }
            run { // 효과음 (앱 안에서만)
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
                die("red", 2)?.let { r.addView(ImageView(this).apply { setImageDrawable(it) }, LinearLayout.LayoutParams(dpi(30f), dpi(30f)).apply { rightMargin = dpi(9f) }) }
                r.addView(dText("", 15f).apply { text = android.text.SpannableString("효과음\n때릴 때 탁탁 소리 (배경화면에선 조용해요)").apply {
                    setSpan(android.text.style.ForegroundColorSpan(0xFFAAB0BC.toInt()), 3, length, 0); setSpan(android.text.style.RelativeSizeSpan(.82f), 3, length, 0) } }, LinearLayout.LayoutParams(0, -2, 1f))
                val tg = btn("", 0, Color.WHITE, 14f)
                fun paint() { val on = Game.optSfx; tg.text = if (on) "켜짐" else "꺼짐"; tg.background = pill(if (on) 0xFF3F6E58.toInt() else 0xFF5A5560.toInt()); tg.setTextColor(if (on) Color.WHITE else 0xFFCFCBE0.toInt()) }
                paint()
                tg.setOnClickListener { Game.optSfx = !Game.optSfx; Game.save(); paint() }
                r.addView(tg, LinearLayout.LayoutParams(dpi(66f), dpi(38f)))
                b.gap(FrameLayout(this).apply { background = nine(R.drawable.pix_card); setPadding(dpi(10f), dpi(7f), dpi(9f), dpi(8f)); addView(r, FrameLayout.LayoutParams(-1, -2)) }, 5f)
            }
            run { // 전면 광고 하루 끄기 (보상 광고는 그대로 볼 수 있어요)
                val left = Game.noInterUntil - System.currentTimeMillis()
                val t = if (left > 0) "일반 광고 꺼짐 · " + adsLeft() + " 남음\n보상 광고(주사위 보너스)는 그대로 볼 수 있어요" else "일반 광고 하루 끄기\n광고 1편을 보면 24시간 동안 아래 배너와 전면 광고가 안 나와요"
                val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
                r.addView(dText(t, 13.5f), LinearLayout.LayoutParams(0, -2, 1f))
                r.addView(btn(if (left > 0) "시간\n더하기" else "광고 보고\n끄기", 0, Color.WHITE, 12.5f).apply { background = pill(0xFF2E5578.toInt()); setOnClickListener { adsOffDay { d.dismiss(); settings() } } }, LinearLayout.LayoutParams(dpi(78f), dpi(46f)))
                b.gap(FrameLayout(this).apply { background = nine(R.drawable.pix_card_gold); setPadding(dpi(10f), dpi(7f), dpi(9f), dpi(8f)); addView(r, FrameLayout.LayoutParams(-1, -2)) }, 8f)
            }
            b.gap(dOpt("배경화면으로 설정", 0xFF574878.toInt()) { d.dismiss(); setWallpaper() }, 8f)
            b.gap(dOpt("이야기 다시 보기", 0xFF5A3A8C.toInt()) { d.dismiss(); if (!splashOn) { splashOn = true; rootF?.addView(Splash(this@MainActivity, true), FrameLayout.LayoutParams(-1, -1)) } }, 6f)
            b.gap(dOpt("처음 안내 다시 보기", 0xFF2E5578.toInt()) { d.dismiss(); Game.guide = 0; tapBase = -1; tab = 0; paintTabs(); buildList(); Game.save() }, 6f)
            b.gap(dText("버전 " + BuildConfig.VERSION_NAME, 12f, 0xFF8E95A3.toInt()).apply { gravity = Gravity.CENTER }, 6f)
        }
    }
    private fun gradeOf(it: Item) = Data.grades[it.def.g]

    /** RPG 장비 창: 가운데 대장 영웅(정면, 도트 그대로), 양옆 장비 6칸, 위에 LV 판 */
    inner class Doll(c: Context) : View(c) {
        var gear = false
        private val px = android.graphics.Paint().apply { isFilterBitmap = false; isAntiAlias = false }
        private val tp = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { typeface = Sprites.font; textAlign = android.graphics.Paint.Align.CENTER }
        private val sp = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { typeface = Sprites.font; textAlign = android.graphics.Paint.Align.CENTER; style = android.graphics.Paint.Style.STROKE; color = 0xFF140B05.toInt() }
        private val fl = android.graphics.Paint()
        private val card = nine(R.drawable.pix_card); private val slot = nine(R.drawable.pix_slot); private val gold = nine(R.drawable.pix_card_gold)
        private val r = android.graphics.Rect(); private val rf = android.graphics.RectF()
        private fun txt(c: Canvas, s: String, x: Float, y: Float, size: Float, col: Int, al: android.graphics.Paint.Align = android.graphics.Paint.Align.CENTER) {
            tp.textSize = size; sp.textSize = size; sp.strokeWidth = size * .22f; tp.textAlign = al; sp.textAlign = al
            c.drawText(s, x, y, sp); tp.color = col; c.drawText(s, x, y, tp)
        }
        private var aL = 0f; private var aR = 0f; private var downX = 0f; private var downY = 0f
        override fun onTouchEvent(e: MotionEvent): Boolean {
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { downX = e.x; downY = e.y; parent?.requestDisallowInterceptTouchEvent(false); return aR > 0f }
                MotionEvent.ACTION_MOVE -> if (kotlin.math.abs(e.x - downX) > dp(14f) && kotlin.math.abs(e.x - downX) > kotlin.math.abs(e.y - downY)) parent?.requestDisallowInterceptTouchEvent(true)
                MotionEvent.ACTION_UP -> { val dx = e.x - downX
                    val d = if (kotlin.math.abs(dx) > dp(36f) && kotlin.math.abs(dx) > kotlin.math.abs(e.y - downY)) (if (dx < 0) 1 else -1)   // 옆으로 밀기
                        else if (kotlin.math.abs(dx) < dp(10f) && e.x < aL + dp(34f) && e.x > aL - dp(4f)) -1 else if (kotlin.math.abs(dx) < dp(10f) && e.x > aR - dp(34f) && e.x < aR + dp(4f)) 1 else 0
                    if (d != 0) { gearGo(d); invalidate(); if (gear) buildList() }
                    return true }
            }
            return true
        }
        override fun onDraw(c: Canvas) {
            val w = width.toFloat(); val h = height.toFloat()
            card.setBounds(0, 0, width, height); card.draw(c)
            val id = Game.gearSel()   // 장비 탭과 같은 영웅 (◀ ▶ 나 옆으로 밀어서 넘겨요)
            val hero = Data.heroById[id]
            // 장비 칸: 왼쪽 3, 오른쪽 3
            val ss = (h - dp(30f)) / 3.3f; val gap = (h - dp(14f) - ss * 3) / 2
            for (si in 0 until min(6, Data.slots.size)) {
                val left = si < 3; val k = si % 3
                val x = if (left) dp(12f) else w - dp(12f) - ss; val y = dp(10f) + k * (ss + gap)
                val it = Game.equip[si]
                slot.setBounds(x.toInt(), y.toInt(), (x + ss).toInt(), (y + ss).toInt()); slot.draw(c)
                if (it != null) {
                    val g = Data.grades[it.def.g]
                    fl.style = android.graphics.Paint.Style.STROKE; fl.strokeWidth = dp(2f); fl.color = g.color
                    c.drawRect(x + dp(1f), y + dp(1f), x + ss - dp(1f), y + ss - dp(1f), fl); fl.style = android.graphics.Paint.Style.FILL
                    Sprites["g/" + it.def.ic]?.let { b -> val p = ss * .14f; rf.set(x + p, y + p, x + ss - p, y + ss - p); px.isFilterBitmap = true; c.drawBitmap(b, null, rf, px); px.isFilterBitmap = false }
                    if (it.enh > 0) txt(c, "+" + it.enh, x + ss - dp(4f), y + ss - dp(5f), dp(11f), 0xFFFFE9A0.toInt(), android.graphics.Paint.Align.RIGHT)
                } else txt(c, Data.slots[si].second, x + ss / 2, y + ss / 2 + dp(4f), dp(10f), 0xFF7A6A55.toInt())
            }
            // 가운데 무대
            val cx = w / 2; val sx0 = dp(12f) + ss + dp(10f); val sx1 = w - dp(12f) - ss - dp(10f)
            gold.setBounds(sx0.toInt(), dp(10f).toInt(), sx1.toInt(), (h - dp(10f)).toInt()); gold.draw(c)
            fl.color = 0x66000000; c.drawRect(sx0 + dp(5f), dp(15f), sx1 - dp(5f), h - dp(15f), fl)
            val ik = "h/" + id + (if (Game.tf.contains(id)) "2" else "")
            val img = Game.skinOn[id]?.let { Sprites[ik + "_s" + it + "_idle"] ?: Sprites["h/" + id + "_s" + it + "_idle"] } ?: Sprites[ik + "_idle"]
            if (img != null) {
                val cell = img.height / 4; val fr = img.width / cell
                val f = ((SystemClock.uptimeMillis() / 160) % fr).toInt()
                val sc = kotlin.math.max(1, ((h - dp(64f)) / cell).toInt())   // 정수 배율 = 도트 그대로
                val dw = cell * sc; val dx = (cx - dw / 2).toInt(); val dy = (h - dp(34f) - dw).toInt()
                fl.color = 0x55000000; rf.set(cx - dw * .22f, dy + dw * .86f, cx + dw * .22f, dy + dw * .95f); c.drawOval(rf, fl)
                r.set(f * cell, 0, f * cell + cell, cell); c.drawBitmap(img, r, android.graphics.Rect(dx, dy, dx + dw, dy + dw), px)
            }
            // LV 판
            val lv = "LV. " + Game.hl
            tp.textSize = dp(13f); val lw = tp.measureText(lv) + dp(16f)
            slot.setBounds((cx - lw / 2).toInt(), dp(14f).toInt(), (cx + lw / 2).toInt(), dp(36f).toInt()); slot.draw(c)
            txt(c, lv, cx, dp(30f), dp(13f), 0xFFE6CF9A.toInt())
            fl.color = 0x88000000.toInt(); c.drawRect(cx - lw / 2 + dp(4f), dp(37f), cx + lw / 2 - dp(4f), dp(40f), fl)
            fl.color = 0xFF6FD3FF.toInt(); c.drawRect(cx - lw / 2 + dp(4f), dp(37f), cx - lw / 2 + dp(4f) + (lw - dp(8f)) * min(1.0, Game.xp / Game.xpNeed()).toFloat(), dp(40f), fl)
            val who = gearWho()
            if (who.size > 1) { aL = sx0 + dp(5f); aR = sx1 - dp(5f)
                txt(c, "◀", sx0 + dp(17f), h / 2 + dp(6f), dp(19f), 0xFFE6CF9A.toInt()); txt(c, "▶", sx1 - dp(17f), h / 2 + dp(6f), dp(19f), 0xFFE6CF9A.toInt()) }
            val nm = if (hero == null) "" else (if (Game.tf.contains(id)) hero.tf else hero.nm) + (if (Game.st(id) > 0) " " + "★".repeat(Game.st(id)) else "") + (if (who.size > 1) "  " + (who.indexOf(id) + 1) + "/" + who.size else "")
            txt(c, nm, cx, h - dp(12f), dp(14f), if (Game.tf.contains(id)) 0xFFE6CF9A.toInt() else 0xFFE8E2D4.toInt())
            postInvalidateDelayed(160)
        }
    }
    private fun addDoll(gear: Boolean = false) { list.addView(Doll(this).also { it.gear = gear }, LinearLayout.LayoutParams(-1, dpi(196f)).apply { topMargin = dpi(6f) }); addStats() }
    /** 능력치 판: 주사위 색 아이콘 + 큰 숫자 6칸 (항상 보임). "자세히" 를 누르면 전체 목록 */
    private fun statList(): List<Triple<String, String, String>> {
        fun pct(v: Double) = "+" + Math.round((v - 1) * 100) + "%"
        return listOf(
            Triple("red", "공격력", Game.fmt(Game.dmg())),
            Triple("blue", "체력", Game.fmt(Game.maxHp())),
            Triple("yellow", "공격 속도", String.format("%.2f회/초", 1 / Game.baseIntv())),
            Triple("gold", "초당 골드", Game.fmt(maxOf(World.gpsNow, Game.gps))),
            Triple("green", "경험치", "x" + String.format("%.2f", Game.xpMul())),
            Triple("purple", "이동 속도", "x" + String.format("%.2f", Game.walkMul())))
    }
    private fun addStats() {
        header("능력치", "자세히") { statDetail() }
        val vals = ArrayList<TextView>()
        val st = statList()
        for (r in 0 until 2) {
            val line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for (k in 0 until 3) {
                val (col, nm, _) = st[r * 3 + k]
                val cell = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(R.drawable.pix_card); setPadding(dpi(6f), dpi(6f), dpi(4f), dpi(6f)) }
                cell.addView(ImageView(this).apply { setImageDrawable(die(col, 1 + k + r * 3)) }, LinearLayout.LayoutParams(dpi(26f), dpi(26f)))
                val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(5f), 0, 0, 0) }
                tx.addView(tv(11f, 0xFFAAB0BC.toInt()).apply { text = nm })
                val v = tv(15f, 0xFFE8E2D4.toInt()); v.setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()); tx.addView(v); vals.add(v)
                cell.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
                cell.setOnClickListener { statDetail() }
                line.addView(cell, LinearLayout.LayoutParams(0, -2, 1f).apply { if (k > 0) leftMargin = dpi(4f) })
            }
            list.addView(line, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(4f) })
        }
        rows.add { val s2 = statList(); for (i in vals.indices) vals[i].text = s2[i].third }
    }
    private fun statDetail() {
        val sb = StringBuilder()
        for ((_, nm, v) in statList()) sb.append(nm).append("  ").append(v).append("\n")
        sb.append("골드 배율  x").append(Game.fmt(Game.gmul())).append("\n")
        sb.append("쉬는 동안 골드  초당 골드의 50%, 앱을 연 뒤 8시간까지 (배경화면 골드도 같이)\n\n")
        sb.append("[ 영웅별 한 방 ]\n")
        for (id in Game.party) { val h = Data.heroById[id] ?: continue
            sb.append(if (Game.tf.contains(id)) h.tf else h.nm).append("  ").append(Game.fmt(Game.heroHit(h))).append(" · 치명 ").append(Math.round(Dice.crit(id) * 100)).append("%\n") }
        sb.append("\n[ 스킨 ]\n공격력·골드  +").append(Game.skinPct()).append("%  (").append(Game.skinOwned.size).append("벌)\n")
        sb.append("\n[ 주사위 보물 ]\n")
        for (i in Game.RELICS.indices) sb.append(Game.RELICS[i].stat).append("  +").append(Game.relicPct(i).toInt()).append("%  (Lv").append(Game.relic[i]).append(")\n")
        var re: (() -> Unit)? = null
        fun n1(v: Double) = if (v == 0.0) "–" else (if (v % 1.0 == 0.0) v.toInt().toString() else String.format(if (v < 1) "%.2f" else "%.1f", v)) + "%"
        pixDialog("능력치") { b, _ ->
            // 영웅별 표: 기본 / 장비 / 강화 / 총합 (어디서 얼마가 오는지 한눈에)
            if (!Game.party.contains(statHero)) statHero = Game.party.firstOrNull() ?: ""
            val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for ((i, id) in Game.party.withIndex()) { val h = Data.heroById[id] ?: continue; val on = id == statHero
                val cell = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(if (on) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(5f), dpi(4f), dpi(5f), dpi(5f)) }
                cell.addView(ImageView(this).apply { setImageDrawable(heroIcon(h)); scaleType = ImageView.ScaleType.FIT_CENTER }, LinearLayout.LayoutParams(dpi(30f), dpi(30f)))
                cell.addView(tv(12.5f, 0xFFE8E2D4.toInt()).apply { text = h.nm; setPadding(dpi(4f), 0, 0, 0) }, LinearLayout.LayoutParams(0, -2, 1f))
                cell.setOnClickListener { statHero = id; re?.invoke() }
                bar.addView(cell, LinearLayout.LayoutParams(0, -2, 1f).apply { if (i > 0) leftMargin = dpi(4f) }) }
            b.addView(bar)
            Data.heroById[statHero]?.let { h -> val id = h.id
                fun line(cells: List<String>, head: Boolean) = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL
                    for ((i, t) in cells.withIndex()) addView(tv(if (head) 11f else 13f, if (head) 0xFFB4B9C4.toInt() else if (i == 3) 0xFFE6CF9A.toInt() else 0xFFE8E2D4.toInt()).apply { text = t; gravity = Gravity.CENTER; if (!head) { background = nine(R.drawable.pix_slot); setPadding(0, dpi(6f), 0, dpi(7f)) } }, LinearLayout.LayoutParams(0, -2, 1f).apply { if (i > 0) leftMargin = dpi(3f) }) }
                val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
                box.addView(line(listOf("기본", "장비", "강화", "총합"), true))
                fun stat(nm: String, base: Double, gear: Double, up: Double, note: String) {
                    box.addView(dText(nm, 13.5f, 0xFFE8D8B0.toInt()), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(6f) })
                    box.addView(line(listOf(n1(base), n1(gear), n1(up), n1(base + gear + up)), false), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(2f) })
                    box.addView(dText(note, 11.5f, 0xFF8E95A3.toInt()), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(1f) }) }
                stat("피해량", h.dp + min(Game.pr(id), 4) * 3.0, Game.gearH(id, "dmg"), Game.pts(id, 0) * Game.PT_STEP[0], "지금 한 방 " + Game.fmt(Game.heroHit(h)) + " · 기본은 영웅 보너스와 승급")
                stat("공격 속도", h.cr, Game.gearH(id, "cd"), Game.pts(id, 1) * Game.PT_STEP[1], "지금 " + String.format("%.2f", Game.heroIntv(h)) + "초마다 한 번 공격")
                stat("치명타 확률", 12 + (Dice.crit(id) + Tree.f("g1")) * 100, 0.0, Game.pts(id, 2) * Game.PT_STEP[2], "기본은 12%에 주사위와 패시브를 더한 값")
                stat("치명타 피해", 200.0, 0.0, Game.pts(id, 3) * Game.PT_STEP[3], "치명타가 터지면 한 방에 이만큼 곱해요")
                b.gap(dCard(box), 5f)
                b.gap(dCard(dText("한 방 = 파티 공격력 × 영웅 무기 × (100% + 피해량) × 주사위\n강화 칸은 영웅 탭의 동료 강화에서 찍은 점수예요.", 12.5f, 0xFFB4B9C4.toInt())), 5f)
            }
            sb.toString().trim().split("\n\n").forEach { part -> b.gap(dCard(dText(part)), 5f) }
        }
        re = lastRefill
    }
    private var statHero = ""
    private fun buildGear() {
        // 누구 장비인지 고르기: 가진 영웅·몬스터만 한 줄에 5칸씩 바둑판으로 (옆으로 밀지 않아도 한눈에 보여요). 출전이 앞
        header("누구 장비를 볼까요? · 출전 " + Game.party.size + " · 전체 " + gearWho().size, null, null)
        val ids = gearWho(); val cols = 5
        for (r0 in ids.indices step cols) {
            val line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for (k in 0 until cols) { val id = ids.getOrNull(r0 + k); val h = id?.let { Data.heroById[it] }
                if (h == null) { line.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f).apply { if (k > 0) leftMargin = dpi(4f) }); continue }
                val on = id == Game.gearSel(); val n = Game.eq(id).count { it != null }; val inP = Game.inParty(id)
                val cell = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL; background = nine(if (on) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(2f), dpi(5f), dpi(2f), dpi(5f)) }
                cell.addView(iconView(heroIcon(h), if (inP) 0xFFE6C578.toInt() else 0).apply { (this as? Portrait)?.badge = if (inP) (Game.party.indexOf(id) + 1).toString() else null }, LinearLayout.LayoutParams(dpi(44f), dpi(44f)))
                cell.addView(tv(11.5f, if (on) 0xFFFFE9A0.toInt() else Color.WHITE).apply { gravity = Gravity.CENTER; text = h.nm; setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(2f) })
                cell.addView(tv(10.5f, if (inP) 0xFF9EF07A.toInt() else 0xFF8E95A3.toInt()).apply { gravity = Gravity.CENTER; text = "장비 " + n + "/6" }, LinearLayout.LayoutParams(-1, -2))
                cell.setOnClickListener { Game.gearHero = id; Game.invVer++; buildList() }
                line.addView(cell, LinearLayout.LayoutParams(0, -2, 1f).apply { if (k > 0) leftMargin = dpi(4f) })
            }
            list.addView(line, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(4f) })
        }
        val left = Data.heroes.count { !Game.owned.contains(it.id) }
        if (left > 0) list.addView(tv(11.5f, 0xFF8A8296.toInt()).apply { gravity = Gravity.CENTER; text = "아직 못 만난 영웅 " + left + "명 · 길과 주사위에서 만나요" }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(5f) })
        gearBoard()
        addStats()
    }
    /** 장비 한 칸: 그림 + 등급 글자 + 강화 단계. 비어 있으면 부위 이름 */
    private fun gearCell(it: Item?, hint: String, on: () -> Unit): View {
        val f = FrameLayout(this).apply { background = slotBg(it?.let { i -> gradeOf(i).color } ?: 0); setOnClickListener { on() } }
        if (it != null) {
            f.addView(ImageView(this).apply { setImageDrawable(gearIcon(it)); scaleType = ImageView.ScaleType.FIT_CENTER }, FrameLayout.LayoutParams(-1, -1).apply { val m = dpi(6f); setMargins(m, m, m, m) })
            f.addView(tv(10.5f, gradeOf(it).color).apply { text = gradeOf(it).g; typeface = Sprites.title; setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.START).apply { leftMargin = dpi(5f); topMargin = dpi(2f) })
            if (it.enh > 0) f.addView(tv(11.5f, Color.WHITE).apply { text = "+" + it.enh; typeface = Sprites.title; setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.END).apply { rightMargin = dpi(5f); bottomMargin = dpi(2f) })
        } else if (hint.isNotEmpty()) f.addView(tv(10.5f, 0xFF8A7A66.toInt()).apply { text = hint; gravity = Gravity.CENTER }, FrameLayout.LayoutParams(-1, -2, Gravity.CENTER))
        return f
    }
    private fun gearWho() = Game.party + Game.owned.filter { !Game.inParty(it) && Data.heroById.containsKey(it) }
    private fun gearGo(d: Int) { val who = gearWho(); if (who.isEmpty()) return; Game.gearHero = who[(who.indexOf(Game.gearSel()).coerceAtLeast(0) + d + who.size) % who.size]; Game.invVer++ }
    /** 아이템창: 가운데 영웅, 양옆에 낀 장비 6칸, 아래에 가방 20칸. 칸을 누르면 정보 창 */
    private fun gearBoard() {
        val hid = Game.gearSel(); val h = Data.heroById[hid]
        val top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(R.drawable.pix_card); setPadding(dpi(8f), dpi(8f), dpi(8f), dpi(4f)) }
        fun col(idx: List<Int>) = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL
            for (si in idx) { if (si >= Data.slots.size) continue
                addView(gearCell(Game.equip[si], Data.slots[si].second) { val it = Game.equip[si]; if (it != null) itemInfo(it, si) else toast(Data.slots[si].second + " 칸이 비었어요. 아래 가방에서 장비를 눌러 끼워요") }, LinearLayout.LayoutParams(dpi(52f), dpi(52f)).apply { bottomMargin = dpi(4f) }) } }
        top.addView(col(listOf(0, 2, 4)))
        val mid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL }
        mid.addView(tv(13f, 0xFFE6CF9A.toInt()).apply { text = "LV. " + Game.hl; typeface = Sprites.title; gravity = Gravity.CENTER; setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) })
        val who = gearWho()   // 화살표로 영웅과 몬스터 동료를 차례로 넘겨요
        fun go(d: Int) { gearGo(d); buildList() }
        val pic = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }
        fun arrow(t: String, d: Int) = TextView(this).apply { text = t; typeface = Sprites.title; textSize = 20f; gravity = Gravity.CENTER; setTextColor(0xFFE6CF9A.toInt()); setShadowLayer(1f, 2f, 2f, 0xFF140B05.toInt()); alpha = if (who.size > 1) 1f else .3f; setOnClickListener { go(d) } }
        pic.addView(arrow("◀", -1), LinearLayout.LayoutParams(dpi(30f), dpi(60f)))
        pic.addView(StandView(this, hid), LinearLayout.LayoutParams(dpi(92f), dpi(104f)))
        pic.addView(arrow("▶", 1), LinearLayout.LayoutParams(dpi(30f), dpi(60f)))
        mid.addView(pic, LinearLayout.LayoutParams(-2, -2).apply { topMargin = dpi(2f) })
        mid.addView(tv(14.5f, 0xFFE8E2D4.toInt()).apply { text = (h?.nm ?: "") + "  " + (who.indexOf(hid) + 1) + "/" + who.size; gravity = Gravity.CENTER; setShadowLayer(1f, 1.5f, 1.5f, 0xFF140B05.toInt()) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(3f) })
        mid.addView(tv(11.5f, 0xFFAAB0BC.toInt()).apply { text = (if (Data.isMate(hid)) "몬스터 · " else "") + "장비 점수 " + Game.equip.filterNotNull().sumOf { it.score() }.toInt(); gravity = Gravity.CENTER })
        top.addView(mid, LinearLayout.LayoutParams(0, -2, 1f))
        top.addView(col(listOf(1, 3, 5)))
        list.addView(top, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(6f) })
        header("가방 " + Game.bag.size + "/20 · 모든 영웅 공용", "자동 장착") { autoEquip() }
        val bag = Game.bag.sortedByDescending { it.score() }
        for (r in 0 until 4) {
            val line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for (k in 0 until 5) { val it = bag.getOrNull(r * 5 + k)
                line.addView(gearCell(it, "") { if (it != null) itemInfo(it, -1) }, LinearLayout.LayoutParams(0, dpi(54f), 1f).apply { if (k > 0) leftMargin = dpi(4f) }) }
            list.addView(line, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(4f) })
        }
        row(iconView(ico("bless")), true, null, { Game.useBless = !Game.useBless; Game.save() }, { Game.useProtect = !Game.useProtect; Game.save() }) { t1, t2, a, b ->
            t1.text = "강화 재료"; t2.text = "강화석 " + Game.fmt(Game.stones) + "개 · 축복 " + Game.bless + "장 · 보호 " + Game.protect + "장"
            a?.let { setBtn(it, "축복\n" + (if (Game.useBless) "쓰기" else "안 씀"), true, col = if (Game.useBless) 0xFF8A6B1E.toInt() else 0xFF33334A.toInt()) }
            setBtn(b, "보호 주문서\n" + (if (Game.useProtect) "쓰기" else "안 씀"), true, col = if (Game.useProtect) 0xFF2B5A8A.toInt() else 0xFF33334A.toInt())
        }
        if (Game.bag.isNotEmpty()) list.addView(dOpt("가방 장비 모두 분해 · 강화석 +" + Game.bag.sumOf { it.stoneValue() }.toInt(), 0xFF4A2E32.toInt()) {
            val v = Game.bag.sumOf { it.stoneValue() }; Game.bag.clear(); Game.stones += v; Game.invVer++; World.toast(null, "모두 분해 · 강화석 +" + v.toInt(), 0xFF8FC4FF.toInt()); Game.save() }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dpi(6f) })
    }
    /** 지금 고른 영웅에게 칸마다 가방과 낀 것 중 점수가 가장 높은 장비를 끼워요 */
    private fun autoEquip() {
        var n = 0
        for ((si, s) in Data.slots.withIndex()) {
            val best = Game.bag.filter { it.def.slot == s.first }.maxByOrNull { it.score() } ?: continue
            val cur = Game.equip[si]
            if (cur == null || best.score() > cur.score()) { Game.bag.remove(best); Game.equip[si] = best; if (cur != null) Game.bag.add(cur); n++ }
        }
        if (n > 0) { Game.invVer++; World.heroHp = minOf(World.heroHp, Game.maxHp()); Game.save(); toast("더 좋은 장비 " + n + "개를 끼웠어요") } else toast("지금 낀 장비가 가장 좋아요")
    }
    /** 장비 정보 창. eq = 낀 칸 번호, 가방 장비면 -1 */
    private fun itemInfo(first: Item, eq: Int) {
        var re: (() -> Unit)? = null
        val hname = Data.heroById[Game.gearSel()]?.nm ?: ""
        pixDialog("장비 정보") { b, d ->
            val it = (if (eq >= 0) Game.equip[eq] else first) ?: return@pixDialog
            val g = gradeOf(it)
            val head = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            head.addView(iconView(gearIcon(it), g.color), LinearLayout.LayoutParams(dpi(64f), dpi(64f)))
            val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(10f), 0, 0, 0) }
            tx.addView(dText("[" + g.g + "] " + it.def.nm + (if (it.enh > 0) " +" + it.enh else ""), 16.5f, g.color))
            tx.addView(dText(it.def.slotKo + " · 장비 레벨 " + it.ilvl, 12.5f, 0xFFAAB0BC.toInt()))
            tx.addView(dText("장비 점수 " + it.score().toInt(), 13.5f, 0xFFE6CF9A.toInt()))
            head.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
            b.addView(head)
            b.gap(dCard(dText(it.line().replace(" · ", "\n"), 14.5f)), 8f)
            if (eq < 0) {
                val si = Data.slots.indexOfFirst { s -> s.first == it.def.slot }
                val cur = Game.equip.getOrNull(si)
                val df = (it.score() - (cur?.score() ?: 0.0)).toInt()
                b.gap(dCard(dText(if (cur == null) hname + "의 이 칸은 비어 있어요" else if (df > 0) hname + "가 낀 것보다 점수 +" + df + " ▲" else if (df < 0) hname + "가 낀 것보다 점수 " + df + " ▼" else hname + "가 낀 것과 점수가 같아요", 13f, if (cur == null || df > 0) 0xFF9EF07A.toInt() else if (df < 0) 0xFFFF9A8A.toInt() else 0xFFAAB0BC.toInt())), 6f)
                b.gap(dOpt(hname + "에게 끼기", 0xFF2E5578.toInt()) {
                    if (si >= 0 && Game.bag.remove(it)) { Game.equip[si] = it; if (cur != null) Game.bag.add(cur); Game.invVer++; World.heroHp = minOf(World.heroHp, Game.maxHp()); Game.save() }
                    d.dismiss() }, 8f)
                b.gap(dOpt("분해 · 강화석 +" + it.stoneValue().toInt(), 0xFF4A2E32.toInt()) {
                    if (Game.bag.remove(it)) { Game.stones += it.stoneValue(); Game.invVer++; World.toast("g/" + it.def.ic, it.def.nm + " 분해 · 강화석 +" + it.stoneValue().toInt(), 0xFF8FC4FF.toInt()); Game.save() }
                    d.dismiss() }, 6f)
            } else {
                if (it.enh >= 10) {
                    val nd = Data.items.firstOrNull { x -> x.slot == it.def.slot && x.g == it.def.g + 1 && x.key.split(":").last() == it.def.key.split(":").last() }
                    val c = it.enhCost() * 3
                    if (nd == null) b.gap(dText("끝까지 강화했어요. 최고 장비예요!", 13.5f, 0xFFE6CF9A.toInt()), 8f)
                    else b.gap(dOpt("등급 올리기 · 골드 " + Game.fmt(c), 0xFF8A6B1E.toInt()) {
                        if (Game.gold >= c) { Game.gold -= c; World.goldShown = Game.gold; Game.equip[eq] = Item(nd.key, it.ilvl, it.mr, it.sr, it.opts, 0); Game.invVer++; World.banner("등급 올리기 성공! [" + Data.grades[nd.g].g + "] " + nd.nm, Data.grades[nd.g].color); Game.save(); re?.invoke() } else toast("골드가 모자라요") }, 8f)
                } else {
                    val c = it.enhCost(); val sn = Game.stoneNeed(it)
                    b.gap(dCard(dText("강화 값: 골드 " + Game.fmt(c) + " · 강화석 " + sn + "개\n가진 것: 골드 " + Game.fmt(Game.gold) + " · 강화석 " + Game.fmt(Game.stones) + "개", 13f, if (Game.stones < sn || Game.gold < c) 0xFFFF9A8A.toInt() else 0xFFAAB0BC.toInt())), 6f)
                    b.gap(dOpt("강화하기 · 성공 " + (Game.enhRate(it) * 100).toInt() + "%", 0xFF3F6E58.toInt()) {
                        val r = Game.enhance(it)
                        if (r >= 0) { World.goldShown = Game.gold; World.enhFx(r, it); re?.invoke() }
                        else if (Game.stones < Game.stoneNeed(it)) toast("강화석이 모자라요\n보스·정예를 잡거나, 가방 장비를 분해하거나, 상점에서 골드로 사요")
                        else toast("골드가 모자라요") }, 6f)
                }
                if (it.def.ro > 0) b.gap(dOpt("옵션 바꾸기 · 결정 " + Game.rerollCost(it).toInt(), 0xFF574878.toInt()) {
                    val n = Game.reroll(it); if (n != null) re?.invoke() else toast("결정이 모자라요") }, 6f)
                b.gap(dOpt("벗어서 가방에 넣기", 0xFF3A3F4A.toInt()) {
                    if (Game.bag.size >= 20) toast("가방이 가득 찼어요") else { Game.equip[eq] = null; Game.bag.add(it); Game.invVer++; World.heroHp = minOf(World.heroHp, Game.maxHp()); Game.save(); d.dismiss() } }, 6f)
            }
        }
        re = lastRefill
    }

    private fun buildShop() {
        Game.ensureDeals()
        row(iconView(gemIcon()), false, null, null, { help("money") }) { t1, t2, _, b ->
            t1.text = "가진 것"; t2.text = "결정 " + Game.fmt(Game.crystals) + " · 강화석 " + Game.fmt(Game.stones) + " · 축복 " + Game.bless + " · 보호 " + Game.protect
            setBtn(b, "안내", true, col = 0xFF2A313D.toInt())
        }
        row(iconView(die("purple", 1 + Game.attDay % 6)), false, null, null, { Attend.show(this) }) { t1, t2, _, b ->
            t1.text = "출석 보상 · " + (Game.attDay % 7 + 1) + "일째"
            t2.text = if (Attend.canClaim()) "오늘 보상을 받을 수 있어요: 결정 " + Attend.REWARD[Game.attDay % 7] else "오늘은 받았어요. 내일 또 와요"
            setBtn(b, if (Attend.canClaim()) "받기" else "보기", true, col = if (Attend.canClaim()) 0xFF574878.toInt() else 0xFF4A2E32.toInt())
        }
        row(iconView(die("blue", 6)), false, null, null, { adsOffDay() }) { t1, t2, _, b ->
            val off = Game.adsOff()
            t1.text = if (off) "일반 광고 꺼짐 · " + adsLeft() + " 남음" else "일반 광고 하루 끄기"
            t2.text = if (off) "보상 광고(주사위 보너스)는 그대로 볼 수 있어요" else "광고 1편 보면 24시간 동안 배너·전면 광고 없음"
            setBtn(b, if (off) "시간\n더하기" else "광고 보고\n끄기", true, col = 0xFF2E5578.toInt())
        }
        mulBar("주사위 보물 · 영구 +1%")
        for (i in Game.RELICS.indices) {
            val r = Game.RELICS[i]
            fun dieIc() = die(r.col, 1 + min(5, Game.relic[i] / 10))
            val ic = iconView(dieIc())
            row(ic, false, null, null, {
                val (k, c) = Game.relicPlan(i, mul)
                if (Game.gold >= c) { val before = Game.relic[i] / 10; Game.gold -= c; World.goldShown = Game.gold; Game.relic[i] += k; Daily.add(1, k)
                    if (Game.relic[i] / 10 > before) World.banner(r.nm + " Lv" + Game.relic[i] + "! 보너스 +5%", 0xFFE6CF9A.toInt())
                    Game.save() }
            }) { t1, t2, _, b ->
                t1.text = r.nm + " Lv" + Game.relic[i]
                t2.text = r.stat + " +" + Game.relicPct(i).toInt() + "% · 다음 10레벨 +5% 보너스"
                ic.setImageDrawable(dieIc())
                setBtn(b, Game.fmt(Game.relicCost(i)), Game.gold >= Game.relicCost(i))
            }
        }
        header("상점", null, null)
        data class S(val icon: BitmapDrawable?, val nm: String, val sub: String, val price: () -> Double, val cur: Int, val buy: () -> Unit)
        val shop = listOf(
            S(ico("coins2"), "광고 보고 골드 주사위", "광고 1편 = 주사위 3개를 굴려 10분 동안 골드 ×2 ~ ×4", { 0.0 }, 2) { OfflineDice.buff(this) },
            S(ico("box"), "장비 뽑기", "S 1.6% · SS 0.35% · SSS 0.05%", { 100.0 }, 1) { openBox(1, false) },
            S(ico("box10"), "장비 뽑기 10번", "B 등급 이상 1개 꼭 들어 있어요", { 900.0 }, 1) { openBox(10, false) },
            S(ico("box_plus"), "고급 장비 뽑기", "B 이상만 · S 5% · SS 0.9% · SSS 0.1%", { 300.0 }, 1) { openBox(1, true) },
            S(ico("stones"), "강화석 20개", "장비 강화에 써요", { Game.boxCost() * 1.5 }, 0) { Game.stones += 20; World.toast(null, "강화석 +20", 0xFF8FC4FF.toInt()) },
            S(ico("bless"), "축복 주문서", "강화 성공 확률 +20%", { 30.0 }, 1) { Game.bless++; World.toast(null, "축복 주문서 +1", 0xFFE6CF9A.toInt()) },
            S(ico("protect"), "보호 주문서", "강화가 실패해도 단계가 안 떨어져요", { 50.0 }, 1) { Game.protect++; World.toast(null, "보호 주문서 +1", 0xFF8FC4FF.toInt()) },
            S(ico("pot_gold"), "골드 2배 물약", "10분 동안 골드 2배 (겹치면 시간 추가)", { 40.0 }, 1) { val n = System.currentTimeMillis(); if (Game.goldBuff <= n) Game.goldBuffMul = 2.0; Game.goldBuff = maxOf(Game.goldBuff, n) + 600_000L; World.banner("골드 2배!", 0xFFE6C578.toInt()) },
            S(ico("pot_atk"), "힘의 물약", "10분 동안 공격력 2배", { 40.0 }, 1) { val n = System.currentTimeMillis(); Game.atkBuff = maxOf(Game.atkBuff, n) + 600_000L; World.banner("힘이 넘쳐요! 공격력 2배", 0xFFFF7A6E.toInt()) })
        for (x in shop) row(iconView(x.icon), false, null, null, {
            if (x.cur == 2) { watchAd { x.buy(); Game.save() }; return@row }
            val p = x.price()
            val ok = if (x.cur == 0) Game.gold >= p else Game.crystals >= p
            if (ok) { if (x.cur == 0) { Game.gold -= p; World.goldShown = Game.gold } else Game.crystals -= p; x.buy(); Game.save() }
        }) { t1, t2, _, b ->
            t1.text = x.nm; t2.text = x.sub; val p = x.price()
            if (x.cur == 2) { setBtn(b, "광고 보기", true, col = 0xFF2E5578.toInt()); return@row }
            setBtn(b, (if (x.cur == 0) "" else "결정 ") + Game.fmt(p), if (x.cur == 0) Game.gold >= p else Game.crystals >= p, col = if (x.cur == 0) 0xFF3F6E58.toInt() else 0xFF574878.toInt())
        }
        val free = System.currentTimeMillis() > Game.freeRefresh
        header("떠돌이 상인 · 4시간마다 교체", if (free) "무료 새로고침" else "새로고침 결정 20") {
            if (System.currentTimeMillis() > Game.freeRefresh) { Game.freeRefresh = System.currentTimeMillis() + 3600_000L; Game.refreshDeals() }
            else if (Game.crystals >= 20) { Game.crystals -= 20; Game.refreshDeals() }
        }
        row(iconView(crop("h/bolt_pt", 48, 0, 0)), false, null, null, {}) { t1, t2, _, b ->
            val left = maxOf(0L, Game.dealsUntil - System.currentTimeMillis()) / 1000
            t1.text = "다음 물건까지 " + (left / 3600) + ":" + String.format("%02d:%02d", left / 60 % 60, left % 60)
            t2.text = if (System.currentTimeMillis() > Game.freeRefresh) "무료 새로고침이 있어요" else "무료 새로고침은 1시간마다"
            b.visibility = View.INVISIBLE
        }
        for (d in Game.deals) {
            val ic = if (d.item != null) gearIcon(d.item) else ico(if (d.kind == "stones") "stones" else if (d.kind == "bless") "bless" else "protect")
            row(iconView(ic, d.item?.let { gradeOf(it).color } ?: 0), false, null, null, {
                if (d.sold || Game.gold < d.price) return@row
                Game.gold -= d.price; World.goldShown = Game.gold; d.sold = true
                when (d.kind) {
                    "gear" -> { val it = d.item!!; Game.pickUp(it); World.toast("g/" + it.def.ic, "[" + gradeOf(it).g + "] " + it.def.nm + (if (Game.isEquipped(it)) " 장착!" else " 가방에"), gradeOf(it).color) }
                    "stones" -> Game.stones += d.amount
                    "bless" -> Game.bless += d.amount
                    else -> Game.protect += d.amount
                }
                Game.save()
            }) { t1, t2, _, b ->
                if (d.item != null) { val g = gradeOf(d.item); t1.text = "[" + g.g + "] " + d.item.def.nm + " · " + d.item.def.slotKo; t1.setTextColor(g.color); t2.text = d.item.line() }
                else { t1.text = when (d.kind) { "stones" -> "강화석 " + d.amount + "개 묶음"; "bless" -> "축복 주문서 " + d.amount + "장"; else -> "보호 주문서 " + d.amount + "장" }; t2.text = "떠돌이 상인 특가" }
                if (d.sold) setBtn(b, "팔림", false, true) else setBtn(b, Game.fmt(d.price), Game.gold >= d.price)
            }
        }
    }

    private fun openBox(n: Int, premium: Boolean) {
        val got = Game.openBox(n, premium)
        for (it in got) Game.pickUp(it)
        val best = got.maxByOrNull { it.def.g }!!
        World.banner("상자 열기! 최고 [" + gradeOf(best).g + "] " + best.def.nm, gradeOf(best).color)
        pixDialog(if (n > 1) "장비 뽑기 " + n + "번" else "장비 뽑기", "좋아요") { box, _ ->
            var line: LinearLayout? = null
            val srt = got.sortedByDescending { it.def.g }
            srt.forEachIndexed { i, it ->
                if (i % 5 == 0) { line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER }; box.addView(line) }
                line!!.addView(iconView(gearIcon(it), gradeOf(it).color), LinearLayout.LayoutParams(dpi(if (n > 1) 52f else 84f), dpi(if (n > 1) 52f else 84f)).apply { setMargins(dpi(3f), dpi(3f), dpi(3f), dpi(3f)) })
            }
            val list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            for (it in srt) list.addView(dText("[" + gradeOf(it).g + "] " + it.def.nm + (if (Game.isEquipped(it)) "  장착!" else ""), 14f, gradeOf(it).color))
            box.gap(dCard(list), 8f)
        }
        Game.invVer++; Game.save()
    }

    private fun refresh() {
        rows.forEach { it() }
        // 방금 따라온 몬스터 동료: 앱을 보고 있을 때 한 번 크게 알려요
        if (Meet.joined.isNotEmpty() && !splashOn) { val id = Meet.joined; Meet.joined = ""; Data.heroById[id]?.let { newHero(it) } }
        if (Game.newMate.isNotEmpty() && !splashOn) { val id = Game.newMate; Game.newMate = ""; Game.awayMates.remove(id); Data.heroById[id]?.let { newHero(it) } }
    }

    /** 보상 광고 보기: 끝까지 보면 f. 아직 준비 안 됐으면 안내만 */
    private fun watchAd(f: () -> Unit) {
        if (!Ads.showReward(this, f)) toast("광고를 불러오는 중이에요. 잠시 뒤 다시 눌러 주세요")
    }

    private fun setWallpaper() {
        try {
            startActivity(Intent(WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER).putExtra(WallpaperManager.EXTRA_LIVE_WALLPAPER_COMPONENT, ComponentName(this, MarchWallpaperService::class.java)))
        } catch (e: Exception) {
            try { startActivity(Intent(WallpaperManager.ACTION_LIVE_WALLPAPER_CHOOSER)) } catch (e2: Exception) { toast("배경화면 설정을 열 수 없어요") }
        }
    }

    override fun onNewIntent(i: Intent?) {
        super.onNewIntent(i); if (i == null) return
        i.getStringExtra("wx")?.let { World.forceWx = it }
        i.getStringExtra("burst")?.let { for (k in 0 until 6) ui.postDelayed({ (list.getChildAt(2) as? LinearLayout)?.let { r -> burst.pop(r.getChildAt(r.childCount - 1), k == 5) } }, 2500L + k * 350) }
        i.getStringExtra("attend")?.let { ui.postDelayed({ Attend.show(this) }, 1500) }
        i.getStringExtra("profile")?.let { ui.postDelayed({ profile() }, 1500) }
        i.getStringExtra("settings")?.let { ui.postDelayed({ settings() }, 1500) }
        i.getStringExtra("pick")?.let { pv -> ui.postDelayed({ World.debugPick(pv == "2") }, 1500) }
        i.getStringExtra("offline")?.toLongOrNull()?.let { m -> ui.postDelayed({ OfflineDice.show(this, Game.gps * m * 60 * .5 + 1234, m, i.getStringExtra("offroll") == "1") }, 1500) }
        i.getStringExtra("die")?.toLongOrNull()?.let { ui.postDelayed({ World.debugDie() }, it * 1000) }
        i.getStringExtra("demo")?.toIntOrNull()?.let { Game.demo(it); World.heroHp = Game.maxHp(); World.goldShown = Game.gold; World.keepArt(); Game.heroVer++ }
        i.getStringExtra("roll")?.let { rv -> if (rv == "3") { Dice.lock.clear(); Dice.forceKind = "atk" }; if (rv == "4") { Dice.lock.clear(); Dice.forceKind = "star" }; ui.postDelayed({ World.rollNow() }, 1200) }
        if (i.getStringExtra("fever") == "1") ui.postDelayed({ World.addFever(100.0) }, 1200)
        i.getStringExtra("tab")?.toIntOrNull()?.let { tab = it; paintTabs(); buildList(); scroll.scrollTo(0, 0) }
    }

    /** 돌아왔을 때 뜨는 창들 (출석, 쉬는 동안 골드). 시작 화면이 끝난 뒤에 떠요 */
    /** 자리를 비운 동안: 비운 시간, 잡은 적, 골드, 강화석, 얻은 장비 목록. 닫으면 골드 주사위로 넘어가요 */
    private fun awaySummary(gold: Double, away: Long, next: () -> Unit) {
        val k = Game.awayK; val st = Game.awayStone; val gear = Game.awayGear.mapNotNull { Data.itemByKey[it] }; val mates = Game.awayMates.mapNotNull { Data.heroById[it] }
        Game.awayReset()
        fun box(big: String, small: String, gold: Boolean = false) = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER; background = nine(if (gold) R.drawable.pix_card_gold else R.drawable.pix_card); setPadding(dpi(6f), dpi(9f), dpi(6f), dpi(9f))
            addView(TextView(this@MainActivity).apply { text = big; typeface = Sprites.title; textSize = 19f; gravity = Gravity.CENTER; maxLines = 1; setTextColor(0xFFE6CF9A.toInt()); setShadowLayer(1f, 2f, 2f, 0xFF140B05.toInt()) }, LinearLayout.LayoutParams(-1, -2))
            addView(tv(12f, 0xFFB4B9C4.toInt()).apply { text = small; gravity = Gravity.CENTER }, LinearLayout.LayoutParams(-1, -2)) }
        val m = away / 60
        pixDialog("자리를 비운 동안", "계속") { b, _ ->
            val top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            top.addView(box(if (m >= 60) (m / 60).toString() + "시간 " + (m % 60) + "분" else m.toString() + "분", "비운 시간"), LinearLayout.LayoutParams(0, -2, 1f))
            if (k > 0) top.addView(box(Game.fmt(k.toDouble()), "잡은 적"), LinearLayout.LayoutParams(0, -2, 1f).apply { leftMargin = dpi(5f) })
            b.addView(top)
            b.gap(box("골드 +" + Game.fmt(gold), "다음 창에서 주사위를 굴리면 더 받아요", true), 5f)
            if (wasFull) {
                b.gap(dCard(dText("골드가 꽉 찼어요 · 8시간까지만 모여요\n8시간마다 들러 주세요", 13f, 0xFFFFCF4A.toInt())), 5f)
                if (!Notif.isOn(this) && !Notif.asked(this)) { Notif.setAsked(this)
                    b.gap(btn("꽉 차면 알려 주세요", 0xFF3F6E58.toInt(), Color.WHITE, 14f).apply { setOnClickListener { Notif.enable(this@MainActivity, true); toast("알림을 켰어요. 밤에는 보내지 않아요"); isEnabled = false; text = "알림 켰어요" } }, 6f) }
            }
            if (st > 0) b.gap(dCard(dText("강화석 +" + st.toInt(), 14f, 0xFF8FC4FF.toInt())), 5f)
            for (h in mates) { val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(R.drawable.pix_card_gold); setPadding(dpi(7f), dpi(5f), dpi(9f), dpi(6f)) }
                r.addView(iconView(heroIcon(h), 0xFFE6C578.toInt()), LinearLayout.LayoutParams(dpi(38f), dpi(38f)))
                r.addView(tv(14f, 0xFFE6CF9A.toInt()).apply { text = "새로운 동료! " + h.nm; setPadding(dpi(9f), 0, dpi(4f), 0) }, LinearLayout.LayoutParams(0, -2, 1f))
                b.gap(r, 5f) }
            if (gear.isNotEmpty()) {
                b.gap(dText("장비 " + gear.size + "개 획득", 14f, 0xFFE6CF9A.toInt()), 10f)
                for (def in gear.sortedByDescending { it.g }.take(8)) { val gr = Data.grades[def.g]
                    val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; background = nine(R.drawable.pix_card); setPadding(dpi(7f), dpi(5f), dpi(9f), dpi(6f)) }
                    r.addView(iconView(crop("g/" + def.ic, 0, 0, 0), gr.color), LinearLayout.LayoutParams(dpi(38f), dpi(38f)))
                    r.addView(tv(14f, 0xFFE8E2D4.toInt()).apply { text = def.nm; setPadding(dpi(9f), 0, dpi(4f), 0) }, LinearLayout.LayoutParams(0, -2, 1f))
                    r.addView(tv(14f, gr.color).apply { text = gr.g + " 등급" })
                    b.gap(r, 4f)
                }
                if (gear.size > 8) b.gap(dText("그 밖에 " + (gear.size - 8) + "개 더", 12.5f, 0xFF8E95A3.toInt()), 4f)
            }
        }.setOnDismissListener { var i = 0
            fun step() { val h = mates.getOrNull(i++); if (h == null || i > 3) next() else newHero(h) { step() } }
            step() }
    }

    private var wasFull = false
    private fun welcomeBack() {
        if (Attend.canClaim() && BuildConfig.DEBUG.not() || (Attend.canClaim() && intent?.getStringExtra("demo") == null && intent?.getStringExtra("tab") == null && intent?.getStringExtra("guide") == null && intent?.getStringExtra("wp") == null)) { if (Game.guide >= 3) Attend.show(this) }
        if (Game.tvNote) { Game.tvNote = false; Game.save()
            pixDialog("훈련이 한 번에 3배로 세졌어요", "알겠어요") { b, _ ->
                b.addView(dCard(dText("훈련 한 번이 +1% 에서 +3% 가 됐어요.\n그래서 레벨 숫자는 줄었지만 힘은 그대로예요.", 15f)))
                b.gap(dCard(dText("덜 쓰게 된 골드는 돌려드렸어요.", 13.5f, 0xFFE8D8B0.toInt())), 5f) } }
        if (Game.ecoNote) { Game.ecoNote = false; Game.save()
            pixDialog("숫자를 작게 새로 맞췄어요", "알겠어요") { b, _ ->
                b.addView(dCard(dText("골드와 강화 숫자가 너무 커져서\n작은 숫자로 다시 짰어요.", 15f)))
                b.gap(dCard(dText("처음부터: 골드, 훈련, 보물, 구역\n그대로: 영웅, 장비, 주사위, 패시브, 스킨, 결정, 영웅 레벨", 13.5f, 0xFFE8D8B0.toInt())), 5f) } }
        val (g, away) = Game.offlineGold()
        wasFull = Game.idleFull(); Game.appSeen = System.currentTimeMillis()   // 앱을 열었으니 8시간 새로 시작
        if (g > 0) {
            Game.last = System.currentTimeMillis()
            // 2027-01-03 꽉 찬 채로 열면: 먼저 영웅들 소동 → 짐 더미를 톡 → 다시 출발 → 그다음에 늘 보던 창
            if (wasFull && World.unloadPending()) { World.fussApp = true; World.fussGold = g; World.fussDone = { awaySummary(g, away) { OfflineDice.show(this, g, away / 60) } } }
            else awaySummary(g, away) { OfflineDice.show(this, g, away / 60) }
        }
    }

    override fun onResume() {
        super.onResume()
        Notif.opened(this)
        if (!::list.isInitialized) return
        Meet.check()   // 2일째: 어제 약속한 영웅이 바로 합류
        if (splashOn) backPending = true else welcomeBack()
        ui.post(tick)
        Bgm.start(this); Sfx.init(this); Sfx.on = true
    }

    override fun onPause() { super.onPause(); ui.removeCallbacks(tick); World.fussSettle(); Bgm.stop(); Sfx.on = false; Game.awayReset(); Game.appSeen = System.currentTimeMillis(); Game.save(); Notif.schedule(this) }
    override fun onRequestPermissionsResult(code: Int, perms: Array<out String>, res: IntArray) {
        super.onRequestPermissionsResult(code, perms, res)
        if (code == 71 && res.isNotEmpty() && res[0] != android.content.pm.PackageManager.PERMISSION_GRANTED) toast("폰 설정에서 알림을 허용해야 받을 수 있어요")
    }
}
