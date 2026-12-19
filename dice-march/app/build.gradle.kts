plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// 광고 ID: 시험(debug) 빌드는 구글 테스트 ID, 출시(release) 빌드는 대열천재님 AdMob ID.
// 환경 변수(ADMOB_*)를 주면 그게 먼저예요.
fun env(k: String, def: String) = System.getenv(k)?.takeIf { it.isNotBlank() } ?: def
val testApp = "ca-app-pub-3940256099942544~3347511713"
val testBanner = "ca-app-pub-3940256099942544/9214589741"
val testReward = "ca-app-pub-3940256099942544/5224354917"
val testInter = "ca-app-pub-3940256099942544/1033173712"
val realApp = env("ADMOB_APP_ID", "ca-app-pub-6540694097552852~6911613305")
val realBanner = env("ADMOB_BANNER_ID", "ca-app-pub-6540694097552852/4893146593")
val realReward = env("ADMOB_REWARDED_ID", "ca-app-pub-6540694097552852/3999701472")
val realInter = env("ADMOB_INTERSTITIAL_ID", "")   // 아직 없음: 비어 있으면 출시 빌드에선 전면 광고를 안 띄워요
// 버전 번호: Codemagic 출시 빌드는 VERSION_CODE를 넘겨줘요 (플레이 스토어에 올라간 것보다 1 크게)
val vcode = env("VERSION_CODE", env("BUILD_NUMBER", env("GITHUB_RUN_NUMBER", "1"))).toInt()

android {
    namespace = "com.dicemarch.game"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.dicemarch.game"
        minSdk = 26
        targetSdk = 36   // 플레이 스토어: 2026-08-31부터 새 앱은 Android 16(API 36) 이상
        versionCode = vcode
        versionName = "1.0." + vcode
    }
    buildFeatures { buildConfig = true }

    signingConfigs {
        // 테스트용 고정 키: 새 빌드를 지우지 않고 덮어 설치할 수 있게
        getByName("debug") {
            storeFile = file("debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
        // 출시용 업로드 키: Codemagic이 CM_KEYSTORE_* 환경 변수로 넘겨줘요 (키 파일은 레포에 절대 안 올림)
        create("release") {
            System.getenv("CM_KEYSTORE_PATH")?.let { p ->
                storeFile = file(p)
                storePassword = System.getenv("CM_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("CM_KEY_ALIAS")
                keyPassword = System.getenv("CM_KEY_PASSWORD")
            }
        }
    }
    buildTypes {
        getByName("debug") {
            signingConfig = signingConfigs.getByName("debug")
            manifestPlaceholders["admobAppId"] = testApp
            buildConfigField("String", "AD_BANNER", "\"" + testBanner + "\"")
            buildConfigField("String", "AD_REWARD", "\"" + testReward + "\"")
            buildConfigField("String", "AD_INTER", "\"" + testInter + "\"")
        }
        getByName("release") {
            isMinifyEnabled = false
            manifestPlaceholders["admobAppId"] = realApp
            buildConfigField("String", "AD_BANNER", "\"" + realBanner + "\"")
            buildConfigField("String", "AD_REWARD", "\"" + realReward + "\"")
            buildConfigField("String", "AD_INTER", "\"" + realInter + "\"")
            if (System.getenv("CM_KEYSTORE_PATH") != null) signingConfig = signingConfigs.getByName("release")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    // 광고 (AdMob): 앱 화면 아래 배너 + 보고 싶을 때만 보는 보상 광고. 배경화면엔 광고 없음
    implementation("com.google.android.gms:play-services-ads:23.6.0")
}
