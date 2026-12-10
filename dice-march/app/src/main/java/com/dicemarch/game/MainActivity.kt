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
import android.util.TypedValue
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.widget.*

/** 앱 화면: 위에는 싸우는 장면, 아래에는 한 줄짜리 강화 목록. */
class MainActivity : Activity() {
    private val ui = Handler(Looper.getMainLooper())
    private var mul = 1
    private lateinit var list: LinearLayout
    private val rows = ArrayList<() -> Unit>()
    private val mulBtns = ArrayList<Button>()
    private val tick = object : Runnable { override fun run() { refresh(); ui.postDelayed(this, 250) } }

    private fun dp(v: Float) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, resources.displayMetrics)
    private fun round(col: Int, r: Float, stroke: Int = 0) = GradientDrawable().apply { setColor(col); cornerRadius = dp(r); if (stroke != 0) setStroke(dp(1f).toInt(), stroke) }

    inner class GameView(c: Context) : View(c) {
        override fun onDraw(c: Canvas) {
            val s = width / 390f
            World.vw = 390f; World.vh = height / s; World.fieldH = height / s; World.top = 0f; World.wallpaper = false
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
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(0xFF0B0B12.toInt()) }
        root.addView(GameView(this), LinearLayout.LayoutParams(-1, 0, 63f))
        val pan = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; background = round(0xFF171725.toInt(), 0f) }
        root.addView(pan, LinearLayout.LayoutParams(-1, 0, 37f))
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(10f).toInt(), dp(8f).toInt(), dp(10f).toInt(), dp(6f).toInt()) }
        val wpBtn = btn("배경화면 설정", 0xFF2B3A6B.toInt(), Color.WHITE, 14f)
        wpBtn.setOnClickListener { setWallpaper() }
        bar.addView(wpBtn, LinearLayout.LayoutParams(-2, dp(38f).toInt()))
        bar.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        for ((label, m) in listOf("x1" to 1, "x10" to 10, "최대" to 0)) {
            val bt = btn(label, 0xFF25253A.toInt(), Color.WHITE, 14f)
            bt.setOnClickListener { mul = m; paintMul(); refresh() }
            mulBtns.add(bt); bt.tag = m
            bar.addView(bt, LinearLayout.LayoutParams(dp(56f).toInt(), dp(38f).toInt()).apply { leftMargin = dp(6f).toInt() })
        }
        pan.addView(bar)
        list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(10f).toInt(), 0, dp(10f).toInt(), dp(12f).toInt()) }
        pan.addView(ScrollView(this).apply { addView(list) }, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)
        paintMul(); buildList()
    }

    private fun btn(t: String, bg: Int, fg: Int, size: Float) = Button(this).apply {
        text = t; isAllCaps = false; setTextColor(fg); textSize = size; typeface = Sprites.font
        background = round(bg, 10f); setPadding(dp(10f).toInt(), 0, dp(10f).toInt(), 0); minWidth = 0; minimumWidth = 0; minHeight = 0; minimumHeight = 0
        stateListAnimator = null
    }

    private fun paintMul() { for (b in mulBtns) { val on = b.tag == mul; b.background = round(if (on) 0xFFFFCF4A.toInt() else 0xFF25253A.toInt(), 10f); b.setTextColor(if (on) 0xFF2A1D00.toInt() else Color.WHITE) } }

    private fun icon(name: String, cell: Int, f: Int, row: Int): ImageView = ImageView(this).apply {
        val bm = Sprites[name]
        if (bm != null) {
            val crop = Bitmap.createBitmap(bm, f * cell, row * cell, cell, cell)
            setImageDrawable(BitmapDrawable(resources, crop).apply { paint.isFilterBitmap = false })
        }
        scaleType = ImageView.ScaleType.FIT_CENTER; background = round(0xFF0D0D17.toInt(), 10f)
        val p = dp(3f).toInt(); setPadding(p, p, p, p)
    }

    private fun row(ic: ImageView, title: String, sub: String, onBuy: () -> Unit, update: (TextView, TextView, Button) -> Unit) {
        val r = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(4f).toInt(), dp(7f).toInt(), dp(4f).toInt(), dp(7f).toInt()) }
        r.addView(ic, LinearLayout.LayoutParams(dp(42f).toInt(), dp(42f).toInt()))
        val tx = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(10f).toInt(), 0, dp(8f).toInt(), 0) }
        val t1 = TextView(this).apply { text = title; setTextColor(0xFFF4EFE2.toInt()); textSize = 16f; typeface = Sprites.font; maxLines = 1; ellipsize = android.text.TextUtils.TruncateAt.END }
        val t2 = TextView(this).apply { text = sub; setTextColor(0xFFA8A3B8.toInt()); textSize = 13f; typeface = Sprites.font; maxLines = 1; ellipsize = android.text.TextUtils.TruncateAt.END }
        tx.addView(t1); tx.addView(t2)
        r.addView(tx, LinearLayout.LayoutParams(0, -2, 1f))
        val b = btn("", 0xFF3D8C4A.toInt(), Color.WHITE, 15f)
        b.setOnClickListener { onBuy(); refresh() }
        r.addView(b, LinearLayout.LayoutParams(dp(100f).toInt(), dp(48f).toInt()))
        list.addView(r)
        list.addView(View(this).apply { setBackgroundColor(0xFF2B2B40.toInt()) }, LinearLayout.LayoutParams(-1, dp(1f).toInt()))
        rows.add { update(t1, t2, b) }
    }

    private fun setBtn(b: Button, label: String, enabled: Boolean, done: Boolean = false) {
        b.text = label; b.isEnabled = enabled && !done
        b.background = round(if (done) 0xFF2B2B40.toInt() else if (enabled) 0xFF3D8C4A.toInt() else 0xFF33334A.toInt(), 12f)
        b.setTextColor(if (done) 0xFFFFD76A.toInt() else if (enabled) Color.WHITE else 0xFF8D89A0.toInt())
    }

    private fun buildList() {
        list.removeAllViews(); rows.clear()
        val icons = listOf(Triple("e/hit_spark", 48, intArrayOf(2, 4)), Triple("e/glow_spark", 32, intArrayOf(0, 0)), Triple("e/hit_spark", 48, intArrayOf(1, 3)), Triple("e/coin_spin", 32, intArrayOf(0, 0)))
        for (i in 0..3) {
            val (n, cell, fr) = icons[i]
            row(icon(n, cell, fr[0], fr[1]), "", "", {
                val (k, c) = Game.plan(i, mul)
                if (!Game.maxed(i) && k > 0 && Game.gold >= c) { Game.gold -= c; World.goldShown = Game.gold; Game.lv[i] += k; if (i == 1) World.heroHp = Game.maxHp(); Game.save() }
            }) { t1, t2, b ->
                t1.text = Game.UPS[i].nm + "  Lv " + Game.lv[i]; t2.text = Game.eff(i)
                if (Game.maxed(i)) setBtn(b, "최대", false, true)
                else { val (k, c) = Game.plan(i, mul); setBtn(b, Game.fmt(c) + "\n+" + k + " 강화", Game.gold >= c) }
            }
        }
        data class Ex(val nm: String, val sub: String, val cost: Double, val ic: String, val ok: () -> Boolean, val need: () -> Boolean, val buy: () -> Unit)
        val ex = listOf(
            Ex("동료 루미", "불꽃 마법으로 뒤에서 공격", 800.0, "h/rumi_idle", { !Game.comp[0] }, { true }) { Game.comp[0] = true; World.banner("루미 합류!", 0xFFFF9A6E.toInt()) },
            Ex("동료 아리아", "수정 마법으로 뒤에서 공격", 12000.0, "h/aria_idle", { !Game.comp[1] }, { true }) { Game.comp[1] = true; World.banner("아리아 합류!", 0xFFC9A2FF.toInt()) },
            Ex("승급 변신", "공격력 40 필요 · 모두 변신, 힘 2.5배", 150000.0, "h/bolt2_idle", { !Game.promo }, { Game.lv[0] >= 40 }) { Game.promo = true; World.promoFx() })
        for (x in ex) row(icon(x.ic, 48, 0, 0), x.nm, x.sub, {
            if (x.ok() && x.need() && Game.gold >= x.cost) { Game.gold -= x.cost; World.goldShown = Game.gold; x.buy(); Game.save() }
        }) { _, _, b -> if (!x.ok()) setBtn(b, "완료", false, true) else setBtn(b, Game.fmt(x.cost), Game.gold >= x.cost && x.need()) }
        refresh()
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
