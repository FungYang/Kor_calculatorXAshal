"""
data/classes.py

Classi di Elsword e relativi Party Buff.

Questo modulo contiene SOLO dati relativi alle classi.
Non contiene formule del calcolatore.

Struttura:

    CharacterClass
        |
        +--> CLASS_PARTY_BUFFS
                  |
                  +--> ClassPartyBuffs

Il calculator engine potrà quindi fare:

    buffs = get_class_party_buffs(CharacterClass.RUNE_MASTER)

senza conoscere direttamente i valori delle singole classi.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Final


# ============================================================
# CHARACTER CLASSES
# ============================================================

class CharacterClass(str, Enum):
    """
    Classi selezionabili dal calcolatore.

    I valori sono i nomi inglesi che verranno mostrati nella UI
    e utilizzati per identificare la classe.

    NOTA:
    Le vecchie denominazioni delle classi / job precedenti non
    vengono utilizzate come nomi principali perché il calculator
    lavora sulla classe attuale.
    """

    # --------------------------------------------------------
    # Elsword
    # --------------------------------------------------------

    KNIGHT_EMPEROR = "Knight Emperor"
    RUNE_MASTER = "Rune Master"
    IMMORTAL = "Immortal"
    GENESIS = "Genesis"

    # --------------------------------------------------------
    # Aisha
    # --------------------------------------------------------

    AETHER_SAGE = "Aether Sage"
    OZ_SORCERER = "Oz Sorcerer"
    METAMORPHY = "Metamorphy"
    LORD_AZOTH = "Lord Azoth"

    # --------------------------------------------------------
    # Rena
    # --------------------------------------------------------

    DAYBREAKER = "Daybreaker"
    ANEMOS = "Anemos"
    TWILIGHT = "Twilight"
    PROPHETESS = "Prophetess"

    # --------------------------------------------------------
    # Raven
    # --------------------------------------------------------

    FURIOUS_BLADE = "Furious Blade"
    RAGE_HEARTS = "Rage Hearts"
    OVERMIND_RAVEN = "Overmind"
    REVENANT = "Revenant"

    # --------------------------------------------------------
    # Eve
    # --------------------------------------------------------

    CODE_ESENCIA = "Code: Esencia"
    CODE_ULTIMATE = "Code: Ultimate"
    CODE_SARIEL = "Code: Sariel"
    CODE_ANTITHEUS = "Code: Antitheus"

    # --------------------------------------------------------
    # Chung
    # --------------------------------------------------------

    COMET_CRUSADER = "Comet Crusader"
    FATAL_PHANTOM = "Fatal Phantom"
    CENTURION = "Centurion"
    CELESTIA_CHUNG = "Celestia"

    # --------------------------------------------------------
    # Ara
    # --------------------------------------------------------

    APSARA = "Apsara"
    DEVI = "Devi"
    SHAKTI = "Shakti"
    SURYA = "Surya"

    # --------------------------------------------------------
    # Elesis
    # --------------------------------------------------------

    EMPIRE_SWORD = "Empire Sword"
    FLAME_LORD = "Flame Lord"
    BLOOD_QUEEN = "Blood Queen"
    ADRESTIA = "Adrestia"

    # --------------------------------------------------------
    # Add
    # --------------------------------------------------------

    DOOM_BRINGER = "Doom Bringer"
    DOMINATOR = "Dominator"
    MAD_PARADOX = "Mad Paradox"
    OVERMIND_ADD = "Overmind (Add)"

    # --------------------------------------------------------
    # Lu / Ciel
    # --------------------------------------------------------

    CATASTROPHE = "Catastrophe"
    INNOCENT = "Innocent"
    DIANGELION = "Diangelion"
    DEMERSIO = "Demersio"

    # --------------------------------------------------------
    # Rose
    # --------------------------------------------------------

    TEMPEST_BURSTER = "Tempest Burster"
    BLACK_MASSACRE = "Black Massacre"
    MINERVA = "Minerva"
    PRIME_OPERATOR = "Prime Operator"

    # --------------------------------------------------------
    # Ain
    # --------------------------------------------------------

    RICHTER = "Richter"
    BLUHEN = "Blühen"
    HERRSCHER = "Herrscher"
    OPFERUNG = "Opferung"

    # --------------------------------------------------------
    # Laby
    # --------------------------------------------------------

    ETERNITY_WINNER = "Eternity Winner"
    RADIANT_SOUL = "Radiant Soul"
    NISHA_LABYRINTH = "Nisha Labyrinth"
    TWINS_PICARO = "Twins Picaro"

    # --------------------------------------------------------
    # Noah
    # --------------------------------------------------------

    LIBERATOR = "Liberator"
    CELESTIA_NOAH = "Celestia (Noah)"
    NYX_PIETA = "Nyx Pieta"
    MORPHEUS = "Morpheus"

    # --------------------------------------------------------
    # Lithia
    # --------------------------------------------------------

    ACHLYS = "Achlys"
    AVARICE = "Avarice"
    RIPSE = "Ripse"
    MISHAP = "Mishap"

    # --------------------------------------------------------
    # Custom
    # --------------------------------------------------------

    CUSTOM_NO_BUFFS = "Custom / No Class Buffs"


# ============================================================
# PARTY BUFF DATA
# ============================================================

@dataclass(frozen=True, slots=True)
class ClassPartyBuffs:
    """
    Party Buff forniti dalla classe.

    Tutti i valori sono rappresentati come frazioni.

    Esempi:

        10%  -> 0.10
        12%  -> 0.12
        14.4% -> 0.144

    Questi valori NON sono ancora applicati al calcolo.

    Sono semplicemente i dati provenienti dalla tabella delle
    classi del workbook.
    """

    party_crit_dmg: float = 0.0
    party_skill_dmg: float = 0.0
    party_phys_atk: float = 0.0
    party_mag_atk: float = 0.0


# ============================================================
# CLASS PARTY BUFF TABLE
# ============================================================

CLASS_PARTY_BUFFS: Final[
    dict[CharacterClass, ClassPartyBuffs]
] = {

    # --------------------------------------------------------
    # Elsword
    # --------------------------------------------------------

    CharacterClass.KNIGHT_EMPEROR: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.144,
        party_mag_atk=0.00,
    ),

    CharacterClass.RUNE_MASTER: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.12,
    ),

    CharacterClass.IMMORTAL: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.GENESIS: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    # --------------------------------------------------------
    # Aisha
    # --------------------------------------------------------

    CharacterClass.AETHER_SAGE: ClassPartyBuffs(
        party_crit_dmg=0.08,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.14,
    ),

    CharacterClass.OZ_SORCERER: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.METAMORPHY: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.LORD_AZOTH: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.12,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Rena
    # --------------------------------------------------------

    CharacterClass.DAYBREAKER: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.ANEMOS: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.12,
        party_mag_atk=0.00,
    ),

    CharacterClass.TWILIGHT: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.PROPHETESS: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Raven
    # --------------------------------------------------------

    CharacterClass.FURIOUS_BLADE: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.RAGE_HEARTS: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.OVERMIND_RAVEN: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.12,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.REVENANT: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    # --------------------------------------------------------
    # Eve
    # --------------------------------------------------------

    CharacterClass.CODE_ESENCIA: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.10,
    ),

    CharacterClass.CODE_ULTIMATE: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.CODE_SARIEL: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.CODE_ANTITHEUS: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Chung
    # --------------------------------------------------------

    CharacterClass.COMET_CRUSADER: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.12,
        party_mag_atk=0.00,
    ),

    CharacterClass.FATAL_PHANTOM: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.CENTURION: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.12,
    ),

    CharacterClass.CELESTIA_CHUNG: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Ara
    # --------------------------------------------------------

    CharacterClass.APSARA: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.12,
        party_mag_atk=0.00,
    ),

    CharacterClass.DEVI: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.SHAKTI: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.SURYA: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Elesis
    # --------------------------------------------------------

    CharacterClass.EMPIRE_SWORD: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.14,
        party_mag_atk=0.00,
    ),

    CharacterClass.FLAME_LORD: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.BLOOD_QUEEN: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.ADRESTIA: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    # --------------------------------------------------------
    # Add
    # --------------------------------------------------------

    CharacterClass.DOOM_BRINGER: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.DOMINATOR: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.12,
    ),

    CharacterClass.MAD_PARADOX: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.OVERMIND_ADD: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Lu / Ciel
    # --------------------------------------------------------

    CharacterClass.CATASTROPHE: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.INNOCENT: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.DIANGELION: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.DEMERSIO: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.08,
        party_mag_atk=0.08,
    ),

    # --------------------------------------------------------
    # Rose
    # --------------------------------------------------------

    CharacterClass.TEMPEST_BURSTER: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.BLACK_MASSACRE: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.MINERVA: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.PRIME_OPERATOR: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.12,
    ),

    # --------------------------------------------------------
    # Ain
    # --------------------------------------------------------

    CharacterClass.RICHTER: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.BLUHEN: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.08,
        party_mag_atk=0.08,
    ),

    CharacterClass.HERRSCHER: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.OPFERUNG: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    # --------------------------------------------------------
    # Laby
    # --------------------------------------------------------

    CharacterClass.ETERNITY_WINNER: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.RADIANT_SOUL: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.08,
        party_mag_atk=0.08,
    ),

    CharacterClass.NISHA_LABYRINTH: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.TWINS_PICARO: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Noah
    # --------------------------------------------------------

    CharacterClass.LIBERATOR: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.CELESTIA_NOAH: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.NYX_PIETA: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.08,
        party_mag_atk=0.08,
    ),

    CharacterClass.MORPHEUS: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Lithia
    # --------------------------------------------------------

    CharacterClass.ACHLYS: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.AVARICE: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    CharacterClass.RIPSE: ClassPartyBuffs(
        party_crit_dmg=0.10,
        party_skill_dmg=0.00,
        party_phys_atk=0.10,
        party_mag_atk=0.00,
    ),

    CharacterClass.MISHAP: ClassPartyBuffs(
        party_crit_dmg=0.00,
        party_skill_dmg=0.10,
        party_phys_atk=0.00,
        party_mag_atk=0.10,
    ),

    # --------------------------------------------------------
    # Custom
    # --------------------------------------------------------

    CharacterClass.CUSTOM_NO_BUFFS: ClassPartyBuffs(),
}


# ============================================================
# HELPERS
# ============================================================

def get_class_party_buffs(
    character_class: CharacterClass,
) -> ClassPartyBuffs:
    """
    Restituisce i Party Buff della classe selezionata.

    Se per qualche motivo viene passata una classe non presente
    nella tabella, viene utilizzato CUSTOM_NO_BUFFS.
    """

    return CLASS_PARTY_BUFFS.get(
        character_class,
        CLASS_PARTY_BUFFS[CharacterClass.CUSTOM_NO_BUFFS],
    )


def get_all_classes() -> tuple[CharacterClass, ...]:
    """
    Restituisce tutte le classi disponibili per la UI.
    """

    return tuple(CharacterClass)


def get_class_display_name(
    character_class: CharacterClass,
) -> str:
    """
    Nome visualizzato nella UI.
    """

    return character_class.value


# ============================================================
# VALIDATION
# ============================================================

def validate_class_data() -> None:
    """
    Controllo interno per assicurarsi che ogni classe abbia
    una voce nella tabella dei buff.

    Viene utilizzato durante lo sviluppo/test.
    """

    missing = [
        character_class
        for character_class in CharacterClass
        if character_class not in CLASS_PARTY_BUFFS
    ]

    if missing:
        missing_names = ", ".join(
            character_class.value
            for character_class in missing
        )

        raise ValueError(
            f"Mancano i Party Buff per le seguenti classi: "
            f"{missing_names}"
        )


# ============================================================
# MODULE VALIDATION
# ============================================================

validate_class_data()


# ============================================================
# OPTIONAL PUBLIC EXPORTS
# ============================================================

__all__ = [
    "CharacterClass",
    "ClassPartyBuffs",
    "CLASS_PARTY_BUFFS",
    "get_class_party_buffs",
    "get_all_classes",
    "get_class_display_name",
    "validate_class_data",
]