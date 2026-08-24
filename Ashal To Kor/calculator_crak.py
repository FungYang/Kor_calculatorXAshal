from enum import Enum
from dataclasses import dataclass
from typing import Dict, Optional

# ============================================================
# 1. ENUM PER LA SELEZIONE DELLA CLASSE (<목록>!D9:P69)
# ============================================================

class CharacterClass(Enum):
    """Elenco delle classi selezionabili dalla tendina C6."""
    # Elsword
    KNIGHT_EMPEROR = "Knight Emperor / Lord Knight"
    RUNE_MASTER = "Rune Master / Rune Slayer"
    IMMORTAL = "Immortal / Executioner"
    GENESIS = "Genesis"

    # Aisha
    AETHER_SAGE = "Aether Sage / Elemental Master"
    OZ_SORCERER = "Oz Sorcerer / Void Princess"
    METAMORPHY = "Metamorphy / Dimension Witch"
    LORD_AZOTH = "Lord Azoth"

    # Rena
    DAYBREAKER = "Daybreaker / Grand Archer"
    ANEMOS = "Anemos / Wind Sneaker"
    TWILIGHT = "Twilight / Night Saver"
    PROPHETESS = "Prophetess"

    # Raven
    FURIOUS_BLADE = "Furious Blade / Blade Master"
    RAGE_HEARTS = "Rage Hearts / Reckless Fist"
    OVERMIND = "Overmind / Veteran Commander"
    REVENANT = "Revenant"

    # Eve
    CODE_ESENCIA = "Code: Esencia / Code: Empress"
    CODE_ULTIMATE = "Code: Ultimate / Code: Nemesis"
    CODE_SARIEL = "Code: Sariel / Code: Battle Seraph"
    CODE_ANTITHEUS = "Code: Antitheus"

    # Chung
    COMET_CRUSADER = "Comet Crusader"
    FATAL_PHANTOM = "Fatal Phantom"
    CENTURION = "Centurion"
    CELESTIA = "Celestia"

    # Ara
    APSARA = "Apsara"
    DEVISHINE = "Devi"
    SHAKTI = "Shakti"
    SURYA = "Surya"

    # Elesis
    EMPIRE_SWORD = "Empire Sword"
    FLAME_LORD = "Flame Lord"
    BLOOD_QUEEN = "Blood Queen"
    ADRESTIA = "Adrestia"

    # Add
    DOOM_BRINGER = "Doom Bringer"
    DOMINATOR = "Dominator"
    MAD_PARADOX = "Mad Paradox"
    OVERMIND_ADD = "Overmind (Add)"

    # Lu/Ciel
    CATASTROPHE = "Catastrophe"
    INNOCENT = "Innocent"
    DIANGELION = "Diangelion"
    DEMERSIO = "Demersio"

    # Rose
    TEMPEST_BURSTER = "Tempest Burster"
    BLACK_MASSACRE = "Black Massacre"
    MINERVA = "Minerva"
    PRIME_OPERATOR = "Prime Operator"

    # Ain
    RICHTER = "Richter"
    BLUHEN = "Blühen"
    HERRSCHER = "Herrscher"
    OPAT = "Opferung"

    # Laby
    ETERNITY_WINNER = "Eternity Winner"
    RADIANT_SOUL = "Radiant Soul"
    NIS_LABYRINTH = "Nisha Labyrinth"
    TWIN_PICARS = "Twins Picaro"

    # Noah
    LIBERATOR = "Liberator"
    CELESTIA_NOAH = "Celestia (Noah)"
    NYX_PIETA = "Nyx Pieta"
    MORPHEUS = "Morpheus"

    # Lithia
    GEMINI = "Achlys"
    AVARICE = "Avarice"
    ROSE_QUARTZ = "Ripse"
    MISHAP = "Mishap"

    CUSTOM_NO_BUFFS = "Custom / No Class Buffs"


@dataclass(frozen=True)
class ClassPartyBuffs:
    """Rappresenta i buff passivi associati a ciascuna classe (VLOOKUP in <목록>)."""
    class_name: str
    party_crit_dmg: float     # H11
    party_skill_dmg: float    # H12
    party_phys_atk: float     # H13
    party_mag_atk: float      # H14


# ============================================================
# 2. TABELLA COMPLETA DEI BUFF PER LE 60 CLASSI (<목록>!D9:P69)
# ============================================================

CLASS_BUFFS_TABLE: Dict[CharacterClass, ClassPartyBuffs] = {
    # Elsword
    CharacterClass.KNIGHT_EMPEROR: ClassPartyBuffs("Knight Emperor", 0.00, 0.10, 0.144, 0.00),
    CharacterClass.RUNE_MASTER: ClassPartyBuffs("Rune Master", 0.10, 0.00, 0.00, 0.12),
    CharacterClass.IMMORTAL: ClassPartyBuffs("Immortal", 0.00, 0.10, 0.10, 0.00),
    CharacterClass.GENESIS: ClassPartyBuffs("Genesis", 0.10, 0.00, 0.10, 0.00),

    # Aisha
    CharacterClass.AETHER_SAGE: ClassPartyBuffs("Aether Sage", 0.08, 0.00, 0.00, 0.14),
    CharacterClass.OZ_SORCERER: ClassPartyBuffs("Oz Sorcerer", 0.00, 0.10, 0.00, 0.10),
    CharacterClass.METAMORPHY: ClassPartyBuffs("Metamorphy", 0.10, 0.00, 0.00, 0.10),
    CharacterClass.LORD_AZOTH: ClassPartyBuffs("Lord Azoth", 0.00, 0.12, 0.00, 0.10),

    # Rena
    CharacterClass.DAYBREAKER: ClassPartyBuffs("Daybreaker", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.ANEMOS: ClassPartyBuffs("Anemos", 0.00, 0.10, 0.12, 0.00),
    CharacterClass.TWILIGHT: ClassPartyBuffs("Twilight", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.PROPHETESS: ClassPartyBuffs("Prophetess", 0.00, 0.10, 0.00, 0.10),

    # Raven
    CharacterClass.FURIOUS_BLADE: ClassPartyBuffs("Furious Blade", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.RAGE_HEARTS: ClassPartyBuffs("Rage Hearts", 0.00, 0.10, 0.10, 0.00),
    CharacterClass.OVERMIND: ClassPartyBuffs("Overmind", 0.00, 0.12, 0.10, 0.00),
    CharacterClass.REVENANT: ClassPartyBuffs("Revenant", 0.10, 0.00, 0.10, 0.00),

    # Eve
    CharacterClass.CODE_ESENCIA: ClassPartyBuffs("Code: Esencia", 0.00, 0.10, 0.10, 0.10),
    CharacterClass.CODE_ULTIMATE: ClassPartyBuffs("Code: Ultimate", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.CODE_SARIEL: ClassPartyBuffs("Code: Sariel", 0.10, 0.00, 0.00, 0.10),
    CharacterClass.CODE_ANTITHEUS: ClassPartyBuffs("Code: Antitheus", 0.00, 0.10, 0.00, 0.10),

    # Chung
    CharacterClass.COMET_CRUSADER: ClassPartyBuffs("Comet Crusader", 0.00, 0.10, 0.12, 0.00),
    CharacterClass.FATAL_PHANTOM: ClassPartyBuffs("Fatal Phantom", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.CENTURION: ClassPartyBuffs("Centurion", 0.00, 0.10, 0.00, 0.12),
    CharacterClass.CELESTIA: ClassPartyBuffs("Celestia", 0.10, 0.00, 0.00, 0.10),

    # Ara
    CharacterClass.APSARA: ClassPartyBuffs("Apsara", 0.00, 0.10, 0.12, 0.00),
    CharacterClass.DEVISHINE: ClassPartyBuffs("Devi", 0.10, 0.00, 0.00, 0.10),
    CharacterClass.SHAKTI: ClassPartyBuffs("Shakti", 0.00, 0.10, 0.10, 0.00),
    CharacterClass.SURYA: ClassPartyBuffs("Surya", 0.00, 0.10, 0.10, 0.10),

    # Elesis
    CharacterClass.EMPIRE_SWORD: ClassPartyBuffs("Empire Sword", 0.00, 0.10, 0.14, 0.00),
    CharacterClass.FLAME_LORD: ClassPartyBuffs("Flame Lord", 0.10, 0.00, 0.00, 0.10),
    CharacterClass.BLOOD_QUEEN: ClassPartyBuffs("Blood Queen", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.ADRESTIA: ClassPartyBuffs("Adrestia", 0.00, 0.10, 0.10, 0.00),

    # Add
    CharacterClass.DOOM_BRINGER: ClassPartyBuffs("Doom Bringer", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.DOMINATOR: ClassPartyBuffs("Dominator", 0.00, 0.10, 0.00, 0.12),
    CharacterClass.MAD_PARADOX: ClassPartyBuffs("Mad Paradox", 0.10, 0.00, 0.00, 0.10),
    CharacterClass.OVERMIND_ADD: ClassPartyBuffs("Overmind (Add)", 0.00, 0.10, 0.00, 0.10),

    # Lu/Ciel
    CharacterClass.CATASTROPHE: ClassPartyBuffs("Catastrophe", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.INNOCENT: ClassPartyBuffs("Innocent", 0.00, 0.10, 0.00, 0.10),
    CharacterClass.DIANGELION: ClassPartyBuffs("Diangelion", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.DEMERSIO: ClassPartyBuffs("Demersio", 0.00, 0.10, 0.08, 0.08),

    # Rose
    CharacterClass.TEMPEST_BURSTER: ClassPartyBuffs("Tempest Burster", 0.00, 0.10, 0.10, 0.00),
    CharacterClass.BLACK_MASSACRE: ClassPartyBuffs("Black Massacre", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.MINERVA: ClassPartyBuffs("Minerva", 0.00, 0.10, 0.00, 0.10),
    CharacterClass.PRIME_OPERATOR: ClassPartyBuffs("Prime Operator", 0.00, 0.10, 0.00, 0.12),

    # Ain
    CharacterClass.RICHTER: ClassPartyBuffs("Richter", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.BLUHEN: ClassPartyBuffs("Blühen", 0.00, 0.10, 0.08, 0.08),
    CharacterClass.HERRSCHER: ClassPartyBuffs("Herrscher", 0.10, 0.00, 0.00, 0.10),
    CharacterClass.OPAT: ClassPartyBuffs("Opferung", 0.00, 0.10, 0.10, 0.00),

    # Laby
    CharacterClass.ETERNITY_WINNER: ClassPartyBuffs("Eternity Winner", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.RADIANT_SOUL: ClassPartyBuffs("Radiant Soul", 0.00, 0.10, 0.08, 0.08),
    CharacterClass.NIS_LABYRINTH: ClassPartyBuffs("Nisha Labyrinth", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.TWIN_PICARS: ClassPartyBuffs("Twins Picaro", 0.00, 0.10, 0.00, 0.10),

    # Noah
    CharacterClass.LIBERATOR: ClassPartyBuffs("Liberator", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.CELESTIA_NOAH: ClassPartyBuffs("Celestia (Noah)", 0.00, 0.10, 0.00, 0.10),
    CharacterClass.NYX_PIETA: ClassPartyBuffs("Nyx Pieta", 0.00, 0.10, 0.08, 0.08),
    CharacterClass.MORPHEUS: ClassPartyBuffs("Morpheus", 0.10, 0.00, 0.00, 0.10),

    # Lithia
    CharacterClass.GEMINI: ClassPartyBuffs("Achlys", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.AVARICE: ClassPartyBuffs("Avarice", 0.00, 0.10, 0.00, 0.10),
    CharacterClass.ROSE_QUARTZ: ClassPartyBuffs("Ripse", 0.10, 0.00, 0.10, 0.00),
    CharacterClass.MISHAP: ClassPartyBuffs("Mishap", 0.00, 0.10, 0.00, 0.10),

    CharacterClass.CUSTOM_NO_BUFFS: ClassPartyBuffs("Custom / No Class Buffs", 0.00, 0.00, 0.00, 0.00),
}


# ============================================================
# 2. ENUMS PER TUTTE LE OPZIONI DEI MENU A TENDINA (D11:L35)
# ============================================================

class MainTitle(Enum):
    """G25: Titolo Principale"""
    NATURAL_FLOW = "Natural Flow"
    DOGMA = "Dogma"
    ATTACK_OF_STEEL_MACHINES = "Attack of Steel Machines"
    BLACK_AND_WHITE = "Black and White"
    THE_SETTING_SUN = "The Setting Sun"
    NIGHT_PARADE = "Night Parade of the White-Ghost"
    DARK_GAZE = "Dark Gaze"
    CONVERSE_WITH_FISTS = "Converse with Fists"
    HAPPY_TRAIN_RIDE = "Happy Train Ride"
    SURVIVAL_OF_THE_COLD = "Survival of the Cold"
    PIERCE_THE_HEAVENS = "Pierce the Heavens"
    SHADOWS_DESCENT = "Shadow's Descent"
    GUARDIAN_SECRET_SPACE = "Guardian of Secret Closed Space"
    BERSERKER = "Berserker"
    SACRIFICE = "Sacrifice"
    START_OF_NEW_ADVENTURE = "Start of a New Adventure"
    RETURNED_ADVENTURER = "A returned adventurer"
    NONE = "N/A"

class BuffTitle(Enum):
    """G26: Titolo Buff (Switching)"""
    GUARDIAN_OF_ELRIANODE = "Guardian of Elrianode"
    FREED_SHADOW = "Freed Shadow"
    CONCERTO = "Concerto"
    NONE = "N/A"

class AtmaAccessory(Enum):
    """J32: Atma / Spirit King's Accessory"""
    FIRE = "Atma of Fire"
    DARKNESS = "Atma of Darkness"
    EARTH = "Atma of the Earth"
    FOREST = "Atma of Forest"
    STREAM = "Atma of the Stream"
    WIND = "Atma of Wind"
    NONE = "N/A"

class FurnitureBlessing(Enum):
    """J17: Benedizione Mobile (Village Buff)"""
    ENHANCED = "Furniture Blessing (Enhanced)"
    DENIFS_BLESSING = "Denifs Blessing"
    RAID_PARTYS_RESOLVE = "Raid Party’s Resolve"
    COEXISTENCE_BUFF = "Coexistence buff"
    NONE = "N/A"

class ElixirBuff(Enum):
    """J18: Buff Elisir"""
    HEAVENLY_DESSERT_PARTY = "Heavenly Dessert Party"
    ADAPTATION_ELIXIR = "Adaptation Elixir"
    ADAPTATION_GIANT_ELIXIR = "Adaptation Giant Elixir"
    BLESSED_GIANT_ELIXIR = "Blessed Giant Elixir"
    NONE = "N/A"

class GoDBuff(Enum):
    """J19: Buff Gate of Darkness"""
    ACTIVATED = "Activated"
    NONE = "N/A"

class PotionBuff(Enum):
    """J20: Buff Pozione"""
    FIGHTER_POTION = "Fighter Potion"
    EXPEDITION_POTION = "Expedition Potion"
    NONE = "N/A"

class SuppEquipBuff(Enum):
    """J21: Buff Equipaggiamento Supporto (Verde)"""
    ACTIVATED_1_ASD = "Activated 1 (Party Crit, ASD 10%)"
    ACTIVATED_2_ATK = "Activated 2 (Party Crit, Phys, Mag. Atk 10%)"
    ACTIVATED_3_CRIT = "Activated 3 (Party Crit 10%)"
    NONE = "N/A"

class EventBuff(Enum):
    """J22: Buff Evento"""
    PUNCH_MASTER = "Powerful Punch Master (Adapt 20%)"
    HALLOWEEN = "Halloween Buff(Adapt 3%, Atk 3%)"
    NONE = "N/A"

class SpecialMark(Enum):
    """J23: Mark Speciale"""
    ARIEL_GIFT = "Ariel’s Special Gift Mark"
    NONE = "N/A"

class FaceTopAccessory(Enum):
    """G28: Accessorio Volto (Sopra)"""
    DEMONIC_VINE_CROWN = "Demonic Vine Crown"
    SOUL_CROWN = "Soul Crown"
    MAESTRO_HALO = "Maestro Halo"
    ERODED_THORN_HORN = "침식된 가시뿔"
    NONE = "N/A"

class FaceBottomAccessory(Enum):
    """G29: Accessorio Volto (Sotto)"""
    BARYON_FUR_ORNAMENT = "Baryon's Fur Ornament"
    ELITE_GLITTER_GUARD = "Elite Glitter Face Guard"
    NONE = "N/A"

class RingAccessory(Enum):
    """G30: Accessorio Anello"""
    COMPLETE_ENERGY_DEVICE = "Complete Energy Conversion Device"
    MIRROR_WORLD_RING = "mirror world ring"
    NONE = "N/A"

class ToggleOption(Enum):
    """G31, G32: Opzioni On/Off (Equipped / N/A)"""
    EQUIPPED = "Equipped"
    NONE = "N/A"

class ArtifactColor(Enum):
    """D34, D35: Colore Armatura Artefatto"""
    RED = "Red"
    BLUE = "Blue"
    YELLOW = "Yellow"
    GREEN = "Green"
    ORANGE = "Orange"

class ArtifactSetPieces(Enum):
    """G34, G35: Pezzi Set Artefatto Equipaggiati"""
    PIECE_1_OR_NONE = "1 Piece or Not Equipped"
    PIECE_2 = "2 Piece"
    PIECE_3 = "3 Piece"
    PIECE_4 = "4 Piece"
    PIECE_5 = "5 Piece"

class ArmorSetEffect(Enum):
    """J30: Effetto Set Armatura"""
    EXASCALE_RED = "Exascale Compute (Red)"
    EXASCALE_BLUE = "Exascale Cycle (Blue)"
    EXASCALE_GREEN = "Exascale Restore (Green)"
    TENEBROUS_HP_DMG = "Tenebrous-(≤10n% HP Dmg +n%)"
    TENEBROUS_ASD = "Tenebrous-(attributes ASD%)"
    TENEBROUS_RESET_CD = "Tenebrous-(n% chance to reset cooldown)"
    NONE = "N/A"


# ============================================================
# 3. TABELLE DI MAPPATURA MOLTIPLICATORI
# ============================================================

MAIN_TITLE_MAP = {
    MainTitle.NATURAL_FLOW: 0.15,
    MainTitle.DOGMA: 0.25,
    MainTitle.ATTACK_OF_STEEL_MACHINES: 0.20,
    MainTitle.BLACK_AND_WHITE: 0.20,
    MainTitle.THE_SETTING_SUN: 0.15,
    MainTitle.NIGHT_PARADE: 0.20,
    MainTitle.DARK_GAZE: 0.15,
    MainTitle.CONVERSE_WITH_FISTS: 0.15,
    MainTitle.HAPPY_TRAIN_RIDE: 0.10,
    MainTitle.SURVIVAL_OF_THE_COLD: 0.15,
    MainTitle.PIERCE_THE_HEAVENS: 0.15,
    MainTitle.SHADOWS_DESCENT: 0.15,
    MainTitle.GUARDIAN_SECRET_SPACE: 0.10,
    MainTitle.BERSERKER: 0.05,
    MainTitle.SACRIFICE: 0.05,
    MainTitle.START_OF_NEW_ADVENTURE: 0.05,
    MainTitle.RETURNED_ADVENTURER: 0.10,
    MainTitle.NONE: 0.00,
}

BUFF_TITLE_MAP = {
    BuffTitle.GUARDIAN_OF_ELRIANODE: 1.15,
    BuffTitle.FREED_SHADOW: 1.15,
    BuffTitle.CONCERTO: 1.20,
    BuffTitle.NONE: 1.00,
}

ATMA_MAP = {
    AtmaAccessory.FIRE: 1.20,
    AtmaAccessory.DARKNESS: 1.20,
    AtmaAccessory.EARTH: 1.20,
    AtmaAccessory.FOREST: 1.20,
    AtmaAccessory.STREAM: 1.20,
    AtmaAccessory.WIND: 1.20,
    AtmaAccessory.NONE: 1.00,
}

FACE_TOP_MAP = {
    FaceTopAccessory.DEMONIC_VINE_CROWN: 0.05,
    FaceTopAccessory.SOUL_CROWN: 0.05,
    FaceTopAccessory.MAESTRO_HALO: 0.1025,
    FaceTopAccessory.ERODED_THORN_HORN: 0.05,
    FaceTopAccessory.NONE: 0.00,
}

FACE_BOTTOM_MAP = {
    FaceBottomAccessory.BARYON_FUR_ORNAMENT: 0.05,
    FaceBottomAccessory.ELITE_GLITTER_GUARD: 0.03,
    FaceBottomAccessory.NONE: 0.00,
}

RING_MAP = {
    RingAccessory.COMPLETE_ENERGY_DEVICE: 0.05,
    RingAccessory.MIRROR_WORLD_RING: 0.04,
    RingAccessory.NONE: 0.00,
}

ELIXIR_MAP = {
    ElixirBuff.HEAVENLY_DESSERT_PARTY: 0.05,
    ElixirBuff.ADAPTATION_ELIXIR: 0.03,
    ElixirBuff.ADAPTATION_GIANT_ELIXIR: 0.03,
    ElixirBuff.BLESSED_GIANT_ELIXIR: 0.00,
    ElixirBuff.NONE: 0.00,
}

POTION_MAP = {
    PotionBuff.FIGHTER_POTION: 0.30,
    PotionBuff.EXPEDITION_POTION: 0.15,
    PotionBuff.NONE: 0.00,
}

GOD_MAP = {
    GoDBuff.ACTIVATED: 0.05,
    GoDBuff.NONE: 0.00,
}

SUPP_EQUIP_MAP = {
    SuppEquipBuff.ACTIVATED_1_ASD: (0.10, 0.00),   # (Skill Dmg %, Atk Power %)
    SuppEquipBuff.ACTIVATED_2_ATK: (0.10, 0.10),
    SuppEquipBuff.ACTIVATED_3_CRIT: (0.00, 0.00),
    SuppEquipBuff.NONE: (0.00, 0.00),
}

ARMOR_SET_MAP = {
    ArmorSetEffect.EXASCALE_RED: 0.20,
    ArmorSetEffect.EXASCALE_BLUE: 0.20,
    ArmorSetEffect.EXASCALE_GREEN: 0.20,
    ArmorSetEffect.TENEBROUS_HP_DMG: 0.15,
    ArmorSetEffect.TENEBROUS_ASD: 0.15,
    ArmorSetEffect.TENEBROUS_RESET_CD: 0.10,
    ArmorSetEffect.NONE: 0.00,
}


# ============================================================
# 4. DATACLASS DI CONFIGURAZIONE SEZIONE <Main>
# ============================================================

@dataclass
class MainSectionConfig:
    """Contiene tutte le scelte selezionabili nel blocco D11:L35 di <Main>."""
    # Titles
    main_title: MainTitle = MainTitle.DOGMA
    buff_title: BuffTitle = BuffTitle.CONCERTO

    # Buffs & Consumables
    furniture: FurnitureBlessing = FurnitureBlessing.ENHANCED
    elixir: ElixirBuff = ElixirBuff.HEAVENLY_DESSERT_PARTY
    god_buff: GoDBuff = GoDBuff.ACTIVATED
    potion: PotionBuff = PotionBuff.FIGHTER_POTION
    supp_equip_buff: SuppEquipBuff = SuppEquipBuff.ACTIVATED_2_ATK
    event_buff: EventBuff = EventBuff.NONE
    special_mark: SpecialMark = SpecialMark.ARIEL_GIFT

    # Accessories & Armor Sets
    face_top: FaceTopAccessory = FaceTopAccessory.MAESTRO_HALO
    face_bottom: FaceBottomAccessory = FaceBottomAccessory.BARYON_FUR_ORNAMENT
    ring: RingAccessory = RingAccessory.MIRROR_WORLD_RING
    empire_3pc: ToggleOption = ToggleOption.NONE
    antenna_earring: ToggleOption = ToggleOption.EQUIPPED
    atma_accessory: AtmaAccessory = AtmaAccessory.STREAM
    armor_set_effect: ArmorSetEffect = ArmorSetEffect.EXASCALE_RED

    # Artifact Armor
    artifact_color: ArtifactColor = ArtifactColor.YELLOW
    artifact_pieces: ArtifactSetPieces = ArtifactSetPieces.PIECE_5

    # Enhancements & Values
    top_enh_lv: int = 11
    pet_encouragement_dmg: float = 0.07
    imprint_atk_percent: float = 0.010625
    imprint_skill_dmg: float = 0.010625


# ============================================================
# 5. LOGICA DI CALCOLO UNIFICATA
# ============================================================

def calculate_main_section_multiplier(config: MainSectionConfig, skill_cdr_multiplier: float) -> float:
    """Calcola il moltiplicatore dinamico AP45 risolvendo tutte le Enum."""
    main_title_val = MAIN_TITLE_MAP[config.main_title]
    buff_title_val = BUFF_TITLE_MAP[config.buff_title]
    face_top_val = FACE_TOP_MAP[config.face_top]
    face_bottom_val = FACE_BOTTOM_MAP[config.face_bottom]
    ring_val = RING_MAP[config.ring]
    elixir_val = ELIXIR_MAP[config.elixir]
    god_val = GOD_MAP[config.god_buff]
    potion_val = POTION_MAP[config.potion]
    atma_val = ATMA_MAP[config.atma_accessory]
    set_effect_val = ARMOR_SET_MAP[config.armor_set_effect]

    supp_skill_dmg, supp_atk_pwr = SUPP_EQUIP_MAP[config.supp_equip_buff]

    # Top Armor formula: (Livello + 2)%
    top_armor_val = (config.top_enh_lv + 2) / 100.0

    # Artifact Bonus
    artifact_val = 0.04 if (config.artifact_color == ArtifactColor.YELLOW and
                             config.artifact_pieces == ArtifactSetPieces.PIECE_5) else 0.0
    
    # Antenna Bonus
    antenna_val = 0.05 if config.antenna_earring == ToggleOption.EQUIPPED else 0.0

    # Formula AP45
    ap45 = (
        (1 + 0.0)
        * (1 + face_top_val)
        * (1 + face_bottom_val)
        * (1 + ring_val)
        * (1 + main_title_val)
        * (1 + config.pet_encouragement_dmg)
        * (1 + elixir_val)
        * (1 + god_val)
        * (1 + potion_val)
        * (1 + top_armor_val)
        * (1 + artifact_val)
        * (1 + config.imprint_atk_percent)
        * (1 + config.imprint_skill_dmg)
        * (1 + supp_skill_dmg)
        * (1 + supp_atk_pwr)
        * (1 + set_effect_val)
        * (1 + antenna_val)
        * skill_cdr_multiplier
        * atma_val
        * buff_title_val
        - 1
    )
    return ap45


def calculate_total_power(
    character_class: CharacterClass,
    attack_power: float,
    critical_chance: float,
    critical_damage: float,
    maximize: float,
    all_skill_dmg_increase: float,
    polarize: float,
    continuous_dmg_3sec: float,
    boss_damage: float,
    bravery_skill_dmg: float,
    strength_skill_dmg: float,
    dmg_above_50pct_hp: float,
    dmg_below_100pct_hp: float,
    dmg_below_50pct_hp: float,
    bravery_skill_cdr: float,
    strength_skill_cdr: float,
    adaptation: float,
    config: Optional[MainSectionConfig] = None,
) -> float:
    """Calcola il Combat Power (CP) totale basandosi sulla Classe e sulle scelte in MainSectionConfig."""
    if config is None:
        config = MainSectionConfig()

    # 1. Recupera i buff di classe
    class_buffs = CLASS_BUFFS_TABLE.get(
        character_class,
        CLASS_BUFFS_TABLE[CharacterClass.CUSTOM_NO_BUFFS]
    )

    # 2. Somma i buff passivi della classe al modello di danno
    effective_crit_damage = critical_damage + class_buffs.party_crit_dmg
    effective_skill_dmg = all_skill_dmg_increase + class_buffs.party_skill_dmg
    class_atk_factor = 1.0 + class_buffs.party_phys_atk + class_buffs.party_mag_atk

    # 3. Moltiplicatore CDR e AP45
    skill_cdr_multiplier = (1 + bravery_skill_cdr) * (1 + strength_skill_cdr)
    ap45_multiplier = calculate_main_section_multiplier(config, skill_cdr_multiplier)

    # 4. Calcolo fattori di danno
    crit_factor = 1.0 + (critical_chance * (effective_crit_damage - 1.0))
    max_factor = 1.0 + (maximize * 0.5)
    hp_conditional_factor = (1.0 + dmg_above_50pct_hp + dmg_below_100pct_hp + dmg_below_50pct_hp)
    skill_tier_factor = (1.0 + bravery_skill_dmg) * (1.0 + strength_skill_dmg)

    stat_multiplier = (
        crit_factor
        * max_factor
        * (1.0 + effective_skill_dmg)
        * class_atk_factor
        * (1.0 + polarize)
        * (1.0 + continuous_dmg_3sec)
        * (1.0 + boss_damage)
        * skill_tier_factor
        * hp_conditional_factor
        * (1.0 + adaptation)
    )

    # 5. Calcolo CP Finale
    total_cp = attack_power * stat_multiplier * (1.0 + ap45_multiplier)
    return round(total_cp, 2)


# ============================================================
# 6. ESEMPIO COMPLETO D'USO
# ============================================================

if __name__ == "__main__":
    # Esempio: Calcolo per Rune Slayer con configurazione personalizzata
    my_config = MainSectionConfig(
        main_title=MainTitle.BLACK_AND_WHITE,
        buff_title=BuffTitle.CONCERTO,
        atma_accessory=AtmaAccessory.FIRE,
        potion=PotionBuff.EXPEDITION_POTION,
        antenna_earring=ToggleOption.EQUIPPED,
        top_enh_lv=12,
    )

    total_cp = calculate_total_power(
        character_class=CharacterClass.RUNE_SLAYER,
        attack_power=183208,
        critical_chance=0.862,
        critical_damage=2.059,
        maximize=0.7125,
        all_skill_dmg_increase=1.384,
        polarize=0.516,
        continuous_dmg_3sec=0.703,
        boss_damage=1.65,
        bravery_skill_dmg=1.253,
        strength_skill_dmg=0.941,
        dmg_above_50pct_hp=0.36,
        dmg_below_100pct_hp=0.38,
        dmg_below_50pct_hp=0.18,
        bravery_skill_cdr=0.35,
        strength_skill_cdr=0.35,
        adaptation=0.595,
        config=my_config,
    )

    print(f"Classe Selezionata: {CharacterClass.RUNE_SLAYER.value}")
    print(f"Titolo Selezionato: {my_config.main_title.value}")
    print(f"Atma Selezionato:   {my_config.atma_accessory.value}")
    print(f"Combat Power (CP):  {total_cp:,.2f}")