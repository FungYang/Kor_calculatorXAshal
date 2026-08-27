"""All lookup data used by the KOR calculator.

Put the maintained class tables TABLE1/TABLE2/TABLE3 in this module too.
The calculator imports them directly, so the normal application call is simply:

    calculator = KorCalculator()

TABLE1: class stats/passives (the existing class database)
TABLE2: class power coefficient
TABLE3: class-specific critical special value from <직업별 특이사항>!C:I
"""

# ---------------------------------------------------------------------------
# CLASS TABLES
# ---------------------------------------------------------------------------
# Replace these three placeholders with the TABLE1/TABLE2/TABLE3 dictionaries
# already maintained by the application. Keeping them here makes this module
# the single source of truth for all calculator lookup tables.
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
    'Knight Emperor': 0.9956237,
    'Rune Master': 0.9955499,
    'Immortal': 0.9992881,
    'Genesis': 1.0000000,
    'Aether Sage': 0.9900465,
    'Oz Sorcerer': 0.9900465,
    'Metamorphy': 1.0000000,
    'Lord Azoth': 0.9878434,
    'Anemos': 1.0000000,
    'Daybreaker': 1.0000000,
    'Twilight': 1.0000000,
    'Prophetess': 1.0000000,
    'Furious Blade': 1.0000000,
    'Rage Hearts': 0.9858022,
    'Nova Imperator': 0.9909950,
    'Revenant': 1.0000000,
    'Code: Ultimate': 1.0000000,
    'Code: Essencia': 0.9900465,
    'Code: Sariel': 1.0000000,
    'Code: Antithese': 1.0000000,
    'Comet Crusader': 0.9977375,
    'Fatal Phantom': 0.9900465,
    'Centurion': 0.9896682,
    'Dius Aer': 0.9900465,
    'Apsara': 1.0000000,
    'Devi': 1.0000000,
    'Shakti': 1.0000000,
    'Surya': 1.0000000,
    'Empire Sword': 1.0000000,
    'Flame Lord': 1.0000000,
    'Bloody Queen': 0.9818848,
    'Adrestia': 1.0000000,
    'Doom Bringer': 0.9867817,
    'Dominator': 1.0000000,
    'Mad Paradox': 0.9943768,
    'Overmind': 0.9977375,

    'Timoria': 0.9979930,
    'Ishtar': 0.9991279,
    'Iblis': 0.9913087,
    'Nihilida': 0.9811364,

    'Tempest Burster': 0.9953038,
    'Black Massacre': 0.9826704,
    'Minerva': 0.9798448,
    'Prime Operator': 0.9995884,
    'Richter': 1.0000000,
    'Bluhen': 1.0000000,
    'Herrscher': 0.9759275,
    'Opferung': 1.0000000,
    'Eternity Winner': 0.9923461,
    'Radiant Soul': 1.0000000,
    'Nisha Labyrinth': 1.0000000,
    'Twins Picaro': 1.0000000,
    'Liberator': 1.0000000,
    'Celestia': 1.0000000,
    'Nyx Pieta': 1.0000000,
    'Morpheus': 1.0000000,
    'Gembliss': 1.0000000,
    'Avarice': 1.0000000,
    'Achlys': 1.0000000,
    'Mischief': 1.0000000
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
TABLE4= {
    'Knight Emperor': 1841100053.41083,
    'Rune Master': 2074704803.80317,
    'Immortal': 2411405838.0,
    'Genesis': 1824161710.83944,
    'Aether Sage': 1649376557.81603,
    'Oz Sorcerer': 1679180602.92496,
    'Metamorphy': 2015791482.61286,
    'Lord Azoth': 1706504757.93148,
    'Anemos': 2004921017.71416,
    'Daybreaker': 2138107562.59144,
    'Twilight': 1889350129.14361,
    'Prophetess': 2117879598.01187,
    'Furious Blade': 1817138664.75296,
    'Rage Hearts': 2013211426.76987,
    'Nova Imperator': 1970916931.49635,
    'Revenant': 1975960928.57213,
    'Code: Ultimate': 1934676384.86163,
    'Code: Esencia': 1683496247.40069,
    'Code: Sariel': 2122482839.0,
    'Code: Antithese': 1898245067.40786,
    'Comet Crusader': 1717132607.75966,
    'Fatal Phantom': 1649376557.81603,
    'Centurion': 1712359910.85915,
    'Dius Aer': 1646071385.18629,
    'Apsara': 1801563188.90137,
    'Devi': 1875626928.7283,
    'Shakti': 1866939775.32356,
    'Surya': 1879488663.33049,
    'Empire Sword': 1894788759.04275,
    'Flame Lord': 1795343144.56938,
    'Bloody Queen': 2388463063.25718,
    'Adrestia': 1840591552.97771,
    'Doom Bringer': 2609165945.80936,
    'Dominator': 2118471508.99825,
    'Mad Paradox': 1972863237.86269,
    'Overmind': 1745830957.87951,
    'Timoria': None,
    'Ishtar': None,
    'Iblis': None,
    'Nihilida': None,
    'Tempest Burster': 1821306048.99019,
    'Black Massacre': 2160758011.08587,
    'Minerva': 1961359459.0,
    'Prime Operator': 1973765528.82767,
    'Richter': 2173571483.0,
    'Bluhen': 1879488663.33049,
    'Herrscher': 2249298562.10179,
    'Opferung': 1890550963.8992,
    'Eternity Winner': 2026679274.45615,
    'Radiant Soul': 1881241168.81477,
    'Nisha Labyrinth': 1781032932.55763,
    'Twins Picaro': 1824161710.83944,
    'Liberator': 2052654890.81994,
    'Celestia': 2051575010.464,
    'Nyx Pieta': 1823724441.61969,
    'Morpheus': 1873258507.07618,
    'Gembliss': 1756446233.0,
    'Avarice': 1941348139.0,
    'Achlys': 1867656043.21379,
    'Mischief': 2163911644.67895,
}

ATMA_TYPES = {
    "Atma of Fire": "Fire",
    "Atma of Darkness": "Darkness",
    "Atma of the Earth": "Earth",
    "Atma of Forest": "Forest",
    "Atma of the Stream": "Stream",
    "Atma of Wind": "Wind",
    "N/A": "N/A",
}

# <교체 정보>!EL4:ER8. Columns are Fire, Darkness, Earth, Forest, Stream, Wind.
ATMA_RARITIES = ["Unique", "Elite", "Rare", "Common", "N/A"]

ATMA_EFFECT_BY_RARITY = {
    "Fire":     {"Unique": 0.20, "Elite": 0.16, "Rare": 0.13, "Common": 0.10, "N/A": 0.00},
    "Darkness": {"Unique": 0.25, "Elite": 0.21, "Rare": 0.18, "Common": 0.15, "N/A": 0.00},
    "Earth":    {"Unique": 0.20, "Elite": 0.16, "Rare": 0.13, "Common": 0.10, "N/A": 0.00},
    "Forest":   {"Unique": 0.30, "Elite": 0.26, "Rare": 0.23, "Common": 0.20, "N/A": 0.00},
    "Stream":   {"Unique": 0.20, "Elite": 0.16, "Rare": 0.13, "Common": 0.10, "N/A": 0.00},
    "Wind":     {"Unique": 0.004, "Elite": 0.003, "Rare": 0.002, "Common": 0.000, "N/A": 0.00},
    "N/A":      {"Unique": 0.0, "Elite": 0.0, "Rare": 0.0, "Common": 0.0, "N/A": 0.0},
}

TITLE_BUFF_BONUS = {
    "Guardian of Elrianode": 0.15,
    "Freed Shadow": 0.15,
    "Concerto": 0.20,
    "N/A": 0.00,
}

MAIN_TITLE_BONUS = {
    "The Setting Sun": 0.15,
    "Black and White": 0.15,
    "Natural Flow": 0.18,
    "Dogma": 0.25,
}

TOP_ITEM_BONUS = {
    "N/A": 0.00,
    "Demonic Vine Crown": 0.10,
    "Soul Crown": 0.05,
    "Maestro Halo": 0.1025,
    "Eroded Thorn Horn": 0.1536,
}

BOTTOM_ITEM_BONUS = {
    "N/A": 0.00,
    "Baryon's Fur Ornament": 0.05,
    "Elite Glitter Face Guard": 0.06,
}

RING_ITEM_BONUS = {
    "N/A": 0.00,
    "Complete Energy Conversion Device": 0.03,
    "mirror world ring": 0.04,
}

# <교체 정보>!FL14:FT18
FURNITURE_BUFFS = {
    "Furniture Blessing (Enhanced)": {"crit": 0.05, "maximize": 0.05, "adaptation": 0.00, "attack": 0.00, "final": 1.00, "boss": 0.02, "crit_damage": 0.0},
    "Denifs Blessing":              {"crit": 0.05, "maximize": 0.05, "adaptation": 0.00, "attack": 0.00, "final": 1.00, "boss": 0.00, "crit_damage": 0.0},
    "Raid Party's Resolve":         {"crit": 0.00, "maximize": 0.00, "adaptation": 0.02, "attack": 0.00, "final": 1.00, "boss": 0.02, "crit_damage": 0.0},
    "Coexistence buff":             {"crit": 0.00, "maximize": 0.00, "adaptation": 0.03, "attack": 0.00, "final": 1.05, "boss": 0.00, "crit_damage": 0.0},
    "N/A":                           {"crit": 0.00, "maximize": 0.00, "adaptation": 0.00, "attack": 0.00, "final": 1.00, "boss": 0.00, "crit_damage": 0.0},
}

# <교체 정보>!FV14:GD18
ELIXIR_BUFFS = {
    "Heavenly Dessert Party":   {"crit": 0.00, "maximize": 0.00, "adaptation": 0.00, "adaptation_elixir": 0.00, "attack": 0.00, "boss": 0.00, "final": 1.05},
    "Adaptation Elixir":        {"crit": 0.00, "maximize": 0.00, "adaptation": 0.03, "adaptation_elixir": 0.03, "attack": 0.00, "boss": 0.00, "final": 1.00},
    "Adaptation Giant Elixir":  {"crit": 0.00, "maximize": 0.00, "adaptation": 0.03, "adaptation_elixir": 0.03, "attack": 0.15, "boss": 0.00, "final": 1.00},
    "Blessed Giant Elixir":     {"crit": 0.00, "maximize": 0.00, "adaptation": 0.00, "adaptation_elixir": 0.00, "attack": 0.15, "boss": 0.00, "final": 1.00},
    "N/A":                      {"crit": 0.00, "maximize": 0.00, "adaptation": 0.00, "adaptation_elixir": 0.00, "attack": 0.00, "boss": 0.00, "final": 1.00},
}

# <교체 정보>!GK14:GS16
EVENT_BUFFS = {
    "Powerful Punch Master (Adapt 20%)": {"crit": 0.00, "maximize": 0.00, "adaptation": 0.20, "attack": 0.00, "boss": 0.00, "final": 1.00},
    "Halloween Buff(Adapt 3%, Atk 3%)": {"crit": 0.00, "maximize": 0.00, "adaptation": 0.03, "attack": 0.00, "boss": 0.00, "final": 1.03},
    "N/A":                           {"crit": 0.00, "maximize": 0.00, "adaptation": 0.00, "attack": 0.00, "boss": 0.00, "final": 1.00},
}

# <교체 정보>!EW14:FB17 and FD14:FI17 are combined here.
SUPPORT_BUFFS = {
    "N/A": {
        "crit": 0.00, "maximize": 0.00, "boss": 0.00,
        "final": 1.00, "crit_damage": 1.00, "skill_damage": 1.00, "attack": 1.00,
    },
    "Activated 1 (Party Crit, ASD 10%)": {
        "crit": 0.00, "maximize": 0.00, "boss": 0.00,
        "final": 1.00, "crit_damage": 1.10, "skill_damage": 1.10, "attack": 1.00,
    },
    "Activated 2 (Party Crit, Phys, Mag. Atk 10%)": {
        "crit": 0.00, "maximize": 0.00, "boss": 0.00,
        "final": 1.00, "crit_damage": 1.10, "skill_damage": 1.10, "attack": 1.10,
    },
    "Activated 3 (Party Crit 10%)": {
        "crit": 0.00, "maximize": 0.00, "boss": 0.00,
        "final": 1.00, "crit_damage": 1.10, "skill_damage": 1.00, "attack": 1.00,
    },
}

POTION_FINAL_DAMAGE = {
    "Fighter Potion": 1.30,
    "Expedition Potion": 1.15,
    "N/A": 1.00,
}

MARK_FINAL_DAMAGE = {
    "Ariel’s Special Gift Mark": 1.05,
    "N/A": 1.00,
}

# Set-effect inputs used by AP39/AP41. The default values reproduce the workbook's
# own non-simulator branch. For a simulator-backed setup these can be overridden.
SET_EFFECTS = {
    "Exascale Compute (Red)": {"skill": 0.20, "final": 0.00},
    "Exascale Cycle (Blue)": {"skill": 0.08, "final": 0.00},
    "Exascale Restore (Green)": {"skill": 0.00, "final": 0.04},
    "N/A": {"skill": 0.00, "final": 0.00},
}

# ============================================================
# ADAPTATION_DB - Crit DB per campo di riferimento
# ============================================================

# ============================================================
# ADAPTATION_DB_CRIT - Crit DB per campo di riferimento (<Main>!L35)
# ============================================================

ADAPTATION_DB_CRIT = {
    "Default\n(2026-01-16)": 0.30,
    "Orchestra Hall\n(Doom Aporia)": 0.30,
    "CBerthe Raid (15)": 0.40,
    "CRosso Raid (12-2)": 0.35,
    "Abyss Raid (18-4)": 0.30,
    "Abyss Raid (18-2,3)": 0.20,
    "Abyss Raid (18-1)": 0.10,
    "Berthe Raid (15)": 0.00,
    "Rosso Raid (12)": 0.00,
    "Elrianode (=Enviornment Debuff x)": 0.00,
    "Monaterra, Tirnog": 0.00,
    "Custom : Enviornment Debuff 95% (=The Great Steel Wall)": 0.00,
    "Custom : Enviornment Debuff 90%": 0.00,
    "Custom : Enviornment Debuff 80%": 0.00,
    "Custom : Enviornment Debuff 70%": 0.00,
    "Custom : Enviornment Debuff 60%": 0.00,
    "Custom : Enviornment Debuff 50%": 0.00,
    "Custom : Enviornment Debuff 40%": 0.00,
    "Custom : Enviornment Debuff 30%": 0.00,
    "Custom : Enviornment Debuff 20%": 0.00,
    "Custom : Enviornment Debuff 10%": 0.00,
}

# ============================================================
# ADAPTATION_DB_ADAPT - Adaptation DB per campo di riferimento (<Main>!L34)
# ============================================================

ADAPTATION_DB_ADAPT = {
    "Default\n(2026-01-16)": 0.95,
    "Orchestra Hall\n(Doom Aporia)": 0.95,
    "CBerthe Raid (15)": 0.90,
    "CRosso Raid (12-2)": 0.90,
    "Abyss Raid (18-4)": 0.90,
    "Abyss Raid (18-2,3)": 0.90,
    "Abyss Raid (18-1)": 0.90,
    "Berthe Raid (15)": 0.80,
    "Rosso Raid (12)": 0.50,
    "Elrianode (=Enviornment Debuff x)": 0.00,
    "Monaterra, Tirnog": 0.90,
    "Custom : Enviornment Debuff 95% (=The Great Steel Wall)": 0.95,
    "Custom : Enviornment Debuff 90%": 0.90,
    "Custom : Enviornment Debuff 80%": 0.80,
    "Custom : Enviornment Debuff 70%": 0.70,
    "Custom : Enviornment Debuff 60%": 0.60,
    "Custom : Enviornment Debuff 50%": 0.50,
    "Custom : Enviornment Debuff 40%": 0.40,
    "Custom : Enviornment Debuff 30%": 0.30,
    "Custom : Enviornment Debuff 20%": 0.20,
    "Custom : Enviornment Debuff 10%": 0.10,
}

SKILL_SHARE_DEFAULTS = {"strength": 0.15, "bravery": 0.85}

# <투력상수계산> fixed calibration cells.
POWER_CONSTANTS = {

    #CLASS FACTOR 1 CONSTANTS
    "Q4": 0.102198223372405,
    "E4": 1.2,
    "F4": 0.9,
    "P10": 0.85,
    "Q10": 0.35,
    "X11": TABLE1['Immortal']["15"],
    "W11": TABLE1['Immortal']["14"],

    #<투력상수계산> Group Correction in questo foglio?
    "R4": 1.0,
    "S4": (13 / 14) * ((0.1 / 1.3 + 1) / 1.1) * 1.063,
    "T4": 0.93096260647714,
    "U4": 1.0,
    "V4": 1.0,
    "W4": 1.0,

    #CLASS FACTOR 2 CONSTANTS
    "L68" : 0.938887825543364,
    "J8" : 1841100053.41083,
        
    
    "normal_strength_factor": 1.2,
    "normal_bravery_factor": 0.9,
    "adaptation_to_power": 0.541666666666667,
}
