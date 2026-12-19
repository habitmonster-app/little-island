package com.dicemarch.game

import android.app.Activity
import android.view.View
import com.google.android.gms.ads.AdError
import com.google.android.gms.ads.AdRequest
import com.google.android.gms.ads.AdSize
import com.google.android.gms.ads.AdView
import com.google.android.gms.ads.FullScreenContentCallback
import com.google.android.gms.ads.LoadAdError
import com.google.android.gms.ads.MobileAds
import com.google.android.gms.ads.interstitial.InterstitialAd
import com.google.android.gms.ads.interstitial.InterstitialAdLoadCallback
import com.google.android.gms.ads.rewarded.RewardedAd
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback

/**
 * 광고: 앱 화면 맨 아래 배너 + 보고 싶을 때만 보는 보상 광고.
 * 배경화면(홈 화면)에는 절대 광고를 넣지 않아요 (MarchWallpaperService는 이 파일을 안 써요).
 * ID는 build.gradle에서 BuildConfig로 넣어 줘요. 기본값은 구글 테스트 ID.
 */
object Ads {
    private var reward: RewardedAd? = null
    private var loading = false
    private var started = false

    fun init(a: Activity) {
        if (started) { loadReward(a); return }
        started = true
        sessionAt = System.currentTimeMillis(); lastInter = sessionAt
        try { MobileAds.initialize(a.applicationContext) { loadReward(a); loadInter(a) } } catch (e: Throwable) { }
    }

    /** 앱 화면 맨 아래 배너 (화면 폭에 맞는 적응형). 실패하면 null */
    fun banner(a: Activity): View? = try {
        val wdp = (a.resources.displayMetrics.widthPixels / a.resources.displayMetrics.density).toInt()
        AdView(a).apply {
            setAdSize(AdSize.getCurrentOrientationAnchoredAdaptiveBannerAdSize(a, wdp))
            adUnitId = BuildConfig.AD_BANNER
            loadAd(AdRequest.Builder().build())
        }
    } catch (e: Throwable) { null }

    fun ready() = reward != null

    // ---------- 전면 광고: 켜자마자는 절대 안 나오고, 탭을 바꾸거나 전체 강화를 한 뒤에 가끔만 ----------
    private var inter: InterstitialAd? = null
    private var interLoading = false
    private var sessionAt = 0L; private var lastInter = 0L
    const val FIRST_MS = 180_000L   // 앱을 켜고 3분 동안은 안 나와요
    const val GAP_MS = 300_000L     // 한 번 나오면 5분은 쉬어요
    private fun loadInter(a: Activity) {
        if (interLoading || inter != null || BuildConfig.AD_INTER.isBlank()) return
        interLoading = true
        try {
            InterstitialAd.load(a, BuildConfig.AD_INTER, AdRequest.Builder().build(), object : InterstitialAdLoadCallback() {
                override fun onAdLoaded(ad: InterstitialAd) { inter = ad; interLoading = false }
                override fun onAdFailedToLoad(e: LoadAdError) { inter = null; interLoading = false }
            })
        } catch (e: Throwable) { interLoading = false }
    }
    /** 보여 줄 때가 됐으면 전면 광고를 띄워요. "하루 끄기" 중이면 안 띄워요 (보상 광고는 이것과 상관없이 늘 볼 수 있어요) */
    fun maybeInter(a: Activity) {
        val now = System.currentTimeMillis()
        if (!started || Game.noInterUntil > now || now - sessionAt < FIRST_MS || now - lastInter < GAP_MS) return
        val ad = inter ?: run { loadInter(a); return }
        inter = null; lastInter = now
        ad.fullScreenContentCallback = object : FullScreenContentCallback() {
            override fun onAdDismissedFullScreenContent() { loadInter(a) }
            override fun onAdFailedToShowFullScreenContent(e: AdError) { loadInter(a) }
        }
        try { ad.show(a) } catch (e: Throwable) { }
    }

    private fun loadReward(a: Activity) {
        if (loading || reward != null) return
        loading = true
        try {
            RewardedAd.load(a, BuildConfig.AD_REWARD, AdRequest.Builder().build(), object : RewardedAdLoadCallback() {
                override fun onAdLoaded(ad: RewardedAd) { reward = ad; loading = false }
                override fun onAdFailedToLoad(e: LoadAdError) { reward = null; loading = false }
            })
        } catch (e: Throwable) { loading = false }
    }

    /** 보상 광고: 끝까지 보고 닫으면 onReward. 광고가 아직 없으면 false (부를 쪽에서 안내) */
    fun showReward(a: Activity, onReward: () -> Unit): Boolean {
        val ad = reward ?: run { loadReward(a); return false }
        reward = null
        var earned = false
        ad.fullScreenContentCallback = object : FullScreenContentCallback() {
            override fun onAdDismissedFullScreenContent() { loadReward(a); if (earned) onReward() }
            override fun onAdFailedToShowFullScreenContent(e: AdError) { loadReward(a) }
        }
        ad.show(a) { earned = true }
        return true
    }
}
