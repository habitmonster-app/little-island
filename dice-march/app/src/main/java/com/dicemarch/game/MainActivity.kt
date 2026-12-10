package com.dicemarch.game

import android.app.Activity
import android.app.AlertDialog
import android.app.WallpaperManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.drawable.BitmapDrawable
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
import kotlin.random.Random

/** 앱 화면: 위에는 싸우는 장면, 아래에는 강화 / 영웅 / 장비 탭. */
class MainActivity : Activity() {
    private val ui = Handler(Looper.getMainLooper())
    private var mul = 1
    private var tab = 0
    private lateinit var list: LinearLayout
    private lateinit var scroll: ScrollView
    private val rows = ArrayList<() -> Unit>()
    private val mulBtns = ArrayList<Button>()
    private val tabBtns = ArrayList<Button>()
    private var builtInv = -1; private var builtHero = -1
    private val tick = object : Runnable { override fun run() {
        if ((tab == 2 && builtInv != Game.invVer) || (tab == 1 && builtHero != Game.heroVer)) buildList()
        refresh(); ui.postDelayed(this, 250)
    } }

    private fun dp(v: Float) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, resources.displayMetrics)
    private fun dpi(v: Float) = dp(v).toInt()
    private fun round(col: Int, r: Float, stroke: Int = 0) = GradientDrawable().apply { setColor(col); cornerRadius = dp(r); if (stroke != 0) setStroke(dpi(2f), stroke) }

    inner class GameView(c: Context, private val wp: Boolean = false) : View(c) {
        override fun onDraw(c: Canvas) {
            val s = width / 390f
            World.vw = 390f; World.vh = height / s; World.fieldH = height / s; World.top = if (wp) 34f else 0f; World.wallpaper = wp
            World.tick(SystemClock.uptimeMillis())
            World.render(c, s)
            postInvalidateOnAnimation()
        }
        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (e.actionMasked == MotionEvent.ACTION_DOWN) { val s = width / 390f; World.tap(e.x / s, e.y / s) }
            return true
        }
    }

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        Game.init(this)
        window.statusBarColor = Color.BLACK
        intent?.getStringExtra("demo")?.toIntOrNull()?.let { Game.demo(it); World.heroHp = Game.maxHp(); World.goldShown = Game.gold; World.keepArt() }
        if (intent?.getStringExtra("wp") == "1") { setContentView(GameView(this, true)); return }
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(0xFF0B0B12.toInt()) }
        root.addView(GameView(this), LinearLayout.LayoutParams(-1, 0, 60f))
        val pan = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(0xFF171725.toInt()) }
        root.addView(pan, LinearLayout.LayoutParams(-1, 0, 40f))
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(8f), dpi(8f), dpi(8f), dpi(6f)) }
        for ((i, label) in listOf("강화", "영웅", "장비").withIndex()) {
            val bt = btn(label, 0xFF25253A.toInt(), Color.WHITE, 15f)
            bt.setOnClickListener { tab = i; paintTabs(); buildList(); scroll.scrollTo(0, 0) }
            tabBtns.add(bt); bar.addView(bt, LinearLayout.LayoutParams(dpi(58f), dpi(38f)).apply { rightMargin = dpi(5f) })
        }
        bar.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        for ((label, m) in listOf("x1" to 1, "x10" to 10, "최대" to 0)) {
            val bt = btn(label, 0xFF25253A.toInt(), Color.WHITE, 13f)
            bt.setOnClickListener { mul = m; paintMul(); refresh() }
            mulBtns.add(bt); bt.tag = m
            bar.addView(bt, LinearLayout.LayoutParams(dpi(44f), dpi(38f)).apply { leftMargin = dpi(4f) })
        }
        pan.addView(bar)
        list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(10f), 0, dpi(10f), dpi(12f)) }
        scroll = ScrollView(this).apply { addView(list) }
        pan.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)
        intent?.getStringExtra("tab")?.let { tab = it.toIntOrNull() ?: 0 }
        paintTabs(); paintMul(); buildList()
    }

    private fun btn(t: String, bg: Int, fg: Int, size: Float) = Button(this).apply {
        text = t; isAllCaps = false; setTextColor(fg); textSize = size; typeface = Sprites.font
        background = round(bg, 10f); setPadding(dpi(6f), 0, dpi(6f), 0); minWidth = 0; minimumWidth = 0; minHeight = 0; minimumHeight = 0
        stateListAnimator = null; setLineSpacing(0f, .92f)
    }
    private fun paintTabs() {
        tabBtns.forEachIndexed { i, b -> val on = i == tab; b.background = round(if (on) 0xFFFFCF4A.toInt() else 0xFF25253A.toInt(), 10f); b.setTextColor(if (on) 0xFF2A1D00.toInt() else Color.WHITE) }
        mulBtns.forEach { it.visibility = if (tab == 0) View.VISIBLE else View.GONE }
    }
    private fun paintMul() { for (b in mulBtns) { val on = b.tag == mul; b.background = round(if (on) 0xFFFFCF4A.toInt() else 0xFF25253A.toInt(), 10f); b.setTextColor(if (on) 0xFF2A1D00.toInt() else Color.WHITE) } }

    private fun crop(name: String, cell: Int, f: Int, row: Int): BitmapDrawable? {
        val bm = Sprites[name] ?: return null
        val c = if (cell == 0) bm else Bitmap.createBitmap(bm, f * cell, row * cell, cell, cell)
        return BitmapDrawable(resources, c).apply { paint.isFilterBitmap = cell == 0 }
    }
    private fun iconView(d: BitmapDrawable?, edge: Int = 0) = ImageView(this).apply {
        setImageDrawable(d); scaleType = ImageView.ScaleType.FIT_CENTER; background = round(0xFF0D0D17.toInt(), 10f, edge)
        val p = dpi(3f); setPadding(p, p, p, p)
    }
    private fun tv(size: Float, col: Int) = TextView(this).apply { setTextColor(col); textSize = size; typeface = Sprites.font; maxLines = 1; ellipsize = TextUtils.TruncateAt.END }

    /** 한 줄: 아이콘, 두 줄 글, 버튼 1~2개 */
    private fun row(ic: ImageView, two: Boolean, onText: (() -> Unit)?, onA: (() -> Unit)?, onB: () -> Unit, update: (TextView, TextView, Button?, Button) -> Unit) {
        val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(2f), dpi(6f), dpi(2f), dpi(6f)) }
        r.addView(ic, LinearLayout.LayoutParams(dpi(44f), dpi(44f)))
        val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dpi(9f), 0, dpi(6f), 0) }
        val t1 = tv(15f, 0xFFF4EFE2.toInt()); val t2 = tv(12.5f, 0xFFA8A3B8.toInt())
        tx.addView(t1); tx.addView(t2)
        if (onText != null) tx.setOnClickListener { onText() }
        r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
        var a: Button? = null
        if (two) { a = btn("", 0xFF2B3A6B.toInt(), Color.WHITE, 13f); a.setOnClickListener { onA?.invoke(); refresh() }; r.addView(a, LinearLayout.LayoutParams(dpi(56f), dpi(46f)).apply { rightMargin = dpi(5f) }) }
        val b = btn("", 0xFF3D8C4A.toInt(), Color.WHITE, 14f)
        b.setOnClickListener { onB(); refresh() }
        r.addView(b, LinearLayout.LayoutParams(dpi(92f), dpi(46f)))
        list.addView(r)
        list.addView(View(this).apply { setBackgroundColor(0xFF2B2B40.toInt()) }, LinearLayout.LayoutParams(-1, dpi(1f)))
        rows.add { update(t1, t2, a, b) }
    }
    private fun header(t: String, btnLabel: String?, on: (() -> Unit)?) {
        val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dpi(2f), dpi(10f), dpi(2f), dpi(4f)) }
        val t1 = tv(14f, 0xFFFFD76A.toInt()); t1.text = t
        r.addView(t1, LinearLayout.LayoutParams(0, -2, 1f))
        if (btnLabel != null) { val b = btn(btnLabel, 0xFF6B2B2B.toInt(), Color.WHITE, 13f); b.setOnClickListener { on?.invoke(); refresh() }; r.addView(b, LinearLayout.LayoutParams(-2, dpi(34f))) }
        list.addView(r)
    }

    private fun setBtn(b: Button, label: String, enabled: Boolean, done: Boolean = false, col: Int = 0xFF3D8C4A.toInt()) {
        b.text = label; b.isEnabled = enabled && !done
        b.background = round(if (done) 0xFF2B2B40.toInt() else if (enabled) col else 0xFF33334A.toInt(), 12f)
        b.setTextColor(if (done) 0xFFFFD76A.toInt() else if (enabled) Color.WHITE else 0xFF8D89A0.toInt())
    }

    private fun buildList() {
        list.removeAllViews(); rows.clear()
        when (tab) { 0 -> buildUp(); 1 -> buildHeroes(); else -> buildGear() }
        builtInv = Game.invVer; builtHero = Game.heroVer
        refresh()
    }

    private fun buildUp() {
        val icons = listOf(Triple("e/hit_spark", 48, intArrayOf(2, 4)), Triple("e/glow_spark", 32, intArrayOf(0, 0)), Triple("e/hit_spark", 48, intArrayOf(1, 3)), Triple("e/coin_spin", 32, intArrayOf(0, 0)))
        for (i in 0..3) {
            val (n, cell, fr) = icons[i]
            row(iconView(crop(n, cell, fr[0], fr[1])), false, null, null, {
                val (k, c) = Game.plan(i, mul)
                if (!Game.maxed(i) && k > 0 && Game.gold >= c) { Game.gold -= c; World.goldShown = Game.gold; Game.lv[i] += k; if (i == 1) World.heroHp = Game.maxHp(); Game.save() }
            }) { t1, t2, _, b ->
                t1.text = Game.UPS[i].nm + "  Lv " + Game.lv[i]; t2.text = Game.eff(i)
                if (Game.maxed(i)) setBtn(b, "최대", false, true)
                else { val (k, c) = Game.plan(i, mul); setBtn(b, Game.fmt(c) + "\n+" + k + " 강화", Game.gold >= c) }
            }
        }
        row(iconView(crop("h/bolt_idle", 48, 0, 0)), false, null, null, { setWallpaper() }) { t1, t2, _, b ->
            t1.text = "배경화면으로 쓰기"; t2.text = "홈 화면에서 계속 걸어가며 싸워요"; setBtn(b, "설정", true, col = 0xFF2B3A6B.toInt())
        }
    }

    private fun heroIcon(h: Data.Hero) = crop("h/" + h.id + (if (Game.tf.contains(h.id)) "2" else "") + "_idle", 48, 0, 0)

    private fun buildHeroes() {
        header("출전 " + Game.party.size + "/3 · 이름을 누르면 자세히 보여요", null, null)
        val order = Data.heroes.sortedWith(compareBy({ if (Game.inParty(it.id)) Game.party.indexOf(it.id) else 99 }, { if (Game.owned.contains(it.id)) 0 else 1 }, { Game.recruitCost(it) }))
        for (h in order) {
            val id = h.id
            row(iconView(heroIcon(h), if (Game.inParty(id)) 0xFFFFCF4A.toInt() else 0), true, { detail(h) }, {
                if (!Game.owned.contains(id)) return@row
                if (Game.inParty(id)) { if (Game.party.size > 1) Game.party.remove(id) }
                else { if (Game.party.size >= 3) Game.party.removeAt(2); Game.party.add(id) }
                World.heroHp = Game.maxHp(); World.keepArt(); Game.heroVer++; Game.save()
            }, {
                if (!Game.owned.contains(id)) {
                    val c = Game.recruitCost(h)
                    if (Game.gold >= c) { Game.gold -= c; World.goldShown = Game.gold; Game.owned.add(id); if (Game.party.size < 3) Game.party.add(id); World.banner(h.nm + " 합류!", 0xFFFFD76A.toInt()); World.keepArt(); Game.heroVer++; Game.save() }
                } else if (Game.pr(id) < 5) {
                    val c = Game.promoCost(h)
                    if (Game.crystals >= c) { Game.crystals -= c; Game.promo[id] = Game.pr(id) + 1; World.banner(h.nm + " 승급 " + Game.pr(id) + "단계", 0xFFC9A2FF.toInt()); Game.heroVer++; Game.save() }
                } else if (Game.st(id) < 3) {
                    val c = Game.starCost(h)
                    if (Game.crystals >= c) { Game.crystals -= c; Game.stars[id] = Game.st(id) + 1; World.banner(h.nm + " ★" + Game.st(id), 0xFFFFD76A.toInt()); Game.heroVer++; Game.save() }
                }
            }) { t1, t2, a, b ->
                val own = Game.owned.contains(id); val p = Game.pr(id); val st = Game.st(id)
                t1.text = (if (Game.tf.contains(id)) h.tf else h.nm) + " · " + h.cls + (if (st > 0) " " + "★".repeat(st) else "") + (if (Game.inParty(id)) "  [" + (Game.party.indexOf(id) + 1) + "번]" else "")
                t1.setTextColor(if (Game.tf.contains(id)) 0xFFFFD76A.toInt() else 0xFFF4EFE2.toInt())
                t2.text = when {
                    !own -> h.ua + ": " + h.uad
                    p < 5 -> "승급 " + p + "/5 · " + h.ua + " · " + h.bonus
                    !Game.tf.contains(id) -> "변신: " + h.ct + " (" + Game.fmt(Game.progress(h)) + "/" + Game.fmt(Game.need(h)) + ")" + (if (!Game.inParty(id)) " · 출전해야 쌓여요" else "")
                    else -> h.tf + ": " + h.sk
                }
                if (a != null) { a.visibility = if (own) View.VISIBLE else View.INVISIBLE; setBtn(a, if (Game.inParty(id)) "빼기" else "출전", !(Game.inParty(id) && Game.party.size <= 1), col = if (Game.inParty(id)) 0xFF5A3A6B.toInt() else 0xFF2B3A6B.toInt()) }
                when {
                    !own -> { val c = Game.recruitCost(h); setBtn(b, "영입\n" + Game.fmt(c), Game.gold >= c) }
                    p < 5 -> { val c = Game.promoCost(h); setBtn(b, "승급 " + (p + 1) + "\n결정 " + Game.fmt(c), Game.crystals >= c, col = 0xFF6B4AA8.toInt()) }
                    st < 3 -> { val c = Game.starCost(h); setBtn(b, "별 ★" + (st + 1) + "\n결정 " + Game.fmt(c), Game.crystals >= c, col = 0xFF8A6B1E.toInt()) }
                    else -> setBtn(b, "최고", false, true)
                }
            }
        }
    }

    private fun detail(h: Data.Hero) {
        val msg = StringBuilder()
        if (h.line.isNotEmpty()) msg.append("\"").append(h.line).append("\"\n\n")
        msg.append("무기: ").append(h.wn).append(" (").append(h.wtk).append(if (h.aoe) ", 범위 공격" else ", 한 마리 공격").append(")\n")
        msg.append("보너스: ").append(h.bonus).append("\n\n")
        msg.append("고유 특성 · ").append(h.ua).append("\n").append(h.uad).append("\n\n")
        msg.append("변신 · ").append(h.tf).append("\n조건: 승급 5단계 뒤 ").append(h.ct).append("\n기술: ").append(h.sk)
        msg.append("\n\n승급 1~4단계: 단계마다 피해 +3%, 체력 +5%\n별 ★: 변신 기술 +10%, 변신 조건 10% 쉬워짐")
        AlertDialog.Builder(this).setTitle(h.nm + " · " + h.cls).setMessage(msg.toString()).setPositiveButton("닫기", null).show()
    }

    private fun gearIcon(it: Item?) = if (it == null) null else crop("g/" + it.def.ic, 0, 0, 0)

    private fun buildGear() {
        header("장착 장비 · 더 좋은 장비는 줍자마자 바로 껴요", null, null)
        for ((si, s) in Data.slots.withIndex()) {
            val it0 = Game.equip[si]
            row(iconView(gearIcon(it0), it0?.let { Data.grades[it.def.g].color } ?: 0), false, null, null, {
                val it = Game.equip[si] ?: return@row
                if (it.enh >= 10) {
                    val nd = Data.items.firstOrNull { d -> d.slot == it.def.slot && d.g == it.def.g + 1 && d.key.split(":").last() == it.def.key.split(":").last() }
                    val c = it.enhCost() * 3
                    if (nd != null && Game.gold >= c) { Game.gold -= c; World.goldShown = Game.gold; Game.equip[si] = Item(nd.key, it.ilvl, it.mr, it.sr, it.opts, 0); Game.invVer++; World.toast("g/" + nd.ic, "등급 올리기 성공! [" + Data.grades[nd.g].g + "] " + nd.nm, Data.grades[nd.g].color); Game.save() }
                    return@row
                }
                val c = it.enhCost()
                if (Game.gold < c) return@row
                Game.gold -= c; World.goldShown = Game.gold
                if (Random.nextDouble() < Data.enh[it.enh]) { it.enh++; World.toast("g/" + it.def.ic, it.def.nm + " +" + it.enh + " 강화 성공!", 0xFF7EE08A.toInt()) }
                else { if (it.enh > 0) it.enh--; World.toast("g/" + it.def.ic, it.def.nm + " 강화 실패… +" + it.enh, 0xFFFF7A6E.toInt()) }
                Game.invVer++; Game.save()
            }) { t1, t2, _, b ->
                val it = Game.equip[si]
                if (it == null) { t1.text = s.second + " · 비어 있음"; t2.text = "몬스터가 떨어뜨려요 (보스는 꼭)"; setBtn(b, "-", false); return@row }
                val g = Data.grades[it.def.g]
                t1.text = "[" + g.g + "] " + it.def.nm + (if (it.enh > 0) " +" + it.enh else ""); t1.setTextColor(g.color); t2.text = it.line()
                if (it.enh >= 10) { if (it.def.g >= 6) setBtn(b, "최고", false, true) else { val c = it.enhCost() * 3; setBtn(b, "등급 올리기\n" + Game.fmt(c), Game.gold >= c, col = 0xFF8A6B1E.toInt()) } }
                else { val c = it.enhCost(); setBtn(b, "강화 " + (Data.enh[it.enh] * 100).toInt() + "%\n" + Game.fmt(c), Game.gold >= c) }
            }
        }
        header("가방 " + Game.bag.size + "/20", if (Game.bag.isEmpty()) null else "모두 팔기") {
            val v = Game.bag.sumOf { it.sellPrice() }; Game.bag.clear(); Game.gold += v; World.goldShown = Game.gold; Game.invVer++
            World.toast(null, "가방 정리 +" + Game.fmt(v) + " 골드", 0xFFFFCF4A.toInt()); Game.save()
        }
        for (it in Game.bag.sortedByDescending { it.score() }) {
            val g = Data.grades[it.def.g]
            row(iconView(gearIcon(it), g.color), false, null, null, {
                val si = Data.slots.indexOfFirst { s -> s.first == it.def.slot }
                val cur = Game.equip[si]; Game.bag.remove(it); Game.equip[si] = it; if (cur != null) Game.bag.add(cur); Game.invVer++; World.heroHp = minOf(World.heroHp, Game.maxHp()); Game.save()
            }) { t1, t2, _, b ->
                t1.text = "[" + g.g + "] " + it.def.nm + (if (it.enh > 0) " +" + it.enh else "") + " · " + it.def.slotKo; t1.setTextColor(g.color); t2.text = it.line()
                setBtn(b, "끼기", true, col = 0xFF2B3A6B.toInt())
            }
        }
    }

    private fun refresh() { rows.forEach { it() } }

    private fun setWallpaper() {
        try {
            startActivity(Intent(WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER).putExtra(WallpaperManager.EXTRA_LIVE_WALLPAPER_COMPONENT, ComponentName(this, MarchWallpaperService::class.java)))
        } catch (e: Exception) {
            try { startActivity(Intent(WallpaperManager.ACTION_LIVE_WALLPAPER_CHOOSER)) } catch (e2: Exception) { Toast.makeText(this, "배경화면 설정을 열 수 없어요", Toast.LENGTH_SHORT).show() }
        }
    }

    override fun onResume() {
        super.onResume()
        if (!::list.isInitialized) return
        val (g, away) = Game.offlineGold()
        if (g > 0) {
            Game.last = System.currentTimeMillis()
            AlertDialog.Builder(this).setTitle("다녀오셨어요!")
                .setMessage((away / 60).toString() + "분 동안 영웅들이 모은 골드\n\n+" + Game.fmt(g) + " 골드")
                .setPositiveButton("받기") { _, _ -> World.gainGold(g); Game.save() }.setCancelable(false).show()
        }
        ui.post(tick)
    }

    override fun onPause() { super.onPause(); ui.removeCallbacks(tick); Game.save() }
}
