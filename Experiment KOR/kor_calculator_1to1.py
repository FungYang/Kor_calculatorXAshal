from __future__ import annotations

"""1:1 Python reconstruction of <계산기>!E44.

The goal is not to reproduce the Excel spaghetti.  The goal is to preserve
its formulas and dependencies while giving every intermediate value a name.

Class tables (TABLE1/TABLE2) are intentionally injected because the caller
already maintains the class database separately.
"""

from dataclasses import dataclass, asdict
from typing import Mapping, Any

from kor_calculator_tables import (
    TABLE1,
    TABLE2,
    TABLE3,
    TABLE4,
    ATMA_EFFECT_BY_RARITY,
    ATMA_TYPES,
    TITLE_BUFF_BONUS,
    MAIN_TITLE_BONUS,
    TOP_ITEM_BONUS,
    BOTTOM_ITEM_BONUS,
    RING_ITEM_BONUS,
    FURNITURE_BUFFS,
    ELIXIR_BUFFS,
    EVENT_BUFFS,
    SUPPORT_BUFFS,
    POTION_FINAL_DAMAGE,
    MARK_FINAL_DAMAGE,
    SET_EFFECTS,
    ADAPTATION_DB_CRIT,
    ADAPTATION_DB_ADAPT,
    SKILL_SHARE_DEFAULTS,
    POWER_CONSTANTS,
)


EPS = 1e-12


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def class_value(table1: Mapping[str, Mapping[str, Any]], classe: str, key: str, default: Any = 0.0) -> Any:
    row = table1.get(classe, {})
    value = row.get(str(key), default)
    return default if value is None else value


def lookup(mapping: Mapping[str, float], key: str, default: float = 0.0) -> float:
    return float(mapping.get(key, default))


@dataclass
class CharacterInput:
    """Exactly the payload produced by the caller before the KOR calculation.

    The field names intentionally match the CharacterInput(...) construction
    used by the application. Values already divided by 100 stay normalized;
    equipment/configuration values keep their original string/int form.
    """

    # ------------------------------------------------------------------
    # From Ashal / character sheet
    # ------------------------------------------------------------------
    classe: str
    attacco_magico: float = 0.0
    attacco_magico_con_maximize: float = 0.0
    probabilita_critico: float = 0.0
    danno_critico: float = 0.0
    maximize: float = 0.0
    polarize: float = 0.0
    danno_boss: float = 0.0
    adattamento: float = 0.0
    danno_sopra_50pct_hp: float = 0.0
    danno_sotto_50pct_hp: float = 0.0
    danno_sotto_100pct_hp: float = 0.0
    danno_continuo_3s: float = 0.0
    danno_abilita_forza: float = 0.0
    danno_abilita_coraggio: float = 0.0
    riduzione_ricarica_abilita_forza: float = 0.0
    riduzione_ricarica_abilita_coraggio: float = 0.0
    aumento_danno_tutte_abilita: float = 0.0

    # ------------------------------------------------------------------
    # From KOR config
    # ------------------------------------------------------------------
    titolo_principale: str = "Dogma"
    titolo_buff: str = "Concerto"
    atma: str = "Atma of the Stream"
    atma_rarita: str = "Unique"

    artefatto_slot1_colore: str = "Yellow"
    artefatto_slot1_pezzi: str = "5 Piece"
    artefatto_slot2_colore: str = "Yellow"
    artefatto_slot2_pezzi: str = "1 Piece or Not Equipped"

    campo_riferimento: str = "Default\n(2026-01-16)"

    pet_incoraggiamento: str = "N/A"
    pet_upgrade_soglia: str = "Above"
    pet_bonus1_tipo: str = "N/A"
    pet_bonus1_valore: float = 0.0
    pet_bonus2_tipo: str = "N/A"
    pet_bonus2_valore: float = 0.0

    incisione_oro_attacco_magico: float = 0.0
    incisione_oro_danno_abilita: float = 0.0
    incisione_oro_danno_critico: float = 0.0

    arma_tipo: str = "N/A"
    arma_livello_potenziamento: int = 0
    top_livello_potenziamento: int = 0
    bottom_livello_potenziamento: int = 0
    scarpe_livello_potenziamento: int = 0
    guanti_livello_potenziamento: int = 0

    set_effect: str = "N/A"
    god_buff: str = "N/A"

    accessorio_viso_basso: str = "N/A"   # <-- AGGIUNGI
    anello: str = "N/A"                   # <-- AGGIUNGI
    accessorio_volto: str = "N/A"
    accessori_impero_3pezzi: str = "N/A"
    orecchino_antenna: str = "N/A"

    buff_party_danno_critico: float = 0.0
    buff_party_danno_abilita: float = 0.0
    buff_party_attacco_fisico: float = 0.0
    buff_party_attacco_magico: float = 0.0

    # I46 / K46
    strength_share: float = 0.50
    bravery_share: float = 0.50

    # Additional fields explicitly passed by the caller.
    attacco_magico_arma: float = 0.0
    adattamento_iper: float = 0.0
    danno_condizionale_hp_bonus: float = 0.0
    reset_chance: float = 0.0

     # ============================================================
    # BUFF AMBIENTE / EVENTO (DA AGGIUNGERE!)
    # ============================================================
    furniture_buff: str = "N/A"
    elixir_buff: str = "N/A"
    event_buff: str = "N/A"
    support_buff: str = "N/A"
    potion_buff: str = "N/A"
    mark: str = "N/A"

    # ------------------------------------------------------------------
    # Internal compatibility aliases.
    # The calculator implementation can remain readable without changing
    # the public constructor used by the application.
    # ------------------------------------------------------------------

    @property
    def buff_face_top(self) -> str:
        return self.accessorio_volto
    
    @property
    def buff_face_bottom(self) -> str:
        return self.accessorio_viso_basso
    
    @property
    def buff_ring(self) -> str:
        return self.anello

    @property
    def atma_rarity(self) -> str:
        return self.atma_rarita

    @property
    def attack(self) -> float:
        return self.attacco_magico

    @property
    def attack_maximize(self) -> float:
        return self.attacco_magico_con_maximize

    @property
    def weapon_attack(self) -> float:
        return self.attacco_magico_arma

    @property
    def adaptation(self) -> float:
        return self.adattamento

    @property
    def hyper_adaptation(self) -> float:
        return self.adattamento_iper

    @property
    def critical_chance(self) -> float:
        return self.probabilita_critico

    @property
    def critical_damage(self) -> float:
        return self.danno_critico

    @property
    def boss_damage(self) -> float:
        return self.danno_boss

    @property
    def continuous_damage_3s(self) -> float:
        return self.danno_continuo_3s

    @property
    def damage_above_50(self) -> float:
        return self.danno_sopra_50pct_hp

    @property
    def damage_below_50(self) -> float:
        return self.danno_sotto_50pct_hp

    @property
    def damage_below_100(self) -> float:
        return self.danno_sotto_100pct_hp

    @property
    def damage_below_10n(self) -> float:
        return self.danno_condizionale_hp_bonus

    @property
    def strength_skill_damage(self) -> float:
        return self.danno_abilita_forza

    @property
    def bravery_skill_damage(self) -> float:
        return self.danno_abilita_coraggio

    @property
    def strength_cooldown_reduction(self) -> float:
        return self.riduzione_ricarica_abilita_forza

    @property
    def bravery_cooldown_reduction(self) -> float:
        return self.riduzione_ricarica_abilita_coraggio

    @property
    def all_skill_damage(self) -> float:
        return self.aumento_danno_tutte_abilita


    @property
    def party_crit_damage(self) -> float:
        return self.buff_party_danno_critico

    @property
    def party_skill_damage(self) -> float:
        return self.buff_party_danno_abilita

    @property
    def party_physical_attack(self) -> float:
        return self.buff_party_attacco_fisico

    @property
    def party_magical_attack(self) -> float:
        return self.buff_party_attacco_magico

    @property
    def top_enhancement(self) -> int:
        return self.top_livello_potenziamento

    @property
    def bottom_enhancement(self) -> int:
        return self.bottom_livello_potenziamento

    @property
    def gloves_enhancement(self) -> int:
        return self.guanti_livello_potenziamento

    @property
    def shoes_enhancement(self) -> int:
        return self.scarpe_livello_potenziamento

    @property
    def weapon_enhancement(self) -> int:
        return self.arma_livello_potenziamento

    @property
    def set_effect_name(self) -> str:
        return self.set_effect

    @property
    def god_buff_state(self) -> str:
        return self.god_buff

    @property
    def pet_mode(self) -> str:
        return self.pet_incoraggiamento

    @property
    def pet_threshold(self) -> str:
        return self.pet_upgrade_soglia

    @property
    def artifact_1_color(self) -> str:
        return self.artefatto_slot1_colore

    @property
    def artifact_1_pieces(self) -> str:
        return self.artefatto_slot1_pezzi

    @property
    def artifact_2_color(self) -> str:
        return self.artefatto_slot2_colore

    @property
    def artifact_2_pieces(self) -> str:
        return self.artefatto_slot2_pezzi

    @property
    def strength_share_input(self) -> float:
        return self.strength_share * 100.0

    @property
    def bravery_share_input(self) -> float:
        return self.bravery_share * 100.0

    @property
    def strength_bravery_application(self) -> str:
        # The caller currently exposes only I46/K46, so preserve the workbook's
        # default branch. If M46 is later exposed, add it here as a real field.
        return "Before STR/BRV DMG"

    @property
    def apply_share_adjustment(self) -> bool:
        return True

    @property
    def buff_face_top(self) -> str:
        return self.accessorio_volto

    @property
    def empire_accessories(self) -> str:
        return self.accessori_impero_3pezzi

    @property
    def antenna_earring(self) -> str:
        return self.orecchino_antenna

    @property
    def extra_stat_field(self) -> str:
        return self.campo_riferimento

    @property
    def adaptation_db(self) -> float:
        return 0.0

    @property
    def simulator_skill_uptime(self):
        return None

    @property
    def simulator_set_days(self):
        return None

    @property
    def simulator_set_stack_time(self):
        return None

    @property
    def simulator_earring_cast_interval(self):
        return None

    @property
    def simulator_extra_damage_interval(self):
        return None


@dataclass
class CalculationTrace:
    """Named intermediate values; useful for debugging Excel vs Python."""
    values: dict[str, Any]

    def __getitem__(self, key: str) -> Any:
        return self.values[key]


class KorCalculator:
    """Readable, dependency-preserving implementation of the E44 chain."""

    def __init__(self, table1: Mapping[str, Mapping[str, Any]] | None = None, table2: Mapping[str, float] | None = None, table3: Mapping[str, float] | None = None, table4: Mapping[str, float] | None = None):
        # The production class tables live in kor_calculator_tables.py.
        # Explicit arguments remain supported for tests/overrides.
        self.table1 = TABLE1 if table1 is None else table1
        self.table2 = TABLE2 if table2 is None else table2
        self.table3 = TABLE3 if table3 is None else table3
        self.table4 = TABLE4 if table4 is None else table4

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def calculate(self, char: CharacterInput) -> float:
        # return self.calculate_with_trace(char).values["calc_E44"]
        trace = self.calculate_with_trace(char)
        print("\n🔍 TRACE COMPLETO (TUTTI I VALORI)")
        print("=" * 80)
        for key in sorted(trace.values.keys()):
            value = trace.values[key]
            if isinstance(value, (int, float)):
                print(f"{key:30} = {value:.10f}")
            else:
                print(f"{key:30} = {value}")
        return trace.values["calc_E44"]

    def calculate_with_trace(self, char: CharacterInput) -> CalculationTrace:
        t: dict[str, float] = {}
        s = t.__setitem__

        cls = char.classe
        c = lambda key, default=0.0: class_value(self.table1, cls, key, default)

        # ================================================================
        # <계산기>!E5:E6 / attack base
        # ================================================================

        
        calc_E5 = cls
        calc_E6 = self._attack_type(cls)
        s("calc_E5", calc_E5)
        s("calc_E6", calc_E6)

        calc_B18 = char.attack
        calc_B19 = char.attack
        calc_E19 = calc_B18
        calc_E20 = calc_B19
        calc_E33 = calc_E19
        calc_E34 = calc_E20

        # ================================================================
        # Critical chance chain Q20:Q50
        # ================================================================
        calc_Q20 = char.critical_chance
        calc_Q30 = c("5")
        calc_Q31 = c("6")
        calc_Q32 = c("7")
        calc_Q33 = c("18")
        calc_Q34 = c("8")
        calc_Q35 = c("9")
        calc_Q37 = ADAPTATION_DB_CRIT.get(char.campo_riferimento, 0.0)

        # Yellow 2-piece artifact
        calc_Q25 = 0.08 if self._has_artifact(char, "Yellow", "2+") else 0.0

        # Party crit chance additions from furniture/event/support.
        party = self._party_buffs(char)
        calc_Q22 = party["crit_chance"]
        calc_Q23 = party["crit_chance_2"]

        calc_Q38 = (
            ((calc_Q20 - 0.86) * 2.5 + 1.05) if calc_Q20 >= 0.86 else
            ((calc_Q20 - 0.68) * (5 / 3) + 0.75) if calc_Q20 >= 0.68 else
            ((calc_Q20 - 0.40) * 1.25 + 0.40) if calc_Q20 >= 0.40 else
            calc_Q20
        ) + calc_Q22 + calc_Q23 + calc_Q30

        calc_Q39 = (
            calc_Q38 if calc_Q38 <= 0.40 else
            ((calc_Q38 - 0.40) * 0.8 + 0.40) if calc_Q38 <= 0.75 else
            ((calc_Q38 - 0.75) * 0.6 + 0.68) if calc_Q38 <= 1.05 else
            ((calc_Q38 - 1.05) * 0.4 + 0.86) if calc_Q38 <= 1.40 else
            1.0
        )

        calc_Q24 = (char.bottom_enhancement + 2) / 100
        calc_Q26 = self._pet_encouragement_strength(char)
        calc_Q27 = self._pet_encouragement_average_probability(char)
        calc_Q28 = self._gold_imprint(char, "Critical Damage")
        calc_Q29 = self._support_party_multiplier(char, "crit_damage") - 1.0
        if char.set_effect_name == "Exascale Compute (Red)" or char.set_effect_name == "Exascale Cycle (Blue)":
            calc_Q29 = 0.1
        
        calc_Q40 = (1 + calc_Q24) * (1 + calc_Q25) * (1 + calc_Q31) - 1
        calc_Q41 = calc_Q32 - calc_Q37
        calc_Q42 = clamp(calc_Q39 * (1 + calc_Q40) + calc_Q41, 0.0, 1.0)
        calc_Q43 = calc_Q39 * (1 + calc_Q40) * (1 + calc_Q26) - calc_Q39 * (1 + calc_Q40)
        calc_Q44 = (
            calc_Q42 + calc_Q43 * calc_Q27
            if calc_Q42 <= 1 - calc_Q43
            else calc_Q42 + (1 - calc_Q42) * calc_Q27
        )

        # Workbook: (1-Q44)*class_special + Q44
        class_crit_special = self._class_crit_special(cls)
        calc_Q45 = (1 - calc_Q44) * class_crit_special + calc_Q44

        atma_crit_multiplier = self._atma_crit_multiplier(char)
        calc_Q36 = (c("20") + 1) * atma_crit_multiplier - 1
        calc_Q46 = calc_Q33 * (
            (1 + calc_Q28)
            * (1 + calc_Q29)
            * (1 + calc_Q36)
        ) - calc_Q33
        calc_Q47 = calc_Q21 if False else char.critical_damage
        calc_Q47 = calc_Q47 + calc_Q34 + calc_Q46 + (calc_Q33 - 1.50)
        calc_Q48 = calc_Q35
        calc_Q49 = calc_Q47 * (1 + calc_Q48)
        calc_Q50 = calc_Q45 * calc_Q49 + (1 - calc_Q45)

        # ================================================================
        # Maximize V20:V32
        # ================================================================
        calc_V20 = char.maximize
        calc_V21 = party["maximize"]
        calc_V22 = (char.shoes_enhancement / 100) + 0.02
        calc_V23 = calc_Q25
        calc_V24 = c("10")
        calc_V25 = c("11")
        calc_V26 = c("12")

        calc_V27 = (
            calc_V20 if calc_V20 < 0.40 else
            (calc_V20 - 0.40) * 4 / 3 + 0.40 if calc_V20 < 0.70 else
            (calc_V20 - 0.70) * 2 + 0.80 if calc_V20 < 0.90 else
            (calc_V20 - 0.90) * 4 + 1.20
        ) + calc_V21 + calc_V24

        calc_V28 = (
            calc_V27 if calc_V27 < 0.40 else
            (calc_V27 - 0.40) * 0.75 + 0.40 if calc_V27 < 0.80 else
            (calc_V27 - 0.80) * 0.5 + 0.70 if calc_V27 < 1.20 else
            (calc_V27 - 1.20) * 0.25 + 0.90 if calc_V27 < 1.60 else
            1.0
        )
        calc_V29 = min(
            1.0,
            calc_V28
            * (1 + calc_V25)
            * (1 + calc_V22)
            * (1 + calc_V23)
            + calc_V26
        )
        maximize_width = 2 * (char.attack_maximize - char.attack)
        calc_V30 = maximize_width
        calc_V31 = calc_V30 * 0.5 * min(calc_V29, 1.0)
        base_attack = calc_E19 if calc_E6 == "Physical" else calc_E20
        calc_V32 = (base_attack + calc_V31) / base_attack - 1 if base_attack else 0.0

        # ================================================================
        # Other direct multipliers V38:V50 / Z24
        # ================================================================
        calc_V38 = char.all_skill_damage
        calc_V39 = calc_V38
        calc_V43 = char.polarize
        calc_V44 = min(calc_V43, 0.60)
        calc_V48 = char.continuous_damage_3s
        calc_V50 = calc_V48 * self._extra_damage_correction(char)

        calc_Z19 = char.boss_damage
        calc_Z20 = 0.025
        calc_Z21 = c("13")
        calc_Z22 = self._gold_imprint(char, "Boss Damage")
        calc_Z23 = party["boss_final_damage"]
        calc_Z24 = calc_Z19 + calc_Z20 + calc_Z21 + calc_Z22 + calc_Z23

        # ================================================================
        # STR / BRV skill share: advanced calculator Q14:R17
        # ================================================================
        adv = self._skill_share(char)
        calc_AD19 = adv["primary_line"]
        if calc_AD19 == "Bravery":
            calc_AD19 = "초월한"
        elif calc_AD19 == "Strength":
            calc_AD19 = "강렬한"
        s("calc_AD19", calc_AD19)
        calc_AD20 = char.strength_skill_damage + self._immortal_skill_bonus(char, "strength")
        calc_AD21 = char.bravery_skill_damage + self._immortal_skill_bonus(char, "bravery")
        calc_AD22 = c("14")
        calc_AD23 = c("15")
        calc_AD24 = calc_AD20 + calc_AD22
        calc_AD25 = calc_AD21 + calc_AD23
        calc_AD9 = adv["primary_share"]
        calc_AD10 = 1 - calc_AD9
        calc_AD11 = 0
        calc_AD26 = 0.0
        # NOTE: the workbook's AD11 term is multiplied by AD11, not zero.
        # Re-evaluate it exactly below.
        # AD15 = "초월한" (Bravery)
        # AD16 = "강렬한" (Strength)

        calc_AD27 = (
            (calc_AD24 if calc_AD19 == "강렬한" else calc_AD25) * calc_AD9
            + (calc_AD25 if calc_AD19 == "강렬한" else calc_AD24) * calc_AD10
            + (calc_AD21 if calc_AD19 == "초월한" else calc_AD20) * calc_AD11
        )
        calc_AD28 = calc_AD27

        # ================================================================
        # HP damage AL19:AL46
        # ================================================================
        calc_AL19 = char.damage_above_50
        calc_AL20 = char.damage_below_50
        calc_AL21 = char.damage_below_100
        calc_AL22 = char.damage_below_10n
        calc_AL23 = 0.0
        calc_AL13 = c("21")
        calc_AL14 = c("22")
        calc_AL15 = calc_AL13 + calc_AL14

        calc_AL24 = (
            (((calc_AL22 * (10 * calc_AL22 - 0.50) / 0.50) + 1) * (1 + calc_AL19) - 1)
            if calc_AL22 > 0.05 else calc_AL19
        )
        calc_AL24 = (1 + calc_AL24) * (1 + calc_AL21) - 1

        calc_AL25 = (
            (((10 * calc_AL22 * calc_AL22 * 2 + calc_AL23 * 0.6 + 1) * (1 + calc_AL20) - 1)
             if calc_AL22 <= 0.05 else
             ((calc_AL20 + 1) * (1 + calc_AL22 + calc_AL23 * 0.6) - 1))
        )
        calc_AL25 = (1 + calc_AL25) * (1 + calc_AL21) - 1
        calc_AL26 = (((1 + calc_AL24) * calc_AL13 + (1 + calc_AL25) * calc_AL14) / calc_AL15 - 1) if calc_AL15 else 0.0

        calc_AL43 = (1 + calc_AL24) / (2 + calc_AL24 + calc_AL25)
        calc_AL44 = (1 + calc_AL25) / (2 + calc_AL24 + calc_AL25)
        meta = cls == "Metamorphy"
        calc_AL45 = (0.10 * calc_AL43 + 0.20 * calc_AL44) if meta else 0.0
        weapon_attack_percent = (char.weapon_attack / (char.attack if char.attack else 1.0)) if char.attack else 0.0
        # Workbook E25/E26 use weapon attack / maximize-width helper cells.
        e21 = 2 * (char.attack_maximize - char.attack)
        e22 = e21
        e23 = char.weapon_attack * 1.1
        e24 = e23
        e25 = 1.0 if e23 == 0 else e21 / e23 - 1.0
        e26 = 1.0 if e24 == 0 else e22 / e24 - 1.0
        calc_AL46 = (((1 + calc_AL45 + (e25 if calc_E6 == "Physical" else e26)) / (1 + (e25 if calc_E6 == "Physical" else e26))) - 1) + 1 if meta else 1.0

        # ================================================================
        # Skill final-damage AP19:AP45
        # ================================================================
        skill_uptime = self._skill_uptime(char, adv, calc_AD19)
        ap = self._skill_damage_chain(
            char=char,
            cls=cls,
            party=party,
            class_value=c,
            skill_uptime=skill_uptime,
            e25=e25,
            e26=e26,
        )
        calc_AP45 = ap["AP45"]

        # ================================================================
        # Adaptation AT19:AT32
        # ================================================================
        calc_AT19 = char.adaptation
        calc_AT20 = party["adaptation"]
        calc_AT21 = party["adaptation_elixir"]
        calc_AT22 = char.hyper_adaptation
        calc_AT23 = min(calc_AT19 + calc_AT20 + calc_AT21, 0.60) + calc_AT22
        calc_AT24 = ADAPTATION_DB_ADAPT.get(char.campo_riferimento, 0.0)
        if calc_AT24 == 0.0:
            calc_AT24 = lookup(ADAPTATION_DB_ADAPT, char.extra_stat_field, 0.0)
        calc_AT25 = (1 - max(calc_AT24 - calc_AT23, 0.0)) / (1 - calc_AT24) - 1 if calc_AT24 < 1 else 0.0
        # AT29: aumento danno con adattamento 55% (riferimento)
        calc_AT29 = (1 - max(calc_AT24 - 0.55, 0.0)) / (1 - calc_AT24) - 1 if calc_AT24 < 1 else 0.0

        # AT31: fattore di correzione potenza
        # (550% = 5.5, quindi 5.5 + 1 = 6.5)
        calc_AT31 = (5.5 + 1) / (1 + calc_AT29)  # = 6.5 / (1 + AT29)

        # AT32: aumento finale di potenza da adattamento
        calc_AT32 = (calc_AT25 + 1) * calc_AT31 - 1

        # ================================================================
        # Attack correction AB4:AB7
        # ================================================================
        calc_AA4 = (e25 if calc_E6 == "Physical" else e26) + calc_AL45
        calc_AB4 = ((1 + calc_AA4 + 0.01) / (1 + calc_AA4)) - 1
        attack_buff = ap["attack_buff_percent"]
        calc_AB5 = attack_buff
        calc_AB6 = calc_AB5 * 100
        calc_AB7 = (calc_AB4 if calc_AB5 else 1.0) * calc_AB6 + 1

        # ================================================================
        # Final E44
        # ================================================================
        power_constant = self._power_constant(char, adv, calc_AD19, c)
        final_attack = calc_E33 if calc_E6 == "Physical" else calc_E34

        calc_E44 = (
            final_attack
            * calc_Q50
            * (1 + calc_V32)
            * (1 + calc_V39)
            * (1 + calc_V44)
            * (1 + calc_V50)
            * (1 + calc_Z24)
            * (1 + calc_AD28)
            * (1 + 0.0)  # AH25
            * (1 + calc_AL26)
            * (1 + 0.0)  # AL36
            * (1 + 0.0)  # AL40
            * (1 + calc_AP45)
            * (1 + calc_AT32)
            * calc_AB7
            * power_constant
            * calc_AL46
        )

        # Named trace. Keep the same cell names used by the workbook.
        for name, value in locals().copy().items():
            if name.startswith("calc_") and isinstance(value, (int, float)):
                s(name, float(value))
        print(power_constant)
        print(final_attack)
        for _ap_name, _ap_value in ap.items():
            if isinstance(_ap_value, (int, float)):
                s(f"calc_{_ap_name}", float(_ap_value))
        print(calc_Q50)
        print(calc_V32)
        print(calc_V39)
        print(calc_V44)
        print(calc_V50)
        print(calc_Z24)
        print( calc_AD28)
        print(0) #AH25
        print(calc_AL26)
        print(0) #AL36
        print(0) #AL40
        print(calc_AP45)
        print(calc_AT32)
        print(calc_AB7)

        return CalculationTrace(t)

    # ------------------------------------------------------------------
    # Workbook table / lookup helpers
    # ------------------------------------------------------------------
    def _attack_type(self, classe: str) -> str:
        value = class_value(self.table1, classe, "2", 0.0)
        if isinstance(value, str):
            v = value.lower()
            if "fis" in v or "physical" in v:
                return "Physical"
            return "Magical"
        # Existing TABLE1 uses the strings directly; this fallback is only for malformed rows.
        return "Magical"

    def _has_artifact(self, char: CharacterInput, color: str, pieces: str) -> bool:
        slots = [
            (char.artifact_1_color, char.artifact_1_pieces),
            (char.artifact_2_color, char.artifact_2_pieces),
        ]
        if pieces == "2+":
            return any(c == color and p != "1 Piece or Not Equipped" for c, p in slots)
        if pieces == "5":
            return any(c == color and p == "5 Piece" for c, p in slots)
        return False

    def _class_crit_special(self, classe: str) -> float:
        # <계산기>!Q45 = (1-Q44)*VLOOKUP(<Main>!C6,<직업별 특이사항>!C:I,7,0)+Q44.
        # This is the old TABLE3 in the user's implementation.
        return float(self.table3.get(classe, 0.0) or 0.0)

    def _party_buffs(self, char: CharacterInput) -> dict[str, float]:
        furniture = FURNITURE_BUFFS.get(char.furniture_buff, FURNITURE_BUFFS["N/A"])
        elixir = ELIXIR_BUFFS.get(char.elixir_buff, ELIXIR_BUFFS["N/A"])
        event = EVENT_BUFFS.get(char.event_buff, EVENT_BUFFS["N/A"])
        support = SUPPORT_BUFFS.get(char.support_buff, SUPPORT_BUFFS["N/A"])
        potion = POTION_FINAL_DAMAGE.get(char.potion_buff, 1)
        mark = MARK_FINAL_DAMAGE.get(char.mark, 1.0)

        return {
            "crit_chance": furniture["crit"] + event["crit"],
            "crit_chance_2": elixir["crit"] + support["crit"],
            "maximize": furniture["maximize"] + event["maximize"] + support["maximize"],
            "boss_final_damage": furniture["boss"] + elixir["boss"] + event["boss"],
            "adaptation": elixir["adaptation"] + event["adaptation"],
            "adaptation_elixir": elixir["adaptation_elixir"],
            "attack_percent": elixir["attack"] + event["attack"],
            "crit_damage": support["crit_damage"],
            "final_damage": potion * support["final"] * mark,
            "potion_final": potion,
            "mark_final": mark,
        }

    def _support_party_multiplier(self, char: CharacterInput, key: str) -> float:
        tmp=0
        exascale = char.set_effect_name
        if(exascale == "Exascale Restore (Green)" and key == "attack"):
            tmp=1.1
           
        return max(tmp,SUPPORT_BUFFS.get(char.support_buff, SUPPORT_BUFFS["N/A"]).get(key, 1.0))

    def _gold_imprint(self, char: CharacterInput, target: str) -> float:
        """Gold engraving contribution from the public CharacterInput fields."""
        
        # Costanti dal workbook
        M19 = 0.85
        M20 = 0.85
        M21 = 0.85
        M22 = 1.0
        M23 = 1.0
        M24 = 1.0
        
        # Mappa dei target
        target_map = {
            "Physical Attack Power Increase (%)": "Physical Attack",
            "Magical Attack Power Increase (%)": "Magical Attack",
            "All Skill Dmg Increase (%)": "All Skill Damage",
            "Critical Damage (%)": "Critical Damage",
            "Boss Damage (%)": "Boss Damage",
        }
        target = target_map.get(target, target)
        
        # I valori delle incisioni
        gold_values = [
            (char.incisione_oro_attacco_magico, "Magical Attack"),
            (char.incisione_oro_danno_abilita, "All Skill Damage"),
            (char.incisione_oro_danno_critico, "Critical Damage"),
        ]
        
        # Se il target è Critical Damage, calcola come Excel
        if target == "Critical Damage":
            # Usa M28 (che è il valore dell'incisione)
            value = char.incisione_oro_danno_critico
            # Applica la formula M31 = M19 * M22 * M25 * M28
            # M25 è la lookup per "Critical Damage"
            return value * 0.85 * 1.0 * 0.25/100  # = 0.010625 per 5%
        
        if target in {"Physical Attack", "Magical Attack"}:
            return char.incisione_oro_attacco_magico * 0.85 * 1.0 * 0.25 /100
        
        if target == "All Skill Damage":
            return char.incisione_oro_danno_abilita * 0.85 * 1.0 * 0.25/100
        
        if target == "Boss Damage":
            return 0.0
        
        return 0.0

    def _pet_encouragement_strength(self, char: CharacterInput) -> float:
        # <계산기>!Q26 = I35 = 65.2%.
        return 0.652

    def _pet_encouragement_average_probability(self, char: CharacterInput) -> float:
        # Q27 = I33. Calcola la probabilità media di Incoraggiamento.
        # Accetta sia "Buff" che "In Use" come pet attivo
        if char.pet_mode not in ["Buff", "In Use"]:
            return 0.0
        
        # Valori dal workbook
        base_cooldown = 180.0
        base_duration = 24.0
        cooldown_reduction = 1/3
        duration_increase = 0.5
        
        # Bonus da pet_bonus (valori in % -> converti in decimale)
        if char.pet_bonus1_tipo == "Encourage Cooldown Decrease":
            cooldown_reduction += char.pet_bonus1_valore / 100.0
        if char.pet_bonus2_tipo == "Encourage Cooldown Decrease":
            cooldown_reduction += char.pet_bonus2_valore / 100.0
        if char.pet_bonus1_tipo == "Encourage Duration Increase":
            duration_increase += char.pet_bonus1_valore / 100.0
        if char.pet_bonus2_tipo == "Encourage Duration Increase":
            duration_increase += char.pet_bonus2_valore / 100.0
        
        effective_cooldown = base_cooldown * (1 - cooldown_reduction)
        effective_duration = base_duration * (1 + duration_increase)
        
        if effective_cooldown > 0:
            return effective_duration / effective_cooldown
        
        return 0.0

    def _atma_crit_multiplier(self, char: CharacterInput) -> float:
        # Q36 uses the Forest-specific Atma bonus. Other Atmas contribute 1.0 here.
        if char.atma != "Atma of Forest":
            return self._ring_crit_multiplier(char)
        return self._ring_crit_multiplier(char) * (1 + self._atma_effect(char, "Forest"))

    def _ring_crit_multiplier(self, char: CharacterInput) -> float:
        # <계산기>!R54/R55.
        # R54 = 1.012 only when G31 is Equipped; R55 = Maestro Halo bonus only.
        r54 = 1.012 if char.empire_accessories == "Equipped" else 1.0
        r55 = 1.02 if char.buff_face_top == "Maestro Halo" else 1.0
        return r54 * r55

    def _atma_effect(self, char: CharacterInput, atma_key: str) -> float:
        return ATMA_EFFECT_BY_RARITY.get(atma_key, {}).get(char.atma_rarity, 0.0)

    def _skill_share(self, char: CharacterInput) -> dict[str, Any]:
        q14 = char.strength_share_input
        r14 = char.bravery_share_input
        total = q14 + r14
        q15 = q14 / total if total else SKILL_SHARE_DEFAULTS["strength"]
        r15 = r14 / total if total else SKILL_SHARE_DEFAULTS["bravery"]
        if char.strength_bravery_application == "After STR/BRV DMG":
            q16 = q15 / (1 + char.strength_skill_damage)
            r16 = r15 / (1 + char.bravery_skill_damage)
        else:
            q16, r16 = q15, r15
        total2 = q16 + r16
        q17 = q16 / total2 if total2 else SKILL_SHARE_DEFAULTS["strength"]
        r17 = r16 / total2 if total2 else SKILL_SHARE_DEFAULTS["bravery"]
        primary = "Bravery" if r17 > q17 else "Strength"
        r10 = 0.85 if primary == "Bravery" else 0.35
        r11 = 1 - r10
        if char.apply_share_adjustment:
            t10, t11 = r17, q17
        else:
            t10, t11 = r10, r11
        p22 = t10 if primary == "Bravery" else t11
        return {
            "strength": q17,
            "bravery": r17,
            "primary_line": primary,
            "primary_share": p22,
            "t10": t10,
            "t11": t11,
            "r10": r10,
            "r11": r11,
        }

    def _skill_uptime(self, char: CharacterInput, adv: dict[str, Any], primary_line: str) -> float:
        # 1. Cap massimo per cooldown reduction
        cap = 0.24 if char.classe == "Gembliss" else 0.35
        
        # 2. Strength e Bravery CDR con cap
        strength_cd = min(char.strength_cooldown_reduction, cap)
        bravery_cd = min(char.bravery_cooldown_reduction, cap)
        
        # 3. Tassi di utilizzo base (inverso del CDR)
        strength_rate = 1 / (1 - strength_cd) if strength_cd < 1 else 1.0
        bravery_rate = 1 / (1 - bravery_cd) if bravery_cd < 1 else 1.0
        
        # 4. Probabilità media di reset cooldown (AL30)
        # AL30 = reset_chance + 8% se Exascale Blue (순환) è equipaggiato
        reset_chance = char.reset_chance
        if char.set_effect_name == "Exascale Cycle (Blue)":
            reset_chance += 0.08
        reset_multiplier = 1 / (1 - reset_chance) if reset_chance < 1 else 1.0
        
        # 5. Accelerazione ciclo (AX33) - solo se Exascale Blue
        cycle_acceleration = 1.0
        if char.set_effect_name == "Exascale Cycle (Blue)":
            # AX13 = 1, AX6 = 0.5, quindi AX33 = 1 + 1*0.2*0.5 = 1.10
            cycle_acceleration = 1.10  # AX33 + 1
        
        # 6. Tasso di utilizzo finale per Strength e Bravery
        strength_final = strength_rate * cycle_acceleration * reset_multiplier
        bravery_final = bravery_rate * cycle_acceleration * reset_multiplier
        
        # 7. Weighted average basato sulle share
        primary_share = adv["primary_share"]
        secondary_share = 1 - primary_share
        
        if primary_line == "Bravery":
            raw = bravery_final * primary_share + strength_final * secondary_share
        else:
            raw = strength_final * primary_share + bravery_final * secondary_share
        
        # 8. Applica correzione K (0.24)
        # AP40 = (AY38 - 1) * 0.24 + 1
        return (raw - 1) * 0.24 + 1

    def _skill_damage_chain(self, *, char: CharacterInput, cls: str, party: dict[str, float], class_value, skill_uptime: float, e25: float, e26: float) -> dict[str, float]:
        # AP20/AP21/AP22: selected top/bottom/ring buff item effects.
        ap20 = lookup(TOP_ITEM_BONUS, char.buff_face_top, 0.0)
        ap21 = lookup(BOTTOM_ITEM_BONUS, char.buff_face_bottom, 0.0)
        ap22 = lookup(RING_ITEM_BONUS, char.buff_ring, 0.0)

        ap23 = MAIN_TITLE_BONUS.get(char.titolo_principale, 0.0) if char.titolo_principale == "The Setting Sun" else 0.0
        ap24 = 0.15 if char.titolo_principale == "Black and White" else 0.0
        ap25 = 0.18 if char.titolo_principale == "Natural Flow" else 0.0
        ap26 = 0.25 if char.titolo_principale == "Dogma" else 0.0

        ap27 = self._pet_skill_damage_bonus(char)
        ap28 = self._skill_environment_final(char)
        ap29 = 0.05 if char.god_buff_state == "Activated" else 0.0
        ap30 = party["final_damage"]
        ap31 = (char.top_enhancement + 2) / 100
        ap32 = 0.04 if self._has_artifact(char, "Yellow", "5") else 0.0
        ap33 = 0.0
        ap34 = self._gold_imprint(char, "Physical Attack" if self._attack_type(cls) == "Physical" else "Magical Attack")
        ap35 = self._gold_imprint(char, "All Skill Damage")
        ap36 = self._support_party_multiplier(char, "skill_damage") - 1.0
        ap37 = self._support_party_multiplier(char, "attack") - 1.0
        ap38 = 0.0
        ap39 = self._set_effect_bonus(char)
        ap40 = skill_uptime
        ap41 = self._set_effect_skill_bonus(char)
        ap42 = self._atma_final_multiplier(char)
        ap43 = self._title_buff_multiplier(cls, char.titolo_buff)

        ap45 = (
            (1 + ap19) if False else 1
        )
        factors = [
            1 + ap20, 1 + ap21, 1 + ap22, 1 + ap23, 1 + ap24, 1 + ap25, 1 + ap26,
            1 + ap27, 1 + ap28, 1 + ap29, ap30 , 1 + ap31, 1 + ap32,
            1 + ap33, 1 + ap34, 1 + ap35, 1 + ap36, 1 + ap37, 1 + ap38,
            1 + ap39, 1 + ap41,
        ]
        ap45 = 1
        for factor in factors:
            ap45 *= factor
        ap45 *= ap40 * ap42 * ap43
        ap45 -= 1

        return {
            "AP45": ap45,
            "AP20": ap20, "AP21": ap21, "AP22": ap22, "AP23": ap23,
            "AP24": ap24, "AP25": ap25, "AP26": ap26, "AP27": ap27,
            "AP28": ap28, "AP29": ap29, "AP30": ap30 - 1,
            "AP31": ap31, "AP32": ap32, "AP34": ap34, "AP35": ap35,
            "AP36": ap36, "AP37": ap37, "AP39": ap39, "AP40": ap40,
            "AP41": ap41, "AP42": ap42, "AP43": ap43,
            "attack_buff_percent": party["attack_percent"],
        }

    def _pet_skill_damage_bonus(self, char: CharacterInput) -> float:
        # <계산기>!AP27 = I34 * I36. Default pet values are 0 unless Buff mode is active.
        if char.pet_mode not in ["Buff", "In Use"] or char.pet_threshold != "Above":
            return 0.0
        return 0.07  # 7% fisso come in Excel

    def _skill_environment_final(self, char: CharacterInput) -> float:
        # AP28 = GD21 * GS19 * FT21 - 1.
        elixir = ELIXIR_BUFFS.get(char.elixir_buff, ELIXIR_BUFFS["N/A"])["final"]
        event = EVENT_BUFFS.get(char.event_buff, EVENT_BUFFS["N/A"])["final"]
        furniture = FURNITURE_BUFFS.get(char.furniture_buff, FURNITURE_BUFFS["N/A"])["final"]
        return elixir * event * furniture - 1.0

    def _set_effect_bonus(self, char: CharacterInput) -> float:
        return SET_EFFECTS.get(char.set_effect_name, {}).get("skill", 0.0)

    def _set_effect_skill_bonus(self, char: CharacterInput) -> float:
        if(char.set_effect != "Exascale Cycle (Blue)"):
            return SET_EFFECTS.get(char.set_effect_name, {}).get("final", 0.0)
        AZ44 = 0
        if char.antenna_earring == "Equipped":
            AZ44 =1
        AX50 =0.08
        AX48 = 30
        AX46 = 1
        AX45 = char.reset_chance + 0.08
        AX47 = (AX46*100*(((AX45*100)+10)**2 + ((AX45*100)+5)**2))/(((AX45*100)+5)*((AX45*100)+10)*(2*(AX45*100)+15)) 
        AX49 = AX48/(AX47 +AX48)
        AP41 = AX50 * AX49* AZ44
        return AP41

    def _atma_final_multiplier(self, char: CharacterInput) -> float:
        effects = ATMA_TYPES.get(char.atma, "N/A")
        if effects == "Forest":
            return 1
        return 1 + ATMA_EFFECT_BY_RARITY.get(effects, {}).get(char.atma_rarity, 0.0)

    def _title_buff_multiplier(self, classe: str, title: str) -> float:
        bonus = lookup(TITLE_BUFF_BONUS, title, 0.0)
        received = class_value(self.table1, classe, "23", 0.0)
        # <교체 정보>!DL39: title uptime normalization with class received-damage modifier.
        return (1.3 * (1 + bonus) + received) / (1.3 + received)

    def _extra_damage_correction(self, char: CharacterInput) -> float:
        return 1.0

    def _immortal_skill_bonus(self, char: CharacterInput, kind: str) -> float:
        # Workbook keeps this at zero unless the special Immortal branch is active.
        return 0.0

    def _power_constant(self, char: CharacterInput, adv: dict[str, Any], primary_line: str, class_lookup) -> float:
        # <투력상수계산>!Y4 = PRODUCT(Q4:X4).
        # Q4:X4 are global calibration constants except X4, which comes from the
        # advanced STR/BRV correction. Keeping this explicit prevents another mystery
        # 0.091306... hardcode.
        
        # ================================================================
        # CLASS FACTOR 1 - <투력상수계산>!$O$4
        # ================================================================

        classe = char.classe

        # Costanti
        Q4 = POWER_CONSTANTS["Q4"]      # 0.102198223372405
        E4 = POWER_CONSTANTS["E4"]      # 1.2
        F4 = POWER_CONSTANTS["F4"]      # 0.9
        P10 = POWER_CONSTANTS["P10"]    # 0.85
        Q10 = POWER_CONSTANTS["Q10"]    # 0.35
        X11 = POWER_CONSTANTS["X11"]    # Boss Damage stat della classe (dipende dalla classe)
        W11 = POWER_CONSTANTS["W11"]    # Strength Skill Damage stat della classe (dipende dalla classe)

        r_to_w = (    POWER_CONSTANTS["R4"]
                    * POWER_CONSTANTS["S4"]
                    * POWER_CONSTANTS["T4"]
                    * POWER_CONSTANTS["U4"]
                    * POWER_CONSTANTS["V4"]
                    * POWER_CONSTANTS["W4"]
                )    
        # Determiniamo se N19 == M19
        n19_equals_m19 = (adv["primary_line"] == "Bravery")

        # V15 e V16
        if n19_equals_m19:
            v16 = E4
            v15 = F4
        else:
            v16 = F4
            v15 = E4

        # W15 e W16
        w15 = v15 / (1 + W11)
        w16 = v16 / (1 + X11)

        # V26, V27
        v26 = Q10 * (1 + F4) + (1 - Q10) * (1 + E4)
        v27 = P10 * (1 + E4) + (1 - P10) * (1 + F4)

        # W26, W27
        w26 = Q10 * (1 + F4 / (1 + W11)) + (1 - Q10) * (1 + E4 / (1 + X11))
        w27 = P10 * (1 + E4 / (1 + X11)) + (1 - P10) * (1 + F4 / (1 + W11))

        # V28, W28
        v28 = v27 / v26 if v26 != 0 else 1.0
        w28 = w27 / w26 if w26 != 0 else 1.0

        # V19, V20, V23
        v19 = Q10 * (1 + v16) + (1 - Q10) * (1 + v15) - 1
        v20 = P10 * (1 + v16) + (1 - P10) * (1 + v15) - 1
        v23 = adv["primary_share"] * (1 + v16) + (1 - adv["primary_share"]) * (1 + v15) - 1

        # X19, X20, X23
        x19 = Q10 * (1 + w16) + (1 - Q10) * (1 + w15) - 1
        x20 = P10 * (1 + w16) + (1 - P10) * (1 + w15) - 1
        x23 = adv["primary_share"] * (1 + w16) + (1 - adv["primary_share"]) * (1 + w15) - 1

        # W19, W20, W23, Y19, Y20, Y23
        w19 = v19 + 1
        w20 = v20 + 1
        w23 = v23 + 1

        # Y19, Y20, Y23 (quando N19 == M19, Y = W)
        y19 = x19 + 1
        y20 = x20 + 1
        y23 = x23 + 1

        # Calcolo V32 e W32
        if n19_equals_m19:
            v32 = w20 / w23 if w23 != 0 else 1.0
            w32 = y20 / y23 if y23 != 0 else 1.0
        else:
            v32 = (w19 + 1) * v28 / w23 if w23 != 0 else 1.0
            w32 = (y19 + 1) * w28 / y23 if y23 != 0 else 1.0

        # X32 = SE(classe = "Immortal", W32, V32)
        is_immortal = (classe == "Immortal")
        x32 = w32 if is_immortal else v32

        # O4 = Q4 * X32
        class_factor_1 = Q4 * x32* r_to_w

        #CLASS FACTOR 2
        O5 = ADAPTATION_DB_CRIT.get(char.campo_riferimento, 0.0)
        J37 = TABLE4.get(char.classe, 0.0)
        J8 = POWER_CONSTANTS["J8"]
        L68 =POWER_CONSTANTS["L68"]
        M37 = J8/J37

        L70 = (1.0-L68)*O5*(10.0/3.0) + L68

        class_factor_2 = M37*L70

        #CLASS FACTOR 2
        AB16 =1
        if(classe == "Metamorphy"):
            AB16 =0.985
        AB22 = 1
        if(char.atma == "Atma of Darkness"):
            AB22 = 0.96

        AB28 = 1
        if(char.set_effect_name == "Exascale Restore (Green)"):
            AB28 = 1.1333
        AB34 = 1
        if(char.atma == "Atma of Forest"):
            AB34 = self.table2.get(classe, 0.0)
        AB40 = 1
        if(char.atma != "N/A"):
            AB40 = 1.02354145342886

        class_factor_3 = AB16*AB22*AB28*AB34*AB40
        print(class_factor_1)
        print(class_factor_2)
        print(class_factor_3)

        return class_factor_1 * class_factor_2 * class_factor_3


__all__ = ["CharacterInput", "CalculationTrace", "KorCalculator"]
