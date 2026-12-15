plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// 광고 ID: 출시 빌드(Codemagic)에서는 환경 변수로 진짜 ID를 넣고, 없으면 구글 테스트 ID를 써요.
fun env(k: String, def: String) = System.getenv(k)?.takeIf { it.isNotBlank() } ?: def
val admobApp = env("ADMOB_APP_ID", "ca-app-pub-3940256099942544~3347511713")
val admobBanner = env("ADMOB_BANNER_ID", "ca-app-pub-3940256099942544/9214589741")
val admobReward = env("ADMOB_REWARDED_ID", "ca-app-pub-3940256099942544/5224354917")
val admobInter = env("ADMOB_INTERSTITIAL_ID", "ca-app-pub-3940256099942544/1033173712")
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
        manifestPlaceholders["admobAppId"] = admobApp
        buildConfigField("String", "AD_BANNER", "\"" + admobBanner + "\"")
        buildConfigField("String", "AD_REWARD", "\"" + admobReward + "\"")
        buildConfigField("String", "AD_INTER", "\"" + admobInter + "\"")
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
        getByName("debug") { signingConfig = signingConfigs.getByName("debug") }
        getByName("release") {
            isMinifyEnabled = false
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
