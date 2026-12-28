package com.dicemarch.game

import org.json.JSONObject
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow

/**
 * 정수 스킬 트리: 주사위에서 나온 색으로 정수를 모아 그 색 갈래를 키워요.
 * 갈래마다 4칸, 앞 칸이 Lv3 이 되면 다음 칸이 열려요.
 * + 목표 보상: 끝없이 이어지는 다음 목표.
 */
object Tree {
    class Branch(val c: String, val nm: String, val col: Int, val sub: String)
    class Node(val k: String, val c: String, val tier: Int, val nm: String, val max: Int, val per: Double, val fmt: String)

    val BR = listOf(
        Branch("red", "불꽃", 0xFFFF6A3D.toInt(), "공격"),
        Branch("yellow", "번개", 0xFFF5DC3C.toInt(), "속도"),
        Branch("blue", "서리", 0xFF5CC4FF.toInt(), "체력"),
        Branch("purple", "망령", 0xFFB67BFF.toInt(), "기술"),
        Branch("green", "맹독", 0xFF62D45A.toInt(), "행운"),
        Branch("gold", "황금", 0xFFFFC94A.toInt(), "주사위"),
    )
    // fmt 의 %s 자리에 (per*lv) 값이 들어가요
    val NODES = listOf(
        Node("r1", "red", 0, "불씨", 10, 8.0, "모든 피해 +%s%%"),
        Node("r2", "red", 1, "화염 일격", 5, 20.0, "치명타 피해 +%s%%"),
        Node("r3", "red", 2, "연쇄 폭발", 5, 5.0, "적을 쓰러뜨리면 %s%% 확률로 폭발"),
        Node("r4", "red", 3, "용 사냥꾼", 5, 15.0, "보스에게 주는 피해 +%s%%"),
        Node("y1", "yellow", 0, "전류", 10, 4.0, "공격 속도 +%s%%"),
        Node("y2", "yellow", 1, "질주", 5, 6.0, "걷는 속도 +%s%%"),
        Node("y3", "yellow", 2, "번개 추가타", 5, 4.0, "공격할 때 %s%% 확률로 번개가 한 번 더"),
        Node("y4", "yellow", 3, "쉬지 않는 원정", 5, 15.0, "다녀오는 동안 골드 +%s%%"),
        Node("b1", "blue", 0, "얼음 갑옷", 10, 10.0, "파티 체력 +%s%%"),
        Node("b2", "blue", 1, "냉기 피부", 5, 4.0, "받는 피해 -%s%%"),
        Node("b3", "blue", 2, "서리 숨결", 5, 1.0, "적을 쓰러뜨리면 체력 %s%% 회복"),
        Node("b4", "blue", 3, "보스 얼리기", 5, 4.0, "보스 체력 -%s%%"),
        Node("p1", "purple", 0, "영혼 불씨", 10, 15.0, "변신 기술 피해 +%s%%"),
        Node("p2", "purple", 1, "망령 행진", 5, 10.0, "2·3번 동료 피해 +%s%%"),
        Node("p3", "purple", 2, "영혼 흡수", 5, 10.0, "변신 조건 진행 +%s%%"),
        Node("p4", "purple", 3, "각성 공명", 5, 10.0, "각성 효과 +%s%%"),
        Node("g1", "green", 0, "독침", 10, 2.0, "치명타 확률 +%s%%"),
        Node("g2", "green", 1, "약탈", 10, 10.0, "골드 +%s%%"),
        Node("g3", "green", 2, "보물 냄새", 5, 10.0, "장비 떨어질 확률 +%s%%"),
        Node("g4", "green", 3, "대장장이 손", 5, 2.0, "강화 성공률 +%s%%"),
        Node("s1", "gold", 0, "족보 보너스", 5, 25.0, "족보 결정 +%s%%"),
        Node("s2", "gold", 1, "한 번 더 굴림", 5, 10.0, "정예를 잡아도 %s%% 확률로 주사위 굴림"),
        Node("s3", "gold", 2, "행운의 진화", 5, 6.0, "굴림마다 %s%% 확률로 진화 +1 더"),
        Node("s4", "gold", 3, "주사위 장인", 5, 10.0, "면 고정·바꾸기 결정 -%s%%"),
    )
    val byKey = NODES.associateBy { it.k }

    val lv = HashMap<String, Int>()
    val ess = HashMap<String, Double>()   // 색별 정수
    var ver = 0

    fun L(k: String) = lv[k] ?: 0
    fun v(k: String) = byKey[k]!!.per * L(k)               // 지금 효과 값 (퍼센트)
    fun f(k: String) = v(k) / 100                          // 비율
    fun has(c: String) = ess[c] ?: 0.0
    fun open(n: Node): Boolean { if (n.tier == 0) return true; val prev = NODES.first { it.c == n.c && it.tier == n.tier - 1 }; return L(prev.k) >= 3 }
    fun cost(n: Node) = floor((2.0 * 2.0.pow(n.tier)) * 1.55.pow(L(n.k))).let { max(1.0, it) }
    fun desc(n: Node, l: Int = L(n.k)): String { val x = n.per * l; return n.fmt.replace("%s", if (x == floor(x)) x.toInt().toString() else String.format("%.1f", x)).replace("%%", "%") }
    fun buy(n: Node): Boolean {
        if (!open(n) || L(n.k) >= n.max) return false
        val c = cost(n); if (has(n.c) < c) return false
        ess[n.c] = has(n.c) - c; lv[n.k] = L(n.k) + 1; ver++; Game.invVer++; Game.save(); return true
    }
    fun total() = lv.values.sum()

    /** 정수 얻기: 얼마나 멀리 왔는지에 따라 조금씩 늘어요 */
    fun gain(c: String, n: Double) { val k = n * (1 + Game.zone / 4.0); ess[c] = has(c) + k; ver++ }
    val ZONE_C = listOf("green", "green", "yellow", "blue", "red", "purple", "purple", "blue", "yellow", "green", "red", "yellow", "blue", "purple", "yellow") // 초원 독숲 사막 서리 용암 묘지 / 수정 해안 구름 늪 그림자 탑 / 탑 안: 회랑 서고 시계탑

    // ---------- 목표 보상 ----------
    var goalN = 0
    val stat = HashMap<String, Double>()     // 쌓이는 기록
    fun add(k: String, v: Double = 1.0) { stat[k] = (stat[k] ?: 0.0) + v }
    class Goal(val txt: String, val cur: Double, val need: Double, val cry: Double, val essC: String, val ess: Double)
    fun goal(): Goal {
        val n = goalN; val r = n / 7; val t = n % 7
        val cry = 20.0 + n * 6; val c = BR[n % 6].c; val e = 3.0 + r * 2
        return when (t) {
            0 -> Goal("보스 " + (3 + r * 3) + "마리 쓰러뜨리기", stat["boss"] ?: 0.0, 3.0 + r * 3, cry, c, e)
            1 -> Goal("주사위 " + (2 + r * 3) + "번 굴리기", Dice.rolls.toDouble(), 2.0 + r * 3, cry, c, e)
            2 -> Goal("훈련 합계 Lv " + (20 + r * 25) + " 만들기", Game.lv.sum().toDouble(), 20.0 + r * 25, cry, c, e)
            3 -> Goal("장비 강화 " + (3 + r * 4) + "번 성공", stat["enh"] ?: 0.0, 3.0 + r * 4, cry, c, e)
            4 -> Goal("스킬 트리 합계 Lv " + (2 + r * 6) + " 찍기", total().toDouble(), 2.0 + r * 6, cry, c, e)
            5 -> Goal("페어 이상 족보 " + (1 + r * 2) + "번", stat["combo"] ?: 0.0, 1.0 + r * 2, cry * 1.5, "gold", 1.0 + r)
            else -> Goal((Game.zone.coerceAtLeast(0) + 1).let { "구역 " + (2 + r * 2) + " 도착" }, Game.zone + 1.0, 2.0 + r * 2, cry, c, e)
        }
    }
    fun claim(): Boolean {
        val g = goal(); if (g.cur < g.need) return false
        Game.crystals += g.cry; ess[g.essC] = has(g.essC) + g.ess; goalN++; ver++; Game.save(); return true
    }

    fun toJson(): JSONObject = JSONObject().put("lv", JSONObject(lv as Map<*, *>)).put("e", JSONObject(ess as Map<*, *>)).put("g", goalN).put("s", JSONObject(stat as Map<*, *>))
    fun fromJson(o: JSONObject?) {
        lv.clear(); ess.clear(); stat.clear(); goalN = 0
        if (o == null) return
        o.optJSONObject("lv")?.let { a -> for (k in a.keys()) if (byKey.containsKey(k)) lv[k] = min(byKey[k]!!.max, a.getInt(k)) }
        o.optJSONObject("e")?.let { a -> for (k in a.keys()) ess[k] = a.getDouble(k) }
        o.optJSONObject("s")?.let { a -> for (k in a.keys()) stat[k] = a.getDouble(k) }
        goalN = o.optInt("g")
    }
}
