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
 * 폰 알림. 켠 사람에게만 보내요 (처음엔 꺼짐, 설정·다녀오셨어요 창·내일 또 와요 카드에서 켜요).
 * - "골드가 꽉 찼어요": 앱을 연 뒤 8시간이 차면 한 번 (2026-12-28)
 * - 설치한 다음 날 낮 12:30, 3일째 저녁 7:00, 7일째 낮 12:30 에 한 번씩 (그날 이미 들어왔으면 안 보내요, 유지율 작업)
 * - 밤 10시 ~ 아침 9시에는 안 보내고 아침 9:30 으로 미뤄요. 날짜 알림은 하루에 많아야 1번.
 */
object Notif {
    private const val CH = "march"
    private const val QUIET_FROM = 22; private const val QUIET_TO = 9
    private val DAYS = intArrayOf(1, 2, 6)                 // 설치한 날 기준 다음 날, 3일째, 7일째
    private val HOUR = intArrayOf(12, 19, 12); private val MIN = intArrayOf(30, 0, 30)
    private val TITLE = arrayOf("출석 2일째 보상이 기다려요", "원정 3일째! 새 과제가 열렸어요", "원정 7일째! 큰 상이 준비됐어요")
    private val TEXT = arrayOf("결정과 무료 황금 주사위를 받아 가세요", "7일 원정 일지에서 확인해 보세요", "7일 원정 일지 큰 상 + 출석 7일째 보상")
    private const val FULL_T = "골드가 꽉 찼어요!"; private const val FULL_X = "8시간 동안 영웅들이 모은 골드를 받아 가세요"

    private fun p(c: Context) = c.applicationContext.getSharedPreferences("notif", 0)
    fun today() = Daily.today()
    fun isOn(c: Context) = p(c).getBoolean("on", false)
    fun asked(c: Context) = p(c).getBoolean("asked", false)
    fun setAsked(c: Context) = p(c).edit().putBoolean("asked", true).apply()
    /** 앱을 켤 때: 설치한 날과 오늘 들어온 것을 적어 둬요 */
    fun opened(c: Context) {
        val s = p(c); val e = s.edit(); if (!s.contains("inst")) e.putLong("inst", today()); e.putLong("open", today()).apply()
    }
    fun canPost(c: Context) = Build.VERSION.SDK_INT < 33 || c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
    fun enable(a: Activity, on: Boolean) {
        p(a).edit().putBoolean("on", on).putBoolean("asked", true).apply()
        if (on && !canPost(a) && Build.VERSION.SDK_INT >= 33) a.requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 71)
        schedule(a)
    }
    private fun at(day: Long, h: Int, m: Int): Long {
        val cal = Calendar.getInstance(); cal.timeInMillis = day * 86_400_000L - java.util.TimeZone.getDefault().getOffset(day * 86_400_000L)
        cal.set(Calendar.HOUR_OF_DAY, h); cal.set(Calendar.MINUTE, m); cal.set(Calendar.SECOND, 0); cal.set(Calendar.MILLISECOND, 0)
        return cal.timeInMillis
    }
    private fun quiet(t: Long): Boolean { val h = Calendar.getInstance().apply { timeInMillis = t }.get(Calendar.HOUR_OF_DAY); return h >= QUIET_FROM || h < QUIET_TO }
    private fun wake(t: Long): Long {
        if (!quiet(t)) return t
        val cal = Calendar.getInstance().apply { timeInMillis = t }
        if (cal.get(Calendar.HOUR_OF_DAY) >= QUIET_FROM) cal.add(Calendar.DAY_OF_YEAR, 1)
        cal.set(Calendar.HOUR_OF_DAY, QUIET_TO); cal.set(Calendar.MINUTE, 30); cal.set(Calendar.SECOND, 0)
        return cal.timeInMillis
    }
    /** 아직 안 보낸 날짜 알림들: (시각, 번호 0..2) */
    private fun dayPlan(c: Context): List<Pair<Long, Int>> {
        val s = p(c); val inst = s.getLong("inst", today()); val sent = s.getInt("dsent", 0)
        return DAYS.indices.filter { sent and (1 shl it) == 0 }.map { at(inst + DAYS[it], HOUR[it], MIN[it]) to it }
    }
    /** 앱을 나갈 때 (그리고 알림을 보낸 뒤): 다음 알림 하나를 예약해요 */
    fun schedule(c: Context) {
        val am = c.getSystemService(AlarmManager::class.java) ?: return
        val pi = PendingIntent.getBroadcast(c, 0, Intent(c, NotifReceiver::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        am.cancel(pi)
        if (!isOn(c)) return
        val now = System.currentTimeMillis(); val s = p(c)
        val times = ArrayList<Long>()
        dayPlan(c).forEach { times.add(wake(it.first)) }
        if (Game.gps > 0) { val end = Game.idleEnd(); s.edit().putLong("for", end).apply(); if (s.getLong("sent", 0) != end) times.add(wake(end)) }
        val next = times.filter { it > now }.minOrNull() ?: return
        am.set(AlarmManager.RTC_WAKEUP, next, pi)   // 몇 분 늦어도 괜찮아요
    }
    fun fire(c: Context) {
        if (!isOn(c)) return
        val now = System.currentTimeMillis()
        if (quiet(now)) { schedule(c); return }
        Game.init(c)
        val s = p(c); val e = s.edit()
        // 골드 가득: 그 사이 앱을 열었으면 (8시간이 새로 시작) 안 보내요
        val forEnd = s.getLong("for", 0)
        var posted = false
        if (forEnd > 0 && s.getLong("sent", 0) != forEnd && Game.idleEnd() == forEnd && Game.idleFull(now)) {
            e.putLong("sent", forEnd); post(c, FULL_T, FULL_X); posted = true
        }
        // 날짜 알림: 지난 것은 표시만 하고, 오늘 안 들어왔고 오늘 아직 안 보냈을 때 하나만
        var dsent = s.getInt("dsent", 0); var postedDay = s.getLong("last", -1) == today()
        for ((t, k) in dayPlan(c).filter { it.first <= now + 60_000 }.sortedBy { it.first }) {
            dsent = dsent or (1 shl k)
            val openedToday = s.getLong("open", -1) >= today()
            if (!posted && !postedDay && !openedToday && today() - (t / 86_400_000L) <= 1) { post(c, TITLE[k], TEXT[k]); posted = true; postedDay = true; e.putLong("last", today()) }
        }
        e.putInt("dsent", dsent).apply()
        schedule(c)
    }
    /** 시험용: k 번째 날짜 알림 (9 또는 없으면 골드 가득) */
    fun test(c: Context, k: Int = 9) { if (k in 0..2) post(c, TITLE[k], TEXT[k]) else post(c, FULL_T, FULL_X) }
    private fun post(c: Context, title: String, text: String) {
        if (!canPost(c)) return
        val nm = c.getSystemService(NotificationManager::class.java) ?: return
        nm.createNotificationChannel(NotificationChannel(CH, "원정 소식", NotificationManager.IMPORTANCE_DEFAULT).apply { description = "출석·원정 일지·골드가 꽉 찼을 때 알림" })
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
