package com.dicemarch.game

import android.content.Context
import android.media.AudioAttributes
import android.media.MediaPlayer
import android.os.Handler
import android.os.Looper

/** 배경음악: 앱 안에서만 (배경화면에선 안 틀어요). 들판 곡이 돌다가 보스가 나오면 보스 곡으로 천천히 바뀌어요. */
object Bgm {
    private const val VOL = .55f
    private var field: MediaPlayer? = null
    private var boss: MediaPlayer? = null
    private var mix = 0f      // 0 = 들판, 1 = 보스
    private var master = 0f   // 켤 때 천천히 커지게
    private var on = false
    private val h = Handler(Looper.getMainLooper())
    private val step = object : Runnable { override fun run() {
        val want = if (bossNow()) 1f else 0f
        mix += (want - mix).coerceIn(-.06f, .06f)            // 약 1.6초 동안 바뀜
        master = (master + .05f).coerceAtMost(1f)
        apply(); h.postDelayed(this, 100)
    } }

    private fun bossNow() = try { World.mons.any { (it.kind == 'b' || it.bounty) && !it.dead } } catch (e: Exception) { mix > .5f }

    private fun make(ctx: Context, res: Int) = try {
        MediaPlayer.create(ctx.applicationContext, res)?.apply {
            setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
            isLooping = true; setVolume(0f, 0f)
        }
    } catch (e: Exception) { null }

    private fun apply() {
        val f = VOL * master * (1 - mix); val b = VOL * master * mix
        field?.let { p -> try { p.setVolume(f, f); if (f > .001f && !p.isPlaying) p.start() else if (f <= .001f && p.isPlaying) p.pause() } catch (e: Exception) {} }
        boss?.let { p -> try { p.setVolume(b, b); if (b > .001f && !p.isPlaying) { p.seekTo(0); p.start() } else if (b <= .001f && p.isPlaying) p.pause() } catch (e: Exception) {} }
    }

    /** onResume 때 부르기 (설정에서 꺼져 있으면 아무것도 안 해요) */
    fun start(ctx: Context) {
        if (!Game.optBgm || on) return
        on = true; master = 0f
        if (field == null) field = make(ctx, R.raw.bgm_field)
        if (boss == null) boss = make(ctx, R.raw.bgm_boss)
        mix = if (bossNow()) 1f else 0f
        h.removeCallbacks(step); h.post(step)
    }

    /** onPause 때 부르기 */
    fun stop() {
        on = false; h.removeCallbacks(step)
        try { field?.pause() } catch (e: Exception) {}
        try { boss?.pause() } catch (e: Exception) {}
    }

    fun release() { stop(); field?.release(); boss?.release(); field = null; boss = null }

    /** 설정에서 켜고 끌 때 */
    fun set(ctx: Context, v: Boolean) { Game.optBgm = v; if (v) start(ctx) else release() }
}
