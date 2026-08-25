"""
Kor_Calculator - Motore di calcolo Total Power in Python puro.

Reimplementazione della catena di formule che porta a <계산기>!E44
(= <Main>!C36, "ACP") nel file Kor_Calculator.xlsx, con tutti gli
input che un app esterna (o una UI come quella nel mockup) puo
impostare, resi VERAMENTE parametrici (non piu congelati):

  - le 17 statistiche lette da Ashal (attacco, crit, maximize, ...)
  - la CLASSE del personaggio (classe)
  - il TITOLO PRINCIPALE e il TITOLO BUFF equipaggiati
  - l'ATMA equipaggiato
  - il colore e il numero di pezzi dei DUE slot ARTEFATTO

Tutto il resto (anelli, orecchini, titoli cosmetici di party, pet,
gemme aggiuntive, ecc.) resta congelato al valore che aveva nel
workbook al momento dell'estrazione: se cambi quell'equipaggiamento
lo script va rigenerato dal file .xlsx aggiornato.

USO STANDALONE (da un'altra applicazione):

    from kor_power_engine import CharacterInput, KorCalculator

    char = CharacterInput(
        classe="Flame Lord",
        titolo_principale="Dogma",
        titolo_buff="Concerto",
        atma="Atma of the Stream",
        artefatto_slot1_colore="Yellow", artefatto_slot1_pezzi="5 Piece",
        artefatto_slot2_colore="Yellow", artefatto_slot2_pezzi="1 Piece or Not Equipped",
        attacco_magico=185630, attacco_magico_con_maximize=220106,
        probabilita_critico=0.894, danno_critico=2.069, maximize=0.7075,
        polarize=0.556, danno_boss=1.65, adattamento=0.625,
        danno_sopra_50pct_hp=0.07, danno_sotto_50pct_hp=0.25, danno_sotto_100pct_hp=0.28,
        danno_continuo_3s=0.713, danno_abilita_forza=0.941, danno_abilita_coraggio=1.253,
        riduzione_ricarica_abilita_forza=0.35, riduzione_ricarica_abilita_coraggio=0.35,
        aumento_danno_tutte_abilita=1.374,
    )
    total_power = KorCalculator.calculate(char)

Le classi disponibili sono in CLASSI_DISPONIBILI (nome originale)
e CLASS_NAME_IT (traduzione italiana informale, vedi nota nel dict:
Elsword non ha localizzazione italiana ufficiale).
"""
from dataclasses import dataclass

TABLE1 = {
    'Knight Emperor': {'2': 'Fisico', '5': 0, '6': 0.2, '7': 0, '8': 0.08, '9': 0, '10': 0, '11': 0.2, '12': 0, '13': 0.2, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Rune Master': {'2': 'Magico', '5': 0, '6': 0.15, '7': 0, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Immortal': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.2, '8': 0.2, '9': 0, '10': 0.23, '11': 0, '12': 0, '13': 0.2, '14': 0.25, '15': 0.25, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Genesis': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1, '22': 1},

    'Aether Sage': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Oz Sorcerer': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Metamorphy': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.17, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1.2, '22': 1.2},
    'Lord Azoth': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1, '22': 1},

    'Anemos': {'2': 'Fisico', '5': 0.2, '6': 0, '7': 0, '8': 0.5, '9': 0, '10': 0.2, '11': 0, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Daybreaker': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.3, '9': 0.15, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Twilight': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.3, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Prophetess': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.48, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0.2, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    'Furious Blade': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Rage Hearts': {'2': 'Magico', '5': 0, '6': 0.2, '7': 0, '8': 0, '9': 0, '10': 0, '11': 0.2, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.1, '21': 1, '22': 1.2},
    'Nova Imperator': {'2': 'Magico', '5': 0, '6': 0.2, '7': 0, '8': 0.1, '9': 0, '10': 0, '11': 0.2, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Revenant': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0.2, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1.084},

    'Code: Ultimate': {'2': 'Magico', '5': 0.2, '6': 0, '7': 0, '8': 0.15, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0.15, '14': None, '15': None, '18': 1.5, '20': 0.05, '21': 1, '22': 1.2},
    'Code: Essencia': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Code: Sariel': {'2': 'Magico', '5': 0.2, '6': 0, '7': 0, '8': 0.15, '9': 0.12, '10': 0, '11': 0.23, '12': 0, '13': 0.2, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Code: Antithese': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    'Comet Crusader': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.1, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Fatal Phantom': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Centurion': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0.12, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Dius Aer': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    'Apsara': {'2': 'Fisico', '5': 0, '6': 0.23, '7': 0, '8': 0.15, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': 0, '15': 0, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Devi': {'2': 'Magico', '5': 0, '6': 0.23, '7': 0, '8': 0.2, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Shakti': {'2': 'Fisico', '5': 0, '6': 0.23, '7': 0, '8': 0.2, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1.15},
    'Surya': {'2': 'Magico', '5': 0, '6': 0.23, '7': 0, '8': 0.25, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    'Empire Sword': {'2': 'Fisico', '5': 0, '6': 0.15, '7': 0, '8': 0.16, '9': 0, '10': 0, '11': 0.15, '12': 0, '13': 0.15, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Flame Lord': {'2': 'Magico', '5': 0, '6': 0, '7': 0.2, '8': 0.15, '9': 0, '10': 0, '11': 0, '12': 0.12, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Bloody Queen': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.18, '8': 0, '9': 0.203879310344827, '10': 0, '11': 0, '12': 0.2, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.2075, '21': 0.15, '22': 0.25},
    'Adrestia': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0.03, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1.1},

    'Doom Bringer': {'2': 'Magico', '5': 0, '6': 0.2, '7': 0, '8': 0.12, '9': 0, '10': 0, '11': 0.2, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.3, '21': 1, '22': 1},
    'Dominator': {'2': 'Fisico', '5': 0, '6': 0.21, '7': 0, '8': 0.565, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Mad Paradox': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.15, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.15, '21': 1, '22': 1},
    'Overmind': {'2': 'Fisico', '5': 0, '6': 0.2, '7': 0, '8': 0.1, '9': 0, '10': 0, '11': 0.2, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    # Lu
    'Timoria': {'2': 'Fisico', '5': 0.38, '6': 0, '7': 0, '8': 0.23, '9': 0, '10': 0.15, '11': 0, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.23, '21': 1, '22': 1},
    'Ishtar': {'2': 'Magico', '5': 0.38, '6': 0, '7': 0, '8': 0.25, '9': 0.12, '10': 0.15, '11': 0, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.23, '21': 1, '22': 1},
    'Iblis': {'2': 'Fisico', '5': 0.38, '6': 0, '7': 0, '8': 0.12, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.23, '21': 1, '22': 1},
    'Nihilida': {'2': 'Magico', '5': 0.23, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.23, '21': 1, '22': 1},

    # Rose
    'Tempest Burster': {'2': 'Fisico', '5': 0, '6': 0, '7': 0, '8': 0.1, '9': 0, '10': 0, '11': 0, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.1, '21': 1, '22': 1},
    'Black Massacre': {'2': 'Fisico', '5': 0, '6': 0.24, '7': 0, '8': 0, '9': 0.12, '10': 0, '11': 0.24, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.1, '21': 1, '22': 1.06},
    'Minerva': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.2705, '21': 1, '22': 1},
    'Prime Operator': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0.1, '14': None, '15': None, '18': 1.5, '20': 0.1, '21': 1, '22': 1},

    # Ain
    'Richter': {'2': 'Fisico', '5': 0, '6': 0.23, '7': 0, '8': 0.2, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0.1, '14': None, '15': None, '18': 1.5, '20': 0.2, '21': 1, '22': 1},
    'Bluhen': {'2': 'Magico', '5': 0, '6': 0.23, '7': 0, '8': 0.25, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Herrscher': {'2': 'Magico', '5': 0, '6': 0.23, '7': 0, '8': 0, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.408, '21': 1, '22': 1},
    'Opferung': {'2': 'Fisico', '5': 0, '6': 0.23, '7': 0, '8': 0.27, '9': 0, '10': 0, '11': 0.23, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    # Laby
    'Eternity Winner': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.15, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0.2, '21': 1, '22': 1},
    'Radiant Soul': {'2': 'Magico', '5': 0.2, '6': 0, '7': 0, '8': 0.2, '9': 0, '10': 0.2, '11': 0, '12': 0, '13': 0.2, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Nisha Labyrinth': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.15, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Twins Picaro': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    # Noah
    'Liberator': {'2': 'Fisico', '5': 0.2, '6': 0, '7': 0, '8': 0.2, '9': 0.12, '10': 0.2, '11': 0, '12': 0, '13': 0.08, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Celestia': {'2': 'Magico', '5': 0, '6': 0.2, '7': 0, '8': 0.2, '9': 0, '10': 0, '11': 0.2, '12': 0, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Nyx Pieta': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.25, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Morpheus': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.15, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0.15, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    # Lithia
    'Gembliss': {'2': 'Fisico', '5': 0, '6': 0, '7': 0.15, '8': 0.2, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Avarice': {'2': 'Fisico', '5': 0.05, '6': 0, '7': 0.15, '8': 0.25, '9': 0, '10': 0.05, '11': 0, '12': 0.15, '13': 0.15, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Achlys': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.26, '9': 0, '10': 0, '11': 0, '12': 0.15, '13': 0, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},
    'Mischief': {'2': 'Magico', '5': 0, '6': 0, '7': 0.15, '8': 0.24, '9': 0.125, '10': 0, '11': 0, '12': 0.15, '13': 0.125, '14': None, '15': None, '18': 1.5, '20': 0, '21': 1, '22': 1},

    '0': {'2': None, '5': None, '6': None, '7': None, '8': None, '9': None, '10': None, '11': None, '12': None, '13': None, '14': None, '15': None, '18': None, '20': None, '21': 1, '22': 1}
}

TABLE2 = {
    'Knight Emperor': 1,
    'Rune Master': 0.887403379042592,
    'Immortal': 0.763496556413513,
    'Genesis': 1.00928554879249,
    'Aether Sage': 1.11623997848536,
    'Oz Sorcerer': 1.09642765656286,
    'Metamorphy': 0.913338541853746,
    'Lord Azoth': 1.07887191339712,
    'Anemos': 0.918290564637751,
    'Daybreaker': 0.861088602661024,
    'Twilight': 0.974462078262513,
    'Prophetess': 0.8693128991559,
    'Furious Blade': 1.01318632921232,
    'Rage Hearts': 0.914509042085467,
    'Nova Imperator': 0.934133764842661,
    'Revenant': 0.931749219728371,
    'Code: Ultimate': 0.951632049585651,
    'Code: Essencia': 1.09361696306332,
    'Code: Sariel': 0.867427533415135,
    'Code: Antithese': 0.969895871203256,
    'Comet Crusader': 1.07219445084845,
    'Fatal Phantom': 1.11623997848536,
    'Centurion': 1.07518287582842,
    'Dius Aer': 1.11848129429847,
    'Apsara': 1.0219458660973,
    'Devi': 0.981591821492518,
    'Shakti': 0.986159316838032,
    'Surya': 0.979574971284139,
    'Empire Sword': 0.971665070644052,
    'Flame Lord': 1.02548644195393,
    'Bloody Queen': 0.770830448137681,
    'Adrestia': 1.00027627011126,
    'Doom Bringer': 0.705627810437992,
    'Dominator': 0.869070009009194,
    'Mad Paradox': 0.933212205527938,
    'Overmind': 1.05456948457772,

    'Timoria': 0.814937274101547,
    'Ishtar': 0.779978575309332,
    'Iblis': 0.884084255361486,
    'Nihilida': 0.921249750419857,

    'Tempest Burster': 1.01086802760668,
    'Black Massacre': 0.852062120776589,
    'Minerva': 0.938685688318964,
    'Prime Operator': 0.932785595107825,
    'Richter': 0.847039109424846,
    'Bluhen': 0.979574971284139,
    'Herrscher': 0.81852186474101,
    'Opferung': 0.973843122225926,
    'Eternity Winner': 0.908431875045883,
    'Radiant Soul': 0.978662429852505,
    'Nisha Labyrinth': 1.0337260023412,
    'Twins Picaro': 1.00928554879249,
    'Liberator': 0.896935993305429,
    'Celestia': 0.89740811036416,
    'Nyx Pieta': 1.00952754231649,
    'Morpheus': 0.982832879955504,
    'Gembliss': 1.04819607822504,
    'Avarice': 0.948361613345017,
    'Achlys': 0.98578111323043,
    'Mischief': 0.850820345617201
}

TABLE3 = {
    'Knight Emperor': 0,
    'Rune Master': 0,
    'Immortal': 0,
    'Genesis': 0,

    'Aether Sage': None,
    'Oz Sorcerer': None,
    'Metamorphy': None,
    'Lord Azoth': None,
    'Anemos': None,
    'Daybreaker': None,
    'Twilight': None,
    'Prophetess': None,
    'Furious Blade': None,
    'Rage Hearts': None,
    'Nova Imperator': None,
    'Revenant': None,
    'Code: Ultimate': None,
    'Code: Essencia': None,
    'Code: Sariel': None,
    'Code: Antithese': None,
    'Comet Crusader': None,
    'Fatal Phantom': None,
    'Centurion': None,
    'Dius Aer': None,
    'Apsara': None,
    'Devi': None,
    'Shakti': None,
    'Surya': None,
    'Empire Sword': None,
    'Flame Lord': None,
    'Bloody Queen': None,
    'Adrestia': None,
    'Doom Bringer': None,
    'Dominator': None,
    'Mad Paradox': None,
    'Overmind': None,

    'Timoria': None,
    'Ishtar': None,
    'Iblis': None,
    'Nihilida': None,

    'Tempest Burster': None,
    'Black Massacre': None,
    'Minerva': None,
    'Prime Operator': None,
    'Richter': None,
    'Bluhen': None,
    'Herrscher': None,
    'Opferung': None,
    'Eternity Winner': None,
    'Radiant Soul': None,
    'Nisha Labyrinth': None,
    'Twins Picaro': None,
    'Liberator': None,
    'Celestia': None,
    'Nyx Pieta': None,
    'Morpheus': None,
    'Gembliss': None,
    'Avarice': None,
    'Achlys': None,
    'Mischief': None
}

TABLE4 = {
    'Guardian of Elrianode': 1.15,
    'Freed Shadow': 1.15,
    'Concerto': 1.2,
    'N/A': 1
}

CLASSI_DISPONIBILI = list(TABLE1.keys())

TITOLI_PRINCIPALI_DISPONIBILI = [
    'A returned adventurer',
    'Attack of Steel Machines',
    'Berserker',
    'Black and White',
    'Converse with Fists',
    'Dark Gaze',
    'Dogma',
    'Guardian of Secret Closed Space',
    'Happy Train Ride',
    'N/A',
    'Natural Flow',
    'Night Parade of the White-Ghost',
    'Pierce the Heavens',
    'Sacrifice',
    "Shadow's Descent",
    'Start of a New Adventure',
    'Survival of the Cold',
    'The Setting Sun'
]

TITOLI_BUFF_DISPONIBILI = [
    'Guardian of Elrianode',
    'Freed Shadow',
    'Concerto',
    'N/A'
]

ATMA_DISPONIBILI = [
    'Atma of Fire',
    'Atma of Darkness',
    'Atma of the Earth',
    'Atma of Forest',
    'Atma of the Stream',
    'Atma of Wind',
    'N/A'
]

COLORI_ARTEFATTO_DISPONIBILI = [
    'Blue',
    'Yellow',
    'Green',
    'Orange',
    'Red'
]

PEZZI_ARTEFATTO_DISPONIBILI = [
    '1 Piece or Not Equipped',
    '2 Piece',
    '3 Piece',
    '4 Piece',
    '5 Piece'
]

CLASS_NAME_IT = {
    'Achlys': 'Achlys',
    'Adrestia': 'Adrestia',
    'Aether Sage': "Saggio dell'Etere",
    'Anemos': 'Anemos',
    'Apsara': 'Apsara',
    'Avarice': 'Avarizia',
    'Black Massacre': 'Strage Nera',
    'Bloody Queen': 'Regina Sanguinaria',
    'Bluhen': 'Bluhen',
    'Celestia': 'Celestia',
    'Centurion': 'Centurione',
    'Code: Antithese': 'Codice: Antitesi',
    'Code: Essencia': 'Codice: Essenza',
    'Code: Sariel': 'Codice: Sariel',
    'Code: Ultimate': 'Codice: Definitivo',
    'Comet Crusader': 'Crociato della Cometa',
    'Daybreaker': 'Spezzalba',
    'Devi': 'Devi',
    'Dius Aer': 'Dius Aer',
    'Dominator': 'Dominatore',
    'Doom Bringer': 'Portatore di Rovina',
    'Empire Sword': "Spada dell'Impero",
    'Eternity Winner': "Vincitore dell'Eternita",
    'Fatal Phantom': 'Fantasma Fatale',
    'Flame Lord': 'Signore della Fiamma',
    'Furious Blade': 'Lama Furiosa',
    'Gembliss': 'Gembliss',
    'Genesis': 'Genesi',
    'Herrscher': 'Sovrano (Herrscher)',
    'Iblis': 'Iblis',
    'Immortal': 'Immortale',
    'Ishtar': 'Ishtar',
    'Knight Emperor': 'Imperatore Cavaliere',
    'Liberator': 'Liberatore',
    'Lord Azoth': 'Lord Azoth',
    'Mad Paradox': 'Paradosso Folle',
    'Metamorphy': 'Metamorfosi',
    'Minerva': 'Minerva',
    'Mischief': 'Malizia',
    'Morpheus': 'Morfeo',
    'Nihilida': 'Nihilida',
    'Nisha Labyrinth': 'Labirinto di Nisha',
    'Nova Imperator': 'Imperatore Nova',
    'Nyx Pieta': 'Nyx Pieta',
    'Opferung': 'Sacrificio (Opferung)',
    'Overmind': 'Mente Suprema',
    'Oz Sorcerer': 'Stregone di Oz',
    'Prime Operator': 'Operatore Primario',
    'Prophetess': 'Profetessa',
    'Radiant Soul': 'Anima Radiosa',
    'Rage Hearts': 'Cuori di Rabbia',
    'Revenant': 'Revenant',
    'Richter': 'Richter',
    'Rune Master': 'Maestro delle Rune',
    'Shakti': 'Shakti',
    'Surya': 'Surya',
    'Tempest Burster': 'Esplosore di Tempeste',
    'Timoria': 'Timoria',
    'Twilight': 'Crepuscolo',
    'Twins Picaro': 'Picaro Gemello',
    'Abysser': 'Abysser',
    'Chevalier': 'Chevalier',
    'Anular': 'Anular',
    'Tyrannus': 'Tyrannus'
}

@dataclass
class CharacterInput:
    """Tutti i dati di un personaggio necessari al calcolo del Total Power."""
    classe: str
    titolo_principale: str
    titolo_buff: str
    atma: str
    artefatto_slot1_colore: str
    artefatto_slot1_pezzi: str
    artefatto_slot2_colore: str
    artefatto_slot2_pezzi: str
    attacco_magico: float
    attacco_magico_con_maximize: float
    probabilita_critico: float
    danno_critico: float
    maximize: float
    polarize: float
    danno_boss: float
    adattamento: float
    danno_sopra_50pct_hp: float
    danno_sotto_50pct_hp: float
    danno_sotto_100pct_hp: float
    danno_continuo_3s: float
    danno_abilita_forza: float
    danno_abilita_coraggio: float
    riduzione_ricarica_abilita_forza: float
    riduzione_ricarica_abilita_coraggio: float
    aumento_danno_tutte_abilita: float
    # ============================================================
    # NUOVI PARAMETRI PER SOSTITUIRE GLI HARDCODED
    # ============================================================
    top_livello_potenziamento: float = 0.0
    incisione_oro_danno_critico: float = 0.0
    buff_party_danno_critico: float = 0.0
    incisione_oro_danno_abilita: float = 0.0
    buff_party_danno_abilita: float = 0.0
    pet_incoraggiamento: float = 0.0
    god_buff: float = 0.0
    set_effect: float = 0.0
    # ============================================================
    # Strength / Bravery Share (distribuzione danno)
    # <Main>!I46 e <Main>!K46
    # ============================================================
    strength_share: float = 0.5
    bravery_share: float = 0.5


class KorCalculator:
    """Porting Python della catena di formule Excel che porta a Total Power."""

    @staticmethod
    def calculate(char: "CharacterInput") -> float:
        classe = char.classe
        titolo_principale = char.titolo_principale
        titolo_buff = char.titolo_buff
        atma = char.atma
        artefatto_slot1_colore = char.artefatto_slot1_colore
        artefatto_slot1_pezzi = char.artefatto_slot1_pezzi
        artefatto_slot2_colore = char.artefatto_slot2_colore
        artefatto_slot2_pezzi = char.artefatto_slot2_pezzi
        attacco_magico = char.attacco_magico
        attacco_magico_con_maximize = char.attacco_magico_con_maximize
        probabilita_critico = char.probabilita_critico
        danno_critico = char.danno_critico
        maximize = char.maximize
        polarize = char.polarize
        danno_boss = char.danno_boss
        adattamento = char.adattamento
        danno_sopra_50pct_hp = char.danno_sopra_50pct_hp
        danno_sotto_50pct_hp = char.danno_sotto_50pct_hp
        danno_sotto_100pct_hp = char.danno_sotto_100pct_hp
        danno_continuo_3s = char.danno_continuo_3s
        danno_abilita_forza = char.danno_abilita_forza
        danno_abilita_coraggio = char.danno_abilita_coraggio
        riduzione_ricarica_abilita_forza = char.riduzione_ricarica_abilita_forza
        riduzione_ricarica_abilita_coraggio = char.riduzione_ricarica_abilita_coraggio
        aumento_danno_tutte_abilita = char.aumento_danno_tutte_abilita

        # ============================================================
        # LEGGI I NUOVI PARAMETRI
        # ============================================================
        top_livello_potenziamento = char.top_livello_potenziamento
        incisione_oro_danno_critico = char.incisione_oro_danno_critico
        buff_party_danno_critico = char.buff_party_danno_critico
        incisione_oro_danno_abilita = char.incisione_oro_danno_abilita
        buff_party_danno_abilita = char.buff_party_danno_abilita
        pet_incoraggiamento = char.pet_incoraggiamento
        god_buff = char.god_buff
        set_effect = char.set_effect

        # ============================================================
        # Strength / Bravery Share
        # ============================================================
        strength_share = char.strength_share
        bravery_share = char.bravery_share

        # <계산기>!E5  (Classe)
        calc_E5 = classe

        # <계산기>!E6  (Tipo di attacco (fisico/magico))
        calc_E6 = (TABLE1[calc_E5].get('2') or 0)

        # <계산기>!B18  (Attacco Fisico)
        calc_B18 = attacco_magico

        # <계산기>!E19  (Attacco Fisico (in dungeon))
        calc_E19 = calc_B18

        # <계산기>!E33  (Attacco Fisico finale (per danno finale))
        calc_E33 = calc_E19

        # <계산기>!B19  (Attacco Magico)
        calc_B19 = attacco_magico

        # <계산기>!E20  (Attacco Magico (in dungeon))
        calc_E20 = calc_B19

        # <계산기>!E34  (Attacco Magico finale (per danno finale))
        calc_E34 = calc_E20

        # <계산기>!Q20  (Stat probabilità critico)
        calc_Q20 = probabilita_critico

        # <계산기>!Q30  (Probabilità critico personaggio (stat%))
        calc_Q30 = (TABLE1[calc_E5].get('5') or 0)

        # <계산기>!Q38  (Stat probabilità critico totale (sezione comune))
        calc_Q38 = ((calc_Q20-(86/100))*2.5+(105/100) if (calc_Q20>=(86/100)) else ((calc_Q20-(68/100))*(5/3)+(75/100) if (calc_Q20>=(68/100)) else ((calc_Q20-(40/100))*1.25+(40/100) if (calc_Q20>=(40/100)) else calc_Q20)))+0.05+0.0+calc_Q30

        # <계산기>!Q39  (Stat probabilità critico (con riduzione progressiva))
        calc_Q39 = (calc_Q38 if (calc_Q38<=(40/100)) else ((calc_Q38-(40/100))*0.8+(40/100) if (calc_Q38<=(75/100)) else ((calc_Q38-(75/100))*0.6+(68/100) if (calc_Q38<=(105/100)) else ((calc_Q38-(105/100))*0.4+(86/100) if (calc_Q38<=(140/100)) else (100/100)))))

        # <계산기>!Q25  (Presenza Artefatto Giallo 2-pezzi (prob. critico))
        calc_Q25 = ((8/100) if (((artefatto_slot1_colore=='Yellow' and artefatto_slot1_pezzi!='1 Piece or Not Equipped') or (artefatto_slot2_colore=='Yellow' and artefatto_slot2_pezzi!='1 Piece or Not Equipped'))) else 0)

        # <계산기>!Q31  (Probabilità critico personaggio (moltiplicativo finale))
        calc_Q31 = (TABLE1[calc_E5].get('6') or 0)

        # <계산기>!Q40  (Valore finale (operazione moltiplicativa))
        # MODIFICATO: 0.13 → top_livello_potenziamento
        calc_Q40 = (1 + (top_livello_potenziamento + 2) / 100) * (1 + calc_Q25) * (1 + calc_Q31) - 1

        # <계산기>!Q32  (Probabilità critico personaggio (additivo finale))
        calc_Q32 = (TABLE1[calc_E5].get('7') or 0)

        # <계산기>!Q41  (Valore finale (operazione additiva))
        calc_Q41 = calc_Q32-0.3

        # <계산기>!Q42  (Probabilità critico)
        calc_Q42 = ((100/100) if (calc_Q39*(1+calc_Q40)+calc_Q41>(100/100)) else ((0/100) if (calc_Q39*(1+calc_Q40)+calc_Q41<0) else calc_Q39*(1+calc_Q40)+calc_Q41))

        # <계산기>!Q43  (Aumento probabilità critico da Incoraggiamento (pet))
        calc_Q43 = calc_Q39*(1+calc_Q40)*(1+0.652)-calc_Q39*(1+calc_Q40)

        # <계산기>!Q44  (Probabilità critico media, incluso effetto Incoraggiamento)
        calc_Q44 = (calc_Q42+(calc_Q43*0.545454545454545) if (calc_Q42<=1-calc_Q43) else (calc_Q42+((100/100)-calc_Q42)*0.545454545454545))

        # <계산기>!Q45  (Probabilità critico media finale (con bonus di classe))
        calc_Q45 = (1-calc_Q44)*((TABLE3.get(classe, 0) or 0))+calc_Q44

        # <계산기>!Q21  (Stat danno critico)
        calc_Q21 = danno_critico

        # <계산기>!Q34  (Danno critico personaggio (stat%))
        calc_Q34 = (TABLE1[calc_E5].get('8') or 0)

        # <계산기>!Q33  (Danno critico base del personaggio)
        calc_Q33 = (TABLE1[calc_E5].get('18') or 0)

        # <Items Simulator>!R57  (Artefatto 'Re degli Spiriti' (etichetta troncata))
        itemsim_R57 = atma

        # <아이템 테이블>!AY210  (Unico)
        x_AY210 = itemsim_R57

        # <교체 정보>!EL17  (Atma della Foresta)
        swap_EL17 = x_AY210=='Atma of Forest'

        # <계산기>!Q56  (Atma della Corrente (Stream))
        calc_Q56 = swap_EL17

        # <계산기>!R56  (Atma della Corrente (Stream))
        calc_R56 = (1.3 if (calc_Q56) else 1)

        # <계산기>!R57  (Totale)
        calc_R57 = 1.0*1.02*calc_R56

        # <계산기>!Q36  (Danno critico personaggio (moltiplicato col base))
        calc_Q36 = ((TABLE1[calc_E5].get('20') or 0)+1)*calc_R57 -1

        # <계산기>!Q46  (Stat danno critico aggiuntivo (varie fonti))
        # MODIFICATO: 0.010625 → incisione_oro_danno_critico, 0.1 → buff_party_danno_critico
        calc_Q46 = calc_Q33 * ((1 + incisione_oro_danno_critico) * (1 + buff_party_danno_critico) * (1 + calc_Q36)) - calc_Q33

        # <계산기>!Q47  (Stat danno critico medio totale)
        calc_Q47 = calc_Q21+calc_Q34+calc_Q46+(calc_Q33-(150/100))

        # <계산기>!Q35  (Danno critico personaggio (danno finale))
        calc_Q35 = (TABLE1[calc_E5].get('9') or 0)

        # <계산기>!Q48  (Danno finale allo scattare del critico (totale))
        calc_Q48 = calc_Q35

        # <계산기>!Q49  (Moltiplicatore danno medio allo scattare del critico)
        calc_Q49 = calc_Q47*(1+calc_Q48)

        # <계산기>!Q50  (Danno finale legato al critico)
        calc_Q50 = calc_Q45*calc_Q49+(1-calc_Q45)

        # <계산기>!B20  (Attacco Fisico Massimizzato (Maximize))
        calc_B20 = attacco_magico_con_maximize

        # <계산기>!E21  (Ampiezza fascia Maximize (fisico))
        calc_E21 = (calc_B20-calc_B18)*2

        # <계산기>!B21  (Attacco Magico Massimizzato (Maximize))
        calc_B21 = attacco_magico_con_maximize

        # <계산기>!E22  (Ampiezza fascia Maximize (magico))
        calc_E22 = (calc_B21-calc_B19)*2

        # <계산기>!V30  (Ampiezza fascia Maximize per tipo attacco principale)
        calc_V30 = (calc_E21 if (calc_E6=="Fisico") else calc_E22)

        # <계산기>!V20  (Stat Maximize)
        calc_V20 = maximize

        # <계산기>!V24  (Probabilità Maximize personaggio (stat%))
        calc_V24 = (TABLE1[calc_E5].get('10') or 0)

        # <계산기>!V27  (Probabilità Maximize totale (somma valori socket))
        calc_V27 = (calc_V20 if (calc_V20<(40/100)) else ((calc_V20-(40/100))*4/3+(40/100) if (calc_V20<(70/100)) else ((calc_V20-(70/100))*2+(80/100) if (calc_V20<(90/100)) else (calc_V20-(90/100))*4+(120/100))))+0.05+calc_V24

        # <계산기>!V28  (Stat Maximize totale (con riduzione progressiva))
        calc_V28 = (calc_V27 if (calc_V27<(40/100)) else ((calc_V27-(40/100))*0.75+(40/100) if (calc_V27<(80/100)) else ((calc_V27-(80/100))*0.5+(70/100) if (calc_V27<(120/100)) else ((calc_V27-(120/100))*0.25+(90/100) if (calc_V27<(160/100)) else (100/100)))))

        # <계산기>!V25  (Probabilità Maximize personaggio (moltiplicativo finale))
        calc_V25 = (TABLE1[calc_E5].get('11') or 0)

        # <계산기>!V23  (Presenza Artefatto Giallo 2-pezzi)
        calc_V23 = calc_Q25

        # <계산기>!V26  (Probabilità Maximize personaggio (additivo finale))
        calc_V26 = (TABLE1[calc_E5].get('12') or 0)

        # <계산기>!V29  (Probabilità Maximize finale (con operatore))
        # MODIFICATO: 0.13 → top_livello_potenziamento
        calc_V29 = ((100/100) if (calc_V28*(1+calc_V25)*(1 + (top_livello_potenziamento + 2) / 100)*(1+calc_V23)+calc_V26>(100/100)) else calc_V28*(1+calc_V25)*(1 + (top_livello_potenziamento + 2) / 100)*(1+calc_V23)+calc_V26)

        # <계산기>!V31  (Attacco medio aumentato da Maximize)
        calc_V31 = calc_V30*0.5*((100/100) if (calc_V29>=(100/100)) else calc_V29)

        # <계산기>!V32  (Danno finale legato a Maximize)
        calc_V32 = ((calc_E19 if (calc_E6=="Fisico") else calc_E20)+calc_V31)/(calc_E19 if (calc_E6=="Fisico") else calc_E20)-1

        # <계산기>!V38  (Stat danno di tutte le abilità)
        calc_V38 = aumento_danno_tutte_abilita

        # <계산기>!V39  (Danno finale legato al danno di tutte le abilità)
        calc_V39 = calc_V38

        # <계산기>!V43  (Stat Polarize)
        calc_V43 = polarize

        # <계산기>!V44  (Danno finale legato a Polarize)
        calc_V44 = (0.6 if (calc_V43>0.6) else calc_V43)

        # <계산기>!V48  (n% del danno inflitto come danno continuo extra per 3s)
        calc_V48 = danno_continuo_3s

        # <계산기>!V50  (Danno finale legato a danno aggiuntivo)
        calc_V50 = calc_V48*1.0

        # <계산기>!Z19  (Stat Danno ai Boss)
        calc_Z19 = danno_boss

        # <계산기>!Z21  (Stat Danno ai Boss del personaggio)
        calc_Z21 = (TABLE1[calc_E5].get('13') or 0)

        # <계산기>!Z24  (Stat Danno ai Boss totale)
        calc_Z24 = calc_Z19+0.025+calc_Z21+0.0+0.02

        # <고급 사용자 모드 계산기>!R3  (Danno Forza/Coraggio (pre-calcolo))
        adv_R3 = danno_abilita_coraggio

        # <고급 사용자 모드 계산기>!R16  (Correzione pre-applicazione (강초))
        adv_R16 = (0.9/(1+adv_R3) if ('강초뎀 적용 이전'=='After STR/BRV DMG') else 0.9)

        # <고급 사용자 모드 계산기>!Q3  (Danno Forza/Coraggio (pre-calcolo))
        adv_Q3 = danno_abilita_forza

        # <고급 사용자 모드 계산기>!Q16  (Correzione pre-applicazione (강초))
        adv_Q16 = (0.1/(1+adv_Q3) if ('강초뎀 적용 이전'=='After STR/BRV DMG') else 0.1)

        # ============================================================
        # STRENGTH / BRAVERY SHARE - DA INPUT UTENTE
        # <Main>!I46 e <Main>!K46
        # ============================================================
        # <고급 사용자 모드 계산기>!R17  ()  <- Bravery Share (da input utente)
        adv_R17 = bravery_share

        # <고급 사용자 모드 계산기>!Q17  ()  <- Strength Share (da input utente)
        adv_Q17 = strength_share

        # <고급 사용자 모드 계산기>!S17  ()
        adv_S17 = ('초월한' if (adv_R17>adv_Q17) else '강렬한')

        # <계산기>!AD19  (Linea abilità principale)
        calc_AD19 = (adv_S17 if (True) else ('강렬한' if (danno_abilita_forza>danno_abilita_coraggio) else '초월한'))

        # <계산기>!AD20  (Stat aumento danno abilità Intense)
        calc_AD20 = danno_abilita_forza+0.0

        # <계산기>!AD22  (Danno abilità Intense del personaggio)
        calc_AD22 = (TABLE1[calc_E5].get('14') or 0)

        # <계산기>!AD24  (Aumento finale danno abilità Intense)
        calc_AD24 = calc_AD20+calc_AD22

        # <계산기>!AD21  (Stat aumento danno abilità Trascendenza)
        calc_AD21 = danno_abilita_coraggio+0.0

        # <계산기>!AD23  (Danno abilità Trascendenza del personaggio)
        calc_AD23 = (TABLE1[calc_E5].get('15') or 0)

        # <계산기>!AD25  (Aumento finale danno abilità Trascendenza)
        calc_AD25 = calc_AD21+calc_AD23

        # <고급 사용자 모드 계산기>!S10  (Linea Trascendenza)
        adv_S10 = adv_R17

        # <고급 사용자 모드 계산기>!T10  (Linea Trascendenza)
        adv_T10 = (adv_S10 if (True) else 0.85)

        # <고급 사용자 모드 계산기>!S11  (Linea abilità Intense)
        adv_S11 = adv_Q17

        # <고급 사용자 모드 계산기>!T11  (Linea abilità Intense)
        adv_T11 = (adv_S11 if (True) else 0.15)

        # <고급 사용자 모드 계산기>!P22  (Quota pura finale)
        adv_P22 = (adv_T10 if ('초월한'=='초월한') else adv_T11)

        # <계산기>!AD9  (Gruppo abilità principale (Trascendenza/Intense))
        calc_AD9 = adv_P22

        # <고급 사용자 모드 계산기>!Q22  (Quota pura finale)
        adv_Q22 = 1-adv_P22

        # <계산기>!AD10  (Gruppo abilità secondario (Trascendenza/Intense))
        calc_AD10 = adv_Q22

        # <계산기>!AD27  (Valore medio danno per gruppo abilità)
        calc_AD27 = (calc_AD24 if (calc_AD19=='강렬한') else calc_AD25)*calc_AD9 + (calc_AD25 if (calc_AD19=='강렬한') else calc_AD24)*calc_AD10 + (calc_AD21+0.0 if (calc_AD19=='초월한') else calc_AD20+0.0)*0.0

        # <계산기>!AD28  (Danno finale da aumento per gruppo di abilità)
        calc_AD28 = calc_AD27

        # <계산기>!AL19  (Danno aggiuntivo a nemici sopra il 50% HP)
        calc_AL19 = danno_sopra_50pct_hp

        # <계산기>!AL21  (Danno aggiuntivo a nemici sotto il 100% HP)
        calc_AL21 = danno_sotto_100pct_hp

        # <계산기>!AL24  (Aumento DPS finale, fascia HP >50%)
        calc_AL24 = ((((0.0*(10*0.0-(50/100))/(50/100))+1)*(1+calc_AL19)-1 if (0.0>(5/100)) else calc_AL19)+1)*(1+calc_AL21) -1

        # <계산기>!AL13  (Danno finale personaggio, fascia "강배")
        calc_AL13 = (TABLE1[calc_E5].get('21') or 0)

        # <계산기>!AL20  (Danno aggiuntivo a nemici sotto il 50% HP)
        calc_AL20 = danno_sotto_50pct_hp

        # <계산기>!AL25  (Aumento DPS finale, fascia HP <=50%)
        calc_AL25 = (((10*0.0*0.0*2+0.0*0.6+1)*(1+calc_AL20)-1 if (0.0<=(5/100)) else (calc_AL20+1)*(1+0.0+0.0*0.6)-1)+1)*(1+calc_AL21) -1

        # <계산기>!AL14  (Danno finale personaggio, fascia "강배" inversa)
        calc_AL14 = (TABLE1[calc_E5].get('22') or 0)

        # <계산기>!AL15  (Totale)
        calc_AL15 = calc_AL13+calc_AL14

        # <계산기>!AL26  (Danno finale da opzione "강배" (= aumento DPS totale))
        calc_AL26 = (((1+calc_AL24)*calc_AL13 + (1+calc_AL25)*calc_AL14)/calc_AL15 )-1

        # <계산기>!AL5  (Crepuscolo (frammento nome titolo))
        calc_AL5 = titolo_principale=='The Setting Sun'

        # <계산기>!AN5  (Crepuscolo (frammento nome titolo))
        calc_AN5 = 0.15*calc_AL5

        # <계산기>!AP23  (Crepuscolo degli Dei (nome oggetto))
        calc_AP23 = calc_AN5

        # <계산기>!AL6  (Capovolgimento Nero (frammento))
        calc_AL6 = titolo_principale=='Black and White'

        # <계산기>!AN6  (Capovolgimento Nero (frammento))
        calc_AN6 = 0.15*calc_AL6

        # <계산기>!AP24  (Capovolgimento Bianco e Nero (nome titolo))
        calc_AP24 = calc_AN6

        # <계산기>!AL7  (Flusso Naturale (nome titolo))
        calc_AL7 = titolo_principale=='Natural Flow'

        # <계산기>!AN7  (Flusso Naturale (nome titolo))
        calc_AN7 = 0.18*calc_AL7

        # <계산기>!AP25  (Flusso Naturale (nome titolo))
        calc_AP25 = calc_AN7

        # <계산기>!AL8  (Dogma (nome titolo))
        calc_AL8 = titolo_principale=='Dogma'

        # <계산기>!AN8  (Dogma (nome titolo))
        calc_AN8 = 0.25*calc_AL8

        # <계산기>!AP26  (Dogma (nome titolo))
        calc_AP26 = calc_AN8

        # <계산기>!AP32  (Artefatto Giallo 5-pezzi)
        calc_AP32 = ((4/100) if (((artefatto_slot1_colore=='Yellow' and artefatto_slot1_pezzi=='5 Piece') or (artefatto_slot2_colore=='Yellow' and artefatto_slot2_pezzi=='5 Piece'))) else 0)

        # <계산기>!AP34  (Pietra Incisione (Att. Fisico/Magico %))
        # MODIFICATO: 0.010625 → incisione_oro_danno_abilita
        calc_AP34 = (0.0 if (calc_E6=="Fisico") else incisione_oro_danno_abilita)

        # <교체 정보>!E12  (Forma di attacco)
        swap_E12 = (TABLE1[calc_E5].get('2') or 0)

        # <교체 정보>!EY27  (Campo inserimento manuale buff di party)
        swap_EY27 = (0.0 if (swap_E12=="Fisico") else 0.0) +1

        # <교체 정보>!FA33  (Calcolatore finale)
        swap_FA33 = max(1.1,1.0,swap_EY27)

        # <계산기>!AP37  (Buff - Aumento Att. Fisico/Magico di party)
        # MODIFICATO: swap_FA33 - 1 → buff_party_danno_abilita
        calc_AP37 = buff_party_danno_abilita

        # <계산기>!AH20  (Riduzione tempo ricarica abilità Trascendenza)
        calc_AH20 = riduzione_ricarica_abilita_coraggio

        # <계산기>!AX27  (Flag: classe specifica (Gembliss)?)
        calc_AX27 = classe=='Gembliss'

        # <계산기>!AY29  (Limite massimo riduzione ricarica finale)
        calc_AY29 = (0.24 if (calc_AX27) else 0.35)

        # <계산기>!AX32  (Riduzione ricarica abilità Trascendenza)
        calc_AX32 = (calc_AY29 if (calc_AH20>calc_AY29) else calc_AH20)

        # <계산기>!AY32  (Riduzione ricarica abilità Trascendenza)
        calc_AY32 = 1/(1-calc_AX32)

        # <계산기>!AY37  (Tasso d'uso finale abilità Trascendenza)
        calc_AY37 = calc_AY32*1.0*1.0

        # <계산기>!AH19  (Riduzione tempo di ricarica abilità Intense)
        calc_AH19 = riduzione_ricarica_abilita_forza

        # <계산기>!AX31  (Riduzione ricarica abilità Intense)
        calc_AX31 = (calc_AY29 if (calc_AH19>calc_AY29) else calc_AH19)

        # <계산기>!AY31  (Riduzione ricarica abilità Intense)
        calc_AY31 = 1/(1-calc_AX31)

        # <계산기>!AY36  (Tasso d'uso finale abilità Intense)
        calc_AY36 = calc_AY31*1.0*1.0

        # <계산기>!BB34  (Abilità della linea principale)
        calc_BB34 = calc_AD19

        # <계산기>!BB36  (Abilità della linea principale)
        calc_BB36 = calc_AD9

        # <계산기>!BB37  (Linea abilità secondaria)
        calc_BB37 = calc_AD10

        # <계산기>!BB38  (Abilità Trascendenza)
        calc_BB38 = (0.0+calc_BB36 if (calc_BB34=='초월한') else calc_BB37)

        # <계산기>!BB39  (Abilità Intense (di supporto al calcolo))
        calc_BB39 = (0.0+calc_BB36 if (calc_BB34=='강렬한') else calc_BB37)

        # <계산기>!AY38  (Tasso d'uso abilità (corretto))
        calc_AY38 = (calc_AY37 if (calc_AD19=='초월한') else calc_AY36)*calc_BB38/(calc_BB38+calc_BB39) + (calc_AY36 if (calc_AD19=='초월한') else calc_AY37)*calc_BB39/(calc_BB38+calc_BB39)

        # <계산기>!AY41  (Moltiplicatore di aumento DPS)
        calc_AY41 = (calc_AY38-1)*0.24 + 1

        # <계산기>!AP40  (Tasso d'uso abilità)
        calc_AP40 = calc_AY41

        # <계산기>!AP43  (Titolo alternativo (switch))
        calc_AP43 = (TABLE4.get(titolo_buff, 1) or 1)

        # <계산기>!AP45  (Calcolo danno finale)
        # MODIFICATO: 0.07→pet_incoraggiamento, 0.05→god_buff, 0.13→top, 0.010625→incisione_oro_danno_abilita, 0.1→buff_party_danno_abilita, 0.2→set_effect
        calc_AP45 = (1+0.0)*(1+0.1025)*(1+0.05)*(1+0.04)*(1+calc_AP23)*(1+calc_AP24)*(1+calc_AP25)*(1+calc_AP26)*(1+pet_incoraggiamento)*(1+god_buff)*(1+0.05)*(1+0.3)*(1+(top_livello_potenziamento+2)/100)*(1+calc_AP32)*(1+0.0)*(1+calc_AP34)*(1+incisione_oro_danno_abilita)*(1+buff_party_danno_abilita)*(1+calc_AP37)*(1+0.0)*(1+set_effect)*(1+0.0)*calc_AP40*1.2*calc_AP43-1

        # <계산기>!AT19  (Stat Adattamento)
        calc_AT19 = adattamento

        # <계산기>!AT23  (Adattamento finale)
        calc_AT23 = (0.6 if (calc_AT19+0.0+0.0>0.6) else calc_AT19+0.0+0.0)+0.08

        # <계산기>!AT25  (Danno finale aumentato da Adattamento)
        calc_AT25 = (1-(0.95-calc_AT23 if (0.95-calc_AT23>=0) else 0))/(1-0.95) - 1

        # <계산기>!AT32  (Aumento finale di potenza da Adattamento)
        calc_AT32 = (calc_AT25+1)*0.541666666666667-1

        # <계산기>!E25  (Attacco Fisico % (stat%))
        calc_E25 = (1 if (0.0==0) else calc_E21/0.0)-1

        # <계산기>!E26  (Attacco Magico % (stat%))
        calc_E26 = (1 if (0.0==0) else calc_E22/0.0)-1

        # <계산기>!AL43  (Quota di danno nella fascia "강배")
        calc_AL43 = (1+calc_AL24)/(2+calc_AL24+calc_AL25)

        # <계산기>!AL44  (Quota di danno fascia "강배" inversa)
        calc_AL44 = (1+calc_AL25)/(2+calc_AL24+calc_AL25)

        # <계산기>!AJ45  (Flag: opzione meta attiva)
        calc_AJ45 = classe=='Metamorphy'

        # <계산기>!AL45  (Bonus % Att. Fisico limitato al 'meta' attuale)
        calc_AL45 = ((10/100)*calc_AL43+(20/100)*calc_AL44)*calc_AJ45

        # <계산기>!AA4  ()
        calc_AA4 = (calc_E25 if (calc_E6=="Fisico") else calc_E26) + calc_AL45

        # <계산기>!AB4  ()
        calc_AB4 = (((1+ calc_AA4 + (1/100)) / (1+ calc_AA4)) ) -1

        # <계산기>!AB7  (Moltiplicatore finale)
        calc_AB7 = (calc_AB4 if (0.0) else 1)*0.0 +1

        # <계산기>!E44  (Potenza reale (costante))
        calc_E44 = (calc_E33 if (calc_E6=="Fisico") else calc_E34)*calc_Q50*(1+calc_V32)*(1+calc_V39)*(1+calc_V44)*(1+calc_V50)*(1+calc_Z24)*(1+calc_AD28)*(1+0.0)*(1+calc_AL26)*(1+0.0)*(1+0.0)*(1+calc_AP45)*(1+calc_AT32)*(calc_AB7)*(0.0913069221109081)*((TABLE2.get(calc_E5, 0) or 0))*1.0*1.02354145342886

        return calc_E44