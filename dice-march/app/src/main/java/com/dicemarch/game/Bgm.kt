package com.dicemarch.game

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.os.Handler
import android.os.Looper
import java.nio.ByteOrder

/**
 * 배경음악: 앱 안에서만 (배경화면에선 안 틀어요).
 * 두 곡을 처음에 한 번 풀어 메모리에 두고 AudioTrack 으로 직접 이어 붙여 틀어요.
 * MediaPlayer 반복처럼 곡 끝에서 틈이 생기지 않고, 보스 곡으로 넘어갈 때도 직접 섞어요.
 */
object Bgm {
    private const val VOL = .25f   // 피아노 곡 (원래 소리가 작아서 .2보다 조금 올림), 잔잔하게 깔리게 (사용자: 소리를 너무 크게 하지 말고)
    private const val SR = 32000
    // make_bgm.py 가 만든 정확한 길이 (반복 이음새가 딱 맞게 자름)
    private const val FIELD_N = 6826667
    private const val BOSS_N = 1706667
    private const val BAR_N = 106667   // 72박자 한 마디 (두 곡 같은 빠르기라 마디를 맞춰 넘어가요)

    @Volatile private var field: ShortArray? = null
    @Volatile private var boss: ShortArray? = null
    @Volatile private var run = false
    @Volatile private var wantBoss = false
    private var th: Thread? = null
    private var fpos = 0; private var bpos = 0   // 멈췄다 다시 켜면 이어서
    private val h = Handler(Looper.getMainLooper())
    private val watch = object : Runnable { override fun run() {
        wantBoss = try { World.mons.any { (it.kind == 'b' || it.bounty) && !it.dead } } catch (e: Exception) { wantBoss }
        h.postDelayed(this, 200)
    } }

    private fun decode(ctx: Context, res: Int, n: Int): ShortArray? = try {
        val afd = ctx.resources.openRawResourceFd(res)
        val ex = MediaExtractor(); ex.setDataSource(afd.fileDescriptor, afd.startOffset, afd.length)
        val fmt = ex.getTrackFormat(0); ex.selectTrack(0)
        val ch = fmt.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
        val dec = MediaCodec.createDecoderByType(fmt.getString(MediaFormat.KEY_MIME)!!)
        dec.configure(fmt, null, null, 0); dec.start()
        val out = ShortArray(n); var w = 0
        val info = MediaCodec.BufferInfo(); var inDone = false; var outDone = false
        while (!outDone && w < n) {
            if (!inDone) {
                val ii = dec.dequeueInputBuffer(10_000)
                if (ii >= 0) {
                    val sz = ex.readSampleData(dec.getInputBuffer(ii)!!, 0)
                    if (sz < 0) { dec.queueInputBuffer(ii, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM); inDone = true }
                    else { dec.queueInputBuffer(ii, 0, sz, ex.sampleTime, 0); ex.advance() }
                }
            }
            val oi = dec.dequeueOutputBuffer(info, 10_000)
            if (oi >= 0) {
                val sb = dec.getOutputBuffer(oi)!!.order(ByteOrder.nativeOrder()).asShortBuffer()
                val frames = sb.remaining() / ch
                for (k in 0 until frames) { if (w >= n) break; out[w++] = sb.get(k * ch) }
                dec.releaseOutputBuffer(oi, false)
                if (info.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0) outDone = true
            }
        }
        dec.stop(); dec.release(); ex.release(); afd.close()
        if (w < n) out.copyOf(w) else out
    } catch (e: Exception) { null }

    /** onResume 때 부르기 (설정에서 꺼져 있으면 아무것도 안 해요) */
    fun start(ctx: Context) {
        if (!Game.optBgm || run) return
        run = true
        val app = ctx.applicationContext
        h.removeCallbacks(watch); h.post(watch)
        th = Thread {
            if (field == null) field = decode(app, R.raw.bgm_field, FIELD_N)
            if (boss == null) boss = decode(app, R.raw.bgm_boss, BOSS_N)
            val f = field ?: return@Thread
            val b = boss
            val min = AudioTrack.getMinBufferSize(SR, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
            val tr = try {
                AudioTrack.Builder()
                    .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
                    .setAudioFormat(AudioFormat.Builder().setSampleRate(SR).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build())
                    .setBufferSizeInBytes(maxOf(min * 2, 8192)).setTransferMode(AudioTrack.MODE_STREAM).build()
            } catch (e: Exception) { return@Thread }
            val C = 1024; val buf = ShortArray(C)
            var mix = if (wantBoss && b != null) 1f else 0f
            var master = 0f
            val stepMix = C / (3f * SR); val stepIn = C / (1.0f * SR)
            tr.play()
            while (run) {
                val target = if (wantBoss && b != null) 1f else 0f
                if (mix == 0f && target > 0f) bpos = fpos % BAR_N   // 보스 곡은 처음부터, 들판 곡과 박자 맞춰
                val m0 = mix; mix = if (target > mix) minOf(target, mix + stepMix) else maxOf(target, mix - stepMix)
                val g0 = master; master = minOf(1f, master + stepIn)
                for (i in 0 until C) {
                    val t = i.toFloat() / C
                    val mm = m0 + (mix - m0) * t; val gg = (g0 + (master - g0) * t) * VOL
                    var v = f[fpos] * (1 - mm)
                    if (b != null && mm > 0f) v += b[bpos] * mm
                    buf[i] = (v * gg).toInt().coerceIn(-32768, 32767).toShort()
                    fpos++; if (fpos >= f.size) fpos = 0   // 들판 곡은 소리 없이도 계속 흘러가서 돌아올 때도 박자가 맞아요
                    if (b != null && mm > 0f) { bpos++; if (bpos >= b.size) bpos = 0 }
                }
                if (tr.write(buf, 0, C) < 0) break
            }
            try { tr.pause(); tr.flush(); tr.stop() } catch (e: Exception) {}
            tr.release()
        }.apply { name = "bgm"; isDaemon = true; start() }
    }

    /** onPause 때 부르기 */
    fun stop() {
        run = false; h.removeCallbacks(watch)
        th?.let { try { it.join(300) } catch (e: Exception) {} }; th = null
    }

    /** 설정에서 켜고 끌 때 */
    fun set(ctx: Context, v: Boolean) { Game.optBgm = v; if (v) start(ctx) else stop() }
}
