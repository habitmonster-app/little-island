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
    var S = 1.2f   // World 가 앱 1.2 · 배경화면 1.35 로 정해요
    const val TOP = 200f   // 사용자 기준선: 기술은 땅에서 이 높이(HUD 줄 바로 위)까지만 올라가요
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

    // ---------- 도트 그림 도구 ----------
    private val bp = Paint().apply { isFilterBitmap = false }
    private val sR = Rect(); private val dR = RectF()
    private const val WHITE = -1
    private fun dark(col: Int, al: Float = 1f) = a(Color.rgb((Color.red(col) * .28f).toInt(), (Color.green(col) * .22f).toInt(), (Color.blue(col) * .3f).toInt()), al)
    /** 원본 폭발 그림(e/explosion)의 색 줄: 주황·초록·보라·파랑·노랑 중 가장 가까운 줄 */
    private val ROWS = intArrayOf(0xFFFEAF76.toInt(), 0xFFA8EE90.toInt(), 0xFFD7B7FE.toInt(), 0xFFB1E3FE.toInt(), 0xFFFBED8A.toInt())
    private fun rowOf(col: Int): Int { var best = 0; var bd = Int.MAX_VALUE
        for (i in ROWS.indices) { val r = ROWS[i]; val d = abs(Color.red(r) - Color.red(col)) + abs(Color.green(r) - Color.green(col)) + abs(Color.blue(r) - Color.blue(col)); if (d < bd) { bd = d; best = i } }
        return best }
    private fun spr(c: Canvas, name: String, cell: Int, f: Int, row: Int, x: Float, y: Float, size: Float, al: Float) {
        val b = Sprites[name] ?: return
        sR.set(f * cell, row * cell, (f + 1) * cell, (row + 1) * cell); dR.set(x - size / 2, y - size / 2, x + size / 2, y + size / 2)
        bp.alpha = (al.coerceIn(0f, 1f) * 255).toInt(); c.drawBitmap(b, sR, dR, bp)
    }
    /** 도트 원 (2단위 줄을 쌓아서) */
    private fun disc(c: Canvas, x: Float, y: Float, r: Float, col: Int) {
        if (r < 1f) return
        p.color = col; var yy = -r
        while (yy < r) { val w = sqrt(max(0f, r * r - (yy + 1) * (yy + 1))); if (w >= 1f) c.drawRect(q(x - w), q(y + yy), q(x + w) + 2, q(y + yy) + 2, p); yy += 2 }
    }
    /** 불덩이: 진한 테두리 → 색 → 밝은 색 → 흰 심 */
    private fun orb(c: Canvas, x: Float, y: Float, r: Float, c1: Int, c2: Int, al: Float) {
        disc(c, x, y, r + 2, dark(c1, al)); disc(c, x, y, r, a(c1, al)); disc(c, x - r * .12f, y - r * .12f, r * .62f, a(c2, al)); disc(c, x - r * .22f, y - r * .22f, r * .3f, a(WHITE, al))
    }
    /** 불꼬리: (x,y)에서 (dx,dy) 쪽으로 가늘어지는 꼬리 + 불티 */
    private fun tail(c: Canvas, o: One, x: Float, y: Float, dx: Float, dy: Float, len: Float, r: Float, c1: Int, c2: Int, al: Float) {
        val n = 9
        for (pass in 0..2) for (j in n downTo 1) {
            val f = j / n.toFloat(); val wob = sin(o.t * 26 + j * 1.7f) * r * .25f * f
            val px = x + dx * len * f - dy * wob; val py = y + dy * len * f + dx * wob; val rr = r * (1 - f * .85f)
            when (pass) { 0 -> disc(c, px, py, rr + 2, dark(c1, al * (1 - f * .5f))); 1 -> disc(c, px, py, rr, a(c1, al * (1 - f * .6f))); else -> if (f < .6f) disc(c, px, py, rr * .55f, a(c2, al)) }
        }
        for (j in 0 until 5) { val f = ((o.t * 2.2f + rnd(o, j + 70)) % 1f); val side = (rnd(o, j + 80) - .5f) * r * 2.4f
            box(c, x + dx * len * f * 1.2f - dy * side, y + dy * len * f * 1.2f + dx * side, 2f, 2f, a(if (j % 2 == 0) c2 else WHITE, al * (1 - f))) }
    }
    /** 불꽃 혀: 땅에서 위로 가늘어져요 */
    private fun flame(c: Canvas, o: One, x: Float, g: Float, h: Float, w: Float, c1: Int, c2: Int, al: Float, ph: Float) {
        if (h < 6) return
        val n = max(3, (h / 7).toInt())
        for (pass in 0..2) for (j in 0 until n) {
            val f = j / n.toFloat(); val px = x + sin(o.t * 14 + ph + f * 5) * w * .35f * f; val py = g - 4 - h * f; val rr = w * .5f * (1 - f).pow(.7f) + 1
            when (pass) { 0 -> disc(c, px, py, rr + 2, dark(c1, al)); 1 -> disc(c, px, py, rr, a(c1, al)); else -> if (f < .55f) disc(c, px, py + 2, rr * .5f, a(if (f < .2f) WHITE else c2, al)) }
        }
    }
    /** 번개 한 줄기: 번짐 → 색 → 흰 심, 곁가지 */
    private fun zap(c: Canvas, o: One, seed: Int, x0: Float, y0: Float, x1: Float, y1: Float, wide: Float, col: Int, al: Float, branch: Boolean) {
        val segs = max(4, (abs(y1 - y0) / 34).toInt()); val tick = (o.t * 16).toInt()
        for (pass in 0..2) {
            var px = x0; var py = y0
            for (s2 in 1..segs) {
                val f = s2 / segs.toFloat(); val ny = y0 + (y1 - y0) * f
                val nx = if (s2 == segs) x1 else x0 + (x1 - x0) * f + (rnd(o, seed + s2 * 13 + tick * 7) - .5f) * 44 * (1 - f * .4f)
                when (pass) { 0 -> { ln.color = a(col, .28f * al); ln.strokeWidth = wide * 2.6f }; 1 -> { ln.color = a(col, al); ln.strokeWidth = wide }; else -> { ln.color = a(WHITE, al); ln.strokeWidth = max(2f, wide * .34f) } }
                c.drawLine(q(px), q(py), q(nx), q(ny), ln)
                if (branch && pass == 1 && s2 % 3 == 1 && s2 < segs - 1) { val dir = if (rnd(o, seed + s2) > .5f) 1 else -1
                    zap(c, o, seed + s2 * 91, nx, ny, nx + dir * (30 + 30 * rnd(o, seed + s2 + 5)), ny + 60 + 40 * rnd(o, seed + s2 + 9), max(2f, wide * .45f), col, al * .8f, false) }
                px = nx; py = ny
            }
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
                box(c, x - 22 * pre, g - 2, 44 * pre, 2f, a(o.d.c1, .7f * pre)); box(c, x - 12 * pre, g - 4, 24 * pre, 2f, a(WHITE, .5f * pre)); continue
            }
            val after = o.t - h
            when (o.d.v) {
                "meteor" -> {
                    if (after < 0) { // 오른쪽 위에서 비스듬히: 바위 심 + 불덩이 + 긴 불꼬리
                        val mx = x + 115 * (1 - k); val my = g - 14 - 150 * (1 - k)
                        val L = sqrt(115f * 115 + 150f * 150); val dx = 115 / L; val dy = -150 / L
                        glow(mx, my, 90f, o.d.c1, .8f)
                        tail(c, o, mx, my, dx, dy, 60f, 10f, o.d.c1, o.d.c2, 1f)
                        orb(c, mx, my, 13f, o.d.c1, o.d.c2, 1f)
                        disc(c, mx + 2, my + 2, 8f, 0xFF4A2A1E.toInt()); disc(c, mx, my, 5f, 0xFF7A4A30.toInt()); box(c, mx - 4, my - 4, 2f, 2f, 0xFFFFE0B0.toInt())
                    } else boom(c, o, x, g, after, glow, 1.25f)
                }
                "pillar" -> { // 빛기둥: 위가 가늘어지는 여러 겹의 빛 + 내려오는 고리 + 별빛
                    val al = if (after < 0) k else 1f - after / .6f
                    if (al > 0) {
                        val top = max(0f, g - TOP); val ph = g - top; val w = 11f + (if (after > 0) 10 * (1 - after / .6f) else 0f)
                        var yy = 0f
                        while (yy < ph) { val f = yy / ph; val tp = if (f > .8f) (1f - f) / .2f else 1f; val ww = max(2f, w * (.35f + .65f * tp)); val fa = al * (.45f + .55f * tp); val py = g - yy - 4
                            box(c, x - ww - 8, py, ww * 2 + 16, 4f, a(o.d.c2, .14f * fa)); box(c, x - ww - 4, py, ww * 2 + 8, 4f, a(o.d.c2, .3f * fa))
                            box(c, x - ww, py, ww * 2, 4f, a(o.d.c1, .75f * fa)); box(c, x - ww * .6f, py, ww * 1.2f, 4f, a(0xFFFFF9C8.toInt(), .9f * fa)); box(c, x - max(1f, ww * .25f), py, max(2f, ww * .5f), 4f, a(WHITE, fa))
                            box(c, x - ww, py, 2f, 4f, a(WHITE, .5f * fa)); yy += 4 }
                        for (j in 0 until 3) { val f = (o.t * 1.8f + j / 3f) % 1f; val ry = top + ph * f; val rw = w + 8 + 6 * f
                            box(c, x - rw, ry, rw * 2, 2f, a(WHITE, .8f * al * (1 - f * .5f))); box(c, x - rw + 2, ry + 2, rw * 2 - 4, 2f, a(o.d.c1, .6f * al)) }
                        for (j in 0 until 7) { val f = (o.t * 1.4f + rnd(o, j + i * 9)) % 1f; val sx = x + (rnd(o, j + 40) - .5f) * w * 4f; val sy = g - ph * f; val sa = al * (1 - f)
                            box(c, sx - 1, sy - 5, 2f, 10f, a(WHITE, sa)); box(c, sx - 5, sy - 1, 10f, 2f, a(WHITE, sa)); box(c, sx - 2, sy - 2, 4f, 4f, a(o.d.c1, sa)) }
                        box(c, x - w * 2.2f, g - 4, w * 4.4f, 4f, a(o.d.c1, .6f * al)); box(c, x - w * 1.4f, g - 6, w * 2.8f, 4f, a(WHITE, .8f * al))
                        if (after > 0) boom(c, o, x, g, after, glow, .85f)
                    }
                }
                else -> { // 번개 (bolt, slam)
                    val al = if (after < 0) 1f else 1f - after / .3f
                    if (al > 0) {
                        val topY = max(0f, g - TOP); val bottom = if (after < 0) topY + (g - topY) * k else g   // 번개는 화면 꼭대기가 아니라 영웅 위쪽 하늘에서
                        val bx = if (after < 0) x + (rnd(o, i * 31) - .5f) * 30 * (1 - k) else x
                        zap(c, o, i * 31, x + (rnd(o, i * 31) - .5f) * 50, topY, bx, bottom, if (o.d.v == "slam") 6f else 4.5f, o.d.c1, al, true)
                    }
                    if (after > 0) { boom(c, o, x, g, after, glow, if (o.d.v == "slam") 1.3f else 1f)
                        if (after < .25f) spr(c, "e/hit_spark", 48, min(4, (after / .05f).toInt()), 0, x, g - 26, 90f, 1f) }
                }
            }
        }
    }

    // 땅에 닿는 순간: 원본 폭발 그림 + 빛 + 튀는 불티 + 납작한 충격파
    private fun boom(c: Canvas, o: One, x: Float, g: Float, after: Float, glow: (Float, Float, Float, Int, Float) -> Unit, s: Float) {
        if (after > .7f) return
        val k = after / .7f
        glow(x, g - 20, 150f * s * (1 - k * .5f), o.d.c1, 1f - k)
        // 옆에서 본 충격: 폭발은 땅 위 반구로만 보이고(땅 아래는 잘라요), 먼지가 땅을 타고 양옆으로 굴러가고, 빛살이 위로 부채꼴로 튀어요
        if (after < .48f) { c.save(); c.clipRect(x - 220f, g - 320f, x + 220f, g); spr(c, "e/explosion", 128, min(7, (after / .06f).toInt()), rowOf(o.d.c1), x, g - 14 * s, 150f * s, 1f); c.restore() }
        if (after < .22f) { val rk = after / .22f
            for (j in 0..6) { val ang = PI.toFloat() * (.12f + .76f * j / 6f); val l0 = (18 + 30 * rk) * s; val l1 = (40 + 70 * rk) * s; var l = l0
                while (l < l1) { box(c, x + cos(ang) * l - 2, g - 8 - sin(ang) * l - 2, if (j % 2 == 0) 4f else 2f, if (j % 2 == 0) 4f else 2f, a(if (j % 2 == 0) WHITE else o.d.c2, 1f - rk)); l += 6 } } }
        for (sd in intArrayOf(-1, 1)) for (j in 0..3) { val dxx = sd * (14 + (46 + j * 24) * k) * s; val r = (10f - j * 1.8f) * s * (1f - k * .35f) * (if (k < .12f) k / .12f else 1f); val dy = g - r * .8f - j * 2 * k
            disc(c, x + dxx, dy, r + 2, a(0xFF4A4034.toInt(), .55f * (1 - k))); disc(c, x + dxx, dy, r, a(0xFFD9CDB4.toInt(), .8f * (1 - k))); disc(c, x + dxx - sd * r * .25f, dy - r * .3f, r * .5f, a(WHITE, .7f * (1 - k))) }
        val rw = 24 + 100 * k * s
        box(c, x - rw, g - 2, rw * 2, 2f, a(WHITE, .7f * (1 - k)))
        box(c, x - rw * .7f, g - 4, rw * 1.4f, 2f, a(o.d.c1, .7f * (1 - k)))
        for (j in 0 until 12) {
            val ang = PI.toFloat() * (.1f + .8f * rnd(o, j + (x.toInt() and 63)))
            val sp = 130 + 180 * rnd(o, j + 50)
            val px = x + cos(ang) * sp * after * (if (j % 2 == 0) 1 else -1); val py = g - sin(ang) * sp * after + 300 * after * after
            if (py < g) { val sz = if (j % 4 == 0) 4f else 2f; box(c, px - 2, py - 2, sz + 4, sz + 4, dark(o.d.c1, 1f - k)); box(c, px, py, sz, sz, a(if (j % 3 == 0) WHITE else o.d.c2, 1f - k)) }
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
                "acid" -> { // 산성 분수: 초록 불꽃 기둥 + 방울
                    for (j in -1..1) flame(c, o, x + j * 14f, g, (74 - abs(j) * 22) * up, 20f, o.d.c2, o.d.c1, 1f, i * 3f + j)
                    if (e > 0 && e < .8f) for (j in 0 until 7) { val k = ((e * 1.4f + rnd(o, j + i * 5)) % 1f); val bx = x + (rnd(o, j + 20) - .5f) * 70; val by = g - 20 - 90 * k
                        disc(c, bx, by, 5f, dark(o.d.c1, 1 - k)); disc(c, bx, by, 3f, a(o.d.c1, 1 - k)); box(c, bx - 2, by - 2, 2f, 2f, a(WHITE, 1 - k)) }
                }
                "flower", "shroom" -> { // 줄기가 솟고 꽃·버섯갓이 피어요
                    val hh = 64 * up
                    if (hh > 14) {
                        var yy = 0f; while (yy < hh) { val wx = sin(yy * .12f + i) * 3; box(c, x + wx - 5, g - yy - 4, 10f, 4f, dark(o.d.c2)); yy += 4 }
                        yy = 0f; while (yy < hh) { val wx = sin(yy * .12f + i) * 3; box(c, x + wx - 3, g - yy - 4, 6f, 4f, a(if (o.d.v == "flower") o.d.c1 else 0xFFF2E8D0.toInt(), 1f)); box(c, x + wx - 3, g - yy - 4, 2f, 4f, a(WHITE, .6f)); yy += 4 }
                        val ty = g - hh; val open = ((e - .1f) / .15f).coerceIn(0f, 1f)
                        if (o.d.v == "flower") {
                            for (pass in 0..1) for (j in 0 until 6) { val ang = j * 1.047f + o.t * 1.5f; val px = x + cos(ang) * 16 * open; val py = ty + sin(ang) * 12 * open
                                if (pass == 0) disc(c, px, py, 11f * open + 2, dark(o.d.c2)) else { disc(c, px, py, 11f * open, a(o.d.c2, 1f)); disc(c, px - 2, py - 2, 5f * open, a(WHITE, .7f)) } }
                            disc(c, x, ty, 8f, dark(o.d.c2)); disc(c, x, ty, 6f, 0xFFFFE27A.toInt()); box(c, x - 2, ty - 2, 2f, 2f, a(WHITE, 1f))
                        } else {
                            val r = (12 + 16 * open) * min(1f, up * 1.4f)
                            var yy2 = -r; while (yy2 <= 0f) { val w = sqrt(max(0f, r * r - yy2 * yy2)); box(c, x - w - 2, ty + yy2 * .75f - 2, w * 2 + 4, 6f, dark(o.d.c1)); yy2 += 2 }
                            yy2 = -r; while (yy2 <= 0f) { val w = sqrt(max(0f, r * r - yy2 * yy2)); box(c, x - w, ty + yy2 * .75f, w * 2, 2f, a(if (yy2 > -4) o.d.c2 else o.d.c1, 1f)); yy2 += 2 }
                            for (j in 0 until 4) disc(c, x - r * .6f + j * r * .4f, ty - r * (.3f + .2f * (j % 2)), 3f, a(WHITE, .95f))
                            box(c, x - r * .7f, ty - r * .62f, r * .5f, 2f, a(WHITE, .5f))
                        }
                    }
                    if (e > .1f && e < .7f) for (j in 0 until 8) { val k = (e - .1f) / .6f; val px = x + (rnd(o, j) - .5f) * 110 * k; val py = g - hh - 10 - 70 * k * rnd(o, j + 9) + 60 * k * k
                        box(c, px - 2, py - 2, 8f, 8f, dark(o.d.c1, 1 - k)); box(c, px, py, 4f, 4f, a(if (j % 2 == 0) o.d.c1 else WHITE, 1 - k)) }
                }
                else -> {
                    // 가시(얼음)·뿌리(덩굴)·뼈: 여러 개가 엇갈려 솟음
                    for (j in -2..2) {
                        val sx = x + j * 18f; val sh = (46 + 30 * rnd(o, i * 7 + j + 3)) * up * (1 - abs(j) * .18f)
                        if (sh <= 4) continue
                        val lean = j * 3f
                        when (o.d.v) {
                            "bone" -> { // 뼈: 곧은 대 + 양쪽 뼈마디
                                box(c, sx - 5 + lean, g - sh, 10f, sh, dark(o.d.c2)); disc(c, sx - 4 + lean, g - sh, 7f, dark(o.d.c2)); disc(c, sx + 4 + lean, g - sh, 7f, dark(o.d.c2))
                                box(c, sx - 3 + lean, g - sh, 6f, sh, a(o.d.c1, 1f)); box(c, sx - 3 + lean, g - sh, 2f, sh, a(WHITE, 1f)); box(c, sx + 1 + lean, g - sh, 2f, sh, a(o.d.c2, 1f))
                                disc(c, sx - 4 + lean, g - sh, 5f, a(o.d.c1, 1f)); disc(c, sx + 4 + lean, g - sh, 5f, a(o.d.c1, 1f)); box(c, sx - 6 + lean, g - sh - 4, 2f, 2f, a(WHITE, 1f))
                                box(c, sx - 1 + lean, g - sh - 6, 2f, 4f, dark(o.d.c2)); if (sh > 30) { box(c, sx - 5 + lean, g - sh * .5f, 10f, 2f, dark(o.d.c2)); box(c, sx - 3 + lean, g - sh * .5f + 2, 6f, 2f, a(o.d.c2, 1f)) }
                                box(c, sx - 9 + lean, g - 6, 18f, 6f, dark(o.d.c2)); box(c, sx - 7 + lean, g - 4, 6f, 4f, a(o.d.c1, 1f)); box(c, sx + 1 + lean, g - 4, 6f, 4f, a(o.d.c2, 1f))
                            }
                            "root" -> { // 덩굴: 구불구불한 줄기 + 잎
                                for (pass in 0..1) { var yy = 0f; while (yy < sh) { val f = yy / sh; val wx = sin(yy * .16f + j * 2f + o.t * 3) * 6 * f; val w = 10f * (1 - f * .6f)
                                    if (pass == 0) box(c, sx + wx - w / 2 - 2, g - yy - 6, w + 4, 8f, dark(o.d.c2)) else { box(c, sx + wx - w / 2, g - yy - 4, w, 4f, a(o.d.c2, 1f)); box(c, sx + wx - w / 2, g - yy - 4, 2f, 4f, a(0xFFB98A58.toInt(), 1f))
                                        if ((yy / 4).toInt() % 4 == 2) { val sd = if ((yy / 4).toInt() % 8 == 2) 1 else -1; box(c, sx + wx + sd * (w / 2 + 4) - 4, g - yy - 6, 8f, 4f, dark(o.d.c1)); box(c, sx + wx + sd * (w / 2 + 4) - 3, g - yy - 5, 6f, 2f, a(o.d.c1, 1f)) } }
                                    yy += 4 } }
                            }
                            else -> { // 얼음 가시: 뾰족한 결정, 왼쪽 밝고 오른쪽 어두움
                                var y2 = g; var w2 = 14f; while (y2 > g - sh) { box(c, sx + lean * (g - y2) / sh - w2 / 2 - 2, y2 - 8, w2 + 4, 8f, dark(o.d.c1)); y2 -= 4; w2 = max(2f, w2 - 14f * 4 / sh) }
                                var yy = g; var w = 14f
                                while (yy > g - sh) { val cx2 = sx + lean * (g - yy) / sh
                                    box(c, cx2 - w / 2, yy - 4, w, 4f, a(o.d.c1, 1f)); box(c, cx2 - w / 2, yy - 4, max(2f, w * .3f), 4f, a(WHITE, .95f)); if (w > 6) box(c, cx2 + w / 2 - w * .3f, yy - 4, w * .3f, 4f, a(o.d.c2, .55f))
                                    yy -= 4; w = max(2f, w - 14f * 4 / sh) }
                                if (e in 0f..0.3f) box(c, sx + lean - 1, g - sh - 8, 2f, 6f, a(WHITE, 1 - e / .3f))
                            }
                        }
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
            "scythe" -> { // 큰 초승달 베기: 가운데가 두껍고 끝이 뾰족
                for (pass in 0..2) for (j in 0..16) { val f = j / 16f; val ang = -1.25f + f * 2.5f; val r = 74f; val th = 9f * sin(f * PI.toFloat()) + 1
                    val px = head - 34 + cos(ang) * r; val py = g - 50 + sin(ang) * r
                    when (pass) { 0 -> disc(c, px, py, th + 2, dark(o.d.c1, fade)); 1 -> disc(c, px, py, th, a(o.d.c1, fade)); else -> disc(c, px + 3, py, th * .5f, a(WHITE, fade)) } }
                for (j in 1..3) box(c, o.hx, g - 30 - j * 14f, (head - o.hx) - 60, 2f, a(o.d.c2, .3f * fade / j))
            }
            "dragon" -> { // 길게 꿰뚫는 얼음 용
                for (pass in 0..1) for (j in 17 downTo 1) { val x = head - j * 22f; val y = g - 50 + sin(j * .7f + o.t * 12) * 10; val r = 11f - j * .45f
                    if (pass == 0) disc(c, x, y, r + 2, dark(o.d.c2, fade)) else { disc(c, x, y, r, a(if (j % 2 == 0) o.d.c1 else o.d.c2, fade)); box(c, x - 2, y - r - 4, 4f, 4f, a(WHITE, fade * .9f)) } }
                val hy2 = g - 50 + sin(o.t * 12) * 10
                orb(c, head, hy2, 15f, o.d.c2, o.d.c1, fade); box(c, head - 8, hy2 - 24, 4f, 10f, a(WHITE, fade)); box(c, head + 2, hy2 - 26, 4f, 12f, a(WHITE, fade)); box(c, head + 6, hy2 - 4, 4f, 4f, dark(o.d.c2, fade))
            }
            "cat" -> { // 혼령 고양이가 달려 나감: 몸·머리·귀·꼬리 + 잔상
                val y = g - 34 - abs(sin(o.t * 18)) * 14; val run = sin(o.t * 30)
                for (j in 3 downTo 1) { disc(c, head - 14 - j * 34f, y, 14f, a(o.d.c2, .22f * fade / j)); disc(c, head + 14 - j * 34f, y - 10, 10f, a(o.d.c2, .22f * fade / j)) }
                for (pass in 0..1) {
                    val ex = if (pass == 0) 2f else 0f; val col = if (pass == 0) dark(o.d.c2, fade) else a(o.d.c1, fade)
                    disc(c, head - 22, y, 13f + ex, col); disc(c, head - 6, y - 1, 14f + ex, col)          // 몸
                    disc(c, head + 16, y - 12, 11f + ex, col)                                                // 머리
                    for (k2 in 0..3) { box(c, head + 8 + k2 - ex, y - 24 - k2 * 2 - ex, 8f - k2 * 2 + ex * 2, 2f + ex * 2, col); box(c, head + 20 + k2 - ex, y - 24 - k2 * 2 - ex, 8f - k2 * 2 + ex * 2, 2f + ex * 2, col) }  // 귀
                    for (k2 in 0..5) disc(c, head - 36 - k2 * 5f, y - 4 - k2 * k2 * .9f, 4f - k2 * .3f + ex, col)   // 꼬리
                    box(c, head - 28 + run * 6 - ex, y + 10 - ex, 6f + ex * 2, 10f + ex, col); box(c, head - 2 - run * 6 - ex, y + 10 - ex, 6f + ex * 2, 10f + ex, col)  // 다리
                }
                disc(c, head - 14, y - 5, 8f, a(WHITE, .35f * fade)); disc(c, head + 14, y - 15, 5f, a(WHITE, .4f * fade)); disc(c, head - 10, y + 6, 7f, a(o.d.c2, .45f * fade))
                for (k2 in 0..2) box(c, head - 26 + k2 * 9f, y - 12, 4f, 8f, a(o.d.c2, .7f * fade))
                box(c, head + 10, y - 26, 4f, 4f, a(0xFFFF9AC8.toInt(), fade)); box(c, head + 22, y - 26, 4f, 4f, a(0xFFFF9AC8.toInt(), fade)); box(c, head + 24, y - 8, 4f, 2f, a(0xFFFF9AC8.toInt(), fade))
                box(c, head + 12, y - 14, 4f, 4f, a(WHITE, fade)); box(c, head + 20, y - 14, 4f, 4f, a(WHITE, fade)); box(c, head + 14, y - 14, 2f, 4f, dark(o.d.c2, fade)); box(c, head + 22, y - 14, 2f, 4f, dark(o.d.c2, fade))
            }
            "snow" -> { val r = 26f; orb(c, head, g - r, r, o.d.c2, o.d.c1, fade); for (j in 0 until 6) box(c, head - 30 - j * 22f, g - 6 - rnd(o, j) * 20, 4f, 4f, a(WHITE, fade * (1 - j / 6f))); box(c, o.hx, g - 2, head - o.hx, 2f, a(o.d.c2, .5f * fade)) }
            else -> { // 불길·모래폭풍·여우불: 땅을 타고 가는 불꽃 벽
                for (j in 15 downTo 0) { val x = head - j * 20f; if (x < o.hx) continue
                    val hh = (96 - j * 5) * (.75f + .25f * sin(o.t * 20 + j * 1.3f))
                    if (o.d.v == "sand") { flame(c, o, x, g, hh * .8f, 22f, 0xFFD89A38.toInt(), 0xFFFFE9A8.toInt(), fade * (1 - j / 18f), j * 2.1f)
                        for (q2 in 0..2) { val f = (o.t * 2.4f + rnd(o, j * 3 + q2)) % 1f; val gx = x + (rnd(o, j * 5 + q2 + 9) - .5f) * 30 + sin(f * 6 + j) * 10; val gy = g - 6 - hh * f
                            box(c, gx - 2, gy - 2, 6f, 6f, a(0xFF5A3A14.toInt(), fade * (1 - f))); box(c, gx, gy, 2f, 2f, a(if (q2 == 0) WHITE else 0xFFFFE9A8.toInt(), fade * (1 - f))) } }
                    else flame(c, o, x, g, hh, 22f, o.d.c1, o.d.c2, fade * (1 - j / 18f), j * 2.1f) }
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
            if (k < 0) { if (o.d.v == "sun") { val ang = o.t * 8 + j * 2.1f; orb(c, o.hx + cos(ang) * 40, o.hy - 30 + sin(ang) * 20, 8f, o.d.c1, o.d.c2, 1f) }; continue }
            if (k <= 1) {
                val arc = if (o.d.v == "crow" || o.d.v == "moth" || o.d.v == "shuriken") 45f else 85f
                val y0 = o.hy - 30
                fun X(kk: Float) = o.hx + (ti - o.hx) * kk
                fun Y(kk: Float) = y0 + (g - 20 - y0) * kk - arc * 4 * kk * (1 - kk)
                val x = X(k); val y = Y(k); val kb = max(0f, k - .04f)
                var dx = X(kb) - x; var dy = Y(kb) - y; val dl = max(1f, sqrt(dx * dx + dy * dy)); dx /= dl; dy /= dl
                when (o.d.v) {
                    "sun", "lava" -> { val r = if (o.d.v == "sun") 10f else 7f
                        tail(c, o, x, y, dx, dy, r * 6, r * .9f, o.d.c1, o.d.c2, 1f); orb(c, x, y, r, o.d.c1, o.d.c2, 1f); if (o.d.v == "sun") glow(x, y, 60f, o.d.c1, .7f) }
                    "shuriken" -> { val sp = (o.t * 30 + j).toInt() % 2 == 0
                        val nv = 0xFF1B2440.toInt(); for (tr in 1..4) box(c, x + dx * tr * 10 - 3, y + dy * tr * 10 - 1, 6f, 2f, a(0xFF7FE0FF.toInt(), .7f - tr * .15f))
                        if (sp) { box(c, x - 12, y - 4, 24f, 8f, nv); box(c, x - 4, y - 12, 8f, 24f, nv); box(c, x - 10, y - 2, 20f, 4f, a(o.d.c1, 1f)); box(c, x - 2, y - 10, 4f, 20f, a(o.d.c1, 1f)); box(c, x - 10, y - 2, 20f, 2f, a(WHITE, 1f)); box(c, x - 2, y - 10, 2f, 20f, a(WHITE, 1f)) }
                        else { for (d2 in -4..4) { box(c, x + d2 * 2f - 4, y + d2 * 2f - 4, 8f, 8f, nv); box(c, x + d2 * 2f - 4, y - d2 * 2f - 4, 8f, 8f, nv) }; for (d2 in -4..4) { box(c, x + d2 * 2f - 2, y + d2 * 2f - 2, 4f, 4f, a(o.d.c1, 1f)); box(c, x + d2 * 2f - 2, y - d2 * 2f - 2, 4f, 4f, a(o.d.c1, 1f)); box(c, x + d2 * 2f - 2, y + d2 * 2f - 2, 2f, 2f, a(WHITE, 1f)) } }
                        box(c, x - 4, y - 4, 8f, 8f, nv); box(c, x - 2, y - 2, 4f, 4f, a(0xFF7FE0FF.toInt(), 1f)) }
                    else -> { val fl = if (sin(o.t * 30 + j) > 0) 6f else -2f   // 까마귀·나방: 몸 + 날개
                        val moth = o.d.v == "moth"; val body = if (moth) o.d.c2 else o.d.c2; val wingC = if (moth) o.d.c1 else 0xFF4A4A5C.toInt(); val dk = 0xFF16161E.toInt()
                        for (pass in 0..1) for (sd in intArrayOf(-1, 1)) for (w2 in 1..3) { val px = x + sd * (2 + w2 * 5f); val py = y - fl * w2 / 3f - (if (moth) 2f else 0f); val sz = if (moth) 9f - w2 else 8f - w2 * 1.5f
                            if (pass == 0) box(c, px - sz / 2 - 2, py - sz / 2 - 2, sz + 4, sz + 4, dk) else { box(c, px - sz / 2, py - sz / 2, sz, sz, a(wingC, 1f)); box(c, px - sz / 2, py - sz / 2, sz, 2f, a(if (moth) WHITE else 0xFF8A8AA0.toInt(), .9f)); if (moth && w2 == 2) box(c, px - 1, py - 1, 2f, 2f, a(o.d.c2, 1f)) } }
                        disc(c, x, y, 6f, dk); disc(c, x, y, 4f, a(body, 1f)); box(c, x - 2, y - 4, 2f, 2f, a(WHITE, .8f))
                        box(c, x + 2, y - 2, 2f, 2f, a(if (moth) WHITE else o.d.c1, 1f)); if (!moth) { box(c, x + 5, y - 1, 5f, 4f, dk); box(c, x + 5, y, 4f, 2f, a(0xFFFFC94A.toInt(), 1f)) }
                        for (tr in 1..3) box(c, x + dx * tr * 10, y + dy * tr * 10, 2f, 2f, a(o.d.c1, .6f - tr * .15f)) }
                }
            } else boom(c, o, ti, g, o.t - h, glow, if (o.d.v == "sun") 1f else .6f)
        }
    }

    // ---------- 묶기 ----------
    private fun bind(c: Canvas, o: One, glow: (Float, Float, Float, Int, Float) -> Unit) {
        val g = o.ground; val k = (o.t / .45f).coerceIn(0f, 1f); val fade = if (o.t > 1f) 1f - (o.t - 1f) / .5f else 1f
        val far = (o.tx.maxOrNull() ?: o.hx) + 40
        if (o.d.v == "ice") {
            // 영웅 발밑부터 서리가 퍼지고, 적이 얼음 결정에 갇힘
            val len = (far - o.hx + 30) * k
            box(c, o.hx - 30, g - 4, len, 6f, dark(o.d.c1, .8f * fade)); box(c, o.hx - 30, g - 4, len, 2f, a(WHITE, .9f * fade)); box(c, o.hx - 30, g - 2, len, 2f, a(o.d.c1, .9f * fade))
            var fx2 = o.hx - 20; var n2 = 0
            while (fx2 < o.hx - 30 + len) { val sh2 = 6 + 10 * rnd(o, n2); box(c, fx2 - 3, g - 4 - sh2, 6f, sh2, dark(o.d.c1, fade)); box(c, fx2 - 1, g - 4 - sh2, 2f, sh2, a(WHITE, fade)); fx2 += 22 + 14 * rnd(o, n2 + 30); n2++ }
            for (x in o.tx) if (o.t > .45f) {
                val e = ((o.t - .45f) / .15f).coerceIn(0f, 1f); val hh = 88 * e; if (hh < 6) continue
                // 육각 결정: 가운데가 넓고 위아래가 뾰족
                for (pass in 0..1) { var yy = 0f; while (yy < hh) { val f = yy / hh; val w = 26f * (if (f < .25f) .55f + f * 1.8f else if (f > .7f) (1 - f) / .3f else 1f)
                    if (pass == 0) box(c, x - w - 2, g - yy - 6, w * 2 + 4, 8f, dark(o.d.c1, fade))
                    else { box(c, x - w, g - yy - 4, w * 2, 4f, a(o.d.c1, .5f * fade)); box(c, x - w, g - yy - 4, max(2f, w * .35f), 4f, a(WHITE, .8f * fade)); box(c, x + w * .5f, g - yy - 4, w * .5f, 4f, a(o.d.c2, .35f * fade)); box(c, x - 2, g - yy - 4, 2f, 4f, a(WHITE, .35f * fade)) }
                    yy += 4 } }
                for (j in 0 until 4) { val tw = (o.t * 3 + j * .25f) % 1f; box(c, x + (rnd(o, j + 60) - .5f) * 50, g - 10 - hh * rnd(o, j + 64), 2f, 2f, a(WHITE, fade * (1 - tw))) }
            }
        } else {
            // 황금 사슬이 날아가 적을 감고 조임: 고리가 번갈아 이어짐 + 자물쇠
            for ((i, x) in o.tx.withIndex()) {
                val tip = o.hx + (x - o.hx) * k; val y0 = o.hy - 40; val y1 = g - 30 - i * 6
                for (pass in 0..1) { var s2 = 0f; var n3 = 0; while (s2 < 1f) { val px = o.hx + (tip - o.hx) * s2; val py = y0 + (y1 - y0) * s2 + sin(s2 * 12 + o.t * 6) * 6
                    if (pass == 0) { if (n3 % 2 == 0) box(c, px - 6, py - 4, 12f, 8f, dark(o.d.c1, fade)) else box(c, px - 4, py - 6, 8f, 12f, dark(o.d.c1, fade)) }
                    else { if (n3 % 2 == 0) { box(c, px - 4, py - 2, 8f, 4f, a(o.d.c1, fade)); box(c, px - 4, py - 2, 8f, 2f, a(WHITE, .8f * fade)) } else { box(c, px - 2, py - 4, 4f, 8f, a(o.d.c2, fade)); box(c, px - 2, py - 4, 2f, 8f, a(o.d.c1, fade)) } }
                    s2 += .04f; n3++ } }
                if (k >= 1) { for (r2 in 0..2) { val ry = y1 - 14 + r2 * 14 + sin(o.t * 8 + r2) * 2
                        for (pass in 0..1) for (q2 in 0..5) { val lx = x - 25 + q2 * 10f; val ly = ry + (if (r2 % 2 == 0) (q2 - 2.5f) * 1.6f else (2.5f - q2) * 1.6f)
                            if (pass == 0) { if (q2 % 2 == 0) box(c, lx - 7, ly - 5, 14f, 10f, dark(o.d.c1, fade)) else box(c, lx - 4, ly - 6, 8f, 12f, dark(o.d.c1, fade)) }
                            else if (q2 % 2 == 0) { box(c, lx - 5, ly - 3, 10f, 6f, a(o.d.c1, fade)); box(c, lx - 5, ly - 3, 10f, 2f, a(WHITE, .85f * fade)); box(c, lx - 2, ly - 1, 4f, 2f, dark(o.d.c1, fade)) }
                            else { box(c, lx - 2, ly - 4, 4f, 8f, a(0xFFE0A63A.toInt(), fade)); box(c, lx - 2, ly - 4, 2f, 8f, a(o.d.c1, fade)) } } }
                    orb(c, x, y1, 8f, o.d.c1, 0xFFFFF2B0.toInt(), fade); box(c, x - 1, y1 - 2, 2f, 6f, dark(o.d.c1, fade)) }
            }
        }
        glow(o.hx, g - 40, 130f, o.d.c1, .7f * fade)
    }
}
