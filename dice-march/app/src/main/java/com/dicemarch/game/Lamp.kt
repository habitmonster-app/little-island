package com.dicemarch.game

import android.animation.ValueAnimator
import android.graphics.*
import android.graphics.drawable.Drawable

/** 등불 단추 (2027-01-03 사용자 "버튼도 이런 감정선이", "고급스러워야 보는 맛이", "낭만이 제일 중요"):
 *  어두운 유리 속에 작은 불이 은은하게 켜져 있고, 누르면 가운데부터 불이 확 차올랐다가 천천히 잦아들어요.
 *  잇달아 누를수록 평소 불빛도 조금씩 따뜻해져요. 돈이 모자라면 불 꺼진 차가운 등. 테두리는 얇은 금선 두 겹 */
class LampD(private val dp: Float) : Drawable() {
    var on = true; set(v) { if (field != v) { field = v; invalidateSelf() } }
    private var heat = 0f; private var warm = 0f; private var lastFlare = 0L
    private val p = Paint(Paint.ANTI_ALIAS_FLAG); private val r = RectF()
    private var an: ValueAnimator? = null
    fun flare() {
        val now = android.os.SystemClock.uptimeMillis()
        warm = if (now - lastFlare < 900) minOf(1f, warm + .12f) else maxOf(0f, warm - .3f); lastFlare = now
        an?.cancel(); an = ValueAnimator.ofFloat(1f, 0f).apply { duration = 700; addUpdateListener { heat = (it.animatedValue as Float).let { v -> v * v }; invalidateSelf() }; start() }
    }
    override fun draw(c: Canvas) {
        val b = bounds; if (b.isEmpty) return
        val w = b.width().toFloat(); val h = b.height().toFloat(); val rad = 6 * dp
        r.set(b); r.inset(dp * .75f, dp * .75f)
        p.style = Paint.Style.FILL; p.shader = null
        if (on) {
            p.color = 0xFF1A1209.toInt(); c.drawRoundRect(r, rad, rad, p)
            val k = (.20f + warm * .12f + heat * .80f).coerceAtMost(1f)
            val lit = 0xF2B85A; val a = (k * 255).toInt()
            p.shader = RadialGradient(b.exactCenterX(), b.top + h * .56f, maxOf(w * .62f, h), intArrayOf((a shl 24) or lit, ((a * .45f).toInt() shl 24) or lit, lit), floatArrayOf(0f, .55f, 1f), Shader.TileMode.CLAMP)
            c.drawRoundRect(r, rad, rad, p)
            if (heat > .02f) { p.shader = RadialGradient(b.exactCenterX(), b.top + h * .55f, w * .38f, intArrayOf(((heat * 150).toInt() shl 24) or 0xFFF6DC, 0x00FFF6DC), null, Shader.TileMode.CLAMP); c.drawRoundRect(r, rad, rad, p) }
            p.shader = null
        } else { p.color = 0xFF121428.toInt(); c.drawRoundRect(r, rad, rad, p) }
        // 금선 두 겹 (불 꺼진 등은 차가운 회청색)
        p.style = Paint.Style.STROKE; p.strokeWidth = dp * 1.3f; p.color = if (on) 0xFFC9A45C.toInt() else 0xFF3A3D62.toInt(); c.drawRoundRect(r, rad, rad, p)
        r.inset(dp * 2.6f, dp * 2.6f); p.strokeWidth = dp * .8f; p.color = if (on) 0x967A6236.toInt() else 0x9624274A.toInt(); c.drawRoundRect(r, rad * .6f, rad * .6f, p)
    }
    override fun setAlpha(a: Int) {}
    override fun setColorFilter(f: ColorFilter?) {}
    @Deprecated("") override fun getOpacity() = PixelFormat.TRANSLUCENT
}

/** 강화 탭 카드: 남색 그라데이션 + 얇은 금 테두리 (gold = 추천·받기처럼 눈에 띄어야 할 줄은 금선을 조금 더 밝게) */
class CardD2(private val dp: Float, private val gold: Boolean) : Drawable() {
    private val p = Paint(Paint.ANTI_ALIAS_FLAG); private val r = RectF()
    override fun draw(c: Canvas) {
        val b = bounds; r.set(b); r.inset(dp * .6f, dp * .6f); val rad = 7 * dp
        p.style = Paint.Style.FILL; p.shader = LinearGradient(0f, b.top.toFloat(), 0f, b.bottom.toFloat(), if (gold) 0xFF221D2E.toInt() else 0xFF181B31.toInt(), if (gold) 0xFF15121E.toInt() else 0xFF0F1122.toInt(), Shader.TileMode.CLAMP)
        c.drawRoundRect(r, rad, rad, p); p.shader = null
        p.style = Paint.Style.STROKE; p.strokeWidth = dp; p.color = if (gold) 0xE0C9A45C.toInt() else 0x9C7A6236.toInt(); c.drawRoundRect(r, rad, rad, p)
        p.strokeWidth = dp * .6f; p.color = 0x552C2F5C; c.drawLine(r.left + rad, r.top + dp * 1.6f, r.right - rad, r.top + dp * 1.6f, p)   // 위쪽 달빛 한 줄
    }
    override fun getPadding(pad: Rect): Boolean { pad.set(0, 0, 0, 0); return false }
    override fun setAlpha(a: Int) {}
    override fun setColorFilter(f: ColorFilter?) {}
    @Deprecated("") override fun getOpacity() = PixelFormat.TRANSLUCENT
}

/** 고른 탭: 작은 등불 빛이 위에서 비치고, 아래에 가는 금줄 + 양끝 작은 마름모 */
class TabOnD(private val dp: Float) : Drawable() {
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    override fun draw(c: Canvas) {
        val b = bounds; val cx = b.exactCenterX(); val w = b.width().toFloat()
        p.style = Paint.Style.FILL
        p.shader = RadialGradient(cx, b.top + b.height() * .42f, w * .62f, intArrayOf(0x38E8A850, 0x12E8A850, 0x00E8A850), floatArrayOf(0f, .5f, 1f), Shader.TileMode.CLAMP); c.drawRect(b, p); p.shader = null
        val y = b.bottom - dp * 2.5f; val hw = w * .28f
        p.color = 0xFFC9A45C.toInt(); c.drawRect(cx - hw, y - dp * .6f, cx + hw, y + dp * .6f, p)
        for (x in floatArrayOf(cx - hw - dp * 2.4f, cx + hw + dp * 2.4f)) { val d = dp * 2f; val pa = Path(); pa.moveTo(x, y - d); pa.lineTo(x + d, y); pa.lineTo(x, y + d); pa.lineTo(x - d, y); pa.close(); c.drawPath(pa, p) }
    }
    override fun setAlpha(a: Int) {}
    override fun setColorFilter(f: ColorFilter?) {}
    @Deprecated("") override fun getOpacity() = PixelFormat.TRANSLUCENT
}
