from pathlib import Path
from playwright.sync_api import sync_playwright
from itertools import product
import json
import time


# ============================================================
# CONFIGURAZIONE
# ============================================================

URL = """https://www.ashal.eu/calcs/equip?$41&slmaw2ww2ow2ow2ow2ow2iw2E1wU!3w102080gxk!3w102080gxk!jgwxx424448ggwx1224488ggww12I5j1g!2g0w10204x1E!i1i2y54agkwExh2y54a8kgExh2y55oaC4E!22080g0w235e!i2w54ackgExh2y54a8kgExh2y54ab0lc1w01020401046as!i98igAx8yh4y94i8Ah8yh4y94i8AlwGj33gEg0w0wg0w2E!410204080g0w10204080g0w10204080g0wc0o0M1w3060c0o0M080w102x222AsSwa8v24k_69JYAgU!3ew!214!36Qw!2866!2_!3aEggcpw!212oCi2g20k4x0w08!317EM04080g0w107!2w108!2c08!bc!dc!4M!8c0801!9c!31!818Gz4zkh6j3xwg!41BAOO0Opcw!45E0E0J0Qc!5k&2wa58kaMEmxma0Im1FI0vE52M8fw910946iceB8uC0dG0rl0SO0zI0i!2zM0r022!2A08Q4hM27w45y8c4gs8wQg4M07gj_yHj0bc6&--------------------ciEkwyL&zmsEpaEcyw&0&&"""

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "ashal_accessory_options.json"
OUTPUT_FILE = BASE_DIR / "ashal_100_results.json"

POWER_SELECTOR = "#skilldmg_breakdown_total3"


# ============================================================
# TEST
# ============================================================

# PRIMA USA 3.
# Quando hai verificato che funziona:
#
# MAX_COMBINATIONS = 100
#
MAX_COMBINATIONS = 3


# Dopo ogni select aspettiamo questo tempo minimo.
WAIT_AFTER_SELECT_MS = 800

# Dopo aver applicato una combinazione,
# aspettiamo che il Power sia stabile.
POWER_STABLE_MS = 700

# Timeout massimo per il ricalcolo.
POWER_TIMEOUT_MS = 15000

# Pausa tra una combinazione e la successiva.
WAIT_BETWEEN_COMBINATIONS_MS = 1500


# ============================================================
# LETTURA JSON
# ============================================================

def load_options():

    data = json.loads(
        INPUT_FILE.read_text(
            encoding="utf-8"
        )
    )

    elements = {}

    # --------------------------------------------------------
    # Supporto formato changed_elements
    # --------------------------------------------------------

    if data.get("changed_elements"):

        for element in data["changed_elements"]:

            element_id = element.get("id")

            if not element_id:
                continue

            elements[element_id] = element

    # --------------------------------------------------------
    # Supporto formato initial_selects
    # --------------------------------------------------------

    elif data.get("initial_selects"):

        elements = data["initial_selects"]

    else:

        raise RuntimeError(
            "Nel JSON non trovo "
            "'changed_elements' né 'initial_selects'."
        )

    result = {}

    for element_id, element in elements.items():

        options = []
        seen = set()

        for option in element.get("options", []):

            value = option.get("value")
            text = option.get("text", "")

            if value is None:
                continue

            # Non testiamo opzioni disabilitate.
            if option.get("disabled", False):
                continue

            # Evita duplicati.
            if value in seen:
                continue

            seen.add(value)

            options.append({
                "value": value,
                "text": text
            })

        if options:
            result[element_id] = options

    return result


# ============================================================
# POWER
# ============================================================

def read_power(page):

    locator = page.locator(
        POWER_SELECTOR
    )

    if locator.count() == 0:
        raise RuntimeError(
            f"Power non trovato: {POWER_SELECTOR}"
        )

    text = locator.inner_text().strip()

    # Esempio:
    #
    # 15 860 682 735.9
    #
    # -> 15860682735.9

    text = text.replace(" ", "")
    text = text.replace("\xa0", "")

    return float(text)


def wait_for_power_stable(page):

    """
    Aspetta che il Power abbia lo stesso valore
    per POWER_STABLE_MS.

    Non ci interessa se il valore è aumentato,
    diminuito oppure è rimasto uguale.
    """

    deadline = (
        time.time()
        + POWER_TIMEOUT_MS / 1000
    )

    last_power = None
    stable_since = None

    while time.time() < deadline:

        try:

            current_power = read_power(page)

        except Exception:

            page.wait_for_timeout(100)
            continue

        # Primo valore letto.
        if last_power is None:

            last_power = current_power
            stable_since = time.time()

        # Valore uguale al precedente.
        elif current_power == last_power:

            elapsed = (
                time.time()
                - stable_since
            ) * 1000

            if elapsed >= POWER_STABLE_MS:

                return current_power

        # Il Power è cambiato.
        else:

            last_power = current_power
            stable_since = time.time()

        page.wait_for_timeout(100)

    # Se abbiamo comunque un valore, lo restituiamo.
    if last_power is not None:
        return last_power

    raise RuntimeError(
        "Timeout durante la lettura del Power."
    )


# ============================================================
# SELECT
# ============================================================

def set_select(page, element_id, value):

    locator = page.locator(
        f"#{element_id}"
    )

    if locator.count() == 0:

        raise RuntimeError(
            f"Select non trovato: #{element_id}"
        )

    # Controlliamo quale valore è attualmente selezionato.
    current_value = locator.input_value()

    # Se è già quello corretto non tocchiamo niente.
    if current_value == value:
        return

    # Cambia il select.
    locator.select_option(
        value=value
    )

    # Piccola pausa per lasciare ad Ashal
    # il tempo di reagire all'evento.
    page.wait_for_timeout(
        WAIT_AFTER_SELECT_MS
    )


# ============================================================
# APPLICA COMBINAZIONE
# ============================================================

def apply_combination(
    page,
    element_ids,
    combination
):

    for element_id, option in zip(
        element_ids,
        combination
    ):

        print(
            f"      → {element_id}: "
            f"{option['text']}"
        )

        set_select(
            page,
            element_id,
            option["value"]
        )

        # Aspettiamo che eventuali eventi JS
        # siano processati.
        page.wait_for_timeout(200)


# ============================================================
# SALVATAGGIO IMMEDIATO
# ============================================================

def save_results(
    results,
    element_ids,
    initial_power
):

    valid_results = [
        x
        for x in results
        if x.get("power") is not None
    ]

    valid_results.sort(
        key=lambda x: x["power"],
        reverse=True
    )

    for rank, result in enumerate(
        valid_results,
        start=1
    ):

        result["rank"] = rank

    output = {

        "tested_combinations":
            len(results),

        "successful_combinations":
            len(valid_results),

        "elements":
            element_ids,

        "initial_power":
            initial_power,

        "results":
            valid_results

    }

    OUTPUT_FILE.write_text(
        json.dumps(
            output,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


# ============================================================
# MAIN
# ============================================================

options_by_element = load_options()

if not options_by_element:

    raise RuntimeError(
        "Nessuna opzione trovata nel JSON."
    )


element_ids = list(
    options_by_element.keys()
)


print()
print("=" * 80)
print("ASHAL - TEST COMBINAZIONI")
print("=" * 80)

print()
print("ELEMENTI:")

for element_id in element_ids:

    print(
        f"  {element_id}: "
        f"{len(options_by_element[element_id])} opzioni"
    )


# ============================================================
# CALCOLO COMBINAZIONI
# ============================================================

total_combinations = 1

for element_id in element_ids:

    total_combinations *= len(
        options_by_element[element_id]
    )


print()
print(
    f"Combinazioni teoriche: "
    f"{total_combinations:,}"
)

print(
    f"Combinazioni da provare: "
    f"{min(total_combinations, MAX_COMBINATIONS)}"
)

print()


# ============================================================
# PLAYWRIGHT
# ============================================================

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=False
    )

    context = browser.new_context()

    page = context.new_page()

    print("Apro Ashal...")

    page.goto(
        URL,
        wait_until="networkidle",
        timeout=120000
    )

    print("Ashal caricato.")

    # --------------------------------------------------------
    # Power iniziale
    # --------------------------------------------------------

    initial_power = wait_for_power_stable(page)

    print()
    print(
        f"POWER INIZIALE: "
        f"{initial_power:,.1f}"
    )

    print()

    # --------------------------------------------------------
    # Combinazioni
    # --------------------------------------------------------

    option_lists = [
        options_by_element[element_id]
        for element_id in element_ids
    ]

    combinations = product(
        *option_lists
    )

    results = []

    for combination_number, combination in enumerate(
        combinations,
        start=1
    ):

        if combination_number > MAX_COMBINATIONS:
            break

        print()
        print("=" * 80)
        print(
            f"COMBINAZIONE "
            f"{combination_number}/"
            f"{MAX_COMBINATIONS}"
        )
        print("=" * 80)

        try:

            # ------------------------------------------------
            # Applica lentamente la combinazione.
            # ------------------------------------------------

            apply_combination(
                page,
                element_ids,
                combination
            )

            print(
                "      Aspetto il ricalcolo..."
            )

            # ------------------------------------------------
            # Aspetta Power stabile.
            # ------------------------------------------------

            power = wait_for_power_stable(
                page
            )

            print()
            print(
                f"      POWER = "
                f"{power:,.1f}"
            )

            # ------------------------------------------------
            # Salva.
            # ------------------------------------------------

            result = {

                "combination_number":
                    combination_number,

                "power":
                    power,

                "combination": {

                    element_id: {

                        "value":
                            option["value"],

                        "text":
                            option["text"]

                    }

                    for element_id, option
                    in zip(
                        element_ids,
                        combination
                    )

                }

            }

            results.append(result)

            # Salviamo SUBITO.
            save_results(
                results,
                element_ids,
                initial_power
            )

        except Exception as error:

            print()
            print(
                f"      ERRORE: {error}"
            )

            result = {

                "combination_number":
                    combination_number,

                "power":
                    None,

                "error":
                    str(error),

                "combination": {

                    element_id: {

                        "value":
                            option["value"],

                        "text":
                            option["text"]

                    }

                    for element_id, option
                    in zip(
                        element_ids,
                        combination
                    )

                }

            }

            results.append(result)

            save_results(
                results,
                element_ids,
                initial_power
            )

        # ----------------------------------------------------
        # Pausa tra combinazioni.
        # ----------------------------------------------------

        print(
            f"      Pausa "
            f"{WAIT_BETWEEN_COMBINATIONS_MS} ms..."
        )

        page.wait_for_timeout(
            WAIT_BETWEEN_COMBINATIONS_MS
        )


    # ========================================================
    # RISULTATI FINALI
    # ========================================================

    valid_results = [
        x
        for x in results
        if x.get("power") is not None
    ]

    valid_results.sort(
        key=lambda x: x["power"],
        reverse=True
    )

    print()
    print()
    print("=" * 80)
    print("RISULTATI")
    print("=" * 80)

    print()

    for result in valid_results[:20]:

        print(
            f"#{result['rank'] if 'rank' in result else '-':>3} "
            f"{result['power']:,.1f}"
        )

        for element_id, option in (
            result["combination"].items()
        ):

            print(
                f"      {element_id}: "
                f"{option['text']}"
            )

        print()


    if valid_results:

        best = valid_results[0]

        print("=" * 80)
        print("MIGLIORE COMBINAZIONE")
        print("=" * 80)

        print()

        print(
            f"POWER: "
            f"{best['power']:,.1f}"
        )

        print()

        for element_id, option in (
            best["combination"].items()
        ):

            print(
                f"{element_id}: "
                f"{option['text']}"
            )

    print()
    print("=" * 80)
    print("TEST TERMINATO")
    print("=" * 80)

    print()
    print(
        f"Risultati salvati in:"
    )
    print(
        OUTPUT_FILE
    )

    print()

    input(
        "Premi INVIO per chiudere Ashal..."
    )

    browser.close()