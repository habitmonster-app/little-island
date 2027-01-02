package com.dicemarch.game

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import android.os.SystemClock
import kotlin.random.Random

/** 타격 효과음 "탁탁" (2027-01-01 사용자 요청). 앱을 보고 있을 때만 나요 (배경화면에선 조용).
 *  잔잔한 게임이라 작게, 너무 자주 겹치지 않게 (0.07초에 한 번까지). 설정 > 효과음 으로 끌 수 있어요 */
object Sfx {
    private const val VOL = .14f   // 사용자: 잠깐 하는 게임이라 소리가 거슬리게 크면 안 돼요
    private var pool: SoundPool? = null
    private var coinId = 0
    private val ids = IntArray(3); private val el = IntArray(5); private var stg = 0; private var lv = 0; private var tp = 0; private var lastTap = 0L
    @Volatile var on = false
    private var last = 0L
    fun init(ctx: Context) {
        if (pool != null) return
        val p = SoundPool.Builder().setMaxStreams(4).setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()).build()
        ids[0] = p.load(ctx, R.raw.sfx_hit1, 1); ids[1] = p.load(ctx, R.raw.sfx_hit2, 1); ids[2] = p.load(ctx, R.raw.sfx_crit, 1)
        el[0] = p.load(ctx, R.raw.sfx_el0, 1); el[1] = p.load(ctx, R.raw.sfx_el1, 1); el[2] = p.load(ctx, R.raw.sfx_el2, 1); el[3] = p.load(ctx, R.raw.sfx_el3, 1); el[4] = p.load(ctx, R.raw.sfx_el4, 1)
        coinId = p.load(ctx, R.raw.sfx_coin, 1)
        stg = p.load(ctx, R.raw.sfx_stagger, 1); lv = p.load(ctx, R.raw.sfx_lvup, 1); tp = p.load(ctx, R.raw.sfx_tap, 1)
        pool = p
    }
    fun hit(crit: Boolean) {
        if (!on || !Game.optSfx) return
        val now = SystemClock.uptimeMillis(); if (now - last < (if (crit) 40 else 70)) return; last = now
        val v = VOL * (if (crit) 1.15f else .8f + Random.nextFloat() * .25f)
        pool?.play(ids[if (crit) 2 else Random.nextInt(2)], v, v, 1, 0, .92f + Random.nextFloat() * .16f)
    }
    private var lastEl = 0L
    /** 보스·정예가 기술에 "맞는 순간" 속성 소리 (불·독·보라·얼음·번개). 탁 소리보다 살짝만 커요 */
    fun impact(ess: Int) {
        if (!on || !Game.optSfx) return
        val now = SystemClock.uptimeMillis(); if (now - lastEl < 110) return; lastEl = now; last = now
        val v = VOL * 1.05f
        pool?.play(el[ess.coerceIn(0, 4)], v, v, 1, 0, .95f + Random.nextFloat() * .1f)
    }
    /** 보스·정예가 휘청일 때 낮고 둥근 "쿵" */
    fun stagger() {
        if (!on || !Game.optSfx) return
        val v = VOL * 1.2f; pool?.play(stg, v, v, 2, 0, 1f)
    }
    /** 짐 내리기: 작은 "짤랑" (배경화면에선 소리가 안 나요: on 은 앱이 켜져 있을 때만) */
    fun coin() {
        if (!on || !Game.optSfx) return
        val v = VOL * .9f; pool?.play(coinId, v, v, 2, 0, 1f)
    }
    /** 고비 보상: 작은 종소리 세 개 (탁 소리와 비슷한 크기, 거슬리지 않게) */
    fun lvup() {
        if (!on || !Game.optSfx) return
        val v = VOL * .9f; pool?.play(lv, v, v, 2, 0, 1f)
    }
    /** 강화 버튼 누를 때 아주 작은 "탁" (꾹 누르는 동안 너무 자주 겹치지 않게 0.06초에 한 번까지) */
    fun tap() {
        if (!Game.optSfx) return
        val now = SystemClock.uptimeMillis(); if (now - lastTap < 60) return; lastTap = now
        val v = VOL * .55f; pool?.play(tp, v, v, 1, 0, .96f + Random.nextFloat() * .08f)
    }
}
