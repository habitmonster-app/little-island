package com.dicemarch.game

import org.json.JSONObject

/**
 * 7일 원정 일지: 시작한 날부터 날마다 과제가 하나씩 열리고, 7일째에 큰 상.
 * 과제와 상은 모두 이미 있는 것(보스, 영입, 황금 주사위, 장비 강화, 현상금, 패시브, 구역)으로만 만들어요.
 * 과제 내용과 상 크기는 임시 숫자예요 (사용자 확인 전).
 */
object Journal {
    class T(val nm: String, val reward: String, val icon: String)
    val TASKS = listOf(
        T("1구역 보스 잡기", "결정 50", "d/red_1"),
        T("새 영웅과 함께 4구역 도착", "강화석 20", "d/blue_2"),
        T("장비 하나를 +3까지 강화", "고급 뽑기 1번", "i/box_plus"),
        T("황금 주사위 굴리기", "축복 주문서 2", "d/gold"),
        T("현상금 보스 잡기", "결정 150", "i/pot_atk"),
        T("패시브 1개 배우기", "보호 주문서 2", "d/purple_6"),
        T("7구역 보스 잡기", "고급 뽑기 10번 + 결정 500", "i/box10"))
    var start = 0L          // 일지를 시작한 날 (폰 날짜)
    var flags = 0           // 한 번 해 본 일: 2 황금 주사위, 4 현상금
    var claimed = 0         // 받은 상
    fun begin() { if (start == 0L) start = Daily.today() }
    fun dayNow() = if (Pace.on) (Pace.gt / Pace.DAY).toInt() else (Daily.today() - start).toInt().coerceAtLeast(0)   // 0 = 첫날 (시험 Pace 는 게임 시간으로 날을 셈)
    fun open(i: Int) = dayNow() >= i
    fun mark(i: Int) { if (flags and (1 shl i) == 0) { flags = flags or (1 shl i); Game.shopVer++ } }
    fun done(i: Int): Boolean = when (i) {
        0 -> Game.zone >= 1
        1 -> Game.owned.contains(Meet.PROMISE) && Game.zone >= 3
        2 -> (Game.allEquipped() + Game.bag).any { it.enh >= 3 }
        3 -> flags and 4 != 0
        4 -> flags and 16 != 0
        5 -> Tree.NODES.any { Tree.L(it.k) > 0 }
        else -> Game.zone >= 7
    }
    fun got(i: Int) = claimed and (1 shl i) != 0
    fun can(i: Int) = open(i) && done(i) && !got(i)
    fun finished() = claimed == 127
    fun waiting() = (0..6).count { can(it) }
    /** 상 주기. 장비 뽑기는 화면에서 열어 줘요(돌려주는 값 = 뽑기 개수) */
    fun claim(i: Int): Int {
        if (!can(i)) return -1
        claimed = claimed or (1 shl i)
        var box = 0
        when (i) {
            0 -> Game.crystals += 50
            1 -> Game.stones += 20
            2 -> box = 1
            3 -> Game.bless += 2
            4 -> Game.crystals += 150
            5 -> Game.protect += 2
            else -> { Game.crystals += 500; box = 10 }
        }
        World.banner(if (i == 6) "7일 원정 완주! 큰 상" else "원정 일지 " + (i + 1) + "일째 완료!", 0xFFFFD76A.toInt())
        Game.shopVer++; Game.invVer++; Game.save()
        return box
    }
    fun toJson() = JSONObject().apply { put("s", start); put("f", flags); put("c", claimed) }
    fun fromJson(o: JSONObject?) { if (o == null) return; start = o.optLong("s"); flags = o.optInt("f"); claimed = o.optInt("c") }
}
