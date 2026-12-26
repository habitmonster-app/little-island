package com.dicemarch.game

import android.app.Activity
import android.app.Dialog
import android.graphics.*
import android.graphics.drawable.ColorDrawable
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import kotlin.math.*

/** 출석 보상: 7일 동안 결정을 점점 많이. 7일째는 결정 + ★황금 고정 주사위 굴림. 하루 한 번, 7일 뒤 처음부터 */
object Attend {
    val REWARD = intArrayOf(30, 50, 80, 120, 160, 220, 500)
    private fun today() = (System.currentTimeMillis() + java.util.TimeZone.getDefault().getOffset(System.currentTimeMillis())) / 86_400_000L
    fun canClaim() = Game.attLast < today()
    fun claim(): Int {
        if (!canClaim()) return -1
        val d = Game.attDay % 7
        Game.crystals += REWARD[d]; Game.attDay = (d + 1) % 7; Game.attLast = today()
        World.banner("출석 " + (d + 1) + "일째! 결정 +" + REWARD[d], 0xFFC9A2FF.toInt())
        if (d == 6) { Game.att7 = true; World.rollNow(true) }
        Game.shopVer++; Game.save()
        return d
    }

    private var open = false
    fun show(a: Activity) {
        if (open) return   // 두 번 겹쳐 뜨지 않게
        open = true
        val d = Dialog(a, android.R.style.Theme_Translucent_NoTitleBar_Fullscreen)
        d.setOnDismissListener { open = false }
        d.setContentView(AV(a) { d.dismiss() }, ViewGroup.LayoutParams(-1, -1))
        d.window?.setBackgroundDrawable(ColorDrawable(0))
        d.show()
    }

    private class AV(val a: Activity, val close: () -> Unit) : View(a) {
        val sm = Paint().apply { isFilterBitmap = true }
        val add = Paint().apply { isFilterBitmap = true; xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) }
        val txt = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER }
        val stroke = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER; style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND; color = Color.BLACK }
        val fill = Paint()
        fun nine(id: Int) = a.resources.getDrawable(id, null).constantState!!.newDrawable().mutate().apply { isFilterBitmap = false }
        val stone = nine(R.drawable.pix_stone); val card = nine(R.drawable.pix_card); val gold = nine(R.drawable.pix_card_gold); val slot = nine(R.drawable.pix_slot)
        val btn = nine(R.drawable.pix_btn)
        val rB = RectF(); val dR = RectF(); val t0 = SystemClock.uptimeMillis()
        var got = -1; var gotAt = 0L

        fun text(c: Canvas, s: String, x: Float, y: Float, size: Float, col: Int, tf: Typeface = Sprites.font, sw: Float = size * .22f) {
            txt.typeface = tf; stroke.typeface = tf; txt.textSize = size; stroke.textSize = size; stroke.strokeWidth = sw
            if (sw > 0) c.drawText(s, x, y, stroke); txt.color = col; c.drawText(s, x, y, txt)
        }
        fun box(c: Canvas, d: android.graphics.drawable.Drawable, l: Float, t: Float, r: Float, b: Float, s: Float) {
            c.restore(); d.setBounds((l * s).toInt(), (t * s).toInt(), (r * s).toInt(), (b * s).toInt()); d.draw(c); c.save(); c.scale(s, s)
        }

        override fun onDraw(c: Canvas) {
            val s = width / 390f; val t = (SystemClock.uptimeMillis() - t0) / 1000f
            c.drawColor(0xD8000000.toInt())
            val H = height / s; val cy = H / 2; val top = cy - 250; val bot = cy + 250
            fill.color = 0xFF1A1210.toInt(); c.drawRect(28 * s, (top + 4) * s, 362 * s, (bot - 4) * s, fill)
            stone.setBounds((24 * s).toInt(), (top * s).toInt(), (366 * s).toInt(), (bot * s).toInt()); stone.draw(c)
            c.save(); c.scale(s, s)
            text(c, "출석 보상", 195f, top + 50, 30f, 0xFFE6CF9A.toInt(), Sprites.title)
            text(c, "매일 한 번 · 7일째는 ★황금 주사위 굴림까지", 195f, top + 76, 13f, 0xFFE8E2FF.toInt())
            val can = Attend.canClaim(); val cur = Game.attDay % 7
            for (i in 0 until 7) {
                val big = i == 6
                val l = if (big) 46f else 46f + (i % 3) * 101f; val tp = top + 96 + (i / 3) * 106f
                val r = if (big) 344f else l + 96f; val b = tp + 100f
                val done = if (got >= 0) i <= got else i < cur
                val now = got < 0 && can && i == cur
                box(c, if (now || big) gold else card, l, tp, r, b, s)
                val cx = (l + r) / 2
                text(c, (i + 1).toString() + "일째", cx, tp + 22, 14f, if (now) 0xFFFFE9A0.toInt() else 0xFFE8E2D4.toInt())
                val dn = if (big) "gold" else "purple_" + (i + 1)
                if (now) Sprites["d/glow_" + (if (big) "gold" else "purple")]?.let { g -> add.alpha = ((.6f + .3f * sin(t * 5)) * 255).toInt(); dR.set(cx - 44, tp + 48 - 44, cx + 44, tp + 48 + 44); c.drawBitmap(g, null, dR, add) }
                Sprites["d/$dn"]?.let { bm -> val z = 40f + (if (now) abs(sin(t * 4)) * 4 else 0f); sm.alpha = if (done) 90 else 255; dR.set(cx - (if (big) 60 else 0) - z / 2, tp + 50 - z / 2, cx - (if (big) 60 else 0) + z / 2, tp + 50 + z / 2); c.drawBitmap(bm, null, dR, sm); sm.alpha = 255 }
                if (big) { text(c, "결정 " + REWARD[i], cx + 30, tp + 52, 20f, 0xFFC9A2FF.toInt(), Sprites.title); text(c, "+ ★황금 고정 굴림", cx + 30, tp + 76, 13f, 0xFFFFE9A0.toInt()) }
                else text(c, "결정 " + REWARD[i], cx, tp + 90, 15f, if (done) 0xFF8A849C.toInt() else 0xFFC9A2FF.toInt(), Sprites.title)
                if (done) text(c, "✔", cx - (if (big) 60 else 0), tp + 62, 34f, 0xFF5FE07A.toInt())
            }
            val by = bot - 70
            rB.set(90f, by, 300f, by + 52)
            val showCan = got < 0 && can
            btn.colorFilter = PorterDuffColorFilter(if (showCan) 0xFFF0B84A.toInt() else 0xFF8A6A4A.toInt(), PorterDuff.Mode.MULTIPLY)
            box(c, btn, rB.left, rB.top, rB.right, rB.bottom, s)
            text(c, if (showCan) "오늘 보상 받기" else if (got >= 0) "받았어요!" else "내일 또 와요 · 닫기", rB.centerX(), rB.centerY() + 7, 19f, if (showCan) 0xFF3A2400.toInt() else Color.WHITE, Sprites.title, if (showCan) 0f else 4f)
            c.restore()
            if (got >= 0 && SystemClock.uptimeMillis() - gotAt > 1100) { close(); return }
            postInvalidateOnAnimation()
        }

        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (e.actionMasked != MotionEvent.ACTION_UP) return true
            val s = width / 390f
            if (got >= 0) return true
            if (rB.contains(e.x / s, e.y / s)) { if (Attend.canClaim()) { got = Attend.claim(); gotAt = SystemClock.uptimeMillis() } else close() }
            else if (!Attend.canClaim()) close()
            return true
        }
    }
}
