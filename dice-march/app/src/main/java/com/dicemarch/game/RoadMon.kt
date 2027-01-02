package com.dicemarch.game

/**
 * 새 길 몬스터 (2027-01-03, tools/monpix5.py). 곳마다 새 몬스터 4 + 정예 1 + 보스 1.
 * 배경이 생기면 World.ZONES 끝에 RoadMon.zone("autumn", "<배경 이름>", "단풍 숲길", 색, 보너스) 로 넣어요.
 * 그러면 동료(Data.mates)도 ZONES 에서 저절로 생겨요. 기술은 Data.mateAtk, 정예·보스 기술은 data.json bosses.
 */
object RoadMon {
    class Set(val n: List<Pair<String, String>>, val e: Pair<String, String>, val b: Pair<String, String>)
    val SETS = linkedMapOf(
        "autumn" to Set(listOf("acorn_sprite" to "도토리 정령", "maple_fox" to "단풍 여우", "leaf_hedgehog" to "낙엽 고슴도치", "moon_owl" to "달밤 부엉이"), "scarecrow" to "호박등 허수아비", "elder_stag" to "고목 사슴왕"),
        "mount" to Set(listOf("goat_warrior" to "산양 전사", "rock_eagle" to "바위 독수리", "cloud_sheep" to "구름 양", "pebble_spirit" to "돌멩이 정령"), "goat_chief" to "산양 족장", "stone_griffin" to "돌 그리핀"),
        "reed" to Set(listOf("blue_wisp" to "푸른 도깨비불", "lotus_bud" to "수련 봉오리", "firefly" to "반딧불이", "heron" to "왜가리"), "reed_hermit" to "갈대 도사", "turtle_king" to "늪거북 왕"),
        "beach" to Set(listOf("hermit_crab" to "소라게", "starfish" to "불가사리", "pearl_clam" to "진주 조개", "baby_seal" to "아기 물개"), "mer_guard" to "인어 파수꾼", "seahorse_knight" to "해마 기사"),
        "boat" to Set(listOf("flying_fish" to "날치", "lamp_angler" to "등불 아귀", "dolphin" to "돌고래", "sea_gull" to "갈매기"), "wave_serpent" to "물결 바다뱀", "great_octopus" to "큰 문어"),
        "cave" to Set(listOf("crystal_newt" to "수정 도롱뇽", "glow_worm" to "반딧불 지렁이", "stalag_imp" to "종유석 괴물", "lamp_snail" to "등불 달팽이"), "lamp_troll" to "등불 트롤", "stone_bear" to "돌곰"),
        "ice" to Set(listOf("penguin_bandit" to "펭귄 도적단", "frost_seal" to "서리 바다표범 전사", "blizzard_spirit" to "눈보라 정령", "narwhal" to "아기 일각고래"), "walrus_chief" to "바다코끼리 족장", "aurora_spirit" to "오로라 정령"),
        "dune" to Set(listOf("frill_lizard" to "목도리 도마뱀", "star_camel" to "별빛 낙타", "meerkat" to "미어캣 파수꾼", "star_scarab" to "별 풍뎅이"), "dune_nomad" to "사막 유랑 검객", "star_sphinx" to "별빛 스핑크스"),
        "fall" to Set(listOf("drop_sprite" to "물방울 정령", "moss_tortoise" to "이끼 거북", "kingfisher" to "물총새", "glide_squirrel" to "날다람쥐"), "kappa" to "계곡 갓파", "fall_dragon" to "폭포 수호룡"),
        "ferry" to Set(listOf("water_strider" to "소금쟁이", "otter_bandit" to "강 수달 도적", "koi" to "비단잉어", "dragonfly" to "물잠자리"), "frog_boatman" to "개구리 뱃사공", "river_catfish" to "강의 주인 메기"),
        "mush" to Set(listOf("root_sprite" to "뿌리 정령", "spore_puff" to "포자 솜뭉치", "cave_cricket" to "귀뚜라미 악사", "pill_bug" to "빛 공벌레"), "gnome_gardener" to "버섯 정원사", "shroom_giant" to "버섯 거인"),
        "lake" to Set(listOf("blind_fish" to "장님 물고기", "glow_shrimp" to "빛새우", "glow_squid" to "빛오징어", "pufferfish" to "복어"), "crystal_croc" to "수정 악어", "light_ray" to "빛 가오리"),
        "city" to Set(listOf("lamp_keeper" to "등불지기", "stone_lion" to "돌사자", "jar_imp" to "항아리 요괴", "bell_spirit" to "종 정령"), "mask_dancer" to "가면 무희", "lost_king" to "잊힌 왕"),
        "mine" to Set(listOf("mole_miner" to "두더지 광부", "coal_sprite" to "석탄 불씨", "mine_canary" to "광산 카나리아", "pangolin" to "천산갑"), "dwarf_smith" to "난쟁이 대장장이", "mole_king" to "두더지 왕"),
        "pine" to Set(listOf("pinecone_sprite" to "솔방울 정령", "snow_sparrow" to "눈참새", "ermine" to "흰담비", "reindeer" to "순록"), "snow_hunter" to "설원 사냥꾼", "snow_bison" to "눈 들소 왕"),
        "frozen" to Set(listOf("frost_fairy" to "서리 요정", "mammoth_calf" to "아기 매머드", "ice_pike" to "얼음 창꼬치", "skate_mouse" to "스케이트 생쥐"), "ice_fisher" to "얼음낚시꾼", "ice_whale" to "얼음 고래"),
        "bamboo" to Set(listOf("tanuki_ninja" to "너구리 닌자", "bamboo_shoot" to "죽순 정령", "red_panda" to "레서판다", "chochin" to "종이등 요괴"), "panda_warrior" to "판다 무사", "wind_swordsman" to "바람 검객"),
        "cherry" to Set(listOf("paper_crane" to "종이학", "petal_sprite" to "꽃잎 정령", "kasa_obake" to "우산 요괴", "drum_rabbit" to "북치는 토끼"), "sakura_knight" to "벚꽃 무사", "blossom_spirit" to "벚꽃 정령"),
        "flower" to Set(listOf("flower_bee" to "꽃벌", "ladybug" to "무당벌레", "tulip_sprite" to "튤립 정령", "dandelion_puff" to "민들레 솜털"), "beekeeper" to "꿀벌 지기", "flower_queen" to "꽃의 여왕"))
    /** 장소 이름 · 색 · 동료 보너스 (배경 작업이 바꿔도 돼요) */
    val INFO = mapOf("autumn" to Triple("단풍 숲길", 0, 4), "mount" to Triple("구름 위 산길", 4, 0), "reed" to Triple("반딧불 갈대늪", 1, 1), "beach" to Triple("달빛 바닷가", 3, 3), "boat" to Triple("밤바다 뱃길", 3, 2), "cave" to Triple("등불 동굴", 2, 5), "ice" to Triple("오로라 얼음바다", 2, 3), "dune" to Triple("별 모래언덕", 0, 1), "fall" to Triple("폭포 계곡", 3, 3), "ferry" to Triple("갈대 강 나룻배", 1, 2), "mush" to Triple("지하 버섯 숲", 1, 5), "lake" to Triple("지하 수정 호수", 2, 3), "city" to Triple("잊힌 지하 도시", 4, 4), "mine" to Triple("깊은 광산", 0, 2), "pine" to Triple("눈 덮인 소나무 숲", 2, 0), "frozen" to Triple("얼어붙은 호수", 2, 1), "bamboo" to Triple("대나무 숲", 0, 1), "cherry" to Triple("벚꽃 강둑", 1, 3), "flower" to Triple("반딧불 꽃밭", 3, 2))
    fun zone(set: String, bg: String, nm: String = INFO[set]!!.first, c: Int = INFO[set]!!.second, bt: Int = INFO[set]!!.third): World.Zone { val s = SETS[set]!!; return World.Zone(bg, nm, s.n, s.e, s.b, c, bt) }
    /** 배경이 아직 없을 때 시험 화면용: 비슷한 예전 배경을 빌려 써요 */
    private val TEST_BG = mapOf("autumn" to "moss", "mount" to "cloud", "reed" to "swamp", "beach" to "coast", "boat" to "coast", "cave" to "crystal", "ice" to "snow", "dune" to "sand", "fall" to "moss", "ferry" to "swamp", "mush" to "crystal", "lake" to "crystal", "city" to "ruin", "mine" to "crystal", "pine" to "snow", "frozen" to "snow", "bamboo" to "grass", "cherry" to "grass", "flower" to "grass")
    fun test(set: String) = zone(set, TEST_BG[set] ?: "grass")
    /** 등장하는 법: f 하늘에서 날아와요, r 물(땅) 속에서 솟아올라요, d 천장에서 실을 타고 내려와요. 없으면 걸어와요 */
    val ENT = mapOf(
        "rock_eagle" to 'f', "sea_gull" to 'f', "firefly" to 'f', "blue_wisp" to 'f', "moon_owl" to 'f', "stone_griffin" to 'f', "blizzard_spirit" to 'f', "aurora_spirit" to 'f', "kingfisher" to 'f', "glide_squirrel" to 'f', "dragonfly" to 'f', "fall_dragon" to 'f', "light_ray" to 'f', "bell_spirit" to 'f', "mine_canary" to 'f', "frost_fairy" to 'f', "chochin" to 'f', "paper_crane" to 'f', "petal_sprite" to 'f', "flower_bee" to 'f', "ladybug" to 'f', "dandelion_puff" to 'f', "blossom_spirit" to 'f', "bamboo_shoot" to 'r', "ice_pike" to 'r', "ice_whale" to 'r', "mole_king" to 'r', "mole_miner" to 'r',
        "lotus_bud" to 'r', "turtle_king" to 'r', "wave_serpent" to 'r', "great_octopus" to 'r', "dolphin" to 'r', "lamp_angler" to 'r', "flying_fish" to 'r', "seahorse_knight" to 'r', "stalag_imp" to 'r', "narwhal" to 'r', "koi" to 'r', "river_catfish" to 'r', "blind_fish" to 'r', "glow_shrimp" to 'r', "glow_squid" to 'r', "pufferfish" to 'r', "crystal_croc" to 'r',
        "glow_worm" to 'd')
    /** 물에 사는 몬스터가 동료가 되면 땅 위에서는 물방울 속에 떠서 따라와요 */
    /** 땅에서 솟는 몬스터 (물결 대신 흙이 튀어요) */
    val DIRT = setOf("stalag_imp", "mole_miner", "mole_king", "bamboo_shoot")
    val SWIM = setOf("lamp_angler", "dolphin", "flying_fish", "narwhal", "koi", "blind_fish", "glow_squid", "pufferfish", "ice_pike")
    /** 시험용: 새 길 몬스터를 동료 목록에 넣어요 (배경이 생기기 전 동료 모습 확인) */
    fun addTestMates() { if (Data.heroById.containsKey("m_acorn_sprite")) return; Data.addMates(SETS.keys.map { test(it) }) }
}
