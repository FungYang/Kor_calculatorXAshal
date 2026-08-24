#!/usr/bin/env python3
"""
filter_accessories.py

Filtra il file "ashal_accessory_options.json" esportato dal calculator
Ashal, mantenendo solo le opzioni relative ai set scelti e le rispettive
versioni [NO SET].

NORMALIZZAZIONE AUTOMATICA DEI DUPLICATI:

Ashal può presentare alcune opzioni SET/[NO SET] con lo stesso identico
nome, dimenticando di aggiungere "[NO SET]" alla seconda.

Esempio:

    value 41 -> Ballad of Hwarang Arm Accessory
    value 42 -> Ballad of Hwarang Arm Accessory

Il filtro riconosce automaticamente il caso e lo trasforma in:

    value 41 -> Ballad of Hwarang Arm Accessory
    value 42 -> [NO SET] Ballad of Hwarang Arm Accessory

La regola è GENERICA:

    stesso select_id
    + stesso nome
    + più VALUE

=> il VALUE maggiore viene considerato [NO SET].

Il VALUE originale di Ashal non viene mai modificato.

USO:
    Metti questo script nella STESSA cartella di:

        ashal_accessory_options.json

    Esegui lo script.

    Il risultato viene salvato come:

        ashal_accessory_filtered.json
"""

import json
import re
from pathlib import Path


# ============================================================
# CONFIG FILE
# ============================================================

SCRIPT_DIR = Path(__file__).resolve().parent

INPUT_FILE = SCRIPT_DIR / "ashal_accessory_options.json"
OUTPUT_FILE = SCRIPT_DIR / "ashal_accessory_filtered.json"


# ============================================================
# REGOLE DI FILTRAGGIO
# ============================================================

# Set generici:
# vengono tenuti in QUALSIASI categoria.

GENERIC_KEYWORDS = [
    "Veritas",
    "Ballad",
    "Aries",
    "Grandiflora",
    "Crest Drain",
    "Tiger's Tale",
    "Erebus",
    "Vita Fontana",
]


# Set con categoria ristretta.
# La keyword viene tenuta SOLO nello slot indicato.

RESTRICTED_KEYWORDS = {
    "Aether Nobilitas": {
        "accs_topacc_ib_select"
    },

    "Tourbillon Assemble": {
        "accs_faceear_ib_select"
    },
}


# ============================================================
# VALUE OVERRIDES
# ============================================================

# Eventuali VALUE che devono essere mantenuti anche se
# il testo non permette di riconoscerli.
#
# Questa parte rimane disponibile per anomalie specifiche
# che non possono essere risolte dalla regola generale.

VALUE_OVERRIDES = {
    "accs_arm_ib_select": {
        "41",
        "42",
    },
}


# ============================================================
# NORMALIZZAZIONE DUPLICATI
# ============================================================

def normalize_duplicate_no_set(data: dict) -> dict:
    """
    Corregge automaticamente i casi in cui Ashal presenta
    due opzioni con lo stesso identico nome ma VALUE diversi.

    Regola:

        stesso select_id
        stesso text
        almeno due VALUE

    -> il VALUE numericamente maggiore viene marcato [NO SET].

    Esempio:

        41 | Ballad of Hwarang Arm Accessory
        42 | Ballad of Hwarang Arm Accessory

    diventa:

        41 | Ballad of Hwarang Arm Accessory
        42 | [NO SET] Ballad of Hwarang Arm Accessory

    Il VALUE originale viene mantenuto.
    """

    result = {
        "elements": {}
    }

    for select_id, select_data in data.get(
        "elements",
        {}
    ).items():

        # Copia della struttura originale
        new_select = dict(select_data)

        options = select_data.get(
            "options",
            []
        )

        # Copiamo le opzioni per non modificare
        # direttamente il JSON originale in memoria.
        new_options = [
            dict(option)
            for option in options
        ]

        # Raggruppamento:
        #
        # stesso testo -> lista di indici delle opzioni
        #
        # Esempio:
        #
        # "Ballad of Hwarang Arm Accessory":
        #     [19, 20]

        groups = {}

        for index, option in enumerate(new_options):

            text = option.get(
                "text",
                ""
            )

            # Le opzioni già marcate [NO SET]
            # non devono essere considerate duplicati
            # da questa normalizzazione.

            if text.startswith("[NO SET]"):
                continue

            groups.setdefault(
                text,
                []
            ).append(index)


        # Analizziamo i gruppi duplicati.

        for text, indexes in groups.items():

            # Un solo elemento -> nessun duplicato.

            if len(indexes) < 2:
                continue


            # Cerchiamo VALUE numerici.

            numeric_indexes = []

            for index in indexes:

                value = str(
                    new_options[index].get(
                        "value",
                        ""
                    )
                )

                try:
                    numeric_value = int(value)
                except (ValueError, TypeError):
                    continue

                numeric_indexes.append(
                    (numeric_value, index)
                )


            # Se non abbiamo almeno due VALUE numerici,
            # non possiamo applicare la regola.

            if len(numeric_indexes) < 2:
                continue


            # VALUE maggiore = [NO SET]

            highest_value, highest_index = max(
                numeric_indexes,
                key=lambda item: item[0]
            )


            # Controlliamo che non sia già [NO SET].

            current_text = new_options[
                highest_index
            ].get(
                "text",
                ""
            )


            if not current_text.startswith(
                "[NO SET]"
            ):

                new_options[
                    highest_index
                ]["text"] = (
                    "[NO SET] "
                    + current_text
                )


                print(
                    "[NORMALIZE NO SET] "
                    f"{select_id} | "
                    f"value={highest_value} | "
                    f"{current_text} "
                    "-> "
                    f"[NO SET] {current_text}"
                )


        new_select["options"] = new_options

        result["elements"][
            select_id
        ] = new_select


    return result


# ============================================================
# LOGICA DI FILTRAGGIO
# ============================================================

def keep_option(
    select_id: str,
    option: dict,
    is_first: bool
) -> bool:
    """
    Decide se tenere una singola opzione.
    """

    value = str(
        option.get(
            "value",
            ""
        )
    )

    text = option.get(
        "text",
        ""
    )


    # --------------------------------------------------------
    # 1. PLACEHOLDER
    # --------------------------------------------------------

    if is_first:
        return True


    # --------------------------------------------------------
    # 2. VALUE OVERRIDE
    # --------------------------------------------------------

    if value in VALUE_OVERRIDES.get(
        select_id,
        set()
    ):
        return True


    # --------------------------------------------------------
    # 3. SET GENERICI
    # --------------------------------------------------------

    for keyword in GENERIC_KEYWORDS:

        if keyword in text:
            return True


    # --------------------------------------------------------
    # 4. SET RISTRETTI
    # --------------------------------------------------------

    for keyword, allowed_slots in RESTRICTED_KEYWORDS.items():

        if (
            keyword in text
            and select_id in allowed_slots
        ):
            return True


    # --------------------------------------------------------
    # 5. SCARTA
    # --------------------------------------------------------

    return False


# ============================================================
# ESTRAZIONE SET_NAMES UNICI
# ============================================================

def extract_set_names_from_options(options):
    """Estrae i nomi dei set unici dalle opzioni."""
    set_names = set()
    
    for option in options:
        text = option.get("text", "")
        # Salta i NO SET
        if text.startswith("[NO SET]"):
            continue
        # Estrai il nome del set (prima della parentesi)
        match = re.match(r'^([^(]+?)\s*(?:\(|$)', text)
        if match:
            name = match.group(1).strip()
            if name:
                set_names.add(name)
    
    return sorted(list(set_names))


# ============================================================
# FILTRAGGIO DATI
# ============================================================

def filter_data(data: dict) -> dict:

    result = {
        "elements": {}
    }


    for select_id, select_data in data.get(
        "elements",
        {}
    ).items():

        options = select_data.get(
            "options",
            []
        )

        new_options = []


        for option in options:

            is_first = (
                str(
                    option.get(
                        "value",
                        ""
                    )
                ) == "0"
            )


            if keep_option(
                select_id,
                option,
                is_first
            ):

                new_options.append(
                    option
                )


        new_select = dict(
            select_data
        )

        new_select["options"] = new_options

        result["elements"][
            select_id
        ] = new_select


    return result


# ============================================================
# DIAGNOSTICA
# ============================================================

def print_summary(result: dict) -> None:

    print()
    print("=" * 70)
    print("RISULTATO FILTRAGGIO")
    print("=" * 70)


    for select_id, select_data in result[
        "elements"
    ].items():

        options = select_data[
            "options"
        ]


        print()
        print(
            f"== {select_id} "
            f"({len(options)} opzioni) =="
        )


        for opt in options:

            value = str(
                opt.get(
                    "value",
                    ""
                )
            )

            text = opt.get(
                "text",
                ""
            )


            print(
                f"  {value:>4}  {text}"
            )


# ============================================================
# CONTROLLO DUPLICATI NO SET
# ============================================================

def check_no_set(result: dict) -> None:

    print()
    print("=" * 70)
    print("CONTROLLO [NO SET]")
    print("=" * 70)


    found = False


    for select_id, select_data in result[
        "elements"
    ].items():

        for option in select_data.get(
            "options",
            []
        ):

            text = option.get(
                "text",
                ""
            )

            if text.startswith(
                "[NO SET]"
            ):

                found = True

                value = str(
                    option.get(
                        "value",
                        ""
                    )
                )

                print(
                    f"[NO SET] "
                    f"{select_id} | "
                    f"value={value} | "
                    f"text={text}"
                )


    if not found:

        print(
            "[INFO] Nessuna opzione [NO SET] "
            "presente nel risultato."
        )


# ============================================================
# CONTROLLO BALLAD
# ============================================================

def check_ballad(result: dict) -> None:

    print()
    print("=" * 70)
    print("CONTROLLO BALLAD OF HWARANG")
    print("=" * 70)


    found = False


    for select_id, select_data in result[
        "elements"
    ].items():

        for option in select_data.get(
            "options",
            []
        ):

            text = option.get(
                "text",
                ""
            )

            value = str(
                option.get(
                    "value",
                    ""
                )
            )


            if (
                "Ballad" in text
                or value in {"41", "42"}
            ):

                found = True

                print(
                    f"[BALLAD] "
                    f"{select_id} | "
                    f"value={value} | "
                    f"text={text}"
                )


    if not found:

        print(
            "[ATTENZIONE] Nessuna Ballad trovata "
            "nel risultato filtrato."
        )


# ============================================================
# MAIN
# ============================================================

def main():

    # --------------------------------------------------------
    # Controllo file
    # --------------------------------------------------------

    if not INPUT_FILE.exists():

        print(
            "[ERRORE] Non trovo il file:\n"
            f"  {INPUT_FILE}\n"
        )

        print(
            "Assicurati che il JSON esportato da Ashal "
            "si chiami esattamente:\n"
            "  ashal_accessory_options.json\n"
            "e sia nella stessa cartella dello script."
        )

        return


    # --------------------------------------------------------
    # Lettura JSON
    # --------------------------------------------------------

    with INPUT_FILE.open(
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)


    # --------------------------------------------------------
    # NORMALIZZAZIONE
    # --------------------------------------------------------

    # IMPORTANTISSIMO:
    #
    # La normalizzazione viene fatta PRIMA del filtro.
    #
    # In questo modo una voce che Ashal ha dimenticato
    # di chiamare "[NO SET]" viene corretta prima che
    # il filtro debba decidere cosa farne.

    normalized_data = normalize_duplicate_no_set(
        data
    )


    # --------------------------------------------------------
    # FILTRAGGIO
    # --------------------------------------------------------

    result = filter_data(
        normalized_data
    )


    # ============================================================
    # ESTRAZIONE SET_NAMES UNICI (AGGIUNTA)
    # ============================================================

    # Raccogli TUTTE le opzioni da tutti i select
    all_options = []
    for select_id, select_data in result["elements"].items():
        all_options.extend(select_data.get("options", []))

    # Estrai i set names unici
    set_names = extract_set_names_from_options(all_options)

    # Aggiungi la chiave "set_names" al risultato
    result["set_names"] = set_names


    # --------------------------------------------------------
    # SALVATAGGIO
    # --------------------------------------------------------

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            result,
            f,
            ensure_ascii=False,
            indent=4
        )


    # --------------------------------------------------------
    # DIAGNOSTICA
    # --------------------------------------------------------

    print_summary(
        result
    )

    check_no_set(
        result
    )

    check_ballad(
        result
    )

    # ============================================================
    # STAMPA SET_NAMES ESTRATTI (AGGIUNTA)
    # ============================================================

    print()
    print("=" * 70)
    print("SET_NAMES ESTRATTI")
    print("=" * 70)
    print()
    for name in set_names:
        print(f"  - {name}")
    print()
    print(f"Totale: {len(set_names)} set names trovati.")


    print()
    print("=" * 70)
    print("FILE SALVATO")
    print("=" * 70)

    print(
        OUTPUT_FILE
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()