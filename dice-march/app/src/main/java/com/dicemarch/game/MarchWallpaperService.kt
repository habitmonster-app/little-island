package com.dicemarch.game

import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.service.wallpaper.WallpaperService
import android.view.MotionEvent
import android.view.SurfaceHolder

/** 홈 화면 배경화면. 보일 때만 30프레임으로 그리고, 가려지면 멈춰서 배터리를 아낀다. */
class MarchWallpaperService : WallpaperService() {
    override fun onCreateEngine(): Engine = MarchEngine()

    inner class MarchEngine : Engine() {
        private val handler = Handler(Looper.getMainLooper())
        private var visible = false
        private var w = 1; private var h = 1
        private val frame = Runnable { drawFrame() }
        private var downX = 0f; private var downY = 0f; private var downT = 0L

        override fun onCreate(holder: SurfaceHolder) {
            super.onCreate(holder)
            Game.init(this@MarchWallpaperService)
            setTouchEventsEnabled(true)
        }

        override fun onVisibilityChanged(v: Boolean) {
            visible = v
            if (v) {
                val (g, away) = Game.offlineGold()
                if (g > 0) { World.gainGold(g); World.banner((away / 60).toString() + "분 동안 +" + Game.fmt(g) + " 골드", 0xFFFFCF4A.toInt()) }
                drawFrame()
            } else { handler.removeCallbacks(frame); Game.save() }
        }

        override fun onSurfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {
            super.onSurfaceChanged(holder, format, width, height); w = width; h = height; drawFrame()
        }

        override fun onSurfaceDestroyed(holder: SurfaceHolder) { super.onSurfaceDestroyed(holder); visible = false; handler.removeCallbacks(frame) }
        override fun onDestroy() { super.onDestroy(); handler.removeCallbacks(frame) }

        override fun onTouchEvent(e: MotionEvent) {
            // 짧게 톡 친 것만 공격으로 (화면 넘기기와 구분)
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { downX = e.x; downY = e.y; downT = SystemClock.uptimeMillis() }
                MotionEvent.ACTION_UP -> {
                    val s = w / 390f
                    if (SystemClock.uptimeMillis() - downT < 250 && Math.abs(e.x - downX) < 20 * s && Math.abs(e.y - downY) < 20 * s) World.tap(e.x / s, e.y / s)
                }
            }
        }

        private fun drawFrame() {
            handler.removeCallbacks(frame)
            val holder = surfaceHolder
            val s = w / 390f
            World.vw = 390f; World.vh = h / s; World.fieldH = h / s; World.top = 34f; World.wallpaper = true
            World.Z = kotlin.math.max(2, Math.round(.4f * 2 * s)) / (2 * s)  // 도트 1칸 = 화면 정수 픽셀
            World.tick(SystemClock.uptimeMillis())
            val c = try { holder.lockHardwareCanvas() } catch (e: Exception) { null } ?: try { holder.lockCanvas() } catch (e: Exception) { null }
            if (c != null) {
                try { World.render(c, s) } finally { try { holder.unlockCanvasAndPost(c) } catch (e: Exception) { } }
            }
            if (visible) handler.postDelayed(frame, 33)
        }
    }
}
