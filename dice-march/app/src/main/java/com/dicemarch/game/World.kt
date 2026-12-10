package com.dicemarch.game

import android.graphics.*
import kotlin.math.*
import kotlin.random.Random

/**
 * 걷고 싸우는 장면. 좌표는 "기준 폭 390" 단위로 계산하고, 그릴 때 화면 크기에 맞춰 키운다.
 * 앱 화면과 배경화면이 이 하나를 같이 쓰므로 두 곳에서 동시에 두 번 돌지 않는다.
 */
object World {
    class Zone(val z: String, val nm: String, val n: List<Pair<String, String>>, val e: Pair<String, String>, val b: Pair<String, String>, val c: Int)
    val ZONES = listOf(
        Zone("grass", "번개초원", listOf("slime" to "슬라임", "blue_slime" to "파란슬라임", "goblin" to "고블린", "goblin_spear" to "고블린창잡이", "wolf" to "늑대", "goblin_shaman" to "고블린주술사"), "goblin_king" to "고블린왕", "thunder_king" to "뇌신", 4),
        Zone("moss", "독안개숲", listOf("mushroom" to "버섯", "poison_mushroom" to "독버섯", "spider" to "거미", "toxic_frog" to "독개구리", "moth" to "독나방", "maneater_flower" to "식인꽃"), "spider_queen" to "거미여왕", "elder_treant" to "고대나무정령", 1),
        Zone("sand", "사막모래", listOf("scorpion" to "전갈", "jackal" to "자칼", "mummy" to "미라", "snake" to "뱀", "soldier_ant" to "병정개미", "rat" to "쥐"), "minotaur_lord" to "미노타우로스대장", "sand_worm" to "모래지렁이", 4),
        Zone("snow", "서리벌판", listOf("snow_rabbit" to "눈토끼", "snowman" to "눈사람", "frost_wolf" to "서리늑대", "ice_golem" to "얼음골렘", "penguin" to "펭귄", "yeti" to "예티"), "frost_giant" to "서리거인", "frost_empress" to "서리여제", 3),
        Zone("lava", "용암바위", listOf("fire_slime" to "불슬라임", "lava_crab" to "용암게", "magma_blob" to "용암덩어리", "salamander" to "불도롱뇽", "imp" to "임프", "hellhound" to "지옥견"), "magma_titan" to "용암거인", "inferno_dragon" to "홍염룡", 0),
        Zone("grave", "묘지흙", listOf("skeleton" to "해골", "zombie" to "좀비", "ghost" to "유령", "ghoul" to "구울", "wraith" to "원혼", "tombstone" to "묘비귀신"), "lich_king" to "리치왕", "archlich" to "대리치", 2))
    val HEROES = listOf("bolt", "rumi", "aria")
    val HNAME = listOf("볼트", "루미", "아리아")
    val HCOL = intArrayOf(4, 0, 2)

    class Mon(val k: String, val nm: String, val kind: Char, var hp: Double, val max: Double, val atk: Double, val gold: Double, val xp: Double, var wx: Float, val sc: Float) {
        var ht = 0f; var dead = false; var dt = 0f; var cd = 1.2f; var lunge = 0f; var t = Random.nextFloat() * 3
    }
    class Fx(val n: String, val cell: Int, val fr: Int, val fps: Float, val row: Int, val x: Float, val y: Float, val sc: Float, val add: Boolean) { var t = 0f }
    class Coin(var x: Float, var y: Float, var vx: Float, var vy: Float, var t: Float, val v: Double, val gem: Boolean)
    class Num(val x: Float, val y: Float, val txt: String, val col: Int, val big: Boolean) { var t = 0f }
    class Shot(var x: Float, var y: Float, val m: Mon, val col: Int) { val tr = ArrayList<FloatArray>() }
    class Actor { var st = "walk"; var t = 0f; var cd = 0f; var ht = 0f; var dt = 0f; var hitDone = false }

    // 화면 설정 (그리는 쪽이 매 프레임 알려 줌)
    var vw = 390f; var vh = 700f; var fieldH = 500f; var top = 0f; var wallpaper = false
    private var goldX = 160f; private var goldY = 60f

    var cam = 0f
    val mons = ArrayList<Mon>(); private val fx = ArrayList<Fx>(); private val coins = ArrayList<Coin>()
    private val nums = ArrayList<Num>(); private val shots = ArrayList<Shot>()
    private val motes = List(16) { floatArrayOf(Random.nextFloat(), Random.nextFloat(), .2f + Random.nextFloat() * .6f, Random.nextFloat() * 6) }
    private var shake = 0f; private var fade = 0f; private var spawnT = .5f; var tod = 0f
    val hero = Actor(); var heroHp = 0.0
    private val comps = arrayOf(Actor().apply { cd = .8f }, Actor().apply { cd = 1.4f })
    private var bannerTxt = ""; private var bannerCol = Color.WHITE; private var bannerT = 9f
    private val timers = ArrayList<Pair<Float, () -> Unit>>()
    private val earn = ArrayDeque<Pair<Float, Double>>()
    var goldShown = 0.0
    private var lastMs = 0L
    private var started = false
    var gpsNow = 0.0

    fun zone() = ZONES[Game.zone % ZONES.size]
    private fun hx() = vw * .3f
    private fun lane() = fieldH * (if (wallpaper) .64f else .6f)

    private fun start() {
        if (started) return; started = true
        heroHp = Game.maxHp(); goldShown = Game.gold
        keepZoneArt()
    }

    private fun keepZoneArt() {
        val z = zone(); Sprites.keepOnly((z.n.map { it.first } + z.e.first + z.b.first).toSet())
    }

    fun banner(t: String, col: Int) { bannerTxt = t; bannerCol = col; bannerT = 0f }
    private fun later(sec: Float, f: () -> Unit) { timers.add(Pair(tod + sec, f)) }
    private fun num(x: Float, y: Float, s: String, col: Int, big: Boolean) { nums.add(Num(x, y, s, col, big)) }
    private fun addFx(n: String, cell: Int, fr: Int, fps: Float, row: Int, x: Float, y: Float, sc: Float, add: Boolean) { fx.add(Fx(n, cell, fr, fps, row, x, y, sc, add)) }

    private fun spawn() {
        val z = zone(); val st = Game.step; val ml = Game.zone * 10 + st
        val kind = if (st == 9) 'b' else if (st == 4) 'e' else 'n'
        val m = when (kind) { 'b' -> z.b; 'e' -> z.e; else -> z.n[Random.nextInt(z.n.size)] }
        val mul = when (kind) { 'b' -> doubleArrayOf(9.0, 1.7, 25.0); 'e' -> doubleArrayOf(4.0, 1.4, 6.0); else -> doubleArrayOf(1.0, 1.0, 1.0) }
        val hp = 22 * 1.16.pow(ml) * mul[0]
        val sc = when (kind) { 'n' -> 2f; 'e' -> 1.8f; else -> 1.7f }
        mons.add(Mon(m.first, m.second, kind, hp, hp, 5 * 1.14.pow(ml) * mul[1], 3 * 1.15.pow(ml) * mul[2], if (kind == 'b') 25.0 else if (kind == 'e') 8.0 else 2.0, cam + vw * 1.1f, sc))
        if (kind == 'b') { banner("보스 등장 · " + m.second, 0xFFFF7A6E.toInt()); shake = .5f }
        else if (kind == 'e') banner("정예 · " + m.second, 0xFFFFD76A.toInt())
    }

    private fun cellOf(m: Mon) = (Sprites["m/" + m.k + "_walk"]?.height ?: 192) / 4f
    private fun range(m: Mon) = 46 + m.sc * cellOf(m) * .42f
    fun target(): Mon? = mons.filter { !it.dead }.minByOrNull { it.wx }

    private fun hitMon(m: Mon, d: Double, col: Int, crit: Boolean) {
        if (m.dead) return
        m.hp -= d; m.ht = .1f
        val sx = m.wx - cam; val y = lane() - 30
        addFx("hit_spark", 48, 5, 25f, col, sx - 10 + Random.nextFloat() * 20, y - Random.nextFloat() * 20, 1.3f, true)
        num(sx, y - 30, Game.fmt(d), if (crit) 0xFFFFD23F.toInt() else Color.WHITE, crit)
        if (m.kind == 'b') shake = max(shake, .12f)
        if (m.hp <= 0) kill(m)
    }

    private fun kill(m: Mon) {
        m.dead = true; m.dt = 0f
        val sx = m.wx - cam; val y = lane()
        val g = m.gold * Game.gmul()
        addFx("coin_burst", 192, 12, 11f, 0, sx, y - 20, .6f, false)
        if (m.kind != 'n') addFx("explosion", 128, 8, 21f, zone().c, sx, y - 40, 1.3f, true)
        val n = when (m.kind) { 'b' -> 14; 'e' -> 9; else -> 5 }
        for (i in 0 until n) coins.add(Coin(sx, y - 30, (Random.nextFloat() - .5f) * 260, -180 - Random.nextFloat() * 200, -i * .03f, g / n, false))
        val gn = if (m.kind == 'n') 1 else 4
        for (i in 0 until gn) coins.add(Coin(sx, y - 20, (Random.nextFloat() - .5f) * 160, -150 - Random.nextFloat() * 120, 0f, m.xp / gn, true))
        if (m.kind == 'b') {
            Game.zone++; Game.step = 0
            banner("보스 처치!", 0xFFFFD76A.toInt())
            later(.9f) { fade = 1f; keepZoneArt(); banner(zone().nm + " 도착", 0xFFBFE6FF.toInt()) }
        } else Game.step++
        Game.save()
    }

    private fun heroDie() {
        hero.st = "dead"; hero.dt = 0f
        banner("후퇴! 강화하고 다시 도전", 0xFFFF7A6E.toInt())
        later(2.4f) { mons.clear(); Game.step = 0; heroHp = Game.maxHp(); hero.st = "walk"; spawnT = 1f }
    }

    fun gainGold(v: Double) { Game.gold += v; earn.addLast(Pair(tod, v)) }
    private fun gainXp(v: Double) {
        Game.xp += v
        while (Game.xp >= Game.xpNeed()) {
            Game.xp -= Game.xpNeed(); Game.hl++
            num(hx(), lane() - 110, "레벨 업!", 0xFF6FD3FF.toInt(), true)
            addFx("explosion", 128, 8, 21f, 3, hx(), lane() - 10, 1f, true); heroHp = Game.maxHp()
        }
    }

    fun promoFx() { banner("승급 변신!", 0xFFFFD76A.toInt()); addFx("explosion", 128, 8, 21f, 4, hx(), lane() - 30, 1.6f, true); shake = .4f; heroHp = Game.maxHp() }

    /** 화면을 톡: 몬스터가 있으면 같이 때리고, 없으면 동전을 줍는다. */
    fun tap(x: Float, y: Float) {
        if (y > fieldH) return
        val tg = target()
        if (tg != null && tg.wx - cam < vw && hero.st != "dead") hitMon(tg, Game.dmg() * .3, HCOL[0], false)
        else coins.add(Coin(x, y, (Random.nextFloat() - .5f) * 120, -200f, 0f, max(1.0, 3 * 1.15.pow(Game.zone * 10 + Game.step) * Game.gmul() * .25), false))
        addFx("hit_spark", 48, 5, 25f, 4, x, y, 1f, true)
    }

    fun tick(nowMs: Long) {
        start()
        val dt = if (lastMs == 0L) .016f else min(.05f, (nowMs - lastMs) / 1000f)
        lastMs = nowMs
        update(dt)
    }

    private fun update(dt: Float) {
        tod += dt
        timers.filter { it.first <= tod }.also { timers.removeAll(it.toSet()) }.forEach { it.second() }
        val ln = lane(); val hx = hx()
        hero.t += dt; hero.cd -= dt; hero.ht -= dt
        val tg = target()
        var walking = false
        if (hero.st == "dead") hero.dt += dt
        else {
            heroHp = min(Game.maxHp(), heroHp + Game.maxHp() * (if (tg != null) .004 else .03) * dt)
            val inR = tg != null && tg.wx - cam - hx < range(tg)
            if (hero.st == "atk") {
                if (!hero.hitDone && hero.t >= 3 / 22f) {
                    hero.hitDone = true
                    if (tg != null && inR) { val cr = Random.nextFloat() < .12f; hitMon(tg, Game.dmg() * (if (cr) 2 else 1) * (.9 + Random.nextDouble() * .2), HCOL[0], cr) }
                }
                if (hero.t >= 8 / 22f) { hero.st = if (inR) "idle" else "walk"; hero.t = 0f }
            } else if (inR) {
                if (hero.cd <= 0) { hero.st = "atk"; hero.t = 0f; hero.hitDone = false; hero.cd = Game.intv().toFloat() }
                else if (hero.st != "idle") { hero.st = "idle"; hero.t = 0f }
            } else { if (hero.st != "walk") { hero.st = "walk"; hero.t = 0f }; walking = true }
        }
        if (walking) cam += 78 * dt
        for (ci in 0..1) {
            if (!Game.comp[ci]) continue
            val c = comps[ci]; c.t += dt; c.cd -= dt
            if (c.st == "atk" && c.t >= 8 / 22f) { c.st = if (walking) "walk" else "idle"; c.t = 0f }
            if (c.st != "atk") { val want = if (walking) "walk" else "idle"; if (c.st != want) { c.st = want; c.t = 0f } }
            if (hero.st != "dead" && tg != null && tg.wx - cam < vw * .98f && c.cd <= 0 && c.st != "atk") {
                c.st = "atk"; c.t = 0f; c.cd = (Game.intv() * 1.7).toFloat()
                val cx = hx - 74; val cy = ln + (if (ci == 1) 34 else -34) - 44
                later(.14f) { if (!tg.dead) shots.add(Shot(cx + 20, cy, tg, HCOL[ci + 1])) }
            }
        }
        val si = shots.iterator()
        while (si.hasNext()) {
            val s = si.next(); val tx = s.m.wx - cam; val ty = ln - 48
            val dx = tx - s.x; val dy = ty - s.y; val d = hypot(dx, dy); val sp = 560 * dt
            s.tr.add(0, floatArrayOf(s.x, s.y)); while (s.tr.size > 6) s.tr.removeAt(s.tr.size - 1)
            if (d < sp || s.m.dead) {
                if (!s.m.dead) { addFx("explosion", 128, 8, 21f, s.col, tx, ty + 30, .75f, true); hitMon(s.m, Game.dmg() * .55, s.col, false) }
                si.remove(); continue
            }
            s.x += dx / d * sp; s.y += dy / d * sp
        }
        spawnT -= dt
        val alive = mons.any { !it.dead }
        if (!alive && spawnT <= 0 && hero.st != "dead") { spawn(); spawnT = .7f }
        if (alive) spawnT = max(spawnT, .7f)
        for (m in mons.toList()) {
            m.t += dt; m.ht -= dt; m.lunge = max(0f, m.lunge - dt)
            if (m.dead) { m.dt += dt; continue }
            val sx = m.wx - cam
            if (sx - hx > range(m) - 4) m.wx -= (if (m.kind == 'b') 30 else 42) * dt
            else if (hero.st != "dead") {
                m.cd -= dt
                if (m.cd <= 0) {
                    m.cd = if (m.kind == 'b') 1.6f else 1.4f; m.lunge = .16f
                    val d = m.atk * (.85 + Random.nextDouble() * .3)
                    heroHp -= d; hero.ht = .15f
                    num(hx, ln - 80, "-" + Game.fmt(d), 0xFFFF6B5E.toInt(), false)
                    if (m.kind == 'b') shake = .25f
                    if (heroHp <= 0) { heroHp = 0.0; heroDie() }
                }
            }
        }
        mons.removeAll { (it.dead && it.dt > .6f) || it.wx - cam < -200 }
        fx.removeAll { it.t += dt; it.t * it.fps >= it.fr }
        nums.removeAll { it.t += dt; it.t >= .9f }
        val ci2 = coins.iterator()
        while (ci2.hasNext()) {
            val c = ci2.next(); c.t += dt
            if (c.t < 0) continue
            if (c.t < .45f) { c.vy += 620 * dt; c.x += c.vx * dt; c.y += c.vy * dt; continue }
            val tx = if (c.gem) hx else goldX; val ty = if (c.gem) ln - 30 else goldY
            val dx = tx - c.x; val dy = ty - c.y; val d = hypot(dx, dy); val sp = (300 + (c.t - .45f) * 1800) * dt
            if (d < sp + 6) { if (c.gem) gainXp(c.v) else gainGold(c.v); ci2.remove(); continue }
            c.x += dx / d * sp; c.y += dy / d * sp
        }
        for (m in motes) { m[0] -= (if (walking) .06f else .01f) * dt * m[2]; m[1] -= .015f * dt * m[2]; if (m[0] < 0) m[0] += 1f; if (m[1] < 0) m[1] += 1f }
        shake = max(0f, shake - dt); fade = max(0f, fade - dt * 1.2f); bannerT += dt
        goldShown += (Game.gold - goldShown) * min(1f, dt * 10); if (abs(Game.gold - goldShown) < 1) goldShown = Game.gold
        while (earn.isNotEmpty() && tod - earn.first().first > 30) earn.removeFirst()
        val span = max(10f, min(30f, tod))
        gpsNow = earn.sumOf { it.second } / span
        if (gpsNow > 0) Game.gps = gpsNow
    }

    // ---------------- 그리기 ----------------
    private val pix = Paint().apply { isFilterBitmap = false; isAntiAlias = false }
    private val smooth = Paint().apply { isFilterBitmap = true }
    private val addP = Paint().apply { isFilterBitmap = true; xfermode = PorterDuffXfermode(PorterDuff.Mode.ADD) }
    private val fill = Paint().apply { isAntiAlias = true }
    private val txt = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER }
    private val stroke = Paint().apply { isAntiAlias = true; textAlign = Paint.Align.CENTER; style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND; color = Color.BLACK }
    private val sR = Rect(); private val dR = RectF()
    private var shadeH = -1f; private var shade: LinearGradient? = null

    private fun hs(i: Int, a: String) = Sprites["h/" + HEROES[i] + (if (Game.promo) "2" else "") + "_" + a]
    private fun frames(b: Bitmap?) = if (b == null) 1 else (b.width / (b.height / 4f)).roundToInt()

    private fun sheet(c: Canvas, b: Bitmap?, f0: Int, row: Int, cx: Float, fy: Float, sc: Float, alpha: Int = 255) {
        if (b == null) return
        val cell = b.height / 4; val n = b.width / cell; val f = min(n - 1, f0)
        sR.set(f * cell, row * cell, (f + 1) * cell, (row + 1) * cell)
        val d = cell * sc; dR.set(cx - d / 2, fy - d, cx + d / 2, fy)
        pix.alpha = alpha; c.drawBitmap(b, sR, dR, pix); pix.alpha = 255
    }
    private fun cellAt(c: Canvas, b: Bitmap?, cell: Int, f: Int, row: Int, x: Float, y: Float, size: Float, p: Paint) {
        if (b == null) return
        sR.set(f * cell, row * cell, (f + 1) * cell, (row + 1) * cell); dR.set(x - size / 2, y - size / 2, x + size / 2, y + size / 2)
        c.drawBitmap(b, sR, dR, p)
    }
    private fun outlined(c: Canvas, s: String, x: Float, y: Float, size: Float, col: Int, align: Paint.Align = Paint.Align.CENTER, sw: Float = 4f) {
        txt.typeface = Sprites.font; stroke.typeface = Sprites.font
        txt.textSize = size; stroke.textSize = size; stroke.strokeWidth = sw; txt.textAlign = align; stroke.textAlign = align
        c.drawText(s, x, y, stroke); txt.color = col; c.drawText(s, x, y, txt)
    }

    /** scale: 실제 픽셀 / 기준 단위 */
    fun render(c: Canvas, scale: Float) {
        val fh = fieldH; val ln = lane(); val hx = hx(); val z = zone()
        c.save(); c.scale(scale, scale)
        if (shake > 0) c.translate((Random.nextFloat() - .5f) * 10 * shake, (Random.nextFloat() - .5f) * 10 * shake)
        c.drawColor(Color.BLACK)
        Sprites["t_" + z.z]?.let { t ->
            val ts = 192f; val ox = -(cam % ts)
            var x = ox - ts
            while (x < vw + ts) { var y = -ts / 2; while (y < vh + ts) { dR.set(x, y, x + ts, y + ts); c.drawBitmap(t, null, dR, smooth); y += ts }; x += ts }
        }
        if (shadeH != fh + ln) {
            shadeH = fh + ln
            shade = LinearGradient(0f, 0f, 0f, fh, intArrayOf(0xC705050C.toInt(), 0x2605050C, 0x0FFFF0C8, 0x8C05050C.toInt()),
                floatArrayOf(0f, max(.01f, (ln - 150) / fh), min(.99f, (ln + 30) / fh), 1f), Shader.TileMode.CLAMP)
        }
        fill.shader = shade; c.drawRect(-20f, -20f, vw + 20, fh + 20, fill); fill.shader = null
        val gs = Sprites["e/glow_spark"]
        for (m in motes) {
            val a = .25f + .25f * sin(tod * 2 + m[3]); addP.alpha = (a * 255).toInt()
            cellAt(c, gs, 32, 0, z.c, m[0] * vw, m[1] * fh, 10 + m[2] * 10, addP)
        }
        addP.alpha = 255
        // 앞뒤 순서대로
        data class E(val y: Float, val f: () -> Unit)
        val ents = ArrayList<E>()
        for (ci in 0..1) if (Game.comp[ci]) { val yy = ln + (if (ci == 1) 34 else -34); ents.add(E(yy) { drawHero(c, ci + 1, comps[ci], hx - 74, yy) }) }
        ents.add(E(ln) { drawHero(c, 0, hero, hx, ln) })
        for (m in mons) ents.add(E(ln + (if (m.kind == 'b') 6 else 0)) { drawMon(c, m) })
        ents.sortBy { it.y }; ents.forEach { it.f() }
        for (s in shots) {
            s.tr.forEachIndexed { i, p -> addP.alpha = ((.5f - i * .08f).coerceAtLeast(0f) * 255).toInt(); cellAt(c, gs, 32, 0, s.col, p[0], p[1], 22f - i * 3, addP) }
            addP.alpha = 255; cellAt(c, gs, 32, 0, s.col, s.x, s.y, 30f, addP)
        }
        for (f in fx) {
            val b = Sprites["e/" + f.n] ?: continue
            val fr = min(f.fr - 1, (f.t * f.fps).toInt())
            cellAt(c, b, f.cell, fr, f.row, f.x, f.y, f.cell * f.sc, if (f.add) addP else pix)
        }
        val cs = Sprites["e/coin_spin"]; val gm = Sprites["e/xp_gem"]
        for (co in coins) {
            if (co.t < 0) continue
            if (co.gem) cellAt(c, gm, 32, 1, 3, co.x, co.y, 18f, pix)
            else cellAt(c, cs, 32, ((tod * 16 + co.x).toInt() % 8 + 8) % 8, 0, co.x, co.y, 20f, pix)
        }
        for (n in nums) {
            val p = n.t / .9f; val sz = (if (n.big) 26f else 19f) * (if (n.t < .08f) 1.3f else 1f)
            val a = if (p > .7f) (1 - p) / .3f else 1f
            txt.alpha = 255; stroke.alpha = (a * 255).toInt()
            val col = (n.col and 0x00FFFFFF) or ((a * 255).toInt() shl 24)
            outlined(c, n.txt, n.x, n.y - p * 34, sz, col)
            stroke.alpha = 255
        }
        drawHud(c)
        mons.firstOrNull { it.kind == 'b' && !it.dead }?.let { b ->
            val bw = vw * .8f; val bx = vw * .1f; val by = if (wallpaper) top + 150 else fh - 30
            fill.color = 0xAA000000.toInt(); c.drawRect(bx - 3, by - 3, bx + bw + 3, by + 13, fill)
            fill.color = 0xFF4A0F12.toInt(); c.drawRect(bx, by, bx + bw, by + 10, fill)
            fill.color = 0xFFFF5A4E.toInt(); c.drawRect(bx, by, bx + bw * max(0.0, b.hp / b.max).toFloat(), by + 10, fill)
            outlined(c, b.nm, bx, by - 6, 14f, Color.WHITE, Paint.Align.LEFT, 3f)
        }
        if (bannerT < 2.2f) {
            val p = bannerT / 2.2f
            val a = if (p < .12f) p / .12f else if (p > .8f) (1 - p) / .2f else 1f
            val s = if (p < .12f) 1.6f - .6f * (p / .12f) else 1f
            val by = fh * .36f
            fill.color = ((a * 200).toInt() shl 24); c.drawRect(0f, by - 26, vw, by + 16, fill)
            c.save(); c.scale(s, s, vw / 2, by - 5)
            outlined(c, bannerTxt, vw / 2, by + 4, 26f, (bannerCol and 0x00FFFFFF) or ((a * 255).toInt() shl 24))
            c.restore()
        }
        if (fade > 0) { fill.color = (min(1f, fade) * 255).toInt() shl 24; c.drawRect(-20f, -20f, vw + 20, vh + 20, fill) }
        c.restore()
    }

    private fun shadow(c: Canvas, x: Float, y: Float, w: Float) { fill.color = 0x59000000; dR.set(x - w, y - 2 - w * .32f, x + w, y - 2 + w * .32f); c.drawOval(dR, fill) }

    private fun drawHero(c: Canvas, i: Int, s: Actor, x: Float, y: Float) {
        val sc = 2f; shadow(c, x, y, 24f)
        if (s.st == "dead") { sheet(c, hs(i, "death"), (s.dt * 4).toInt(), 2, x, y, sc); return }
        if (s.ht > 0) { sheet(c, hs(i, "hit"), 0, 2, x, y, sc); return }
        val a = when (s.st) { "atk" -> "attack"; "walk" -> "walk"; else -> "idle" }
        val fps = when (a) { "attack" -> 22f; "walk" -> 16f; else -> 6f }
        val img = hs(i, a)
        sheet(c, img, if (a == "attack") (s.t * fps).toInt() else (s.t * fps).toInt() % frames(img), 2, x, y, sc)
        if (i == 0) {
            val w = 54f; val hp = max(0.0, heroHp / Game.maxHp()).toFloat()
            fill.color = 0xBB000000.toInt(); c.drawRect(x - w / 2 - 1, y + 4, x + w / 2 + 1, y + 10, fill)
            fill.color = if (hp > .35f) 0xFF5FE07A.toInt() else 0xFFFF5A4E.toInt(); c.drawRect(x - w / 2, y + 5, x - w / 2 + w * hp, y + 9, fill)
            outlined(c, "Lv" + Game.hl + " " + HNAME[0], x, y + 24, 12f, Color.WHITE, Paint.Align.CENTER, 3f)
        }
    }

    private fun drawMon(c: Canvas, m: Mon) {
        val x = m.wx - cam - (if (m.lunge > 0) 16 * sin(m.lunge / .16f * PI.toFloat()) else 0f)
        val y = lane() + (if (m.kind == 'b') 6 else 0)
        val w = Sprites["m/" + m.k + "_walk"] ?: return
        val d = w.height / 4 * m.sc
        if (m.dead) { sheet(c, Sprites["m/" + m.k + "_death"], (m.dt * 10).toInt(), 1, x, y, m.sc); return }
        shadow(c, x, y, d * .3f)
        if (m.kind == 'b') {
            addP.alpha = ((.25f + .1f * sin(tod * 4)) * 255).toInt()
            cellAt(c, Sprites["e/glow_spark"], 32, 0, 0, x, y - d * .55f, d * 1.1f, addP); addP.alpha = 255
        }
        if (m.ht > 0) sheet(c, Sprites["m/" + m.k + "_hit"], 0, 1, x, y, m.sc)
        else sheet(c, w, (m.t * 7).toInt() % frames(w), 1, x, y, m.sc)
        if (m.kind != 'b' && m.hp < m.max) {
            val bw = min(60f, d * .5f)
            fill.color = 0xBB000000.toInt(); c.drawRect(x - bw / 2 - 1, y + 3, x + bw / 2 + 1, y + 9, fill)
            fill.color = if (m.kind == 'e') 0xFFFFB340.toInt() else 0xFFFF5A4E.toInt(); c.drawRect(x - bw / 2, y + 4, x - bw / 2 + bw * (m.hp / m.max).toFloat(), y + 8, fill)
        }
        if (m.kind == 'e') outlined(c, m.nm, x, y - d * .92f, 13f, 0xFFFFD76A.toInt(), Paint.Align.CENTER, 3f)
    }

    private fun drawHud(c: Canvas) {
        val t0 = top
        val z = zone(); val lap = Game.zone / ZONES.size
        outlined(c, (Game.zone + 1).toString() + "구역 · " + z.nm + (if (lap > 0) " " + (lap + 1) + "회차" else ""), 14f, t0 + 26, 15f, 0xFFE8E2FF.toInt(), Paint.Align.LEFT, 3f)
        outlined(c, "Lv " + Game.hl + " · 영웅 레벨", vw - 14, t0 + 24, 14f, 0xFFBFE6FF.toInt(), Paint.Align.RIGHT, 3f)
        fill.color = 0x88000000.toInt(); c.drawRect(vw - 106, t0 + 30, vw - 14, t0 + 35, fill)
        fill.color = 0xFF6FD3FF.toInt(); c.drawRect(vw - 106, t0 + 30, vw - 106 + 92 * min(1.0, Game.xp / Game.xpNeed()).toFloat(), t0 + 35, fill)
        val g = Game.fmt(goldShown)
        txt.typeface = Sprites.font; txt.textSize = 40f
        val tw = txt.measureText(g); val cx = vw / 2 + 19
        outlined(c, g, cx, t0 + 82, 40f, 0xFFFFCF4A.toInt(), Paint.Align.CENTER, 5f)
        goldX = cx - tw / 2 - 22; goldY = t0 + 68
        cellAt(c, Sprites["e/coin_spin"], 32, ((tod * 16).toInt()) % 8, 0, goldX, goldY, 30f, pix)
        outlined(c, "초당 " + Game.fmt(gpsNow) + " 골드", vw / 2, t0 + 104, 13f, 0xFFA8A3B8.toInt(), Paint.Align.CENTER, 3f)
        var x = vw / 2 - 128f; val py = t0 + 118
        for (i in 0 until 10) {
            val w = when (i) { 9 -> 30f; 4 -> 26f; else -> 20f }
            fill.color = when {
                i < Game.step -> 0xFFFFD76A.toInt()
                i == Game.step -> if (i == 9) 0xFFFF5A4E.toInt() else Color.WHITE
                i == 9 -> 0x55FF5A4E
                else -> 0x30FFFFFF
            }
            dR.set(x, py, x + w, py + 7); c.drawRoundRect(dR, 4f, 4f, fill); x += w + 5
        }
    }
}
