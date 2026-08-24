from pathlib import Path
from playwright.sync_api import sync_playwright
import json


# ============================================================
# CONFIG
# ============================================================

URL = """https://www.ashal.eu/calcs/equip?$41&slmaw2ww2ow2ow2ow2ow2iw2E1wU!3w102080gxk!jgwxx424448ggwx1224488ggww12I5j1g!2g0w10204x1E!i1i2y54agkwExh2y54a8kgExh2y55oaC4E!22080g0w235e!i2w54ackgExh2y54a8kgExh2y54ab0lc1w01020401046as!i98igAx8yh4y94i8Ah8yh4y94i8AlwGj33gEg0w0wg0w2E!410204080g0w10204080g0w10204080g0wc0o0M1w3060c0o0M080w102x222AsSwa8v24k_69JYAgU!3ew!214!36Qw!2866!2_!3aEggcpw!212oCi2g20k4x0w08!317EM04080g0w107!2w108!2c08!bc!dc!4M!8c0801!9c!31!818Gz4zkh6j3xwg!41BAOO0Opcw!45E0E0J0Qc!5k&2wa58kaMEmxma0Im1FI0vE52M8fw910946iceB8uC0dG0rl0SO0zI0i!2zM0r022!2A08Q4hM27w45y8c4gs8wQg4M07gj_yHj0bc6&--------------------ciEkwyL&zmsEpaEcyw&0&&"""

OUTPUT_FILE = (
    Path(__file__).resolve().parent
    / "ashal_accessory_options.json"
)

# Le 12 categorie note (accessori)
SELECT_IDS = [
    "accs_wepcos_select",
    "accs_wepacc_ib_select",
    "accs_support_ib_select",
    "accs_facetop_ib_select",
    "accs_topacc_ib_select",
    "accs_botacc_ib_select",
    "accs_facemid_ib_select",
    "accs_facebot_ib_select",
    "accs_faceear_ib_select",
    "accs_arm_ib_select",
    "accs_neck_ib_select",
    "accs_ring_ib_select",
]


# ============================================================
# ESTRAZIONE DIRETTA (senza click)
# ============================================================

def extract_select_data(page, select_id):
    """Legge direttamente dal <select> nativo (nascosto sotto Select2)
    tutte le opzioni e la selezione attuale, senza bisogno di aprire
    il dropdown."""

    return page.evaluate(
        """(id) => {
            const select = document.getElementById(id);
            if (!select) return null;

            const options = Array.from(select.options)
                .filter(o => !o.disabled)
                .map(o => ({
                    value: o.value,
                    text: o.text.trim()
                }));

            const selected = select.selectedOptions.length
                ? select.selectedOptions[0]
                : null;

            const selectedData = selected
                ? { value: selected.value, text: selected.text.trim() }
                : null;

            return {
                id: id,
                selected: selectedData,
                options: options,
                selectedHistory: selectedData ? [selectedData] : []
            };
        }""",
        select_id,
    )


# ============================================================
# MAIN
# ============================================================

with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    print()
    print("=" * 70)
    print("ASHAL ACCESSORY EXTRACTOR (automatico)")
    print("=" * 70)
    print()

    print("Apro Ashal...")
    page.goto(URL, wait_until="networkidle", timeout=120000)
    print("Ashal caricato.")
    print()

    print(f"Estraggo {len(SELECT_IDS)} categorie note...")
    print()

    elements = {}
    missing = []

    for select_id in SELECT_IDS:
        data = extract_select_data(page, select_id)

        if data is None:
            missing.append(select_id)
            print(f"[MANCA] {select_id}: select non trovato nel DOM.")
            continue

        elements[select_id] = data

        selected_text = (
            data["selected"]["text"] if data["selected"] else "(nessuna selezione)"
        )

        print(
            f"[OK] {select_id:28} "
            f"{len(data['options']):3} opzioni  |  selezionato: {selected_text}"
        )

    print()
    print("=" * 70)

    if missing:
        print("ATTENZIONE: alcune categorie non sono state trovate:")
        for select_id in missing:
            print(f"  - {select_id}")
        print()
        print(
            "Possibili cause: id diverso da quello atteso, oppure la "
            "sezione non è ancora stata renderizzata (es. dietro un tab "
            "che va aperto prima). In quel caso apri manualmente quella "
            "sezione su Ashal e rilancia lo script, oppure usa la "
            "versione manuale con il tracker basato sui click."
        )
        print("=" * 70)
        print()

    else:
        print(f"Tutte le {len(SELECT_IDS)} categorie estratte correttamente.")
        print("=" * 70)
        print()

    # ------------------------------------------------------------
    # SALVATAGGIO
    # ------------------------------------------------------------

    output = {"elements": elements}

    OUTPUT_FILE.write_text(
        json.dumps(output, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Salvato in:\n{OUTPUT_FILE}")
    print()

    input("Premi INVIO per chiudere Ashal...")

    browser.close()