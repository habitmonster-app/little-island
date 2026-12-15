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
 * "다녀오셨어요!" 창: 그냥 받거나, 광고를 보고 진화 주사위를 굴려 ×2 · ×3 · ×4 배로 받아요.
 * 주사위 눈이 곧 배율 (2·3·4 눈만 나와요). 굴리는 시간은 진화 주사위와 같은 느낌으로.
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

    private class DV(val a: Activity, val gold: Double, val away: Long, val done: (Int) -> Unit) : View(a) {
        var onAd: () -> Unit = {}
        var st = 0; var t0 = SystemClock.uptimeMillis(); var mul = 1; var faceCol = "red"
        val p = Paint().apply { isFilterBitmap = false }
        val sm = Paint().apply { isFilterBitmap = true }
        val add = Paint().apply { isFilterBitmap = true; xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) }
        val txt = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER }
        val stroke = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER; style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND; color = Color.BLACK }
        val fill = Paint()
        val stone = a.resources.getDrawable(R.drawable.pix_stone, null).mutate().apply { isFilterBitmap = false }
        val btnL = a.resources.getDrawable(R.drawable.pix_btn, null).mutate().apply { isFilterBitmap = false; colorFilter = PorterDuffColorFilter(0xFF8A6A4A.toInt(), PorterDuff.Mode.MULTIPLY) }
        val btnR = a.resources.getDrawable(R.drawable.pix_btn, null).constantState!!.newDrawable().mutate().apply { isFilterBitmap = false; colorFilter = PorterDuffColorFilter(0xFFF0B84A.toInt(), PorterDuff.Mode.MULTIPLY) }
        val rL = RectF(); val rR = RectF(); val dR = RectF()
        val cols = mapOf(2 to "red", 3 to "purple", 4 to "yellow")
        var sparks = ArrayList<FloatArray>()

        fun roll() {
            if (st != 0) return
            val r = Random.nextInt(100)
            mul = if (r < 60) 2 else if (r < 90) 3 else 4
            faceCol = cols[mul]!!
            st = 1; t0 = SystemClock.uptimeMillis(); invalidate()
        }

        fun text(c: Canvas, s: String, x: Float, y: Float, size: Float, col: Int, tf: Typeface = Sprites.font, sw: Float = size * .22f) {
            txt.typeface = tf; stroke.typeface = tf; txt.textSize = size; stroke.textSize = size; stroke.strokeWidth = sw
            c.drawText(s, x, y, stroke); txt.color = col; c.drawText(s, x, y, txt)
        }
        fun die(c: Canvas, name: String, x: Float, y: Float, sz: Float, rot: Float = 0f) {
            val b = Sprites["d/$name"] ?: return
            c.save(); c.rotate(rot, x, y); dR.set(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2); c.drawBitmap(b, null, dR, sm); c.restore()
        }

        override fun onDraw(c: Canvas) {
            val s = width / 390f; val t = (SystemClock.uptimeMillis() - t0) / 1000f
            c.drawColor(0xD0000000.toInt())
            c.save(); c.scale(s, s)
            val H = height / s; val cy = H / 2
            val top = cy - 230; val bot = cy + 230
            stone.setBounds((24 * s).toInt(), (top * s).toInt(), (366 * s).toInt(), (bot * s).toInt())
            c.restore(); stone.draw(c); c.save(); c.scale(s, s)
            text(c, "다녀오셨어요!", 195f, top + 52, 30f, 0xFFFFD76A.toInt(), Sprites.title)
            text(c, away.toString() + "분 동안 영웅들이 모은 골드", 195f, top + 80, 14f, 0xFFE8E2FF.toInt())
            // 골드 숫자 (결과 땐 촤르르 올라감)
            val shown = if (st == 2) { val k = min(1f, (t - .2f).coerceAtLeast(0f) / 1.1f); gold * (1 + (mul - 1) * (1 - (1 - k) * (1 - k) * (1 - k))) } else gold
            text(c, "+" + Game.fmt(shown) + " 골드", 195f, top + 118, if (st == 2) 30f else 26f, 0xFFFFD23F.toInt(), Sprites.title)
            // 주사위
            val dy = cy + 10
            when (st) {
                0 -> { // 기다리는 주사위: 2·3·4 눈이 번갈아 보이며 살짝 들썩
                    val f = 2 + ((t / .45f).toInt() % 3)
                    Sprites["d/glow_" + cols[f]]?.let { g -> add.alpha = ((.45f + .2f * sin(t * 4)) * 255).toInt(); dR.set(195f - 95, dy - 95, 195f + 95, dy + 95); c.drawBitmap(g, null, dR, add) }
                    die(c, cols[f] + "_" + f, 195f, dy - abs(sin(t * 3)) * 6, 112f, sin(t * 3) * 4)
                    text(c, "광고 보고 굴리면", 195f, dy + 86, 13f, 0xFFCFCBE0.toInt())
                    // 배율표: 작은 주사위 + ×N
                    for ((i, m) in listOf(2, 3, 4).withIndex()) {
                        val x = 105f + i * 90
                        die(c, cols[m] + "_" + m, x - 16, dy + 112, 30f)
                        text(c, "×$m", x + 14, dy + 119, 18f, if (m == 4) 0xFFFFD76A.toInt() else Color.WHITE, Sprites.title)
                        text(c, intArrayOf(60, 30, 10)[i].toString() + "%", x, dy + 142, 11f, 0xFFAFA8C8.toInt())
                    }
                }
                1 -> { // 굴러요: 위에서 떨어져 세 번 튀고, 눈이 빠르게 바뀌다 천천히 멈춤
                    val T = 1.7f
                    val k = min(1f, t / T)
                    val bounce = abs(cos(k * PI.toFloat() * 3.2f)) * (1 - k) * 130
                    val x = 195f + sin(k * 9) * 30 * (1 - k)
                    val period = .04f + k * k * .22f
                    val f = 1 + ((t / period).toInt() * 7 % 6)
                    val ccol = listOf("red", "blue", "green", "purple", "yellow")[(t / period).toInt() % 5]
                    die(c, ccol + "_" + f, x, dy - bounce, 112f, (1 - k) * 720 * k * 2)
                    if (t >= T) { st = 2; t0 = SystemClock.uptimeMillis()
                        for (i in 0 until 26) sparks.add(floatArrayOf(195f, dy, (Random.nextFloat() - .5f) * 520, -Random.nextFloat() * 520 - 100, Random.nextFloat())) }
                }
                else -> { // 결과: 멈춘 눈 = 배율
                    val pop = if (t < .25f) 1 + .35f * sin(t / .25f * PI.toFloat()) else 1f
                    Sprites["d/glow_$faceCol"]?.let { g -> add.alpha = ((.7f + .25f * sin(t * 6)) * 255).toInt(); val gz = 120f * pop + (if (mul == 4) 30f else 0f); dR.set(195f - gz, dy - gz, 195f + gz, dy + gz); c.drawBitmap(g, null, dR, add) }
                    die(c, faceCol + "_" + mul, 195f, dy, 112f * pop)
                    for (sp in sparks) { val tt = t; val sx = sp[0] + sp[2] * tt; val sy = sp[1] + sp[3] * tt + 700 * tt * tt
                        if (tt < 1.4f) { fill.color = (((1 - tt / 1.4f) * 255).toInt() shl 24) or (if (sp[4] > .5f) 0xFFE066 else 0xFFFFFF); c.drawRect(sx - 3, sy - 3, sx + 3, sy + 3, fill) } }
                    text(c, "×$mul" + (if (mul == 4) " 잭팟!" else "!"), 195f, dy + 110, 40f * pop, if (mul == 4) 0xFFFFD76A.toInt() else if (mul == 3) 0xFFC9A2FF.toInt() else 0xFFFF9A6E.toInt(), Sprites.title)
                }
            }
            // 버튼
            val by = bot - 78
            if (st == 0) {
                rL.set(44f, by, 150f, by + 52); rR.set(160f, by, 346f, by + 52)
                btn(c, btnL, rL, s); btn(c, btnR, rR, s)
                text(c, "받기", rL.centerX(), rL.centerY() + 7, 19f, Color.WHITE)
                text(c, "▶ 광고 보고 굴리기", rR.centerX(), rR.centerY() + 7, 18f, 0xFF3A2400.toInt(), sw = 0f)
            } else if (st == 2 && t > .5f) {
                rR.set(90f, by, 300f, by + 52); rL.setEmpty()
                btn(c, btnR, rR, s)
                text(c, "받기 ×$mul", rR.centerX(), rR.centerY() + 8, 22f, 0xFF3A2400.toInt(), Sprites.title, 0f)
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
            if (st == 0 && rL.contains(x, y)) done(1)
            else if (st == 0 && rR.contains(x, y)) onAd()
            else if (st == 2 && rR.contains(x, y)) done(mul)
            return true
        }
    }
}
