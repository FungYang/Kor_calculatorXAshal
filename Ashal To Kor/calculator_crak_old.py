"""
Kor_Calculator.xlsx - Total Power (<계산기> sheet, cell E44)
reimplemented in pure Python.

HOW THIS FILE WAS CREATED
-------------------------
E44 depends, directly or indirectly, on more than 500 cells spread across
7 sheets of the workbook. By analyzing the entire dependency tree, however,
I discovered that ONLY 17 of those cells are "live":

They are exactly the 17 statistics that your Playwright script writes into
the <Main> sheet (C11:C35), reading them from Ashal.

All the other ~490 cells are constants related to class/equipment/artifacts
that DO NOT change between Ashal executions. Therefore, they have been
"frozen" at their current values and written here as literal numbers.

WHEN THIS SCRIPT BECOMES INVALID
--------------------------------
If you change CLASS, EQUIPMENT, ARTIFACTS or SET (anything in the <Main>
sheet or the other sheets that is NOT one of the 17 Ashal statistics),
the frozen constants may change and this file must be regenerated from
the updated workbook.

As long as you are only comparing different accessory builds/options
that affect exclusively the 17 Ashal statistics, the result should remain
identical to Excel.

The 17 input statistics:

    Ashal name                         Python parameter
    ---------------------------------------------------------------
    Mag./Phys Atk w/o Maximize      -> magical_attack_power
    Mag./Phys Atk w/ Maximize       -> mag_atk_w_maximize
    Adaptation (%)                  -> adaptation
    Critical Chance (%)             -> critical_chance
    Critical Damage (%)             -> critical_damage
    Maximize (%)                    -> maximize
    Polarize (%)                    -> polarize
    Boss Damage (%)                 -> boss_damage
    DMG above 50% HP                -> dmg_above_50pct_hp
    DMG below 50% HP                -> dmg_below_50pct_hp
    DMG below 100% HP               -> dmg_below_100pct_hp
    Continuous DMG (3 sec)          -> continuous_dmg_3sec
    Strength Skill Dmg (%)          -> strength_skill_dmg
    Bravery Skill Dmg (%)           -> bravery_skill_dmg
    Strength Skill CDR (%)          -> strength_skill_cdr
    Bravery Skill CDR (%)           -> bravery_skill_cdr
    All Skill Dmg Increase (%)      -> all_skill_dmg_increase

NOTE:
Action Speed (Main!C35) is not included because the dependency chain
leading to E44 does not use it. It probably affects DPS calculations
elsewhere in the workbook, but it does not affect this particular
"Total Power" cell.

All percentage values must be passed as FRACTIONS:

    89.4% -> 0.894
    70.75% -> 0.7075

This is exactly how your Inspector.py script already writes them.
"""


def calculate_total_power(
    magical_attack_power,
    critical_chance,
    critical_damage,
    mag_atk_w_maximize,
    maximize,
    all_skill_dmg_increase,
    polarize,
    continuous_dmg_3sec,
    boss_damage,
    bravery_skill_dmg,
    strength_skill_dmg,
    dmg_above_50pct_hp,
    dmg_below_100pct_hp,
    dmg_below_50pct_hp,
    bravery_skill_cdr,
    strength_skill_cdr,
    adaptation,
):

    # ============================================================
    # ATTACK POWER
    # ============================================================

    # <계산기>!B18 - Physical Attack
    calc_B18 = magical_attack_power

    # <계산기>!E19 - Physical Attack (Dungeon)
    calc_E19 = calc_B18

    # <계산기>!E33 - Final Physical Attack (Final Damage)
    calc_E33 = calc_E19

    # <계산기>!B19 - Magical Attack
    calc_B19 = magical_attack_power

    # <계산기>!E20 - Magical Attack (Dungeon)
    calc_E20 = calc_B19

    # <계산기>!E34 - Final Magical Attack (Final Damage)
    calc_E34 = calc_E20


    # ============================================================
    # CRITICAL CHANCE
    # ============================================================

    # <계산기>!Q20 - Critical Chance Stat
    calc_Q20 = critical_chance

    # <계산기>!Q38 - Total Critical Chance Stat
    # including the base/socket modifiers
    calc_Q38 = (
        (
            (calc_Q20 - (86 / 100)) * 2.5
            + (105 / 100)
            if (calc_Q20 >= (86 / 100))
            else (
                (calc_Q20 - (68 / 100)) * (5 / 3)
                + (75 / 100)
                if (calc_Q20 >= (68 / 100))
                else (
                    (calc_Q20 - (40 / 100)) * 1.25
                    + (40 / 100)
                    if (calc_Q20 >= (40 / 100))
                    else calc_Q20
                )
            )
        )
        + 0.05
        + 0.0
        + 0.0
    )

    # <계산기>!Q39 - Critical Chance after diminishing returns
    calc_Q39 = (
        calc_Q38
        if (calc_Q38 <= (40 / 100))
        else (
            (calc_Q38 - (40 / 100)) * 0.8
            + (40 / 100)
            if (calc_Q38 <= (75 / 100))
            else (
                (calc_Q38 - (75 / 100)) * 0.6
                + (68 / 100)
                if (calc_Q38 <= (105 / 100))
                else (
                    (calc_Q38 - (105 / 100)) * 0.4
                    + (86 / 100)
                    if (calc_Q38 <= (140 / 100))
                    else (100 / 100)
                )
            )
        )
    )

    # <계산기>!Q42 - Final Critical Chance
    calc_Q42 = (
        (100 / 100)
        if (calc_Q39 * (1 + 0.2204) + -0.1 > (100 / 100))
        else (
            (0 / 100)
            if (calc_Q39 * (1 + 0.2204) + -0.1 < 0)
            else calc_Q39 * (1 + 0.2204) + -0.1
        )
    )

    # <계산기>!Q43 - Critical Chance increase when Encouragement activates
    calc_Q43 = (
        calc_Q39 * (1 + 0.2204) * (1 + 0.652)
        - calc_Q39 * (1 + 0.2204)
    )

    # <계산기>!Q44 - Average Critical Chance including Encouragement
    calc_Q44 = (
        calc_Q42
        + (calc_Q43 * 0.545454545454545)
        if (calc_Q42 <= 1 - calc_Q43)
        else (
            calc_Q42
            + ((100 / 100) - calc_Q42) * 0.545454545454545
        )
    )

    # <계산기>!Q45 - Final average Critical Chance
    # after class-specific effects
    calc_Q45 = (1 - calc_Q44) * 0.0 + calc_Q44


    # ============================================================
    # CRITICAL DAMAGE
    # ============================================================

    # <계산기>!Q21 - Critical Damage Stat
    calc_Q21 = critical_damage

    # <계산기>!Q47 - Total Average Critical Damage Stat
    calc_Q47 = (
        calc_Q21
        + 0.15
        + 0.200881875
        + (1.5 - (150 / 100))
    )

    # <계산기>!Q49 - Average Critical Hit Damage Multiplier
    calc_Q49 = calc_Q47 * (1 + 0.0)

    # <계산기>!Q50 - Final Damage from Critical Hits
    calc_Q50 = (
        calc_Q45 * calc_Q49
        + (1 - calc_Q45)
    )


    # ============================================================
    # MAXIMIZE
    # ============================================================

    # <계산기>!B20 - Maximize Physical Attack
    calc_B20 = mag_atk_w_maximize

    # <계산기>!E21 - Maximize Attack Range (Physical)
    calc_E21 = (calc_B20 - calc_B18) * 2

    # <계산기>!B21 - Maximize Magical Attack
    calc_B21 = mag_atk_w_maximize

    # <계산기>!E22 - Maximize Attack Range (Magical)
    calc_E22 = (calc_B21 - calc_B19) * 2

    # <계산기>!V30 - Main Attack Type Maximize Range
    calc_V30 = (
        calc_E21
        if ("Magical" == "Physical")
        else calc_E22
    )

    # <계산기>!V20 - Maximize Stat
    calc_V20 = maximize

    # <계산기>!V27 - Total Maximize Chance
    # after socket bonuses
    calc_V27 = (
        calc_V20
        if (calc_V20 < (40 / 100))
        else (
            (calc_V20 - (40 / 100)) * 4 / 3
            + (40 / 100)
            if (calc_V20 < (70 / 100))
            else (
                (calc_V20 - (70 / 100)) * 2
                + (80 / 100)
                if (calc_V20 < (90 / 100))
                else (
                    (calc_V20 - (90 / 100)) * 4
                    + (120 / 100)
                )
            )
        )
    ) + 0.05 + 0.0

    # <계산기>!V28 - Total Maximize Stat after diminishing returns
    calc_V28 = (
        calc_V27
        if (calc_V27 < (40 / 100))
        else (
            (calc_V27 - (40 / 100)) * 0.75
            + (40 / 100)
            if (calc_V27 < (80 / 100))
            else (
                (calc_V27 - (80 / 100)) * 0.5
                + (70 / 100)
                if (calc_V27 < (120 / 100))
                else (
                    (calc_V27 - (120 / 100)) * 0.25
                    + (90 / 100)
                    if (calc_V27 < (160 / 100))
                    else (100 / 100)
                )
            )
        )
    )

    # <계산기>!V29 - Final Maximize Chance
    calc_V29 = (
        (100 / 100)
        if (
            calc_V28
            * (1 + 0.0)
            * (1 + 0.13)
            * (1 + 0.08)
            + 0.12
            > (100 / 100)
        )
        else (
            calc_V28
            * (1 + 0.0)
            * (1 + 0.13)
            * (1 + 0.08)
            + 0.12
        )
    )

    # <계산기>!V31 - Average Attack Power gained from Maximize
    calc_V31 = (
        calc_V30
        * 0.5
        * (
            (100 / 100)
            if (calc_V29 >= (100 / 100))
            else calc_V29
        )
    )

    # <계산기>!V32 - Final Damage from Maximize
    calc_V32 = (
        (
            (calc_E19 if ("Magical" == "Physical") else calc_E20)
            + calc_V31
        )
        / (calc_E19 if ("Magical" == "Physical") else calc_E20)
        - 1
    )


    # ============================================================
    # ALL SKILL DAMAGE
    # ============================================================

    # <계산기>!V38 - All Skill Damage Stat
    calc_V38 = all_skill_dmg_increase

    # <계산기>!V39 - Final Damage from All Skill Damage
    calc_V39 = calc_V38


    # ============================================================
    # POLARIZE
    # ============================================================

    # <계산기>!V43 - Polarize Stat
    calc_V43 = polarize

    # <계산기>!V44 - Final Damage from Polarize
    calc_V44 = (
        0.6
        if (calc_V43 > 0.6)
        else calc_V43
    )


    # ============================================================
    # CONTINUOUS DAMAGE
    # ============================================================

    # <계산기>!V48 - Additional damage dealt continuously for 3 seconds
    calc_V48 = continuous_dmg_3sec

    # <계산기>!V50 - Final Damage from Continuous Damage
    calc_V50 = calc_V48 * 1.0


    # ============================================================
    # BOSS DAMAGE
    # ============================================================

    # <계산기>!Z19 - Boss Damage Stat
    calc_Z19 = boss_damage

    # <계산기>!Z24 - Total Boss Damage Stat
    calc_Z24 = (
        calc_Z19
        + 0.025
        + 0.0
        + 0.0
        + 0.02
    )


    # ============================================================
    # STRENGTH / BRAVERY SKILL DAMAGE
    # ============================================================

    # <고급 사용자 모드 계산기>!R3
    # Bravery Skill Damage
    adv_R3 = bravery_skill_dmg

    # <고급 사용자 모드 계산기>!R16
    # Modifier before Strength/Bravery damage
    adv_R16 = (
        0.9 / (1 + adv_R3)
        if ("Before Strength/Bravery Damage"
            == "After Strength/Bravery Damage")
        else 0.9
    )

    # <고급 사용자 모드 계산기>!Q3
    # Strength Skill Damage
    adv_Q3 = strength_skill_dmg

    # <고급 사용자 모드 계산기>!Q16
    # Modifier before Strength/Bravery damage
    adv_Q16 = (
        0.1 / (1 + adv_Q3)
        if ("Before Strength/Bravery Damage"
            == "After Strength/Bravery Damage")
        else 0.1
    )

    # <고급 사용자 모드 계산기>!R17
    # Bravery pure skill share
    adv_R17 = (
        adv_R16
        / (adv_Q16 + adv_R16)
    )

    # <고급 사용자 모드 계산기>!Q17
    # Strength pure skill share
    adv_Q17 = (
        adv_Q16
        / (adv_Q16 + adv_R16)
    )

    # <고급 사용자 모드 계산기>!S17
    # Determine the dominant skill line
    adv_S17 = (
        "Bravery"
        if (adv_R17 > adv_Q17)
        else "Strength"
    )


    # ============================================================
    # MAIN SKILL LINE
    # ============================================================

    # <계산기>!AD19 - Main skill line
    calc_AD19 = (
        adv_S17
        if (True)
        else (
            "Strength"
            if (strength_skill_dmg > bravery_skill_dmg)
            else "Bravery"
        )
    )

    # <계산기>!AD20 - Strength Skill Damage Increase
    calc_AD20 = strength_skill_dmg + 0.0

    # <계산기>!AD24 - Final Strength Skill Damage Increase
    calc_AD24 = calc_AD20 + 0.0

    # <계산기>!AD21 - Bravery Skill Damage Increase
    calc_AD21 = bravery_skill_dmg + 0.0

    # <계산기>!AD25 - Final Bravery Skill Damage Increase
    calc_AD25 = calc_AD21 + 0.0


    # ============================================================
    # STRENGTH / BRAVERY SKILL SHARE
    # ============================================================

    # <고급 사용자 모드 계산기>!S10 - Bravery line
    adv_S10 = adv_R17

    # <고급 사용자 모드 계산기>!T10 - Bravery line
    adv_T10 = (
        adv_S10
        if (True)
        else 0.85
    )

    # <고급 사용자 모드 계산기>!S11 - Strength line
    adv_S11 = adv_Q17

    # <고급 사용자 모드 계산기>!T11 - Strength line
    adv_T11 = (
        adv_S11
        if (True)
        else 0.15
    )

    # <고급 사용자 모드 계산기>!P22 - Final pure skill share
    adv_P22 = (
        adv_T10
        if ("Bravery" == "Bravery")
        else adv_T11
    )

    # <계산기>!AD9 - Bravery/Strength main skill-group share
    calc_AD9 = adv_P22

    # <고급 사용자 모드 계산기>!Q22
    # Final pure share of the secondary skill group
    adv_Q22 = 1 - adv_P22

    # <계산기>!AD10 - Secondary skill-group share
    calc_AD10 = adv_Q22


    # ============================================================
    # AVERAGE SKILL DAMAGE
    # ============================================================

    # <계산기>!AD27
    # Average skill-group damage increase
    calc_AD27 = (
        (
            calc_AD24
            if (calc_AD19 == "Strength")
            else calc_AD25
        )
        * calc_AD9
        +
        (
            calc_AD25
            if (calc_AD19 == "Strength")
            else calc_AD24
        )
        * calc_AD10
        +
        (
            calc_AD21 + 0.0
            if (calc_AD19 == "Bravery")
            else calc_AD20 + 0.0
        )
        * 0.0
    )

    # <계산기>!AD28
    # Final Damage from Strength/Bravery Skill Damage
    calc_AD28 = calc_AD27


    # ============================================================
    # ENEMY HP-BASED DAMAGE
    # ============================================================

    # <계산기>!AL19
    # Damage increase against enemies above 50% HP
    calc_AL19 = dmg_above_50pct_hp

    # <계산기>!AL21
    # Damage increase against enemies below 100% HP
    calc_AL21 = dmg_below_100pct_hp

    # <계산기>!AL24
    # DPS increase while enemy HP is above 50%
    calc_AL24 = (
        (
            (
                (
                    0.0
                    * (10 * 0.0 - (50 / 100))
                    / (50 / 100)
                )
                + 1
            )
            * (1 + calc_AL19)
            - 1
            if (0.0 > (5 / 100))
            else calc_AL19
        )
        + 1
    ) * (1 + calc_AL21) - 1

    # <계산기>!AL20
    # Damage increase against enemies at or below 50% HP
    calc_AL20 = dmg_below_50pct_hp

    # <계산기>!AL25
    # DPS increase while enemy HP is 50% or lower
    calc_AL25 = (
        (
            (
                10 * 0.0 * 0.0 * 2
                + 0.0 * 0.6
                + 1
            )
            * (1 + calc_AL20)
            - 1
            if (0.0 <= (5 / 100))
            else (
                (calc_AL20 + 1)
                * (1 + 0.0 + 0.0 * 0.6)
                - 1
            )
        )
        + 1
    ) * (1 + calc_AL21) - 1

    # <계산기>!AL26
    # Total DPS increase from HP-based damage bonuses
    calc_AL26 = (
        (
            (1 + calc_AL24) * 1.0
            + (1 + calc_AL25) * 1.0
        )
        / 2.0
    ) - 1


    # ============================================================
    # SKILL COOLDOWN REDUCTION
    # ============================================================

    # <계산기>!AH20 - Bravery Skill Cooldown Reduction
    calc_AH20 = bravery_skill_cdr

    # <계산기>!AX32 - Bravery Skill CDR
    calc_AX32 = (
        0.35
        if (calc_AH20 > 0.35)
        else calc_AH20
    )

    # <계산기>!AY32 - Bravery Skill CDR multiplier
    calc_AY32 = 1 / (1 - calc_AX32)

    # <계산기>!AY37 - Final Bravery Skill uptime
    calc_AY37 = calc_AY32 * 1.0 * 1.0


    # <계산기>!AH19 - Strength Skill Cooldown Reduction
    calc_AH19 = strength_skill_cdr

    # <계산기>!AX31 - Strength Skill CDR
    calc_AX31 = (
        0.35
        if (calc_AH19 > 0.35)
        else calc_AH19
    )

    # <계산기>!AY31 - Strength Skill CDR multiplier
    calc_AY31 = 1 / (1 - calc_AX31)

    # <계산기>!AY36 - Final Strength Skill uptime
    calc_AY36 = calc_AY31 * 1.0 * 1.0


    # ============================================================
    # SKILL UPTIME / DPS
    # ============================================================

    # <계산기>!BB34 - Main skill line
    calc_BB34 = calc_AD19

    # <계산기>!BB36 - Main skill line share
    calc_BB36 = calc_AD9

    # <계산기>!BB37 - Secondary skill line share
    calc_BB37 = calc_AD10

    # <계산기>!BB38 - Bravery skill share
    calc_BB38 = (
        0.0 + calc_BB36
        if (calc_BB34 == "Bravery")
        else calc_BB37
    )

    # <계산기>!BB39 - Strength skill share
    calc_BB39 = (
        0.0 + calc_BB36
        if (calc_BB34 == "Strength")
        else calc_BB37
    )

    # <계산기>!AY38 - Adjusted skill uptime
    calc_AY38 = (
        (
            (
                calc_AY37
                if (calc_AD19 == "Bravery")
                else calc_AY36
            )
            * calc_BB38
            / (calc_BB38 + calc_BB39)
        )
        +
        (
            (
                calc_AY36
                if (calc_AD19 == "Bravery")
                else calc_AY37
            )
            * calc_BB39
            / (calc_BB38 + calc_BB39)
        )
    )

    # <계산기>!AY41 - DPS increase multiplier
    calc_AY41 = (
        (calc_AY38 - 1) * 0.24
        + 1
    )

    # <계산기>!AP40 - Skill uptime
    calc_AP40 = calc_AY41


    # ============================================================
    # FINAL DAMAGE MULTIPLIER
    # ============================================================

    # <계산기>!AP45
    # Final Damage multiplier from all frozen workbook constants
    calc_AP45 = (
        (1 + 0.0)
        * (1 + 0.1025)
        * (1 + 0.05)
        * (1 + 0.04)
        * (1 + 0.0)
        * (1 + 0.0)
        * (1 + 0.0)
        * (1 + 0.25)
        * (1 + 0.07)
        * (1 + 0.05)
        * (1 + 0.05)
        * (1 + 0.3)
        * (1 + 0.13)
        * (1 + 0.04)
        * (1 + 0.0)
        * (1 + 0.010625)
        * (1 + 0.010625)
        * (1 + 0.1)
        * (1 + 0.1)
        * (1 + 0.0)
        * (1 + 0.2)
        * (1 + 0.0)
        * calc_AP40
        * 1.2
        * 1.2
        - 1
    )


    # ============================================================
    # ADAPTATION
    # ============================================================

    # <계산기>!AT19 - Adaptation Stat
    calc_AT19 = adaptation

    # <계산기>!AT23 - Final Adaptation
    calc_AT23 = (
        0.6
        if (calc_AT19 + 0.0 + 0.0 > 0.6)
        else calc_AT19 + 0.0 + 0.0
    ) + 0.08

    # <계산기>!AT25 - Final Damage from Adaptation
    calc_AT25 = (
        1
        - (
            0.95 - calc_AT23
            if (0.95 - calc_AT23 >= 0)
            else 0
        )
    ) / (1 - 0.95) - 1

    # <계산기>!AT32 - Combat Power increase from Adaptation
    calc_AT32 = (
        (calc_AT25 + 1)
        * 0.541666666666667
        - 1
    )


    # ============================================================
    # ATTACK STAT PERCENTAGES
    # ============================================================

    # <계산기>!E25 - Physical Attack % from stats
    calc_E25 = (
        1
        if (0.0 == 0)
        else calc_E21 / 0.0
    ) - 1

    # <계산기>!E26 - Magical Attack % from stats
    calc_E26 = (
        1
        if (0.0 == 0)
        else calc_E22 / 0.0
    ) - 1


    # ============================================================
    # HP-BASED DAMAGE SHARE
    # ============================================================

    # <계산기>!AL43 - Damage share above 50% HP
    calc_AL43 = (
        (1 + calc_AL24)
        / (2 + calc_AL24 + calc_AL25)
    )

    # <계산기>!AL44 - Damage share below 50% HP
    calc_AL44 = (
        (1 + calc_AL25)
        / (2 + calc_AL24 + calc_AL25)
    )

    # <계산기>!AL45
    # Additional Physical Attack % for the specific meta
    calc_AL45 = (
        (
            (10 / 100) * calc_AL43
            + (20 / 100) * calc_AL44
        )
        * False
    )


    # ============================================================
    # FINAL ATTACK MULTIPLIER
    # ============================================================

    # <계산기>!AA4
    calc_AA4 = (
        calc_E25
        if ("Magical" == "Physical")
        else calc_E26
    ) + calc_AL45

    # <계산기>!AB4
    calc_AB4 = (
        (
            (1 + calc_AA4 + (1 / 100))
            / (1 + calc_AA4)
        )
    ) - 1

    # <계산기>!AB7 - Final multiplier
    calc_AB7 = (
        (calc_AB4 if (0.0) else 1) * 0.0
        + 1
    )


    # ============================================================
    # TOTAL POWER
    # ============================================================

    # <계산기>!E44
    #
    # Final Combat Power / Total Power
    #
    # This is the final formula reconstructed from the workbook.
    calc_E44 = (
        (
            calc_E33
            if ("Magical" == "Physical")
            else calc_E34
        )
        * calc_Q50
        * (1 + calc_V32)
        * (1 + calc_V39)
        * (1 + calc_V44)
        * (1 + calc_V50)
        * (1 + calc_Z24)
        * (1 + calc_AD28)
        * (1 + 0.0)
        * (1 + calc_AL26)
        * (1 + 0.0)
        * (1 + 0.0)
        * (1 + calc_AP45)
        * (1 + calc_AT32)
        * (calc_AB7)
        * (0.0913069221109081)
        * 1.02548644195393
        * 1.0
        * 1.02354145342886
    )

    return calc_E44


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    # Example using the values extracted from Kor_Calculator.xlsx
    # at the time of the original analysis.
    #
    # Expected result:
    #
    #     148542279.64972
    #
    # Total Power from <계산기>!E44.

    result = calculate_total_power(
        magical_attack_power=185630,
        critical_chance=0.894,
        critical_damage=2.069,
        mag_atk_w_maximize=220106,
        maximize=0.7075,
        all_skill_dmg_increase=1.374,
        polarize=0.556,
        continuous_dmg_3sec=0.713,
        boss_damage=1.65,
        bravery_skill_dmg=1.253,
        strength_skill_dmg=0.941,
        dmg_above_50pct_hp=0.07,
        dmg_below_100pct_hp=0.28,
        dmg_below_50pct_hp=0.25,
        bravery_skill_cdr=0.35,
        strength_skill_cdr=0.35,
        adaptation=0.625,
    )

    print(
        f"Total Power calculated : {result:,.2f}"
    )

    print(
        f"Expected from Excel    : 148542279.65"
    )