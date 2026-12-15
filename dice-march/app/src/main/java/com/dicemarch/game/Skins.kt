package com.dicemarch.game

/** 스킨 75벌 (영웅마다 보통·화려·전설). 원본 다이스 서바이버 data.json 에서 뽑은 표 (scratch skins75.py) */
class Skin(val n: Int, val nm: String, val part: String, val circle: Int)
object Skins {
    val LIST: Map<String, List<Skin>> = linkedMapOf(
        "rumi" to listOf(Skin(1, "숲의 견습 마법사", "", 0), Skin(2, "얼음 마법사", "snow", 0), Skin(3, "황금 대마법사", "spark", 1)),
        "kai" to listOf(Skin(1, "산타 닌자", "", 0), Skin(2, "보랏빛 그림자 닌자", "smoke", 0), Skin(3, "진홍 용 닌자", "spark", 1)),
        "serin" to listOf(Skin(1, "숲의 요정", "", 0), Skin(2, "불꽃 여왕", "ember", 0), Skin(3, "서리 여제", "spark", 1)),
        "bolt" to listOf(Skin(1, "진홍 은기사", "", 0), Skin(2, "에메랄드 기사", "spark", 0), Skin(3, "태양 성기사", "spark", 1)),
        "bone" to listOf(Skin(1, "얼음 해골", "", 0), Skin(2, "황금 해골", "spark", 0), Skin(3, "저승 군주 해골", "spark", 1)),
        "orin" to listOf(Skin(1, "숲의 점성술사", "", 0), Skin(2, "장밋빛 점성술사", "petal", 0), Skin(3, "은하 점성술사", "spark", 1)),
        "mor" to listOf(Skin(1, "은빛 사신", "", 0), Skin(2, "핏빛 사신", "smoke", 0), Skin(3, "황혼의 대사신", "spark", 1)),
        "pori" to listOf(Skin(1, "파란 요정버섯", "", 0), Skin(2, "황금 버섯 왕", "spark", 0), Skin(3, "별빛 버섯 요정", "spark", 1)),
        "aria" to listOf(Skin(1, "하늘 학자", "", 0), Skin(2, "벚꽃 수정 학자", "petal", 0), Skin(3, "태양 현자", "spark", 1)),
        "lilia" to listOf(Skin(1, "단풍 드루이드", "", 0), Skin(2, "봄꽃 드루이드", "petal", 0), Skin(3, "세계수 드루이드", "spark", 1)),
        "phoenix" to listOf(Skin(1, "초록 불새", "", 0), Skin(2, "보랏빛 불새", "ember", 0), Skin(3, "푸른 불사조", "spark", 1)),
        "magma" to listOf(Skin(1, "청동 골렘", "", 0), Skin(2, "자수정 골렘", "spark", 0), Skin(3, "용암 심장 골렘", "spark", 1)),
        "frost" to listOf(Skin(1, "은빛 용기사", "", 0), Skin(2, "진홍 용기사", "ember", 0), Skin(3, "황금 용기사", "spark", 1)),
        "yeti" to listOf(Skin(1, "솜사탕 눈보", "", 0), Skin(2, "레몬 눈보", "snow", 0), Skin(3, "오로라 설인", "spark", 1)),
        "gob" to listOf(Skin(1, "푸른 전사 고블린", "", 0), Skin(2, "황금 대족장", "spark", 0), Skin(3, "고블린 황제", "spark", 1)),
        "jar" to listOf(Skin(1, "밤 사막 도적", "", 0), Skin(2, "붉은 사막 도적", "smoke", 0), Skin(3, "황금 술탄", "spark", 1)),
        "echo" to listOf(Skin(1, "은빛 메아리", "", 0), Skin(2, "나비 요정", "petal", 0), Skin(3, "달빛 나비 여왕", "spark", 1)),
        "ramu" to listOf(Skin(1, "모래빛 파라오", "", 0), Skin(2, "흑요석 파라오", "spark", 0), Skin(3, "태양신 파라오", "spark", 1)),
        "gron" to listOf(Skin(1, "용암 오크", "", 0), Skin(2, "얼음 오크", "snow", 0), Skin(3, "불꽃 오크 대왕", "spark", 1)),
        "pim" to listOf(Skin(1, "얼음 임프", "", 0), Skin(2, "불꽃 임프", "ember", 0), Skin(3, "어둠 임프 군주", "spark", 1)),
        "hoya" to listOf(Skin(1, "붉은 여우", "", 0), Skin(2, "검은 구미호", "smoke", 0), Skin(3, "백호 구미호", "spark", 1)),
        "veno" to listOf(Skin(1, "숲 역병 의사", "", 0), Skin(2, "진홍 역병 의사", "smoke", 0), Skin(3, "비취 가면 의사", "spark", 1)),
        "nyang" to listOf(Skin(1, "검은 고양이 혼령", "", 0), Skin(2, "하얀 고양이 혼령", "spark", 0), Skin(3, "별 고양이 신령", "spark", 1)),
        "peng" to listOf(Skin(1, "딸기 펭귄", "", 0), Skin(2, "왕관 펭귄", "snow", 0), Skin(3, "황금 황제펭귄", "spark", 1)),
        "volt" to listOf(Skin(1, "은빛 로봇", "", 0), Skin(2, "황금 로봇", "spark", 0), Skin(3, "플라스마 로봇", "spark", 1))
    )
    val COUNT = LIST.values.sumOf { it.size }
    fun of(id: String, n: Int) = LIST[id]?.firstOrNull { it.n == n }
}
