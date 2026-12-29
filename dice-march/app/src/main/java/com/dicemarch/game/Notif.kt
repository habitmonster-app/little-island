package com.dicemarch.game

import android.Manifest
import android.app.Activity
import android.app.AlarmManager
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import java.util.Calendar

/**
 * 폰 알림 "골드가 꽉 찼어요" (2026-12-28). 켠 사람에게만 (처음엔 꺼짐, 설정·다녀오셨어요 창에서 켜요).
 * 앱을 연 뒤 8시간이 차면 한 번. 밤 10시 ~ 아침 9시에는 안 보내고 아침 9:30 으로 미뤄요.
 * (유지율 작업 브랜치 xsdwzp 의 Notif.kt 에서 가득 알림만 가져왔어요)
 */
object Notif {
    private const val CH = "march"
    private const val QUIET_FROM = 22; private const val QUIET_TO = 9
    private fun p(c: Context) = c.applicationContext.getSharedPreferences("notif", 0)
    fun isOn(c: Context) = p(c).getBoolean("on", false)
    fun asked(c: Context) = p(c).getBoolean("asked", false)
    fun setAsked(c: Context) = p(c).edit().putBoolean("asked", true).apply()
    fun canPost(c: Context) = Build.VERSION.SDK_INT < 33 || c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
    fun enable(a: Activity, on: Boolean) {
        p(a).edit().putBoolean("on", on).putBoolean("asked", true).apply()
        if (on && !canPost(a) && Build.VERSION.SDK_INT >= 33) a.requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 71)
        schedule(a)
    }
    private fun quiet(t: Long): Boolean { val h = Calendar.getInstance().apply { timeInMillis = t }.get(Calendar.HOUR_OF_DAY); return h >= QUIET_FROM || h < QUIET_TO }
    private fun wake(t: Long): Long {
        if (!quiet(t)) return t
        val cal = Calendar.getInstance().apply { timeInMillis = t }
        if (cal.get(Calendar.HOUR_OF_DAY) >= QUIET_FROM) cal.add(Calendar.DAY_OF_YEAR, 1)
        cal.set(Calendar.HOUR_OF_DAY, QUIET_TO); cal.set(Calendar.MINUTE, 30); cal.set(Calendar.SECOND, 0)
        return cal.timeInMillis
    }
    /** 앱을 나갈 때: 8시간 뒤(밤이면 아침) 한 번 */
    fun schedule(c: Context) {
        val am = c.getSystemService(AlarmManager::class.java) ?: return
        val pi = PendingIntent.getBroadcast(c, 0, Intent(c, NotifReceiver::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        am.cancel(pi)
        if (!isOn(c) || Game.gps <= 0) return
        val at = wake(Game.idleEnd())
        p(c).edit().putLong("for", Game.idleEnd()).apply()
        if (at > System.currentTimeMillis()) am.set(AlarmManager.RTC_WAKEUP, at, pi)   // 몇 분 늦어도 괜찮아요
    }
    fun fire(c: Context) {
        if (!isOn(c)) return
        val now = System.currentTimeMillis()
        if (quiet(now)) { schedule(c); return }
        val s = p(c); val forEnd = s.getLong("for", 0)
        if (forEnd <= 0 || s.getLong("sent", 0) == forEnd) return   // 이번 8시간에는 이미 보냈어요
        // 그 사이 앱을 열었으면 (8시간이 새로 시작) 안 보내요
        Game.init(c); if (Game.idleEnd() != forEnd || !Game.idleFull(now)) { schedule(c); return }
        s.edit().putLong("sent", forEnd).apply()
        post(c, "골드가 꽉 찼어요!", "8시간 동안 영웅들이 모은 골드를 받아 가세요")
    }
    fun test(c: Context) = post(c, "골드가 꽉 찼어요!", "8시간 동안 영웅들이 모은 골드를 받아 가세요")
    private fun post(c: Context, title: String, text: String) {
        if (!canPost(c)) return
        val nm = c.getSystemService(NotificationManager::class.java) ?: return
        nm.createNotificationChannel(NotificationChannel(CH, "원정 소식", NotificationManager.IMPORTANCE_DEFAULT).apply { description = "골드가 꽉 찼을 때 알림" })
        val open = PendingIntent.getActivity(c, 1, Intent(c, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP), PendingIntent.FLAG_IMMUTABLE)
        val n = android.app.Notification.Builder(c, CH).setSmallIcon(R.drawable.ic_stat_dice).setContentTitle(title).setContentText(text)
            .setContentIntent(open).setAutoCancel(true).build()
        nm.notify(7, n)
    }
}

class NotifReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        if (i.action == Intent.ACTION_BOOT_COMPLETED) { Game.init(c); Notif.schedule(c) } else Notif.fire(c)
    }
}
