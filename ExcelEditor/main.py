"""
Ashal -> Python Total Power

- Ashal viene aperto con Playwright.
- I dati vengono letti direttamente da Ashal.
- I dati vengono trasformati in CharacterInput.
- Total Power viene calcolato direttamente da Python.
- Excel NON viene utilizzato.
"""

from playwright.sync_api import sync_playwright

from elaborate import CharacterInput, KorCalculator


# ============================================================
# CONFIGURAZIONE
# ============================================================

URL = (
    "https://www.ashal.eu/calcs/equip?$41&85maw2Cw2uw2uw2ww2uw2o!31wU!210102040gxk!jgwxx424448ggwx12244888g0w12I5j1g!2g0w10204N1E!i1x3264c8ogMxx3264c8ogMxx3265oaC4E!22080g0w235e!i2w54ackgExh2y54a8kgExh2y54ab0lc1w!2A20401044as!i94i8Ah8yh4y94i8Ah8yh4y94i8AlwGi0w0880g0wK1s2M!5w10204080g0w10204080g0w10204080gbwn0K1s2U5Mbwn0K040o0Mw!66wa9v14i_60BYAgU!3ew!214!36Ii045w!3_!3awwgEpw!210Yqb2bg!24x0w0a!317EM04080g0w108!2w1080Ew4!41B5aucc0w4080g1Fdi2sk0w!4M513g!2A0w!31!9w!31!819p95FUqmF7A0U!41BAOO0Opcw!45E0E0J0Qc!5k&1g52Aa5okbgH50mb0QS0fQ23U2gg5c0rk0SG1xU11oy314728d41c01Q8-E2QM2P1Au0T01&--------------------ciD4Ar4&z6sEpaE1Ww&8&!-!-!D&"
)


# ============================================================
# ASHAL
# ============================================================

def get_value(page, element_id):
    locator = page.locator(
        f"[id='{element_id}']"
    )

    if locator.count() == 0:
        return None

    value = locator.first.text_content()

    if value is None:
        return None

    return value.strip()


def get_selected_class(page):
    char_locator = page.locator(
        "input[name='accs_char']:checked"
    )

    if char_locator.count() == 0:
        raise RuntimeError(
            "Nessun personaggio selezionato in Ashal."
        )

    char_value = char_locator.first.get_attribute(
        "value"
    )

    if not char_value:
        raise RuntimeError(
            "Impossibile leggere il personaggio selezionato."
        )

    class_locator = page.locator(
        f"input[name='accs_class_{char_value}']:checked"
    )

    if class_locator.count() == 0:
        raise RuntimeError(
            f"Nessuna classe selezionata per '{char_value}'."
        )

    class_value = class_locator.first.get_attribute(
        "value"
    )

    if not class_value:
        raise RuntimeError(
            f"Impossibile leggere la classe di '{char_value}'."
        )

    class_name = class_value.replace(
        "_",
        " "
    )

    class_name_map = {
        "code ultimate": "Code: Ultimate",
        "code essencia": "Code: Esencia",
        "code sariel": "Code: Sariel",
        "code antithese": "Code: Antithese",
    }

    return class_name_map.get(
        class_name,
        class_name.title()
    )


def parse_number(value):
    if value is None:
        return None

    cleaned = str(value).strip()

    cleaned = cleaned.replace("%", "")
    cleaned = cleaned.replace(" ", "")
    cleaned = cleaned.replace("\xa0", "")

    if "," in cleaned and "." not in cleaned:
        cleaned = cleaned.replace(",", ".")
    else:
        cleaned = cleaned.replace(",", "")

    try:
        return float(cleaned)
    except ValueError:
        return None


# ============================================================
# START
# ============================================================

print(
    "\n=============================================="
)

print(
    "       ASHAL -> KOR CALCULATOR"
)

print(
    "==============================================\n"
)


# ============================================================
# PLAYWRIGHT / ASHAL
# ============================================================

with sync_playwright() as p:

    print(
        "Apro Ashal..."
    )

    browser = p.chromium.launch(
        headless=False
    )

    page = browser.new_page()

    page.goto(
        URL,
        wait_until="domcontentloaded"
    )

    print(
        "Attendo caricamento Ashal..."
    )

    page.wait_for_timeout(
        5000
    )

    print(
        "Ashal caricato.\n"
    )


    # ========================================================
    # CLASSE SELEZIONATA
    # ========================================================

    class_name = get_selected_class(
        page
    )

    print(
        f"Classe selezionata in Ashal: {class_name}"
    )


    # ========================================================
    # ATTACK RANGE
    # ========================================================

    print(
        "Attendo 2 secondi prima di leggere "
        "Attack Range..."
    )

    page.wait_for_timeout(
        2000
    )

    print(
        "Leggo Attack Range dopo Maximize..."
    )

    matk_min = get_value(
        page,
        "accs_total_norm_matk_min_maxi"
    )

    patk_min = get_value(
        page,
        "accs_total_norm_patk_min_maxi"
    )

    matk_max = get_value(
        page,
        "accs_total_norm_matk_max_maxi"
    )

    patk_max = get_value(
        page,
        "accs_total_norm_patk_max_maxi"
    )


    # ========================================================
    # CONVERSIONE ATTACK
    # ========================================================

    matk_min_number = parse_number(
        matk_min
    )

    patk_min_number = parse_number(
        patk_min
    )

    matk_max_number = parse_number(
        matk_max
    )

    patk_max_number = parse_number(
        patk_max
    )


    if (
        matk_min_number is not None
        and
        patk_min_number is not None
    ):
        min_attack = max(
            matk_min_number,
            patk_min_number
        )
    else:
        min_attack = None


    if (
        matk_max_number is not None
        and
        patk_max_number is not None
    ):
        max_attack = max(
            matk_max_number,
            patk_max_number
        )
    else:
        max_attack = None


    # ========================================================
    # DATI ASHAL
    # ========================================================

    ashal_data = {

        "Adaptation (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_adapt"
                )
            ),

        "Polarize (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_aadmg"
                )
            ),

        "DMG below 50% HP":
            parse_number(
                get_value(
                    page,
                    "accs_total_dmg50"
                )
            ),

        "DMG above 50% HP":
            parse_number(
                get_value(
                    page,
                    "accs_total_dmg50+"
                )
            ),

        "DMG below 100% HP":
            parse_number(
                get_value(
                    page,
                    "accs_total_dmg100"
                )
            ),

        "Continuous DMG":
            parse_number(
                get_value(
                    page,
                    "accs_total_acdmg"
                )
            ),

        "Boss Damage (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_bossdmg"
                )
            ),

        "Critical Chance (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_crit"
                )
            ),

        "Maximize (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_maxi"
                )
            ),

        "All Skill Dmg Increase (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_alldmg"
                )
            ),

        "Strength Skill Dmg (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_strength"
                )
            ),

        "Bravery Skill Dmg (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_brave"
                )
            ),

        "Min Attack w/ Maximize":
            min_attack,

        "Mag. Atk w/ Maximize":
            max_attack,

        "Critical Damage (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_critdmg"
                )
            ),

        "Strength Skill CDR (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_strengthcdr"
                )
            ),

        "Bravery Skill CDR (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_bravecdr"
                )
            ),

        "Action Speed (%)":
            parse_number(
                get_value(
                    page,
                    "accs_total_norm_as"
                )
            ),
    }


    # ========================================================
    # STAMPA DATI ASHAL
    # ========================================================

    print(
        "\n=============================================="
    )

    print(
        "              DATI ASHAL"
    )

    print(
        "==============================================\n"
    )

    for name, value in ashal_data.items():

        print(
            f"{name:<40} {value}"
        )


    print(
        "\n----------------------------------------------"
    )

    print(
        f"MATK min after Maximize : {matk_min}"
    )

    print(
        f"PATK min after Maximize : {patk_min}"
    )

    print(
        f"Min Attack              : {min_attack}"
    )

    print()

    print(
        f"MATK max after Maximize : {matk_max}"
    )

    print(
        f"PATK max after Maximize : {patk_max}"
    )

    print(
        f"Max Attack              : {max_attack}"
    )


    # ========================================================
    # CHIUSURA ASHAL
    # ========================================================

    print(
        "\nChiudo browser Ashal..."
    )

    browser.close()


# ============================================================
# CHARACTER INPUT
# ============================================================

character = CharacterInput(

    # --------------------------------------------------------
    # CONFIGURAZIONE PERSONAGGIO
    # --------------------------------------------------------

    classe=class_name,

    titolo_principale="Dogma",

    titolo_buff="Concerto",

    atma="Atma of the Stream",

    artefatto_slot1_colore="Yellow",
    artefatto_slot1_pezzi="5 Piece",

    artefatto_slot2_colore="Yellow",
    artefatto_slot2_pezzi="1 Piece or Not Equipped",


    # --------------------------------------------------------
    # STATISTICHE ASHAL
    # --------------------------------------------------------

    attacco_magico=
        ashal_data["Min Attack w/ Maximize"],

    attacco_magico_con_maximize=
        ashal_data["Mag. Atk w/ Maximize"],

    probabilita_critico=
        ashal_data["Critical Chance (%)"] / 100.0,

    danno_critico=
        ashal_data["Critical Damage (%)"] / 100.0,

    maximize=
        ashal_data["Maximize (%)"] / 100.0,

    polarize=
        ashal_data["Polarize (%)"] / 100.0,

    danno_boss=
        ashal_data["Boss Damage (%)"] / 100.0,

    adattamento=
        ashal_data["Adaptation (%)"] / 100.0,

    danno_sopra_50pct_hp=
        ashal_data["DMG above 50% HP"] / 100.0,

    danno_sotto_50pct_hp=
        ashal_data["DMG below 50% HP"] / 100.0,

    danno_sotto_100pct_hp=
        ashal_data["DMG below 100% HP"] / 100.0,

    danno_continuo_3s=
        ashal_data["Continuous DMG"] / 100.0,

    danno_abilita_forza=
        ashal_data["Strength Skill Dmg (%)"] / 100.0,

    danno_abilita_coraggio=
        ashal_data["Bravery Skill Dmg (%)"] / 100.0,

    riduzione_ricarica_abilita_forza=
        ashal_data["Strength Skill CDR (%)"] / 100.0,

    riduzione_ricarica_abilita_coraggio=
        ashal_data["Bravery Skill CDR (%)"] / 100.0,

    aumento_danno_tutte_abilita=
        ashal_data["All Skill Dmg Increase (%)"] / 100.0,
)


# ============================================================
# TOTAL POWER PYTHON
# ============================================================

python_total_power = KorCalculator.calculate(
    character
)


# ============================================================
# OUTPUT
# ============================================================

print(
    "\n=============================================="
)

print(
    "              TOTAL POWER"
)

print(
    "==============================================\n"
)

print(
    f"Classe             : {class_name}"
)

print(
    f"Python Total Power : {python_total_power:,.6f}"
)


print(
    "\n=============================================="
)

print(
    "        OPERAZIONE COMPLETATA"
)

print(
    "=============================================="
)

print(
    "\nTotal Power Python finale:"
)

print(
    f"{python_total_power:,.6f}"
)

input(
    "\nPremi INVIO per terminare..."
)