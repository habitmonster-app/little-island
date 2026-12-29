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
            // 시스템 미리보기 화면에선 터치를 안 받아요: 삼성 미리보기에서 누른 게 설정창까지 가려 버리지 않게
            setTouchEventsEnabled(!isPreview)
        }

        override fun onVisibilityChanged(v: Boolean) {
            visible = v
            if (v) {
                val (g, away) = Game.offlineGold()
                if (g > 0) { World.gainGold(g, false); Game.last = System.currentTimeMillis(); World.banner((away / 60).toString() + "분 동안 +" + Game.fmt(g) + " 골드", 0xFFFFCF4A.toInt()) }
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
                    val dw = resources.displayMetrics.widthPixels; val sw = if (dw > 0 && w > dw * 1.15f) dw else w; val s = minOf(sw, h) / 390f
                    if (SystemClock.uptimeMillis() - downT < 250 && Math.abs(e.x - downX) < 20 * s && Math.abs(e.y - downY) < 20 * s) World.tap((e.x - (w - sw) / 2f) / s, e.y / s)
                }
            }
        }

        private fun drawFrame() {
            handler.removeCallbacks(frame)
            val holder = surfaceHolder
            // 런처가 배경화면을 화면보다 넓게(페이지 넘김용) 주면, 화면 폭 기준으로 크기를 잡고 가운데에 그려요
            val dw = resources.displayMetrics.widthPixels
            val sw = if (dw > 0 && w > dw * 1.15f) dw else w
            val ox = (w - sw) / 2f
            // 가로 모드: 짧은 쪽(높이) 기준으로 크기를 잡아서 세로일 때와 같은 먼 거리로 보이게 해요
            val s = minOf(sw, h) / 390f
            World.vw = sw / s; World.vh = h / s; World.fieldH = h / s; World.top = 34f; World.wallpaper = true
            World.Z = World.pickZ(.36f, s)  // 2026-12-27 사용자가 고른 크기: 1080 화면에서 도트 2px, 영웅 키 약 72px
            World.tick(SystemClock.uptimeMillis())
            val c = try { holder.lockHardwareCanvas() } catch (e: Exception) { null } ?: try { holder.lockCanvas() } catch (e: Exception) { null }
            if (c != null) {
                try { if (ox > 0) { c.drawColor(android.graphics.Color.BLACK); c.translate(ox, 0f) }; World.render(c, s) } finally { try { holder.unlockCanvasAndPost(c) } catch (e: Exception) { } }
            }
            if (visible) handler.postDelayed(frame, 33)
        }
    }
}
