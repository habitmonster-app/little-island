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
 * 폰 알림 (사용자가 켠 경우에만, 처음엔 꺼짐).
 * - 다음 날 낮 12:30, 3일째 저녁 7:00, 7일째 낮 12:30 에 한 번씩 (그날 이미 들어왔으면 안 보내요)
 * - 자리 비움 골드가 12시간으로 가득 차면 한 번
 * - 밤 10시 ~ 아침 9시에는 절대 안 보내고, 하루에 많아야 1번
 */
object Notif {
    private const val CH = "march"
    private const val QUIET_FROM = 22; private const val QUIET_TO = 9
    private val DAYS = intArrayOf(1, 2, 6)                 // 설치한 날 기준 다음 날, 3일째, 7일째
    private val HOUR = intArrayOf(12, 19, 12); private val MIN = intArrayOf(30, 0, 30)
    private val TITLE = arrayOf("출석 2일째 보상이 기다려요", "원정 3일째! 새 과제가 열렸어요", "원정 7일째! 큰 상이 준비됐어요")
    private val TEXT = arrayOf("결정과 무료 황금 주사위를 받아 가세요", "7일 원정 일지에서 확인해 보세요", "7일 원정 일지 큰 상 + 출석 7일째 보상")

    private fun p(c: Context) = c.applicationContext.getSharedPreferences("notif", 0)
    fun today() = Daily.today()
    fun isOn(c: Context) = p(c).getBoolean("on", false)
    /** 앱을 켤 때: 설치한 날과 오늘 들어온 것을 적어 둬요 */
    fun opened(c: Context) {
        val e = p(c).edit(); if (!p(c).contains("inst")) e.putLong("inst", today()); e.putLong("open", today()).apply()
    }
    /** 앱을 나갈 때: 자리 비움 시작 시각을 적고 다음 알림을 예약해요 */
    fun paused(c: Context, gps: Double) {
        p(c).edit().putLong("away", System.currentTimeMillis()).putBoolean("gps", gps > 0).apply()
        schedule(c)
    }
    fun canPost(c: Context) = Build.VERSION.SDK_INT < 33 || c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
    fun enable(a: Activity, on: Boolean) {
        p(a).edit().putBoolean("on", on).apply()
        if (on && !canPost(a) && Build.VERSION.SDK_INT >= 33) a.requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 71)
        schedule(a)
    }

    private fun at(day: Long, h: Int, m: Int): Long {
        val cal = Calendar.getInstance(); cal.timeInMillis = day * 86_400_000L - java.util.TimeZone.getDefault().getOffset(day * 86_400_000L)
        cal.set(Calendar.HOUR_OF_DAY, h); cal.set(Calendar.MINUTE, m); cal.set(Calendar.SECOND, 0); cal.set(Calendar.MILLISECOND, 0)
        return cal.timeInMillis
    }
    private fun quiet(t: Long): Boolean { val h = Calendar.getInstance().apply { timeInMillis = t }.get(Calendar.HOUR_OF_DAY); return h >= QUIET_FROM || h < QUIET_TO }
    /** 밤이면 다음 아침 9:30 으로 미뤄요 */
    private fun wake(t: Long): Long {
        if (!quiet(t)) return t
        val cal = Calendar.getInstance().apply { timeInMillis = t }
        if (cal.get(Calendar.HOUR_OF_DAY) >= QUIET_FROM) cal.add(Calendar.DAY_OF_YEAR, 1)
        cal.set(Calendar.HOUR_OF_DAY, QUIET_TO); cal.set(Calendar.MINUTE, 30); cal.set(Calendar.SECOND, 0)
        return cal.timeInMillis
    }
    /** 아직 안 보낸 알림들: (시각, 종류) 종류 0..2 = 날짜 알림, 9 = 자리 비움 가득 */
    private fun plan(c: Context): List<Pair<Long, Int>> {
        val s = p(c); val inst = s.getLong("inst", today()); val sent = s.getInt("sent", 0)
        val out = ArrayList<Pair<Long, Int>>()
        for (k in DAYS.indices) if (sent and (1 shl k) == 0) out.add(at(inst + DAYS[k], HOUR[k], MIN[k]) to k)
        val away = s.getLong("away", 0)
        if (away > 0 && s.getBoolean("gps", false) && s.getLong("idleFor", 0) != away) out.add(wake(away + Game.OFF_HOURS * 3_600_000L) to 9)
        return out
    }
    fun schedule(c: Context) {
        val am = c.getSystemService(AlarmManager::class.java) ?: return
        val pi = PendingIntent.getBroadcast(c, 0, Intent(c, NotifReceiver::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        am.cancel(pi)
        if (!isOn(c)) return
        val now = System.currentTimeMillis()
        val next = plan(c).map { it.first }.filter { it > now }.minOrNull() ?: return
        am.set(AlarmManager.RTC_WAKEUP, next, pi)   // 정확한 시각이 아니어도 돼요 (몇 분 늦을 수 있어요)
    }
    /** 예약한 시각이 되면: 보낼 것 하나만 보내고 나머지 지난 것은 건너뛰어요 */
    fun fire(c: Context) {
        val s = p(c); val now = System.currentTimeMillis()
        if (!isOn(c)) return
        if (quiet(now)) { schedule(c); return }
        val due = plan(c).filter { it.first <= now + 60_000 }.sortedBy { it.first }
        var sent = s.getInt("sent", 0); val e = s.edit()
        var posted = s.getLong("last", -1) == today()       // 오늘 이미 하나 보냈으면 더는 안 보내요
        for ((_, k) in due) {
            if (k == 9) { e.putLong("idleFor", s.getLong("away", 0)); if (!posted) { post(c, "자리 비움 골드가 가득 찼어요!", "12시간 동안 영웅들이 모은 골드를 받아 가세요"); posted = true; e.putLong("last", today()) } }
            else { sent = sent or (1 shl k); val openedToday = s.getLong("open", -1) >= today()
                if (!posted && !openedToday) { post(c, TITLE[k], TEXT[k]); posted = true; e.putLong("last", today()) } }
        }
        e.putInt("sent", sent).apply()
        schedule(c)
    }
    /** 시험용: k 번째 알림을 바로 보여 줘요 (9 = 자리 비움) */
    fun test(c: Context, k: Int) { if (k == 9) post(c, "자리 비움 골드가 가득 찼어요!", "12시간 동안 영웅들이 모은 골드를 받아 가세요") else post(c, TITLE[k], TEXT[k]) }
    private fun post(c: Context, title: String, text: String) {
        if (!canPost(c)) return
        val nm = c.getSystemService(NotificationManager::class.java) ?: return
        nm.createNotificationChannel(NotificationChannel(CH, "원정 소식", NotificationManager.IMPORTANCE_DEFAULT).apply { description = "출석·원정 일지·자리 비움 골드 알림" })
        val open = PendingIntent.getActivity(c, 1, Intent(c, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP), PendingIntent.FLAG_IMMUTABLE)
        val n = android.app.Notification.Builder(c, CH).setSmallIcon(R.drawable.ic_stat_dice).setContentTitle(title).setContentText(text)
            .setContentIntent(open).setAutoCancel(true).build()
        nm.notify(7, n)
    }
}

class NotifReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        if (i.action == Intent.ACTION_BOOT_COMPLETED) Notif.schedule(c) else Notif.fire(c)
    }
}
