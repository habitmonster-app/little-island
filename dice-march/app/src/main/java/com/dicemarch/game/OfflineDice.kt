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
 * 광고 주사위 보너스 (원본 다이스 서바이버 규칙): 광고를 끝까지 보면 주사위 3개를 굴려 ×2 ~ ×4.
 * 숫자 1이 3개 ×4 · 같은 숫자 3개 ×3.5 · 같은 색 3개 ×3 · 같은 색 2개 ×2.5 · 그 밖 ×2 (위에서부터 먼저 맞는 것 하나)
 * 쓰는 곳 2곳: "다녀오셨어요!" 창(쉬는 동안 골드), 상점 "광고 보고 골드 주사위"(10분 골드 배수).
 */
object OfflineDice {
    var force = 0.0   // 화면 확인용: 결과 배수 고정
    fun show(a: Activity, gold: Double, awayMin: Long, auto: Boolean = false) {
        val d = Dialog(a, android.R.style.Theme_Translucent_NoTitleBar_Fullscreen)
        // 보상은 굴리는 순간 먼저 주고 저장해요 (창 보는 중에 앱이 꺼져도 받게)
        val v = DV(a, gold, awayMin, false, { mul -> World.gainGold(gold * mul, false); Game.save() }) { d.dismiss() }
        v.onAd = {
            if (auto) v.roll()
            else if (!Ads.showReward(a) { v.roll() }) Toast.makeText(a, "광고를 불러오는 중이에요. 잠시 뒤 다시 눌러 주세요", Toast.LENGTH_SHORT).show()
        }
        open(d, v)
        if (auto) v.postDelayed({ v.roll() }, 2500)
    }
    /** 상점 광고: 광고를 다 본 뒤에 불러요. 10분 동안 골드 ×2~×4 */
    fun buff(a: Activity) {
        val d = Dialog(a, android.R.style.Theme_Translucent_NoTitleBar_Fullscreen)
        val v = DV(a, 0.0, 10, true, { mul ->
            val n = System.currentTimeMillis()
            Game.goldBuffMul = if (Game.goldBuff > n) max(Game.goldBuffMul, mul) else mul
            Game.goldBuff = max(Game.goldBuff, n) + 600_000L; Game.save()
        }) { d.dismiss() }
        open(d, v); v.postDelayed({ v.roll() }, 500)
    }
    private fun open(d: Dialog, v: View) {
        d.setContentView(v, ViewGroup.LayoutParams(-1, -1))
        d.window?.setBackgroundDrawable(ColorDrawable(0))
        d.setCancelable(false)
        d.show()
    }

    private class DV(val a: Activity, val gold: Double, val away: Long, val buff: Boolean, val give: (Double) -> Unit, val close: () -> Unit) : View(a) {
        var onAd: () -> Unit = {}
        var st = 0; var t0 = SystemClock.uptimeMillis(); var mul = 1.0; var combo = ""
        val COLS = listOf("red", "blue", "green", "purple", "yellow")
        val rc = arrayOf("red", "blue", "green"); val re = intArrayOf(1, 2, 3)   // 결과: 주사위 3개의 색과 눈
        val STOP = floatArrayOf(1.0f, 1.6f, 2.2f); val hit = booleanArrayOf(false, false, false)
        var END = 2.7f; val banged = booleanArrayOf(false, false, false); var shakeT = 0f; var shakeK = 0f; var flashT = 0f
        val rings = ArrayList<FloatArray>()   // 쾅! 퍼지는 고리: x, y, 나이, 세기
        val ring = Paint().apply { isAntiAlias = true; style = Paint.Style.STROKE }
        fun bang(x: Float, y: Float, k: Float) { shakeT = .28f; shakeK = k; rings.add(floatArrayOf(x, y, 0f, k)); Game.vib((18 * k).toLong())
            for (j in 0 until (10 * k).toInt()) sparks2.add(floatArrayOf(x, y, (Random.nextFloat() - .5f) * 520, (Random.nextFloat() - .6f) * 520, 0f)) }
        val sparks2 = ArrayList<FloatArray>()
        var last = 0L; val conf = ArrayList<FloatArray>(); var confT = 0f                                // 하나씩 멈추는 때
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

        fun roll() {
            if (st != 0) return
            do {
                for (i in 0..2) { rc[i] = COLS[Random.nextInt(5)]; re[i] = 1 + Random.nextInt(6) }
                val sameN = re[0] == re[1] && re[1] == re[2]; val c3 = rc[0] == rc[1] && rc[1] == rc[2]
                val c2 = rc[0] == rc[1] || rc[1] == rc[2] || rc[0] == rc[2]
                when {
                    sameN && re[0] == 1 -> { mul = 4.0; combo = "대박! 숫자 1이 3개!" }
                    sameN -> { mul = 3.5; combo = "같은 숫자 3개!" }
                    c3 -> { mul = 3.0; combo = "같은 색 3개!" }
                    c2 -> { mul = 2.5; combo = "같은 색 2개!" }
                    else -> { mul = 2.0; combo = "기본 보너스" }
                }
            } while (force > 0 && mul != force)
            // 맞춘 주사위만 빛나요
            for (i in 0..2) hit[i] = mul >= 3.0 || (mul == 2.5 && (0..2).any { it != i && rc[it] == rc[i] })
            give(mul)
            // 앞의 두 개가 같은 색이거나 같은 숫자면 마지막 주사위가 뜸을 들여요 (두근두근)
            val tease = rc[0] == rc[1] || re[0] == re[1]
            STOP[2] = if (tease) 3.1f else 2.2f; END = STOP[2] + .5f
            for (i in 0..2) banged[i] = false
            st = 1; t0 = SystemClock.uptimeMillis(); invalidate()
        }
        fun mcol(m: Double) = when (m) { 4.0 -> 0xFFFF8AE0.toInt(); 3.5 -> 0xFFFF9A3C.toInt(); 3.0 -> 0xFFE6CF9A.toInt(); 2.5 -> 0xFF8FE4FF.toInt(); else -> 0xFFE8E2FF.toInt() }
        val CONF = intArrayOf(0xFFFF5A4E.toInt(), 0xFF5AD86A.toInt(), 0xFFB07AFF.toInt(), 0xFF5AB8FF.toInt(), 0xFFFFD23F.toInt(), 0xFFFFFFFF.toInt(), 0xFFFF8AE0.toInt())
        fun cannon(n: Int) { for (side in 0..1) for (k in 0 until n) { val ang = Math.toRadians((if (side == 0) 60.0 else 120.0) + (Random.nextDouble() - .5) * 50); val sp = 380 + Random.nextFloat() * 420
            conf.add(floatArrayOf(if (side == 0) 20f else 370f, height / (width / 390f) - 40, (cos(ang) * sp).toFloat(), (-sin(ang) * sp).toFloat(), Random.nextInt(CONF.size).toFloat(), Random.nextFloat() * 6.28f, 3 + Random.nextFloat() * 4, 0f)) } }
        fun ms(m: Double) = if (m % 1.0 != 0.0) "×" + m else "×" + m.toInt()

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
            val now = SystemClock.uptimeMillis(); val dt = if (last == 0L) 0f else min(.05f, (now - last) / 1000f); last = now
            if (shakeT > 0) { shakeT -= dt; val k = shakeK * (shakeT / .28f).coerceAtLeast(0f); if (Game.optShake) c.translate((Random.nextFloat() - .5f) * 14 * k, (Random.nextFloat() - .5f) * 14 * k) }
            text(c, if (buff) "골드 주사위 보너스" else "다녀오셨어요!", 195f, top + 54, 30f, 0xFFE6CF9A.toInt(), Sprites.title)
            val cap = Game.OFF_HOURS * 60L; val full = away >= cap
            text(c, if (buff) "주사위 3개로 골드 배수가 정해져요" else if (full) Game.OFF_HOURS.toString() + "시간 꽉 찼어요! 영웅들이 모은 골드" else (if (away >= 60) (away / 60).toString() + "시간 " else "") + (away % 60) + "분 동안 영웅들이 모은 골드", 195f, top + 80, 14f, 0xFFE8E2FF.toInt())
            if (!buff) {   // 자리 비움 막대: 8시간까지 얼마나 찼는지
                val k = (away.toFloat() / cap).coerceIn(0f, 1f)
                fill.color = 0xFF3A2A20.toInt(); c.drawRect(95f, top + 89, 295f, top + 96, fill)
                fill.color = if (full) 0xFFFF9A3C.toInt() else 0xFFFFD23F.toInt(); c.drawRect(95f, top + 89, 95f + 200f * k, top + 96, fill)
            }
            if (buff) text(c, if (st == 2) "10분 동안 골드 " + ms(mul) else "10분 동안 골드 ×2 ~ ×4", 195f, top + 122, if (st == 2) 28f else 24f, 0xFFFFD23F.toInt(), Sprites.title)
            else { val shown = if (st == 2) { val k = min(1f, (t - .2f).coerceAtLeast(0f) / 1.1f); gold * (1 + (mul - 1) * (1 - (1 - k) * (1 - k) * (1 - k))) } else gold
                text(c, "+" + Game.fmt(shown) + " 골드", 195f, top + 128, if (st == 2) 30f else 26f, 0xFFFFD23F.toInt(), Sprites.title) }
            // 주사위 3개
            val dy = top + 198; val DS = 84f
            for (i in 0..2) {
                val x = 195f + (i - 1) * 104
                when {
                    st == 0 -> { val f = 1 + ((t / .5f).toInt() + i * 2) % 6; val cc = COLS[((t / .5f).toInt() + i) % 5]
                        die(c, cc + "_" + f, x, dy - abs(sin(t * 3 + i)) * 5, DS, sin(t * 3 + i) * 4) }
                    st == 1 && t < STOP[i] -> { // 구르는 중: 아주 빠르게 돌면서 잔상, 멈추기 직전에만 느려져요
                        val k = t / STOP[i]; val slow = ((k - .8f) / .2f).coerceIn(0f, 1f); val period = .03f + slow * slow * .14f; val n = (t / period).toInt()
                        val wait = i == 2 && STOP[2] > 3f && t > 2.2f   // 뜸 들이는 중: 제자리에서 부르르
                        val bounce = if (wait) abs(sin(t * 40)) * 5 else abs(sin(t * (13f + i * 2))) * (1 - slow) * 26
                        val rot = t * (1100f + i * 180) * (1 - slow * .85f)
                        val jx = if (wait) (Random.nextFloat() - .5f) * 6 else 0f
                        sm.alpha = 70; die(c, COLS[(n + i + 4) % 5] + "_" + (1 + (n * 7 + i + 5) % 6), x + jx, dy - bounce - 12 * (1 - slow), DS * 1.04f, rot - 50)
                        sm.alpha = 130; die(c, COLS[(n + i + 2) % 5] + "_" + (1 + (n * 7 + i + 3) % 6), x + jx, dy - bounce - 6 * (1 - slow), DS * 1.02f, rot - 25)
                        sm.alpha = 255; die(c, COLS[(n + i) % 5] + "_" + (1 + (n * 7 + i) % 6), x + jx, dy - bounce, DS, rot)
                        if (wait) Sprites["d/glow_" + rc[0]]?.let { g -> add.alpha = (120 + 100 * sin(t * 18)).toInt().coerceIn(0, 255); val gz = DS * (.9f + .1f * sin(t * 18)); dR.set(x - gz, dy - gz, x + gz, dy + gz); c.drawBitmap(g, null, dR, add) } }
                    else -> { // 멈춤: 결과
                        val lt = if (st == 1) t - STOP[i] else 9f
                        if (st == 1 && !banged[i]) { banged[i] = true; bang(x, dy, if (i == 2) 1.6f else 1f) }   // 쾅! 하고 멈춰요
                        val pop = if (lt < .22f) 1.55f - .55f * (lt / .22f) else 1f
                        val hit = st == 2 && this.hit[i]
                        sm.alpha = if (st == 2 && mul > 2.0 && !hit) 110 else 255
                        if (hit || lt < .3f) Sprites["d/glow_" + rc[i]]?.let { g -> add.alpha = ((if (hit) .6f + .25f * sin(t * 6 + i) else 1 - lt / .3f) * 255).toInt(); val gz = DS * .95f; dR.set(x - gz, dy - gz, x + gz, dy + gz); c.drawBitmap(g, null, dR, add) }
                        die(c, rc[i] + "_" + re[i], x, dy, DS * pop); sm.alpha = 255 }
                }
            }
            if (st == 1 && t >= END) { st = 2; t0 = SystemClock.uptimeMillis()
                bang(195f, dy + 74, (1.2f + (mul - 2).toFloat()).toFloat()); flashT = .22f; Game.vib(if (mul >= 3.0) 120L else 50L)   // 빠방! 배수 도장
                for (i in 0 until (mul * 14).toInt()) sparks.add(floatArrayOf(195f, dy, (Random.nextFloat() - .5f) * 560, -Random.nextFloat() * 520 - 100, Random.nextFloat()))
                if (mul >= 3.0) { cannon((mul * 26).toInt()); confT = .5f } }
            if (st == 2) {
                for (sp in sparks) { val sx = sp[0] + sp[2] * t; val sy = sp[1] + sp[3] * t + 700 * t * t
                    if (t < 1.4f) { fill.color = (((1 - t / 1.4f) * 255).toInt() shl 24) or (if (sp[4] > .5f) 0xFFE066 else 0xFFFFFF); c.drawRect(sx - 3, sy - 3, sx + 3, sy + 3, fill) } }
                // 배수 도장: 크게 찍혔다가 제자리, 뒤에서 빛살이 천천히 돌아요
                val pop = if (t < .22f) 3.4f - 2.4f * (t / .22f) else if (t < .34f) 1 - .08f * sin((t - .22f) / .12f * PI.toFloat()) else 1f
                if (mul > 2.0) { val rp = Path(); fill.color = (mcol(mul) and 0xFFFFFF) or 0x30000000
                    for (k in 0 until 10) { val a0 = t * .5f + k * .628f; rp.rewind(); rp.moveTo(195f, dy + 74); rp.lineTo(195f + cos(a0) * 150, dy + 74 + sin(a0) * 60); rp.lineTo(195f + cos(a0 + .22f) * 150, dy + 74 + sin(a0 + .22f) * 60); rp.close(); c.drawPath(rp, fill) } }
                text(c, combo + " " + ms(mul), 195f, dy + 86, 30f * pop, mcol(mul), Sprites.title)
            }
            run { val ri = rings.iterator(); while (ri.hasNext()) { val r = ri.next(); r[2] += dt; val k = r[2] / .45f; if (k >= 1) { ri.remove(); continue }
                ring.strokeWidth = 7 * (1 - k) * r[3]; ring.color = (((1 - k) * 230).toInt() shl 24) or 0xFFF3C0; c.drawCircle(r[0], r[1], 30 + k * 110 * r[3], ring) }
              val si = sparks2.iterator(); while (si.hasNext()) { val p = si.next(); p[4] += dt; if (p[4] > .5f) { si.remove(); continue }; p[0] += p[2] * dt; p[1] += p[3] * dt; p[3] += 900 * dt
                fill.color = (((1 - p[4] / .5f) * 255).toInt() shl 24) or 0xFFE9A0; c.drawRect(p[0] - 2.5f, p[1] - 2.5f, p[0] + 2.5f, p[1] + 2.5f, fill) } }
            // 족보표
            val ly = dy + 116
            val rows = listOf(Triple("그 밖 (기본)", 2.0, mcol(2.0)), Triple("같은 색 2개", 2.5, mcol(2.5)), Triple("같은 색 3개", 3.0, mcol(3.0)), Triple("같은 숫자 3개", 3.5, mcol(3.5)), Triple("숫자 1이 3개", 4.0, mcol(4.0)))
            for ((i, r) in rows.withIndex()) {
                val y = ly + i * 19.5f; val on = st == 2 && r.second == mul
                if (on) { fill.color = 0x55FFD76A; c.drawRect(60f, y - 15, 330f, y + 6, fill) }
                txt.textAlign = Paint.Align.LEFT; stroke.textAlign = Paint.Align.LEFT
                text(c, r.first, 70f, y, 14f, if (st == 2 && !on) 0xFF7A748C.toInt() else r.third)
                txt.textAlign = Paint.Align.RIGHT; stroke.textAlign = Paint.Align.RIGHT
                text(c, ms(r.second), 320f, y, 16f, if (st == 2 && !on) 0xFF7A748C.toInt() else r.third, Sprites.title)
                txt.textAlign = Paint.Align.CENTER; stroke.textAlign = Paint.Align.CENTER
            }
            // 버튼
            val by = bot - 72
            if (st == 0 && buff) { rL.setEmpty(); rR.setEmpty() }
            else if (st == 0) {
                rL.set(44f, by, 150f, by + 52); rR.set(160f, by, 346f, by + 52)
                btn(c, btnL, rL, s); btn(c, btnR, rR, s)
                text(c, "받기", rL.centerX(), rL.centerY() + 7, 19f, Color.WHITE)
                text(c, "▶ 광고 보고 굴리기", rR.centerX(), rR.centerY() + 7, 18f, 0xFF3A2400.toInt(), sw = 0f)
            } else if (st == 2 && t > .5f) {
                rR.set(90f, by, 300f, by + 52); rL.setEmpty()
                btn(c, btnR, rR, s)
                text(c, "확인 " + ms(mul), rR.centerX(), rR.centerY() + 8, 22f, 0xFF3A2400.toInt(), Sprites.title, 0f)
            } else { rL.setEmpty(); rR.setEmpty() }
            // 축포 (×3 이상): 양쪽 아래에서 색종이 대포, 창이 떠 있는 동안 위에서 조금씩 내려요
            if (st == 2 && mul >= 3.0) { confT -= dt
                if (confT <= 0) { confT = .12f; if (t < 1.2f && mul >= 3.5) cannon(10)
                    for (k in 0 until (mul - 1).toInt()) conf.add(floatArrayOf(Random.nextFloat() * 390, -10f, (Random.nextFloat() - .5f) * 60, 60 + Random.nextFloat() * 80, Random.nextInt(CONF.size).toFloat(), Random.nextFloat() * 6.28f, 3 + Random.nextFloat() * 4, 0f)) } }
            val ci = conf.iterator()
            while (ci.hasNext()) { val p = ci.next(); p[7] += dt; p[3] += 520 * dt; p[2] *= 1 - 1.2f * dt; if (p[3] > 150) p[3] = 150f + (p[3] - 150) * (1 - 4 * dt); p[0] += (p[2] + sin(p[7] * 5 + p[5]) * 30) * dt; p[1] += p[3] * dt; p[5] += 7 * dt
                if (p[1] > H + 20 || p[7] > 7) { ci.remove(); continue }
                fill.color = CONF[p[4].toInt()]; c.save(); c.rotate(p[5] * 57.3f, p[0], p[1]); c.drawRect(p[0] - p[6], p[1] - p[6] * .45f * abs(cos(p[5] * 1.3f)) - 1, p[0] + p[6], p[1] + p[6] * .45f * abs(cos(p[5] * 1.3f)) + 1, fill); c.restore() }
            if (flashT > 0) { flashT -= dt; if (Game.optFlash) { fill.color = ((flashT / .22f).coerceIn(0f, 1f) * 150).toInt() shl 24 or 0xFFFFFF; c.drawRect(-20f, -20f, 410f, H + 20, fill) } }
            c.restore()
            postInvalidateOnAnimation()
        }
        fun btn(c: Canvas, d: android.graphics.drawable.Drawable, r: RectF, s: Float) {
            c.restore(); d.setBounds((r.left * s).toInt(), (r.top * s).toInt(), (r.right * s).toInt(), (r.bottom * s).toInt()); d.draw(c); c.save(); c.scale(s, s)
        }

        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (e.actionMasked != MotionEvent.ACTION_UP) return true
            val s = width / 390f; val x = e.x / s; val y = e.y / s
            if (st == 0 && rL.contains(x, y)) { give(1.0); close() }
            else if (st == 0 && rR.contains(x, y)) onAd()
            else if (st == 2 && rR.contains(x, y)) close()
            return true
        }
    }
}
