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
        try { MobileAds.initialize(a.applicationContext) { loadReward(a) } } catch (e: Throwable) { }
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
