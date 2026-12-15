package com.dicemarch.game

import android.app.Activity
import android.app.Dialog
import android.graphics.*
import android.graphics.drawable.ColorDrawable
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.widget.Toast
import kotlin.math.*
import kotlin.random.Random

/**
 * "다녀오셨어요!" 창: 그냥 받거나, 광고를 보고 진화 주사위를 굴려 주사위 3개를 굴려 족보대로 ×2 ~ ×4 배로 받아요.
 */
object OfflineDice {
    fun show(a: Activity, gold: Double, awayMin: Long, auto: Boolean = false) {
        val d = Dialog(a, android.R.style.Theme_Translucent_NoTitleBar_Fullscreen)
        val v = DV(a, gold, awayMin) { mul -> World.gainGold(gold * mul); Game.save(); d.dismiss() }
        v.onAd = {
            if (auto) v.roll()
            else if (!Ads.showReward(a) { v.roll() }) Toast.makeText(a, "광고를 불러오는 중이에요. 잠시 뒤 다시 눌러 주세요", Toast.LENGTH_SHORT).show()
        }
        d.setContentView(v, ViewGroup.LayoutParams(-1, -1))
        d.window?.setBackgroundDrawable(ColorDrawable(0))
        d.setCancelable(false)
        d.show()
        if (auto) v.postDelayed({ v.roll() }, 2500)
    }

    private class DV(val a: Activity, val gold: Double, val away: Long, val done: (Double) -> Unit) : View(a) {
        var onAd: () -> Unit = {}
        var st = 0; var t0 = SystemClock.uptimeMillis(); var mul = 1.0; var combo = ""
        val COLS = listOf("red", "blue", "green", "purple", "yellow")
        val rc = arrayOf("red", "blue", "green"); val re = intArrayOf(1, 2, 3)   // 결과: 주사위 3개의 색과 눈
        val STOP = floatArrayOf(1.0f, 1.7f, 2.4f)                                // 하나씩 멈추는 때
        val sm = Paint().apply { isFilterBitmap = true }
        val add = Paint().apply { isFilterBitmap = true; xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) }
        val txt = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER }
        val stroke = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER; style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND; color = Color.BLACK }
        val fill = Paint()
        val stone = a.resources.getDrawable(R.drawable.pix_stone, null).mutate().apply { isFilterBitmap = false }
        val btnL = a.resources.getDrawable(R.drawable.pix_btn, null).mutate().apply { isFilterBitmap = false; colorFilter = PorterDuffColorFilter(0xFF8A6A4A.toInt(), PorterDuff.Mode.MULTIPLY) }
        val btnR = a.resources.getDrawable(R.drawable.pix_btn, null).constantState!!.newDrawable().mutate().apply { isFilterBitmap = false; colorFilter = PorterDuffColorFilter(0xFFF0B84A.toInt(), PorterDuff.Mode.MULTIPLY) }
        val rL = RectF(); val rR = RectF(); val dR = RectF()
        var sparks = ArrayList<FloatArray>()

        /** 족보: 아무것도 아니면 ×2, 같은 수 ×2.5, 같은 색 ×3, 같은 색·같은 수 ×4 */
        fun roll() {
            if (st != 0) return
            val r = Random.nextInt(100)
            val cs = COLS.shuffled(); val es = (1..6).shuffled()
            when {
                r < 55 -> { mul = 2.0; combo = "꽝"; for (i in 0..2) { rc[i] = cs[i]; re[i] = es[i] } }
                r < 82 -> { mul = 2.5; combo = "같은 수!"; for (i in 0..2) { rc[i] = cs[i]; re[i] = es[0] } }
                r < 97 -> { mul = 3.0; combo = "같은 색!"; for (i in 0..2) { rc[i] = cs[0]; re[i] = es[i] } }
                else -> { mul = 4.0; combo = "잭팟!"; for (i in 0..2) { rc[i] = cs[0]; re[i] = es[0] } }
            }
            st = 1; t0 = SystemClock.uptimeMillis(); invalidate()
        }
        fun ms(m: Double) = if (m == 2.5) "×2.5" else "×" + m.toInt()

        fun text(c: Canvas, s: String, x: Float, y: Float, size: Float, col: Int, tf: Typeface = Sprites.font, sw: Float = size * .22f) {
            txt.typeface = tf; stroke.typeface = tf; txt.textSize = size; stroke.textSize = size; stroke.strokeWidth = sw
            if (sw > 0) c.drawText(s, x, y, stroke); txt.color = col; c.drawText(s, x, y, txt)
        }
        fun die(c: Canvas, name: String, x: Float, y: Float, sz: Float, rot: Float = 0f) {
            val b = Sprites["d/$name"] ?: return
            c.save(); c.rotate(rot, x, y); dR.set(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2); c.drawBitmap(b, null, dR, sm); c.restore()
        }

        override fun onDraw(c: Canvas) {
            val s = width / 390f; val t = (SystemClock.uptimeMillis() - t0) / 1000f
            c.drawColor(0xD8000000.toInt())
            val H = height / s; val cy = H / 2
            val top = cy - 240; val bot = cy + 240
            fill.color = 0xFF1A1210.toInt(); c.drawRect(28 * s, (top + 4) * s, 362 * s, (bot - 4) * s, fill)
            stone.setBounds((24 * s).toInt(), (top * s).toInt(), (366 * s).toInt(), (bot * s).toInt()); stone.draw(c)
            c.save(); c.scale(s, s)
            text(c, "다녀오셨어요!", 195f, top + 54, 30f, 0xFFFFD76A.toInt(), Sprites.title)
            text(c, away.toString() + "분 동안 영웅들이 모은 골드", 195f, top + 82, 14f, 0xFFE8E2FF.toInt())
            val shown = if (st == 2) { val k = min(1f, (t - .2f).coerceAtLeast(0f) / 1.1f); gold * (1 + (mul - 1) * (1 - (1 - k) * (1 - k) * (1 - k))) } else gold
            text(c, "+" + Game.fmt(shown) + " 골드", 195f, top + 122, if (st == 2) 30f else 26f, 0xFFFFD23F.toInt(), Sprites.title)
            // 주사위 3개
            val dy = top + 215; val DS = 84f
            for (i in 0..2) {
                val x = 195f + (i - 1) * 104
                when {
                    st == 0 -> { val f = 1 + ((t / .5f).toInt() + i * 2) % 6; val cc = COLS[((t / .5f).toInt() + i) % 5]
                        die(c, cc + "_" + f, x, dy - abs(sin(t * 3 + i)) * 5, DS, sin(t * 3 + i) * 4) }
                    st == 1 && t < STOP[i] -> { // 구르는 중: 통통 튀고 눈·색이 빠르게 바뀌다 느려짐
                        val k = t / STOP[i]; val period = .04f + k * k * .16f; val n = (t / period).toInt()
                        val bounce = abs(cos(k * PI.toFloat() * (2.5f + i))) * (1 - k) * 60
                        die(c, COLS[(n + i) % 5] + "_" + (1 + (n * 7 + i) % 6), x, dy - bounce, DS, (1 - k) * 540 * k) }
                    else -> { // 멈춤: 결과
                        val lt = if (st == 1) t - STOP[i] else 9f
                        val pop = if (lt < .2f) 1 + .25f * sin(lt / .2f * PI.toFloat()) else 1f
                        val hit = st == 2 && mul > 2.0
                        if (hit || lt < .3f) Sprites["d/glow_" + rc[i]]?.let { g -> add.alpha = ((if (hit) .6f + .25f * sin(t * 6 + i) else 1 - lt / .3f) * 255).toInt(); val gz = DS * .95f; dR.set(x - gz, dy - gz, x + gz, dy + gz); c.drawBitmap(g, null, dR, add) }
                        die(c, rc[i] + "_" + re[i], x, dy, DS * pop) }
                }
            }
            if (st == 1 && t >= STOP[2] + .35f) { st = 2; t0 = SystemClock.uptimeMillis()
                if (mul > 2.0) for (i in 0 until (mul * 10).toInt()) sparks.add(floatArrayOf(195f, dy, (Random.nextFloat() - .5f) * 560, -Random.nextFloat() * 520 - 100, Random.nextFloat())) }
            if (st == 2) {
                for (sp in sparks) { val sx = sp[0] + sp[2] * t; val sy = sp[1] + sp[3] * t + 700 * t * t
                    if (t < 1.4f) { fill.color = (((1 - t / 1.4f) * 255).toInt() shl 24) or (if (sp[4] > .5f) 0xFFE066 else 0xFFFFFF); c.drawRect(sx - 3, sy - 3, sx + 3, sy + 3, fill) } }
                val pop = if (t < .25f) 1 + .35f * sin(t / .25f * PI.toFloat()) else 1f
                text(c, combo + " " + ms(mul), 195f, dy + 96, 34f * pop, when (mul) { 4.0 -> 0xFFFFD76A.toInt(); 3.0 -> 0xFFC9A2FF.toInt(); 2.5 -> 0xFF8FE4FF.toInt(); else -> 0xFFE8E2FF.toInt() }, Sprites.title)
            }
            // 족보표
            val ly = dy + 128
            val rows = listOf(Triple("아무것도 아니면", 2.0, 0xFFE8E2FF.toInt()), Triple("같은 수", 2.5, 0xFF8FE4FF.toInt()), Triple("같은 색", 3.0, 0xFFC9A2FF.toInt()), Triple("같은 색 · 같은 수", 4.0, 0xFFFFD76A.toInt()))
            for ((i, r) in rows.withIndex()) {
                val y = ly + i * 22f; val on = st == 2 && r.second == mul
                if (on) { fill.color = 0x55FFD76A; c.drawRect(60f, y - 15, 330f, y + 6, fill) }
                txt.textAlign = Paint.Align.LEFT; stroke.textAlign = Paint.Align.LEFT
                text(c, r.first, 70f, y, 14f, if (st == 2 && !on) 0xFF7A748C.toInt() else r.third)
                txt.textAlign = Paint.Align.RIGHT; stroke.textAlign = Paint.Align.RIGHT
                text(c, ms(r.second), 320f, y, 16f, if (st == 2 && !on) 0xFF7A748C.toInt() else r.third, Sprites.title)
                txt.textAlign = Paint.Align.CENTER; stroke.textAlign = Paint.Align.CENTER
            }
            // 버튼
            val by = bot - 72
            if (st == 0) {
                rL.set(44f, by, 150f, by + 52); rR.set(160f, by, 346f, by + 52)
                btn(c, btnL, rL, s); btn(c, btnR, rR, s)
                text(c, "받기", rL.centerX(), rL.centerY() + 7, 19f, Color.WHITE)
                text(c, "▶ 광고 보고 굴리기", rR.centerX(), rR.centerY() + 7, 18f, 0xFF3A2400.toInt(), sw = 0f)
            } else if (st == 2 && t > .5f) {
                rR.set(90f, by, 300f, by + 52); rL.setEmpty()
                btn(c, btnR, rR, s)
                text(c, "받기 " + ms(mul), rR.centerX(), rR.centerY() + 8, 22f, 0xFF3A2400.toInt(), Sprites.title, 0f)
            } else { rL.setEmpty(); rR.setEmpty() }
            c.restore()
            postInvalidateOnAnimation()
        }
        fun btn(c: Canvas, d: android.graphics.drawable.Drawable, r: RectF, s: Float) {
            c.restore(); d.setBounds((r.left * s).toInt(), (r.top * s).toInt(), (r.right * s).toInt(), (r.bottom * s).toInt()); d.draw(c); c.save(); c.scale(s, s)
        }

        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (e.actionMasked != MotionEvent.ACTION_UP) return true
            val s = width / 390f; val x = e.x / s; val y = e.y / s
            if (st == 0 && rL.contains(x, y)) done(1.0)
            else if (st == 0 && rR.contains(x, y)) onAd()
            else if (st == 2 && rR.contains(x, y)) done(mul)
            return true
        }
    }
}
