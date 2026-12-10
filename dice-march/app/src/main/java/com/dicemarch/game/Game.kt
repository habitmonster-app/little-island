package com.dicemarch.game

import android.content.Context
import android.content.SharedPreferences
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Typeface
import org.json.JSONObject
import kotlin.math.floor
import kotlin.math.min
import kotlin.math.pow

/** 저장되는 진행 상태와 숫자 공식. 앱 화면과 배경화면이 같은 것을 함께 쓴다. */
object Game {
    var gold = 0.0
    val lv = intArrayOf(0, 0, 0, 0)          // 공격력, 체력, 공격 속도, 골드 획득
    val comp = booleanArrayOf(false, false)  // 동료 루미, 아리아
    var promo = false
    var zone = 0
    var step = 0
    var xp = 0.0
    var hl = 1
    var last = 0L
    var gps = 0.0
    private var prefs: SharedPreferences? = null

    fun init(c: Context) {
        if (prefs != null) return
        prefs = c.applicationContext.getSharedPreferences("save", 0)
        Sprites.init(c.applicationContext)
        load()
    }

    private fun load() {
        val s = prefs?.getString("s", null)
        if (s == null) { last = System.currentTimeMillis(); return }
        try {
            val o = JSONObject(s)
            gold = o.optDouble("gold", 0.0)
            val l = o.optJSONArray("lv"); if (l != null) for (i in 0 until min(4, l.length())) lv[i] = l.optInt(i)
            comp[0] = o.optBoolean("c0"); comp[1] = o.optBoolean("c1")
            promo = o.optBoolean("promo"); zone = o.optInt("zone"); step = o.optInt("step")
            xp = o.optDouble("xp", 0.0); hl = o.optInt("hl", 1); last = o.optLong("last", System.currentTimeMillis())
            gps = o.optDouble("gps", 0.0)
        } catch (e: Exception) { last = System.currentTimeMillis() }
    }

    fun save() {
        last = System.currentTimeMillis()
        val o = JSONObject()
        o.put("gold", gold); o.put("lv", org.json.JSONArray(lv.toList()))
        o.put("c0", comp[0]); o.put("c1", comp[1]); o.put("promo", promo)
        o.put("zone", zone); o.put("step", step); o.put("xp", xp); o.put("hl", hl); o.put("last", last); o.put("gps", gps)
        prefs?.edit()?.putString("s", o.toString())?.apply()
    }

    fun dmg() = (8 + lv[0] * 4) * 1.07.pow(lv[0]) * (if (promo) 2.5 else 1.0) * (1 + (hl - 1) * .05)
    fun maxHp() = (120 + lv[1] * 25) * 1.07.pow(lv[1]) * (if (promo) 1.8 else 1.0) * (1 + (hl - 1) * .05)
    fun intv() = .9 / (1 + lv[2] * .07)
    fun gmul() = (1 + lv[3] * .15) * 1.04.pow(lv[3])
    fun xpNeed() = floor(10 * 1.18.pow(hl - 1))

    class Up(val nm: String, val base: Double, val g: Double, val max: Int)
    val UPS = listOf(Up("공격력", 10.0, 1.14, 0), Up("체력", 12.0, 1.14, 0), Up("공격 속도", 60.0, 1.32, 20), Up("골드 획득", 40.0, 1.2, 0))
    fun cost(i: Int, l: Int) = UPS[i].base * UPS[i].g.pow(l)
    fun maxed(i: Int) = UPS[i].max > 0 && lv[i] >= UPS[i].max

    /** mul: 1, 10, 0(=살 수 있는 만큼). 몇 번 올리고 얼마 드는지. */
    fun plan(i: Int, mul: Int): Pair<Int, Double> {
        var l = lv[i]; var n = 0; var c = 0.0
        val lim = if (mul == 0) 100000 else mul
        while (n < lim && !(UPS[i].max > 0 && l >= UPS[i].max)) {
            val k = cost(i, l); if (mul == 0 && c + k > gold) break
            c += k; l++; n++
        }
        if (mul == 0 && n == 0) { n = 1; c = cost(i, lv[i]) }
        return Pair(n, c)
    }

    fun eff(i: Int) = when (i) {
        0 -> "한 번에 " + fmt(dmg())
        1 -> "최대 체력 " + fmt(maxHp())
        2 -> "1초에 " + String.format("%.2f", 1 / intv()) + "번"
        else -> "골드 x" + String.format("%.2f", gmul())
    }

    /** 앱이나 배경화면이 오랫동안 안 보였으면 그동안 모은 골드 (최대 8시간, 절반 효율). */
    fun offlineGold(): Pair<Double, Long> {
        val away = (System.currentTimeMillis() - last) / 1000
        if (away < 60 || gps <= 0) return Pair(0.0, away)
        return Pair(gps * min(away.toDouble(), 8 * 3600.0) * .5, away)
    }

    fun fmt(v: Double): String {
        val n = floor(v)
        if (n < 1e4) return String.format("%,d", n.toLong())
        val units = listOf(1e16 to "경", 1e12 to "조", 1e8 to "억", 1e4 to "만")
        for ((u, s) in units) if (n >= u) {
            val x = n / u
            return (if (x < 10) String.format("%.2f", x) else if (x < 100) String.format("%.1f", x) else String.format("%,d", x.toLong())) + s
        }
        return n.toLong().toString()
    }
}

/** assets/a 안의 그림을 필요할 때 읽어 둔다. */
object Sprites {
    private val cache = HashMap<String, Bitmap?>()
    private var ctx: Context? = null
    var font: Typeface = Typeface.DEFAULT_BOLD

    fun init(c: Context) {
        ctx = c
        try { font = Typeface.createFromAsset(c.assets, "jua.ttf") } catch (e: Exception) { }
    }

    operator fun get(name: String): Bitmap? {
        if (cache.containsKey(name)) return cache[name]
        val b = try {
            ctx!!.assets.open("a/$name.png").use { BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inScaled = false }) }
        } catch (e: Exception) { null }
        cache[name] = b
        return b
    }

    /** 지금 지역이 아닌 몬스터 그림은 놓아 준다 (메모리 절약). */
    fun keepOnly(prefixes: Set<String>) {
        val drop = cache.keys.filter { it.startsWith("m/") && prefixes.none { p -> it.startsWith("m/" + p + "_") } }
        drop.forEach { cache.remove(it) }
    }
}
