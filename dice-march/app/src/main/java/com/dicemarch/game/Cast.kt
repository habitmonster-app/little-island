package com.dicemarch.game

import android.graphics.*
import kotlin.math.*
import kotlin.random.Random

/**
 * 변신 기술의 "옆모습" 연출.
 * 원본 기술은 위에서 내려다본 그림이라, 옆에서 보는 이 화면에서는 같은 느낌을 5가지 방식으로 다시 그려요.
 *  SKY   하늘에서 내리꽂기 (번개·운석·빛기둥)
 *  GROUND 땅에서 솟기 (얼음 가시·뿌리·버섯·산성·뼈)
 *  SWEEP 옆으로 휩쓸기 (낫·용·불길·모래폭풍·고양이)
 *  VOLLEY 날려 보내기 (태양·용암·까마귀·나비·수리검)
 *  BIND  묶기 (얼음 결계·황금 사슬)
 * 색은 원본 무기 색 두 가지를 써요. 모든 도형은 세상 2단위(=도트 1칸)에 맞춰요.
 */
object Cast {
    enum class St { SKY, GROUND, SWEEP, VOLLEY, BIND }
    class Def(val st: St, val c1: Int, val c2: Int, val v: String)
    private fun C(h: Long) = h.toInt()
    val DEF = mapOf(
        "rumi" to Def(St.VOLLEY, C(0xFFFF8A3D), C(0xFFFFD27A), "sun"),
        "kai" to Def(St.VOLLEY, C(0xFF9FD3FF), C(0xFFFFFFFF), "shuriken"),
        "serin" to Def(St.BIND, C(0xFF7FE0FF), C(0xFFE0F8FF), "ice"),
        "bolt" to Def(St.SKY, C(0xFFFFE95C), C(0xFFFFFFFF), "bolt"),
        "bone" to Def(St.GROUND, C(0xFFE8DCC0), C(0xFFA89A7A), "bone"),
        "orin" to Def(St.SKY, C(0xFFFF6A3D), C(0xFFFFB04A), "meteor"),
        "mor" to Def(St.SWEEP, C(0xFFB48CFF), C(0xFFE6D1FF), "scythe"),
        "pori" to Def(St.GROUND, C(0xFF7FE07A), C(0xFF2F8F3A), "shroom"),
        "aria" to Def(St.SKY, C(0xFFFFF27A), C(0xFF9AD0FF), "pillar"),
        "lilia" to Def(St.GROUND, C(0xFF9EF07A), C(0xFFFF7AA8), "flower"),
        "phoenix" to Def(St.SWEEP, C(0xFFFF7A3D), C(0xFFFFD27A), "fire"),
        "magma" to Def(St.VOLLEY, C(0xFFFF6A2A), C(0xFFFFD27A), "lava"),
        "frost" to Def(St.SWEEP, C(0xFFBFE6FF), C(0xFF5CC4FF), "dragon"),
        "yeti" to Def(St.GROUND, C(0xFF9FE6FF), C(0xFFE0F8FF), "spike"),
        "gob" to Def(St.SKY, C(0xFFFFE95C), C(0xFF9AD0FF), "bolt"),
        "jar" to Def(St.SWEEP, C(0xFFF5DC3C), C(0xFFE8D8A8), "sand"),
        "echo" to Def(St.VOLLEY, C(0xFFD6B8FF), C(0xFF7A4AFF), "moth"),
        "ramu" to Def(St.BIND, C(0xFFFFD27A), C(0xFFB67BFF), "chain"),
        "gron" to Def(St.GROUND, C(0xFF7FE07A), C(0xFF8A5A30), "root"),
        "pim" to Def(St.GROUND, C(0xFF9EF07A), C(0xFF3F8F3A), "acid"),
        "hoya" to Def(St.SWEEP, C(0xFFFF8A3D), C(0xFFFFE27A), "fox"),
        "veno" to Def(St.VOLLEY, C(0xFF9EF07A), C(0xFF2A2A34), "crow"),
        "nyang" to Def(St.SWEEP, C(0xFFD6B8FF), C(0xFF8A4AFF), "cat"),
        "peng" to Def(St.SWEEP, C(0xFFEEF7FF), C(0xFF8FBBE0), "snow"),
        "volt" to Def(St.SKY, C(0xFFFFE95C), C(0xFFE04A4A), "slam"))

    class One(val id: String, val d: Def, val hx: Float, val hy: Float, val tx: FloatArray, val ground: Float, val seed: Int) { var t = 0f }
    val list = ArrayList<One>()
    const val DUR = 1.5f
    var flash = 0f
    private val p = Paint().apply { isAntiAlias = false }
    private val ln = Paint().apply { isAntiAlias = false; strokeCap = Paint.Cap.SQUARE; style = Paint.Style.STROKE }

    /** 연출 크기: 영웅 발밑을 중심으로 키워서 그려요 (표적 위치는 거꾸로 줄여 저장) */
    var S = 1.6f   // 배경화면은 더 멀리 보이니 World 가 2.1 로 바꿔요
    fun start(id: String, hx: Float, hy: Float, targets: List<Float>, ground: Float) {
        val d = DEF[id] ?: return
        val xs = (if (targets.isEmpty()) listOf(hx + 200f) else targets.take(6)).map { hx + (it - hx) / S }.toFloatArray()
        list.add(One(id, d, hx, ground + (hy - ground) / S, xs, ground, Random.nextInt(1000)))
    }
    /** 각 표적에 "맞는 순간" (초): 이때 흔들림·번쩍임 */
    fun hitTime(o: One, i: Int): Float = when (o.d.st) {
        St.SKY -> .35f + i * .12f
        St.GROUND -> .3f + i * .1f
        St.SWEEP -> .2f + .6f * ((o.tx[i] - o.hx) / 700f).coerceIn(0f, 1f)
        St.VOLLEY -> .55f + i * .08f
        St.BIND -> .45f
    }
    fun update(dt: Float, onHit: (Float) -> Unit) {
        flash = max(0f, flash - dt)
        val it = list.iterator()
        while (it.hasNext()) {
            val o = it.next(); val t0 = o.t; o.t += dt
            for (i in o.tx.indices) { val h = hitTime(o, i); if (t0 < h && o.t >= h) { onHit(o.tx[i]); flash = max(flash, if (o.d.st == St.SKY) .12f else .07f) } }
            if (o.t >= DUR) it.remove()
        }
    }

    private fun a(col: Int, al: Float) = (col and 0x00FFFFFF) or ((al.coerceIn(0f, 1f) * 255).toInt() shl 24)
    private fun q(v: Float) = floor(v / 2f) * 2f
    private fun box(c: Canvas, x: Float, y: Float, w: Float, h: Float, col: Int) { p.color = col; c.drawRect(q(x), q(y), q(x) + max(2f, q(w)), q(y) + max(2f, q(h)), p) }
    private fun rnd(o: One, k: Int) = ((o.seed * 7919 + k * 104729) % 1000) / 1000f

    fun draw(c: Canvas, glow: (Float, Float, Float, Int, Float) -> Unit) {
        for (o in list) {
            c.save(); c.scale(S, S, o.hx, o.ground)
            when (o.d.st) {
                St.SKY -> sky(c, o, glow)
                St.GROUND -> ground(c, o, glow)
                St.SWEEP -> sweep(c, o, glow)
                St.VOLLEY -> volley(c, o, glow)
                St.BIND -> bind(c, o, glow)
            }
            c.restore()
        }
    }

    // ---------- 하늘에서 내리꽂기 ----------
    private fun sky(c: Canvas, o: One, glow: (Float, Float, Float, Int, Float) -> Unit) {
        val g = o.ground
        for (i in o.tx.indices) {
            val h = hitTime(o, i); val k = (o.t - (h - .2f)) / .2f  // 0~1 내려오는 중
            val x = o.tx[i]
            if (o.t < h - .2f) { // 예고: 땅에 빛 고리
                val pre = (o.t / (h - .2f)).coerceIn(0f, 1f)
                box(c, x - 20 * pre, g - 2, 40 * pre, 4f, a(o.d.c1, .6f * pre)); continue
            }
            val after = o.t - h
            when (o.d.v) {
                "meteor" -> {
                    if (after < 0) { // 오른쪽 위에서 비스듬히
                        val mx = x + 160 * (1 - k); val my = g - 520 * (1 - k)
                        for (j in 0 until 7) box(c, mx + j * 10f, my - j * 30f, 12f - j, 12f - j, a(if (j < 2) o.d.c2 else o.d.c1, 1f - j * .13f))
                        box(c, mx - 10, my - 10, 20f, 20f, a(o.d.c2, 1f)); box(c, mx - 6, my - 6, 12f, 12f, a(0xFFFFFFFF.toInt(), .9f))
                    } else boom(c, o, x, g, after, glow, 1.2f)
                }
                "pillar" -> {
                    val al = if (after < 0) k else 1f - after / .6f
                    if (al > 0) {
                        val w = 18f + (if (after > 0) 14 * (1 - after / .6f) else 0f)
                        box(c, x - w, 0f, w * 2, g, a(o.d.c2, .35f * al)); box(c, x - w * .45f, 0f, w * .9f, g, a(o.d.c1, .8f * al)); box(c, x - 3, 0f, 6f, g, a(0xFFFFFFFF.toInt(), al))
                        if (after > 0) boom(c, o, x, g, after, glow, .8f)
                    }
                }
                else -> { // 번개: 지그재그 기둥 (bolt, slam)
                    val al = if (after < 0) 1f else 1f - after / .35f
                    if (al > 0) {
                        val segs = 12; var px = x + (rnd(o, i * 31) - .5f) * 60; var py = 0f
                        val bottom = if (after < 0) g * k else g
                        for (s in 1..segs) {
                            val ny = bottom * s / segs; val nx = if (s == segs) x else x + (rnd(o, i * 31 + s + (o.t * 20).toInt()) - .5f) * 50
                            ln.color = a(o.d.c1, .9f * al); ln.strokeWidth = if (o.d.v == "slam") 14f else 10f; c.drawLine(q(px), q(py), q(nx), q(ny), ln)
                            ln.color = a(0xFFFFFFFF.toInt(), al); ln.strokeWidth = 4f; c.drawLine(q(px), q(py), q(nx), q(ny), ln)
                            px = nx; py = ny
                        }
                    }
                    if (after > 0) boom(c, o, x, g, after, glow, if (o.d.v == "slam") 1.3f else 1f)
                }
            }
        }
    }

    // 땅에 닿는 순간: 빛 + 튀는 도트 + 납작한 충격파
    private fun boom(c: Canvas, o: One, x: Float, g: Float, after: Float, glow: (Float, Float, Float, Int, Float) -> Unit, s: Float) {
        if (after > .7f) return
        val k = after / .7f
        glow(x, g - 20, 140f * s * (1 - k * .5f), o.d.c1, 1f - k)
        val rw = 30 + 110 * k * s
        box(c, x - rw, g - 2, rw * 2, 4f, a(o.d.c2, .8f * (1 - k)))
        box(c, x - rw * .6f, g - 6, rw * 1.2f, 4f, a(o.d.c1, .6f * (1 - k)))
        for (j in 0 until 10) {
            val ang = PI.toFloat() * (.1f + .8f * rnd(o, j + (x.toInt() and 63)))
            val sp = 120 + 160 * rnd(o, j + 50)
            val px = x + cos(ang) * sp * after * (if (j % 2 == 0) 1 else -1); val py = g - sin(ang) * sp * after + 260 * after * after
            if (py < g) box(c, px, py, 4f, 4f, a(if (j % 3 == 0) 0xFFFFFFFF.toInt() else o.d.c1, 1f - k))
        }
    }

    // ---------- 땅에서 솟기 ----------
    private fun ground(c: Canvas, o: One, glow: (Float, Float, Float, Int, Float) -> Unit) {
        val g = o.ground
        // 영웅에서 표적까지 땅을 타고 가는 금
        val run = (o.t / .3f).coerceIn(0f, 1f); val far = o.tx.maxOrNull() ?: o.hx
        if (o.t < 1f) box(c, o.hx, g - 2, (far - o.hx) * run, 2f, a(o.d.c1, .7f * (1 - o.t)))
        for (i in o.tx.indices) {
            val h = hitTime(o, i); val x = o.tx[i]; val e = o.t - h
            if (e < -.1f) continue
            val up = if (e < 0) 0f else if (e < .15f) e / .15f else if (e < .7f) 1f else max(0f, 1f - (e - .7f) / .4f)
            when (o.d.v) {
                "flower", "shroom", "acid" -> {
                    // 덩어리가 땅에서 솟아 터짐
                    val hh = 70 * up; val w = 34f
                    box(c, x - w / 2, g - hh, w, hh, a(o.d.c2, .95f)); box(c, x - w / 2 + 4, g - hh, w - 8, 6f, a(o.d.c1, 1f))
                    if (o.d.v == "flower") { box(c, x - 28, g - hh - 16, 56f, 18f, a(o.d.c2, 1f)); box(c, x - 22, g - hh - 10, 44f, 6f, a(0xFF2A0A12.toInt(), 1f)) }
                    else { box(c, x - 26, g - hh - 14, 52f, 16f, a(o.d.c1, 1f)); for (j in 0 until 4) box(c, x - 20 + j * 12f, g - hh - 10, 4f, 4f, a(0xFFFFFFFF.toInt(), .9f)) }
                    if (e > 0 && e < .6f) for (j in 0 until 8) { val k = e / .6f; box(c, x + (rnd(o, j) - .5f) * 90 * k, g - hh - 20 - 80 * k * rnd(o, j + 9), 6f, 6f, a(o.d.c1, 1 - k)) }
                }
                else -> {
                    // 가시·뿌리·뼈: 여러 개가 엇갈려 솟음
                    for (j in -2..2) {
                        val sx = x + j * 18f; val sh = (46 + 30 * rnd(o, i * 7 + j + 3)) * up * (1 - abs(j) * .18f)
                        var yy = g; var w = 12f
                        while (yy > g - sh) { box(c, sx - w / 2, yy - 6, w, 6f, a(if (yy < g - sh + 10) o.d.c2 else o.d.c1, 1f)); yy -= 6; w = max(2f, w - 1.6f) }
                    }
                }
            }
            if (e > 0 && e < .2f) glow(x, g - 30, 120f, o.d.c1, 1f - e / .2f)
        }
    }

    // ---------- 옆으로 휩쓸기 ----------
    private fun sweep(c: Canvas, o: One, glow: (Float, Float, Float, Int, Float) -> Unit) {
        val g = o.ground; val k = ((o.t - .2f) / .6f).coerceIn(0f, 1f)
        if (o.t < .2f) { glow(o.hx, g - 40, 120f * o.t / .2f, o.d.c1, 1f); return }
        val head = o.hx + 700 * k; val fade = if (o.t > .9f) 1f - (o.t - .9f) / .6f else 1f
        if (fade <= 0) return
        when (o.d.v) {
            "scythe" -> { // 큰 초승달 베기가 앞으로
                for (j in 0 until 14) { val ang = -1.2f + j * .17f; val r = 70f
                    box(c, head + cos(ang) * r - 30, g - 50 + sin(ang) * r, 10f, 10f, a(if (j in 4..9) 0xFFFFFFFF.toInt() else o.d.c1, fade)) }
                box(c, o.hx, g - 52, head - o.hx, 4f, a(o.d.c2, .4f * fade))
            }
            "dragon" -> { // 길게 꿰뚫는 얼음 용
                for (j in 0 until 18) { val x = head - j * 26f; val y = g - 50 + sin(j * .7f + o.t * 12) * 10
                    box(c, x - 10, y - 8, 22f - j * .6f, 16f - j * .5f, a(if (j == 0) 0xFFFFFFFF.toInt() else if (j % 2 == 0) o.d.c1 else o.d.c2, fade * (1 - j * .04f))) }
                box(c, head - 4, g - 66, 18f, 8f, a(o.d.c2, fade))
            }
            "cat" -> { // 혼령 고양이가 달려 나감
                val y = g - 40 - abs(sin(o.t * 18)) * 14
                box(c, head - 40, y, 52f, 26f, a(o.d.c1, .85f * fade)); box(c, head + 8, y - 14, 22f, 22f, a(o.d.c1, .9f * fade))
                box(c, head + 10, y - 22, 6f, 8f, a(o.d.c1, fade)); box(c, head + 22, y - 22, 6f, 8f, a(o.d.c1, fade)); box(c, head + 20, y - 8, 4f, 4f, a(0xFFFFFFFF.toInt(), fade))
                for (j in 1..4) box(c, head - 40 - j * 30f, y + 6, 26f, 14f, a(o.d.c2, .25f * fade / j))
            }
            "snow" -> { val r = 28f; box(c, head - r, g - r * 2, r * 2, r * 2, a(o.d.c1, fade)); box(c, head - r + 6, g - r * 2 + 6, 14f, 10f, a(0xFFFFFFFF.toInt(), fade)); box(c, o.hx, g - 4, head - o.hx, 4f, a(o.d.c2, .5f * fade)) }
            else -> { // 불길·모래폭풍·여우불: 땅을 타고 가는 벽
                for (j in 0 until 16) { val x = head - j * 22f; if (x < o.hx) break
                    val hh = (90 - j * 5) * (.7f + .3f * sin(o.t * 20 + j)); val w = 18f
                    box(c, x - w / 2, g - hh, w, hh, a(o.d.c1, fade * (1 - j / 16f)))
                    box(c, x - w / 4, g - hh * .7f, w / 2, hh * .7f, a(o.d.c2, fade * (1 - j / 16f))) }
            }
        }
        glow(head, g - 40, 150f, o.d.c1, .8f * fade)
    }

    // ---------- 날려 보내기 ----------
    private fun volley(c: Canvas, o: One, glow: (Float, Float, Float, Int, Float) -> Unit) {
        val g = o.ground
        val n = when (o.d.v) { "lava" -> 8; "sun" -> 3; "shuriken" -> 6; else -> 7 }
        for (j in 0 until n) {
            val ti = o.tx[j % o.tx.size] + (rnd(o, j) - .5f) * 30
            val st = .15f + j * .05f; val h = st + .4f
            val k = ((o.t - st) / .4f)
            if (k < 0) { if (o.d.v == "sun") { val ang = o.t * 8 + j * 2.1f; box(c, o.hx + cos(ang) * 40 - 8, o.hy - 30 + sin(ang) * 20 - 8, 16f, 16f, a(o.d.c2, 1f)) }; continue }
            if (k <= 1) {
                val arc = if (o.d.v == "crow" || o.d.v == "moth" || o.d.v == "shuriken") 60f else 220f
                val x = o.hx + (ti - o.hx) * k; val y = (o.hy - 30) + (g - 20 - (o.hy - 30)) * k - arc * 4 * k * (1 - k)
                val sz = when (o.d.v) { "sun" -> 22f; "lava" -> 14f; "shuriken" -> 12f; else -> 10f }
                for (tr in 1..4) { val kk = max(0f, k - tr * .05f); val tx = o.hx + (ti - o.hx) * kk; val ty = (o.hy - 30) + (g - 20 - (o.hy - 30)) * kk - arc * 4 * kk * (1 - kk); box(c, tx - sz / 4, ty - sz / 4, sz / 2, sz / 2, a(o.d.c1, .5f - tr * .1f)) }
                box(c, x - sz / 2, y - sz / 2, sz, sz, a(o.d.c1, 1f))
                if (o.d.v == "crow" || o.d.v == "moth") { val fl = if (sin(o.t * 30 + j) > 0) 6f else -2f; box(c, x - sz, y - fl, sz * 2, 4f, a(o.d.c2, 1f)) }
                else box(c, x - sz / 4, y - sz / 4, sz / 2, sz / 2, a(o.d.c2, 1f))
            } else boom(c, o, ti, g, o.t - h, glow, if (o.d.v == "sun") 1f else .6f)
        }
    }

    // ---------- 묶기 ----------
    private fun bind(c: Canvas, o: One, glow: (Float, Float, Float, Int, Float) -> Unit) {
        val g = o.ground; val k = (o.t / .45f).coerceIn(0f, 1f); val fade = if (o.t > 1f) 1f - (o.t - 1f) / .5f else 1f
        val far = (o.tx.maxOrNull() ?: o.hx) + 40
        if (o.d.v == "ice") {
            // 영웅 발밑부터 얼음 바닥이 퍼지고, 적이 얼음 기둥에 갇힘
            box(c, o.hx - 30, g - 4, (far - o.hx + 30) * k, 8f, a(o.d.c2, .8f * fade))
            for (x in o.tx) if (o.t > .45f) {
                val e = ((o.t - .45f) / .15f).coerceIn(0f, 1f)
                box(c, x - 24, g - 80 * e, 48f, 80 * e, a(o.d.c1, .45f * fade)); box(c, x - 24, g - 80 * e, 6f, 80 * e, a(0xFFFFFFFF.toInt(), .7f * fade)); box(c, x + 18, g - 80 * e, 6f, 80 * e, a(o.d.c2, .7f * fade))
            }
        } else {
            // 황금 사슬이 날아가 적을 감고 끌어당김
            for ((i, x) in o.tx.withIndex()) {
                val tip = o.hx + (x - o.hx) * k; val y0 = o.hy - 40; val y1 = g - 30 - i * 6
                var s = 0f; while (s < 1f) { val px = o.hx + (tip - o.hx) * s; val py = y0 + (y1 - y0) * s + sin(s * 12 + o.t * 6) * 6; box(c, px - 4, py - 3, 8f, 6f, a(if ((s * 20).toInt() % 2 == 0) o.d.c1 else o.d.c2, fade)); s += .05f }
                if (k >= 1) { box(c, x - 26, y1 - 4, 52f, 6f, a(o.d.c1, fade)); box(c, x - 26, y1 + 10, 52f, 6f, a(o.d.c1, fade)) }
            }
        }
        glow(o.hx, g - 40, 130f, o.d.c1, .7f * fade)
    }
}
